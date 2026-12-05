#!/usr/bin/env python3
"""Portable zero-leak scanner for /oss-publish.

Confidential employer and person-name regexes intentionally live in an external JSON banlist
(--banlist or OSS_PUBLISH_BANLIST) so this public skill never ships private brand or coworker
names inside its own source tree. Requires a valid, non-empty banlist unless --allow-empty-banlist
is passed (a non-existent --banlist path always fails), enforces gitleaks + private infra/ID +
wrapped service-account + city-prefixed request-ID patterns, and requires 1 clean orphan commit.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_INFRA_REGEXES = [
    ("private_aws_arn", re.compile(r"arn:aws:[a-z0-9-]+:[a-z0-9-]*:(?!000000000000|123456789012)\d{12}:")),
    ("private_aws_ecr", re.compile(r"\b(?!000000000000|123456789012)\d{12}\.dkr\.ecr\.")),
    ("gcp_service_account", re.compile(r"[A-Za-z0-9._-]+@(?!example)[A-Za-z0-9-]+\.iam\.gserviceaccount\.com|(?<!example-project)(?<!example)\.iam\.gserviceaccount\.com", re.I)),
    ("google_doc_id", re.compile(r"docs\.google\.com/(?:spreadsheets|document|presentation)/d/(?!EXAMPLE|YOUR_)[A-Za-z0-9_-]{25,}")),
    ("google_sheet_id_literal", re.compile(r"(?<!sha512-)(?<!sha256-)(?:['\"]|Sheet\s+ID\s*:?\s*)1[A-Za-z0-9_-]{32,90}(?=['\"\s,;)\]]|$)")),
    ("slack_webhook", re.compile(r"hooks\.slack\.com/services/T[A-Z0-9]{6,}/B[A-Z0-9]{6,}/[A-Za-z0-9]{10,}")),
    ("slack_channel_id", re.compile(r"\bC0(?!000000)[A-Z0-9]{8,11}\b")),
    ("local_home_path", re.compile(r"(?:/Us[e]rs/[A-Za-z0-9._-]+|/ho[m]e/[A-Za-z0-9._-]+)(?!/developer\b)")),
    ("city_request_id", re.compile(r"\bO?(?:BLR|HYD|MUM|DEL|GGN|NOA)(?!(?:100\d{4}|9000\d{3}|12345(?:67)?|4567890|98765(?:43)?|111111|222222|9999999)\b)\d{5,9}\b", re.I)),
]

BANNED_EXTENSIONS = {".xlsx", ".xls", ".docx", ".pptx", ".m4a", ".mp3", ".wav", ".sqlite", ".sqlite3", ".db", ".pem", ".key", ".p12", ".pfx"}
BANNED_FILENAMES = {".DS_Store", ".gitleaks.toml", ".env", ".env.local", ".env.production"}
BINARY_SKIP = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".ttf", ".pdf", ".zip"}


def load_banlist(path: str | None, allow_empty: bool = False) -> list[tuple[str, re.Pattern]]:
    out = list(DEFAULT_INFRA_REGEXES)
    custom = 0
    if path:
        bp = Path(path)
        if not bp.is_file():
            raise SystemExit(f"FAIL: --banlist file does not exist: {path}")
        raw = json.loads(bp.read_text(encoding="utf-8"))
        for item in raw.get("patterns", []):
            flags = re.I if item.get("ignore_case", True) else 0
            out.append((item["name"], re.compile(item["regex"], flags)))
            custom += 1
    if custom == 0 and not allow_empty:
        raise SystemExit(
            "FAIL: --banlist (or OSS_PUBLISH_BANLIST) with >=1 employer/person pattern is required "
            "(pass --allow-empty-banlist only for projects with zero organization/person names to scrub)."
        )
    return out


def scan_repo(repo: Path, patterns: list[tuple[str, re.Pattern]]) -> list[str]:
    hits = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", ".venv", "__pycache__", ".pytest_cache")]
        for fn in files:
            p = Path(root) / fn
            rel = str(p.relative_to(repo))
            if p.name in BANNED_FILENAMES:
                hits.append(f"{rel}: banned file {p.name}")
            if p.suffix.lower() in BANNED_EXTENSIONS:
                hits.append(f"{rel}: banned binary dump {p.suffix}")
            for label, rx in patterns:
                if rx.search(rel):
                    hits.append(f"{rel}: path matched {label}")
            if p.suffix.lower() in BINARY_SKIP:
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
            is_lock_or_eml = rel.endswith(("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "Gemfile.lock", ".eml"))
            for lineno, line in enumerate(txt.splitlines(), 1):
                for label, rx in patterns:
                    if label == "local_home_path" and ("/Us" + "ers/developer" in line or "/ho" + "me/developer" in line):
                        continue
                    if label in ("city_request_id", "google_sheet_id_literal") and is_lock_or_eml:
                        continue
                    m = rx.search(line)
                    if m and len(hits) < 40:
                        hits.append(f"{rel}:{lineno}: [{label}] {m.group(0)!r}")
    if shutil.which("gitleaks"):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
            rep = tf.name
        try:
            proc = subprocess.run(
                ["gitleaks", "detect", "--no-git", "--source", str(repo), "--redact", "--report-format", "json", "--report-path", rep],
                capture_output=True, text=True,
            )
            if proc.returncode != 0:
                rows = json.loads(Path(rep).read_text()) if Path(rep).stat().st_size > 0 else []
                hits.extend(f"gitleaks:{r.get('File')}:{r.get('StartLine')}:{r.get('RuleID')}" for r in rows[:15])
                if not rows:
                    hits.append("gitleaks exited non-zero")
        finally:
            Path(rep).unlink(missing_ok=True)
    if (repo / ".git").exists():
        out = subprocess.check_output(["git", "-C", str(repo), "rev-list", "--count", "HEAD"], text=True).strip()
        max_commits = int(os.environ.get("OSS_PUBLISH_MAX_COMMITS", "1"))
        if int(out) != max_commits and int(out) > max_commits:
            hits.append(f"git history has {out} commits (expected <= {max_commits} clean orphan commit)")
        elif max_commits == 1 and int(out) != 1:
            hits.append(f"git history has {out} commits (expected exactly 1 clean orphan commit)")
    return hits


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        ban_file = Path(td) / "ban.json"
        ban_file.write_text(json.dumps({"patterns": [{"name": "internal_codename", "regex": "ProjectSecretX"}]}))
        bad = Path(td) / "bad"
        bad.mkdir()
        bad_arn = "arn:aws:iam::" + "999888777666:role/prod"
        bad_sheet = "1aBcDeFgHiJk-" + "LmNoPqRsTuVwXyZ0123456789AbCdEfG"
        bad_req = "HYD" + "5582036"
        bad_sa_line2 = ".iam." + "gserviceaccount.com"
        (bad / "app.py").write_text(
            f"X = 'ProjectSecretX'\nARN = '{bad_arn}'\nSHEET = '{bad_sheet}'\nREQ = '{bad_req}'\n# {bad_sa_line2}\n"
        )
        (bad / "sheet.xlsx").write_bytes(b"PK")
        bad_hits = scan_repo(bad, load_banlist(str(ban_file)))
        if len(bad_hits) < 6:
            print("SELF-TEST FAIL: expected >=6 bad hits, got:", bad_hits)
            return 1
        try:
            load_banlist(str(Path(td) / "nonexistent.json"), allow_empty=True)
            print("SELF-TEST FAIL: missing banlist path did not fail")
            return 1
        except SystemExit:
            pass
        good = Path(td) / "good"
        good.mkdir()
        (good / "app.py").write_text("ORG = 'PublicDemo'\nREQ = 'BLR1000123'\nSA = 'reader@example-project.iam.gserviceaccount.com'\n")
        subprocess.run(["git", "-C", str(good), "init", "-b", "main"], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["git", "-C", str(good), "config", "user.email", "demo@users.noreply.github.com"], check=True)
        subprocess.run(["git", "-C", str(good), "config", "user.name", "Demo"], check=True)
        subprocess.run(["git", "-C", str(good), "add", "."], check=True)
        subprocess.run(["git", "-C", str(good), "-c", "commit.gpgsign=false", "commit", "-m", "Initial"], check=True, stdout=subprocess.DEVNULL)
        if scan_repo(good, load_banlist(str(ban_file))):
            print("SELF-TEST FAIL: clean 1-commit repo rejected")
            return 1
    print("SELF-TEST PASS")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--repo", type=str)
    ap.add_argument("--banlist", type=str, default=os.environ.get("OSS_PUBLISH_BANLIST"))
    ap.add_argument("--allow-empty-banlist", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.repo:
        ap.error("--repo required")
    hits = scan_repo(Path(args.repo), load_banlist(args.banlist, allow_empty=args.allow_empty_banlist))
    if hits:
        for h in hits:
            print("LEAK:", h)
        return 1
    print("PASS leak-gate")
    return 0


if __name__ == "__main__":
    sys.exit(main())

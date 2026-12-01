#!/usr/bin/env python3
"""Portable zero-leak scanner for /oss-publish.

Checks custom banlist regexes (from JSON file or OSS_PUBLISH_BANLIST), private IP/path/ARN/ID
patterns, banned binary dump extensions, gitleaks, and clean orphan git history.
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
    ("gcp_service_account", re.compile(r"[A-Za-z0-9._-]+@(?!example)[A-Za-z0-9-]+\.iam\.gserviceaccount\.com", re.I)),
    ("google_doc_id", re.compile(r"docs\.google\.com/(?:spreadsheets|document|presentation)/d/(?!EXAMPLE|YOUR_)[A-Za-z0-9_-]{25,}")),
    ("google_sheet_id_literal", re.compile(r"(?<!sha512-)(?<!sha256-)(?:['\"]|Sheet\s+ID\s*:?\s*)1[A-Za-z0-9_-]{32,90}(?=['\"\s,;)\]]|$)")),
    ("slack_webhook", re.compile(r"hooks\.slack\.com/services/T[A-Z0-9]{6,}/B[A-Z0-9]{6,}/[A-Za-z0-9]{10,}")),
    ("slack_channel_id", re.compile(r"\bC0(?!000000)[A-Z0-9]{8,11}\b")),
    ("local_home_path", re.compile(r"(?:/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+)(?!/developer\b)")),
]

BANNED_EXTENSIONS = {".xlsx", ".xls", ".docx", ".pptx", ".m4a", ".mp3", ".wav", ".sqlite", ".sqlite3", ".db", ".pem", ".key", ".p12", ".pfx"}
BANNED_FILENAMES = {".DS_Store", ".gitleaks.toml", ".env", ".env.local", ".env.production"}
BINARY_SKIP = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".ttf", ".pdf", ".zip"}


def load_banlist(path: str | None) -> list[tuple[str, re.Pattern]]:
    out = list(DEFAULT_INFRA_REGEXES)
    if path and Path(path).is_file():
        raw = json.loads(Path(path).read_text())
        for item in raw.get("patterns", []):
            flags = re.I if item.get("ignore_case", True) else 0
            out.append((item["name"], re.compile(item["regex"], flags)))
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
            for lineno, line in enumerate(txt.splitlines(), 1):
                for label, rx in patterns:
                    if label == "local_home_path" and ("/Users/developer" in line or "/home/developer" in line):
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
        if int(out) > 15:
            hits.append(f"git history has {out} commits (>15 suggests cloned private history)")
    return hits


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        ban_file = Path(td) / "ban.json"
        ban_file.write_text(json.dumps({"patterns": [{"name": "internal_codename", "regex": "ProjectSecretX"}]}))
        bad = Path(td) / "bad"
        bad.mkdir()
        bad_arn = "arn:aws:iam::" + "999888777666:role/prod"
        bad_sheet = "1aBcDeFgHiJk-" + "LmNoPqRsTuVwXyZ0123456789AbCdEfG"
        (bad / "app.py").write_text(f"X = 'ProjectSecretX'\nARN = '{bad_arn}'\nSHEET = '{bad_sheet}'\n")
        (bad / "sheet.xlsx").write_bytes(b"PK")
        if len(scan_repo(bad, load_banlist(str(ban_file)))) < 3:
            print("SELF-TEST FAIL: bad repo not caught")
            return 1
        good = Path(td) / "good"
        good.mkdir()
        (good / "app.py").write_text("ORG = 'PublicDemo'\n")
        if scan_repo(good, load_banlist(str(ban_file))):
            print("SELF-TEST FAIL: clean repo rejected")
            return 1
    print("SELF-TEST PASS")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--repo", type=str)
    ap.add_argument("--banlist", type=str, default=os.environ.get("OSS_PUBLISH_BANLIST"))
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.repo:
        ap.error("--repo required")
    hits = scan_repo(Path(args.repo), load_banlist(args.banlist))
    if hits:
        for h in hits:
            print("LEAK:", h)
        return 1
    print("PASS leak-gate")
    return 0


if __name__ == "__main__":
    sys.exit(main())

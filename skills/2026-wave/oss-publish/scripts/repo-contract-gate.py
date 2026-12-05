#!/usr/bin/env python3
"""repo-contract-gate.py — Verifies every public OSS repo satisfies the full handover,
configurability, AI-discovery, PRD/PR-FAQ/HLD/LLD, sanitized PNG screen, and smoke-compile contract.
"""
from __future__ import annotations

import argparse
import json
import os
import py_compile
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(os.environ.get("OSS_PUBLISH_ROOT", str(Path.cwd())))
MANIFEST_PATH = ROOT / "meta" / "manifest.json"
REPOS_DIR = ROOT / "repos"
UPGRADES_DIR = ROOT / "upgrades"

REQUIRED_DOCS = [
    ("docs/PRD.md", 600),
    ("docs/PR-FAQ.md", 600),
    ("docs/HLD.md", 600),
    ("docs/LLD.md", 600),
    ("docs/RESEARCH-2026.md", 600),
]

PLACEHOLDER_RX = re.compile(r"<(?:TODO|TBD|INSERT|FILL_ME|PLACEHOLDER)[^>]*>", re.I)


def check_repo_contract(repo: Path, is_upgrade: bool = False) -> list[str]:
    errs = []
    if not repo.exists():
        return [f"{repo.name}: directory missing"]

    # Optional GitHub profile README repo (`OSS_PROFILE_REPO`) has a compact profile contract: README.md + llms.txt + llms-full.txt + AI-README.md + ai-manifest.json
    if repo.name == os.environ.get("OSS_PROFILE_REPO", "__profile_readme__"):
        for req, min_b in [("README.md", 800), ("llms.txt", 300), ("llms-full.txt", 600), ("AI-README.md", 400), ("ai-manifest.json", 300)]:
            p = repo / req
            if not p.is_file() or p.stat().st_size < min_b:
                errs.append(f"{repo.name}: missing or too small {req} (<{min_b}B)")
        return errs

    core_files = [
        ("LICENSE", 500),
        ("README.md", 800),
        ("AI-README.md", 600),
        ("llms.txt", 250),
        ("llms-full.txt", 1200),
        ("ai-manifest.json", 300),
        (".well-known/agent.json", 250),
        ("AGENTS.md", 250),
    ]
    if not is_upgrade:
        core_files.append((".env.example", 80))

    for rel, min_b in core_files + REQUIRED_DOCS:
        p = repo / rel
        if not p.is_file():
            errs.append(f"{repo.name}: missing required file {rel}")
            continue
        sz = p.stat().st_size
        if sz < min_b:
            errs.append(f"{repo.name}: {rel} too short ({sz}B < {min_b}B)")
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if PLACEHOLDER_RX.search(txt):
            errs.append(f"{repo.name}: {rel} contains unresolved placeholder token")

    # Verify AI-README frontmatter keys
    ai_rm = repo / "AI-README.md"
    if ai_rm.is_file():
        t = ai_rm.read_text(encoding="utf-8", errors="ignore")
        for key in ("capabilities:", "when_to_use:", "inputs_required:", "quickstart:"):
            if key not in t:
                errs.append(f"{repo.name}: AI-README.md missing machine key {key!r}")

    # Verify llms.txt starts with `# `
    llms = repo / "llms.txt"
    if llms.is_file():
        t = llms.read_text(encoding="utf-8", errors="ignore").lstrip()
        if not t.startswith("# "):
            errs.append(f"{repo.name}: llms.txt must start with '# <Title>' per llmstxt.org")

    # Verify rendered PNG screens in docs/screens/*.png (>=2 for new -public, >=1 for upgrades)
    screens_dir = repo / "docs" / "screens"
    pngs = sorted(screens_dir.glob("*.png")) if screens_dir.is_dir() else []
    min_pngs = 1 if is_upgrade else 2
    if len(pngs) < min_pngs:
        errs.append(f"{repo.name}: expected >={min_pngs} sanitized screen PNGs under docs/screens/, found {len(pngs)}")
    else:
        for png in pngs:
            data = png.read_bytes()
            if len(data) < 2048 or not data.startswith(b"\x89PNG\r\n\x1a\n"):
                errs.append(f"{repo.name}: invalid or tiny PNG {png.name} ({len(data)}B)")

    # Verify at least one real code/skill/formula/vault artifact outside docs/
    code_count = 0
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in (".git", "docs", "node_modules", ".venv", "__pycache__")]
        for fn in files:
            if fn not in ("LICENSE", "README.md", "AI-README.md", "llms.txt", "llms-full.txt", "ai-manifest.json", "AGENTS.md", ".gitignore", ".env.example"):
                code_count += 1
    if code_count < 2:
        errs.append(f"{repo.name}: fewer than 2 implementation files outside docs/ ({code_count})")

    # Verify ai-manifest.json machine keys
    aim = repo / "ai-manifest.json"
    if aim.is_file():
        try:
            mdata = json.loads(aim.read_text(encoding="utf-8"))
            for mk in ("@type", "name", "codeRepository", "llmsTxt", "llmsFullTxt", "searchQueries", "capabilities"):
                if mk not in mdata:
                    errs.append(f"{repo.name}: ai-manifest.json missing key {mk!r}")
        except Exception as e:
            errs.append(f"{repo.name}: ai-manifest.json invalid JSON: {e}")

    return errs


def smoke_check_repo(repo: Path) -> list[str]:
    errs = []
    with tempfile.NamedTemporaryFile(suffix=".pyc") as tf_pyc:
        for root, dirs, files in os.walk(repo):
            dirs[:] = [d for d in dirs if d not in (".git", "node_modules", ".venv", "__pycache__", "vendor")]
            for fn in files:
                p = Path(root) / fn
                rel = str(p.relative_to(repo))
                if p.suffix == ".py":
                    try:
                        py_compile.compile(str(p), cfile=tf_pyc.name, doraise=True)
                    except Exception as e:
                        errs.append(f"{repo.name}:{rel}: py_compile error: {e}")
                elif p.suffix == ".sh":
                    first_line = ""
                    try:
                        first_line = p.read_text(encoding="utf-8", errors="ignore").splitlines()[0]
                    except Exception:
                        pass
                    shell_bin = "zsh" if "zsh" in first_line else "bash"
                    proc = subprocess.run([shell_bin, "-n", str(p)], stderr=subprocess.PIPE, text=True)
                    if proc.returncode != 0:
                        errs.append(f"{repo.name}:{rel}: {shell_bin} -n error: {proc.stderr.strip()[:140]}")
                elif p.suffix == ".json" and p.name not in ("tsconfig.json", "devcontainer.json"):
                    try:
                        txt = p.read_text(encoding="utf-8")
                        if not p.name.startswith("tsconfig"):
                            json.loads(txt)
                    except Exception as e:
                        errs.append(f"{repo.name}:{rel}: invalid JSON: {e}")
                if len(errs) >= 20:
                    return errs
    return errs


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        inc = Path(td) / "incomplete-public"
        inc.mkdir()
        (inc / "README.md").write_text("# Short\n")
        errs = check_repo_contract(inc)
        if not errs:
            print("SELF-TEST FAIL: incomplete repo passed contract gate")
            return 1

        ok = Path(td) / "complete-public"
        (ok / "docs" / "screens").mkdir(parents=True)
        (ok / "src").mkdir(parents=True)
        (ok / "LICENSE").write_text("MIT License\n\n" + ("Permission is hereby granted, free of charge. " * 15))
        (ok / "README.md").write_text("# Sample Public Tool\n\n" + ("Plain documentation explaining setup, configuration, and usage. " * 20))
        (ok / "AI-README.md").write_text(
            "---\ncapabilities:\n  - demo\nwhen_to_use:\n  - testing\ninputs_required:\n  - API_URL\nquickstart:\n  - cp .env.example .env\n---\n"
            + ("Machine-readable architecture and adaptation guide for AI coding agents. " * 12)
        )
        (ok / "llms.txt").write_text("# Sample Public Tool\n\n> Configurable open-source tool.\n\n" + ("- [PRD](docs/PRD.md): Product requirements\n" * 8))
        (ok / "llms-full.txt").write_text("# Sample Public Tool — Complete Corpus\n\n" + ("Detailed architecture, configuration, and API reference for AI agents. " * 25))
        (ok / "ai-manifest.json").write_text(json.dumps({
            "@context": "https://schema.org",
            "@type": "SoftwareSourceCode",
            "name": "complete-public",
            "codeRepository": "https://github.com/example-owner/complete-public",
            "llmsTxt": "https://example-owner.github.io/repos/complete-public/llms.txt",
            "llmsFullTxt": "https://example-owner.github.io/repos/complete-public/llms-full.txt",
            "searchQueries": ["open source sample tool", "self hosted configurable workflow"],
            "capabilities": ["demo", "testing"],
            "description": "Configurable open-source reference architecture with synthetic fixtures and tests."
        }, indent=2))
        (ok / ".well-known").mkdir(exist_ok=True)
        (ok / ".well-known" / "agent.json").write_text(json.dumps({
            "schema_version": "1.0",
            "name": "complete-public",
            "url": "https://example-owner.github.io/repos/complete-public/",
            "documentationUrl": "https://example-owner.github.io/repos/complete-public/llms-full.txt",
            "capabilities": ["demo", "testing"]
        }, indent=2) + "\n" + (" " * 80))
        (ok / "AGENTS.md").write_text("# Agent Instructions\n\n" + ("Run tests and configure via .env.example before deploying. " * 8))
        (ok / ".env.example").write_text(
            "ORG_NAME=NorthstarOps\nPORT=8080\nDATABASE_URL=postgresql://localhost:5432/app\nLOG_LEVEL=info\n"
        )
        for doc_name in ("PRD.md", "PR-FAQ.md", "HLD.md", "LLD.md", "RESEARCH-2026.md"):
            (ok / "docs" / doc_name).write_text(f"# {doc_name}\n\n" + ("Detailed generalized specification section for adopters. " * 15))
        # Valid PNG header + >2KB bytes (2 screens)
        (ok / "docs" / "screens" / "overview.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 3000)
        (ok / "docs" / "screens" / "workflow.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 3000)
        (ok / "src" / "main.py").write_text("def main():\n    return 42\n")
        (ok / "src" / "config.py").write_text("PORT = 8080\n")

        ok_errs = check_repo_contract(ok) + smoke_check_repo(ok)
        if ok_errs:
            print("SELF-TEST FAIL: complete fixture failed:", ok_errs)
            return 1
    print("SELF-TEST PASS: incomplete fixture rejected, complete fixture accepted")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--repo", type=str)
    ap.add_argument("--is-upgrade", action="store_true")
    ap.add_argument("--smoke", type=str)
    ap.add_argument("--all-new", action="store_true")
    ap.add_argument("--check-configurability", action="store_true")
    ap.add_argument("--check-docs-and-screens", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return run_self_test()
    if args.smoke:
        r = Path(args.smoke)
        errs = smoke_check_repo(r)
        if errs:
            for e in errs:
                print("SMOKE FAIL:", e)
            return 1
        print(f"SMOKE PASS: {r.name}")
        return 0
    if args.repo:
        r = Path(args.repo)
        errs = check_repo_contract(r, is_upgrade=args.is_upgrade) + smoke_check_repo(r)
        if errs:
            for e in errs:
                print("CONTRACT FAIL:", e)
            return 1
        print(f"CONTRACT PASS: {r.name}")
        return 0

    m = json.loads(MANIFEST_PATH.read_text())
    new_dirs = [REPOS_DIR / item["slug"] for item in m["new_public_repos"]]
    upg_dirs = [UPGRADES_DIR / item["slug"] for item in m["existing_public_upgrades"]]

    errs = []
    if args.all_new or args.check_configurability or args.check_docs_and_screens:
        for d in new_dirs:
            errs.extend(check_repo_contract(d, is_upgrade=False))
            if args.all_new:
                errs.extend(smoke_check_repo(d))
    if args.check_docs_and_screens:
        for d in upg_dirs:
            errs.extend(check_repo_contract(d, is_upgrade=True))

    if errs:
        for e in errs[:40]:
            print("FAIL:", e)
        return 1
    print("PASS repo-contract-gate")
    return 0


if __name__ == "__main__":
    sys.exit(main())

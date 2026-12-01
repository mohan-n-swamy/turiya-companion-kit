#!/usr/bin/env python3
"""Self-contained plain-English anti-slop prose linter for /oss-publish."""
from __future__ import annotations
import re, sys
from pathlib import Path

BANNED = re.compile(
    r"\b(?:delve|tapestry|testament\s+to|seamless(?:ly)?|unlock\s+the\s+power|game[- ]changer|"
    r"paradigm\s+shift|cutting[- ]edge|battle[- ]tested\s+synergy|ever[- ]evolving)\b",
    re.I,
)

def main() -> int:
    if "--self-test" in sys.argv:
        assert BANNED.search("Let us delve into this seamless tapestry")
        assert not BANNED.search("Copy .env.example to .env and run pytest.")
        print("SELF-TEST PASS")
        return 0
    errs = []
    for arg in sys.argv[1:]:
        if arg.startswith("-"):
            continue
        p = Path(arg)
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for idx, line in enumerate(txt.splitlines(), 1):
            m = BANNED.search(line)
            if m:
                errs.append(f"{p}:{idx}: banned filler phrase {m.group(0)!r}")
    if errs:
        for e in errs:
            print("PROSE-LINT FAIL:", e)
        return 1
    print("PROSE-LINT PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())

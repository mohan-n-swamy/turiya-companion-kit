#!/usr/bin/env python3
"""Build one upload-ready ZIP per skill for the Claude apps (claude.ai, Desktop, mobile).

    python3 scripts/make-app-zips.py [out_dir]      # default: dist/app-skills

Each ZIP holds the skill folder at its top level (<name>/SKILL.md ...), which is
the shape the app's "Upload a skill" button expects. The app accepts only the
standard frontmatter keys (name, description, license, compatibility, metadata,
allowed-tools), so any other key (for example `pillar:`) is moved under
`metadata:` in the zipped copy. The files in skills/ are never changed.
Standard library only.
"""
import json
import re
import sys
import zipfile
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else KIT / "dist" / "app-skills"
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
SKIP_DIRS = {"__pycache__", ".pytest_cache", "tests"}


def split_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return (m.group(1), text[m.end():]) if m else (None, text)


def blocks(fm):
    """Top-level YAML keys with their (possibly multi-line) values, in order."""
    out, cur = [], None
    for line in fm.splitlines():
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):(.*)$", line)
        if m:
            cur = [m.group(1), [line]]
            out.append(cur)
        elif cur:
            cur[1].append(line)
    return out


def flat(lines):
    """A key's value as one string: inline value plus any continuation lines."""
    first = lines[0].split(":", 1)[1].strip()
    rest = [l.strip().lstrip("- ").strip() for l in lines[1:] if l.strip()]
    if first in (">", "|", ">-", "|-"):
        first = ""
    return " ".join(x for x in [first, *rest] if x).strip().strip("'\"")


def normalize(text):
    text = text.replace("\r\n", "\n")
    fm, body = split_frontmatter(text)
    if fm is None:
        return text
    keep, meta = [], {}
    for key, lines in blocks(fm):
        if key == "metadata":
            # re-read the existing block's children at any indent, as key: value
            for child in blocks("\n".join(l.strip() for l in lines[1:] if l.strip())):
                meta[child[0]] = flat(child[1])
        elif key == "description":
            keep.append(f"description: {json.dumps(flat(lines), ensure_ascii=False)}")  # quoted: safe for any ': ' inside
        elif key in ALLOWED:
            keep.extend(lines)
        else:
            value = flat(lines)
            if value:
                meta[key] = value
    if meta:
        keep.append("metadata:")
        keep.extend(f"  {k}: {json.dumps(v)}" for k, v in meta.items())  # always a quoted string
    return "---\n" + "\n".join(keep) + "\n---\n" + body


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = 0
    for skill_md in sorted(KIT.glob("skills/*/*/SKILL.md")):
        src = skill_md.parent
        name = src.name
        with zipfile.ZipFile(OUT / f"{name}.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(src.rglob("*")):
                if not f.is_file() or SKIP_DIRS & set(f.relative_to(src).parts) or f.name == ".DS_Store":
                    continue
                arc = f"{name}/{f.relative_to(src).as_posix()}"
                if f == skill_md:
                    z.writestr(arc, normalize(f.read_text()))
                else:
                    z.write(f, arc)
        made += 1
    print(f"{made} skill zips in {OUT}")


if __name__ == "__main__":
    main()

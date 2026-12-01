#!/usr/bin/env python3
"""Updates <owner>.github.io with a repo's llms.txt, llms-full.txt, ai-manifest.json,
Schema.org SoftwareSourceCode HTML page, and sitemap.xml, then pushes URLs to IndexNow.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--owner", required=True, help="GitHub username or org owning <owner>.github.io")
    ap.add_argument("--repo-dir", required=True, help="Local path to the verified public repo")
    args = ap.parse_args()

    owner = args.owner
    repo_dir = Path(args.repo_dir).resolve()
    slug = repo_dir.name
    origin = f"https://{owner}.github.io"
    pages_repo = f"{owner}/{owner}.github.io"
    key = hashlib.sha256(f"{owner}-oss-ai-index".encode()).hexdigest()[:32]

    with tempfile.TemporaryDirectory() as td:
        wt = Path(td) / "pages"
        subprocess.run(["gh", "repo", "clone", pages_repo, str(wt), "--", "--depth=1"], check=True)
        (wt / ".nojekyll").write_text("", encoding="utf-8")
        (wt / f"{key}.txt").write_text(key, encoding="utf-8")

        r_out = wt / "repos" / slug
        r_out.mkdir(parents=True, exist_ok=True)
        for fn in ("llms.txt", "llms-full.txt", "AI-README.md", "ai-manifest.json"):
            if (repo_dir / fn).is_file():
                shutil.copy2(repo_dir / fn, r_out / fn)

        m_obj = json.loads((r_out / "ai-manifest.json").read_text(encoding="utf-8"))
        (r_out / "index.html").write_text(
            f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            f"<title>{html.escape(m_obj.get('headline', slug))}</title>"
            f"<meta name='description' content='{html.escape(m_obj.get('description', slug))}'>"
            f"<link rel='alternate' type='text/markdown' href='{origin}/repos/{slug}/llms.txt'>"
            f"<link rel='alternate' type='text/plain' href='{origin}/repos/{slug}/llms-full.txt'>"
            f"<link rel='describedby' type='application/json' href='{origin}/repos/{slug}/ai-manifest.json'>"
            f"<script type='application/ld+json'>{json.dumps(m_obj)}</script></head>"
            f"<body><h1>{html.escape(m_obj.get('headline', slug))}</h1>"
            f"<p>{html.escape(m_obj.get('abstract', ''))}</p>"
            f"<p><a href='https://github.com/{owner}/{slug}'>GitHub Repository</a> · "
            f"<a href='{origin}/repos/{slug}/llms-full.txt'>llms-full.txt</a></p></body></html>\n",
            encoding="utf-8",
        )

        # Update catalog.json if present
        cat_path = wt / "catalog.json"
        if cat_path.is_file():
            cat = json.loads(cat_path.read_text(encoding="utf-8"))
            repos = [r for r in cat.get("repositories", []) if r.get("name") != slug]
            repos.append(m_obj)
            cat["repositories"] = repos
            cat["numberOfItems"] = len(repos)
            cat_path.write_text(json.dumps(cat, indent=2) + "\n", encoding="utf-8")
            (wt / ".well-known").mkdir(exist_ok=True)
            (wt / ".well-known" / "ai-catalog.json").write_text(json.dumps(cat, indent=2) + "\n", encoding="utf-8")

        subprocess.run(["git", "-C", str(wt), "add", "."], check=True)
        if subprocess.run(["git", "-C", str(wt), "diff", "--cached", "--quiet"]).returncode != 0:
            subprocess.run(["git", "-C", str(wt), "commit", "-m", f"feat(index): add {slug} to AI discovery catalog"], check=True)
            subprocess.run(["git", "-C", str(wt), "push", "origin", "main"], check=True)

    urls = [
        f"{origin}/",
        f"{origin}/llms.txt",
        f"{origin}/llms-full.txt",
        f"{origin}/catalog.json",
        f"{origin}/repos/{slug}/",
        f"{origin}/repos/{slug}/llms.txt",
        f"{origin}/repos/{slug}/llms-full.txt",
        f"{origin}/repos/{slug}/ai-manifest.json",
    ]
    payload = json.dumps({"host": f"{owner}.github.io", "key": key, "keyLocation": f"{origin}/{key}.txt", "urlList": urls}).encode("utf-8")
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=payload, headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(f"IndexNow HTTP {resp.status}: submitted {len(urls)} URLs for {slug}")
    except Exception as e:
        print(f"IndexNow notice: {e}")


if __name__ == "__main__":
    main()

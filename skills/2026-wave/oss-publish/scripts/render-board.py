#!/usr/bin/env python3
"""Renders an HTML board file to a 1440x900 PNG screenshot via headless Chromium."""
import argparse, shutil, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("html_file")
ap.add_argument("output_png")
args = ap.parse_args()

chrome = shutil.which("chromium") or shutil.which("google-chrome") or str(Path.home() / ".local/bin/chromium")
out = Path(args.output_png)
out.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(
    [chrome, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--window-size=1440,900", f"--screenshot={out}", f"file://{Path(args.html_file).resolve()}"],
    check=True,
)
print(f"Rendered {out} ({out.stat().st_size} bytes)")

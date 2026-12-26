#!/usr/bin/env python3
"""Draws the share image and touch icon: python3 tools/make_images.py (needs Chrome). Then build."""
import subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
star = lambda s, c='#2F5BFF': f'<svg width="{s}" height="{s}" viewBox="0 0 16 16"><path d="M8 0 9.4 6.6 16 8 9.4 9.4 8 16 6.6 9.4 0 8 6.6 6.6Z" fill="{c}"/></svg>'
og = f'''<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600&display=block">
<style>body{{margin:0;width:1200px;height:630px;background:#F5F5F3;color:#111113;font-family:'Inter Tight';font-weight:600;position:relative;overflow:hidden}}
.l{{position:absolute;left:72px;top:62px;display:flex;gap:14px;align-items:center;font-size:38px;letter-spacing:-.02em}}
h1{{position:absolute;left:68px;bottom:64px;margin:0;font-size:132px;line-height:.95;letter-spacing:-.045em;font-weight:600}}</style>
<div class="l">app {star(34)} launch studios</div><h1>Turn your<br>audience into<br>monthly income.</h1>'''
icon = f'<!DOCTYPE html><style>body{{margin:0}}div{{width:182px;height:182px;background:#111113;display:grid;place-items:center}}</style><div>{star(124, '#5B7FFF')}</div>'
with tempfile.TemporaryDirectory() as d:
    for name, page, size in [("og.png", og, "1200,630"), ("touch-icon.png", icon, "500,500")]:
        f = Path(d) / "p.html"; f.write_text(page)
        out = ROOT / "src/assets" / name
        out.unlink(missing_ok=True)
        # Chrome can exit non-zero after writing the picture, so check the picture
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={d}/{name}", f"--window-size={size}",
                        "--virtual-time-budget=6000", f"--screenshot={out}", f.as_uri()], capture_output=True)
        if not out.exists():
            raise SystemExit(f"Chrome did not write {name}")
subprocess.run(["sips", "-c", "180", "180", "--cropOffset", "1", "1", str(ROOT / "src/assets/touch-icon.png")], check=True, capture_output=True)

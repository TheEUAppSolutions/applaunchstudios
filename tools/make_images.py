#!/usr/bin/env python3
"""Draws the share image and touch icon in the current palette: python3 tools/make_images.py (needs Chrome).
Run it after changing `palette` in src/site.json, then build."""
import json, subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).parent.parent
site = json.loads((ROOT / "src/site.json").read_text())
p = json.loads((ROOT / "src/palettes.json").read_text())[site["palette"]]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
fam, q, w = {"fraunces": ("Fraunces", "Fraunces:opsz,wght@9..144,700", 700), "grotesk": ("Space Grotesk", "Space+Grotesk:wght@700", 700),
             "bricolage": ("Bricolage Grotesque", "Bricolage+Grotesque:opsz,wght@12..96,800", 800)}[p["font"]]
mark = lambda s, r=8: (f'<svg width="{s}" height="{s}" viewBox="0 0 32 32"><rect width="32" height="32" rx="{r}" fill="{p["panel"]}"/>'
                       f'<circle cx="16" cy="13" r="6.5" fill="{p["hi"]}"/><path d="M7 25h18" stroke="{p["onpanel"]}" stroke-width="2.6" stroke-linecap="round"/></svg>')
og = f'''<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={q}&display=block">
<style>body{{margin:0;width:1200px;height:630px;background:{p["page"]};color:{p["ink"]};font-family:'{fam}';font-weight:{w};position:relative;overflow:hidden}}
.c{{position:absolute;width:560px;height:560px;border-radius:50%;background:{p["hi"]};right:-120px;top:-150px}}
.l{{position:absolute;left:72px;top:64px;display:flex;gap:18px;align-items:center;font-size:36px}}
h1{{position:absolute;left:72px;bottom:60px;margin:0;font-size:104px;line-height:1;letter-spacing:-.02em;width:880px}}</style>
<div class="c"></div><div class="l">{mark(56)}{site["name"]}</div><h1>Turn your audience into monthly income.</h1>'''
icon = f'<!DOCTYPE html><style>body{{margin:0}}svg{{display:block}}</style>{mark(180, 0)}'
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

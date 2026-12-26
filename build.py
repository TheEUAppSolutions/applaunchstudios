#!/usr/bin/env python3
"""Builds applaunchstudios.com from src/. Standard library only.

  python3 build.py --draft    -> docs/     to show people before launch: hidden from search engines, no privacy or terms
  python3 build.py            -> docs/     the site to publish; stops if anything is still missing
  python3 build.py --preview  -> preview/  like the real one, with missing items marked in yellow (never published)
"""
import hashlib, html, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
PREVIEW = "--preview" in sys.argv
DRAFT = "--draft" in sys.argv
OUT = ROOT / ("preview" if PREVIEW else "docs")
site = json.loads((SRC / "site.json").read_text())
e = lambda s: html.escape(str(s), quote=True)
BASE = f"https://{site['domain']}"
NAME = e(site["name"])

# ---- what still has to come from a person
missing = [label for key, label in [
    ("calendly_url", "Calendly link"), ("contact_email", "contact email"),
    ("legal_name", "who runs the site"), ("legal_address", "their address")] if not site[key]]
if missing and not PREVIEW and not DRAFT:
    sys.exit("Not ready to publish. Still missing in src/site.json: " + ", ".join(missing))
field = lambda key, label: e(site[key]) if site[key] else f'<mark class="todo">{label}</mark>'

TITLE, DESC = "Let’s build an app for your audience", "Pick a niche, sketch your app and see what it could earn. Takes about two minutes."
HIDDEN = '<meta name="robots" content="noindex">'
ICONS = '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">\n<link rel="apple-touch-icon" href="/assets/touch-icon.png">'
FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700&amp;display=swap">'
css = (SRC / "pages.css").read_text()
version = lambda text: hashlib.sha256(text.encode()).hexdigest()[:10]


def social(path, title, desc):
    return "\n".join([f'<meta name="description" content="{e(desc)}">', f'<link rel="canonical" href="{BASE}{path}">',
        f'<meta property="og:title" content="{e(title)}">', f'<meta property="og:description" content="{e(desc)}">',
        '<meta property="og:type" content="website">', f'<meta property="og:url" content="{BASE}{path}">',
        f'<meta property="og:image" content="{BASE}/assets/og.png">', '<meta name="twitter:card" content="summary_large_image">'])


def head(path, title, desc):
    return "\n".join(['<!DOCTYPE html>', '<html lang="en">', '<head>', '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">', f"<title>{e(title)} | {NAME}</title>",
        *([HIDDEN] if PREVIEW or DRAFT or not path else []), *([social(path, title, desc)] if path else []),
        ICONS, FONT, f'<link rel="stylesheet" href="/assets/pages.css?v={version(css)}">', "</head>"])


# legal_registration is for a company: "Registered in England and Wales, company number 12345678". UK companies have to
# show it, with the registered office, on their website. Leave it empty if a person runs the site.
registration = f' {e(site["legal_registration"])}.' if site["legal_registration"] else ""
legal_name, legal_address = field("legal_name", "who runs the site"), field("legal_address", "their address")
footer = f"© 2026 {NAME}" + ("" if DRAFT else ' · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a>'
                             f"<br>{NAME} is run by {legal_name}.{registration} {legal_address}")
parts = {
    "home_head": "\n".join([f"<title>{e(TITLE)} | {NAME}</title>", *([HIDDEN] if PREVIEW or DRAFT else []), social("/", TITLE, DESC), ICONS]),
    "social": social("/", TITLE, DESC),
    "booking": json.dumps({"calendly": site["calendly_url"], "email": site["contact_email"]}),
    "appicon": "appicon.js?v=" + version((SRC / "home/appicon.js").read_text()),
    "home_footer": footer,
    "header": f'<header><a class="logo" href="/" aria-label="{NAME}, home">app <i>✦</i> launch studios</a></header>',
    "footer": f"<footer>{footer}</footer>",
    "legal_name": legal_name, "legal_address": legal_address,
    "contact_link": f'<a href="mailto:{e(site["contact_email"])}">{e(site["contact_email"])}</a>',
    "name": NAME, "domain": e(site["domain"]), "updated": e(site["updated"]),
}
# source -> (where it goes, its address, title, description)
PAGES = {
    "home/index.html": ("index.html", "/", TITLE, DESC),
    "start.html": ("start/index.html", None, "", ""),  # the funnel's first address, forwards to the home page
    "404.html": ("404.html", None, "Page not found", ""),
}
if not DRAFT:  # these two need to say who runs the site
    PAGES["privacy.html"] = ("privacy/index.html", "/privacy/", "Privacy", "What applaunchstudios.com collects and who receives it.")
    PAGES["terms.html"] = ("terms/index.html", "/terms/", "Terms", "The terms for using applaunchstudios.com.")

shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC / "home", OUT, ignore=shutil.ignore_patterns(".DS_Store"))
shutil.copytree(SRC / "assets", OUT / "assets", ignore=shutil.ignore_patterns(".DS_Store"))
(OUT / "assets/pages.css").write_text(css)
(OUT / "assets/favicon.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="#111113"/>'
    '<path transform="translate(5 5) scale(1.375)" d="M8 0 9.4 6.6 16 8 9.4 9.4 8 16 6.6 9.4 0 8 6.6 6.6Z" fill="#5B7FFF"/></svg>')

for name, (target, path, title, desc) in PAGES.items():
    values = {**parts, "head": head(path, title, desc)}
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: values.get(m[1], m[0]), (SRC / name).read_text())
    left = re.findall(r"\{\{\w+\}\}", text)
    if left:
        sys.exit(f"{name}: unknown placeholders {left}")
    (OUT / target).parent.mkdir(parents=True, exist_ok=True)
    (OUT / target).write_text(text)

(OUT / ".nojekyll").write_text("")
(OUT / "CNAME").write_text(site["domain"] + "\n")
if not DRAFT and not PREVIEW:
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{BASE}{p[1]}</loc></url>" for p in PAGES.values() if p[1]) + "</urlset>\n")
print(f"Built {OUT.name}/.")
if missing: print("Missing before launch: " + ", ".join(missing))

#!/usr/bin/env python3
"""Builds applaunchstudios.com from src/. Standard library only.

  python3 build.py --draft    -> docs/     to show people before launch: no loose ends, hidden from search engines,
                                          served from draft_url in site.json
  python3 build.py            -> docs/     the site to publish; stops if anything is still missing
  python3 build.py --preview  -> preview/  missing items are marked in yellow (never published)
"""
import hashlib, html, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
PREVIEW = "--preview" in sys.argv
DRAFT = "--draft" in sys.argv
OUT = ROOT / ("preview" if PREVIEW else "docs")
site = json.loads((SRC / "site.json").read_text())
data = json.loads((SRC / "content.json").read_text())
palettes = {k: v for k, v in json.loads((SRC / "palettes.json").read_text()).items() if k != "_"}
e = lambda s: html.escape(str(s), quote=True)

FONTS = {
    "fraunces": ("Fraunces", "Fraunces:opsz,wght@9..144,500;9..144,700", "Georgia, serif"),
    "grotesk": ("Space Grotesk", "Space+Grotesk:wght@500;700", "system-ui, sans-serif"),
    "bricolage": ("Bricolage Grotesque", "Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800", "system-ui, sans-serif"),
}
TOKENS = "page card card2 line border ink mute btn onbtn accent panel onpanel hi onhi".split()

# ---- what still has to come from a person
missing = [label for key, label in [
    ("calendly_url", "Calendly link"), ("contact_email", "contact email"),
    ("legal_name", "who runs the site"), ("legal_address", "their address")] if not site[key]]
if missing and not PREVIEW and not DRAFT:
    sys.exit("Not ready to publish. Still missing in src/site.json: " + ", ".join(missing))
todo = lambda text: f'<mark class="todo">{e(text)}</mark>'
field = lambda key, label: e(site[key]) if site[key] else todo(label)


def luminance(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    a, b = sorted((luminance(a), luminance(b)), reverse=True)
    return (a + .05) / (b + .05)


for key, p in palettes.items():
    for fg, bg in [("ink", "page"), ("ink", "card"), ("mute", "page"), ("mute", "card"), ("accent", "page"),
                   ("onbtn", "btn"), ("onpanel", "panel"), ("onhi", "hi")]:
        ratio = contrast(p[fg], p[bg])
        if ratio < 4.5:
            print(f"contrast: {key} {fg} on {bg} is {ratio:.2f}:1")


def palette_css(key):
    p = palettes[key]
    family, _, fallback = FONTS[p["font"]]
    weight = 800 if p["font"] == "bricolage" else 700
    return (f"color-scheme:{p['scheme']};--display:'{family}',{fallback};--dw:{weight};"
            + "".join(f"--{t}:{p[t]};" for t in TOKENS))


def font_link():
    keys = {palettes[k]["font"] for k in [site["palette"]]}
    fams = "&amp;".join("family=" + FONTS[k][1] for k in sorted(keys))
    return ('<link rel="preconnect" href="https://fonts.googleapis.com">'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fams}&amp;family=Inter:wght@400;500;600&amp;display=swap">')


# ---- pieces of the page
def tile(w):
    if w["t"] == "stat":
        return f'<div class="tile stat {w["tone"]}"><b>{e(w["n"])}</b><span>{e(w["l"])}</span></div>'
    url = f'https://apps.apple.com/app/id{w["id"]}'
    count = f'<span>{e(w["n"])} ratings</span>' if w.get("n") else ""
    if w["t"] == "app":
        return (f'<a class="tile app" href="{url}"><img src="/assets/icons/{w["icon"]}" width="56" height="56" alt="" loading="lazy">'
                f'<b>{e(w["name"])}</b>{count}</a>')
    img = f'<img src="/assets/wall/{w["img"]}" width="{w["w"]}" height="{w["h"]}" alt="{e(w["alt"])}" loading="lazy">'
    if w.get("video"):
        img = (f'<video data-src="/assets/wall/{w["video"]}" poster="/assets/wall/{w["img"]}" width="{w["w"]}" height="{w["h"]}" '
               f'muted loop playsinline preload="none" aria-label="{e(w["alt"])}"></video>')
    return f'<a class="tile shot" href="{url}">{img}<span class="cap"><b>{e(w["name"])}</b>{count}</span></a>'


def meter(n):
    return (f'<span class="meter" role="img" aria-label="Effort {n} out of 5">'
            + "".join(f'<i class="on"></i>' if i < n else "<i></i>" for i in range(5)) + "</span>")


def side(text, n, note, label):
    return f'<td data-l="{label}"><p>{e(text)}</p><div class="eff">{meter(n)}<span>{e(note)}</span></div></td>'


def member(t):
    photo = f'<img src="/assets/team/{e(t["photo"])}" width="320" height="320" alt="" loading="lazy">' if t["photo"] else ""
    if t["name"]:
        return f'<li>{photo}<h3>{e(t["name"])}</h3><p class="role">{e(t["role"])}</p><p>{e(t["line"])}</p></li>'
    return f'<li>{photo}<h3>{e(t["role"])}</h3><p>{e(t["line"])}</p></li>'


if site["calendly_url"]:
    booking = f'<iframe class="cal" src="{e(site["calendly_url"])}" title="Choose a time for your call" loading="lazy"></iframe>'
elif DRAFT:
    booking = f'<div class="cal mail"><a class="btn" href="mailto:{e(site["contact_email"])}?subject=Book%20a%20call">Email us to book</a><p>{e(site["contact_email"])}</p></div>'
else:
    booking = f'<div class="cal empty">{todo("Calendly goes here")}</div>'

answers = [q for q in data["faq"] if q[1] or PREVIEW]
email = site["contact_email"]
contact_link = f'<a href="mailto:{e(email)}">{e(email)}</a>' if email else todo("contact email")
links = [("#apps", "Our apps"), ("#how", "How it works"), ("#calculator", "Calculator"), ("#faq", "FAQ")]

parts = {
    "wall": "".join(map(tile, data["wall"])),
    "ratings_checked": e(data["ratings_checked"]),
    "steps": "".join(
        f'<li><h3>{e(t)}</h3><div><h4>We</h4><p>{e(we)}</p></div><div><h4>You</h4><p>{e(you)}</p><span class="time">{e(tm)}</span></div></li>'
        for t, we, you, tm in data["steps"]),
    "compare": "".join(
        f'<tr><th scope="row">{e(r[0])}</th>{side(r[1], r[2], r[3], "On your own with AI")}{side(r[4], r[5], r[6], "With us")}</tr>'
        for r in data["compare"]),
    "team": "".join(map(member, data["team"])),
    # "These are the people" only makes sense once there are people to show
    "team_intro": "We’ve been building and growing our own apps for years."
                  + (" These are the people you’ll work with." if all(t["name"] for t in data["team"]) else ""),
    "booking": booking,
    "faq": "".join(f'<div><dt>{e(q)}</dt><dd>{e(a) if a else todo("Answer to confirm. Hidden until it has one.")}</dd></div>' for q, a in answers),
    "legal_name": field("legal_name", "who runs the site"),
    "legal_address": field("legal_address", "their address"),
    "contact_link": contact_link,
    "name": e(site["name"]), "domain": e(site["domain"]), "updated": e(site["updated"]),
}
logo = f'<a class="logo" href="/"><svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="var(--panel)"/><circle cx="16" cy="13" r="6.5" fill="var(--hi)"/><path d="M7 25h18" stroke="var(--onpanel)" stroke-width="2.6" stroke-linecap="round"/></svg>{e(site["name"])}</a>'
parts["header"] = (f'<header class="top"><div class="wrap">{logo}<nav aria-label="Main">'
                   + "".join(f'<a href="/{h}">{t}</a>' for h, t in links)
                   + '</nav><a class="btn small" href="/#book">Book a call</a></div></header>')
# legal_registration is for a company: "Registered in England and Wales, company number 12345678". UK companies have to
# show it, with the registered office, on their website. Leave it empty if a person runs the site.
registration = f' {e(site["legal_registration"])}.' if site["legal_registration"] else ""
legal_line = f'{e(site["name"])} is run by {parts["legal_name"]}.{registration} {parts["legal_address"]}'
parts["footer"] = (f'<footer class="foot"><div class="wrap">{logo}<nav aria-label="Footer">'
                   + "".join(f'<a href="/{h}">{t}</a>' for h, t in links[1:])
                   + '<a href="/#book">Contact</a>' + ("" if DRAFT else '<a href="/privacy/">Privacy</a><a href="/terms/">Terms</a>') + '</nav><span>© 2026 '
                   + e(site["name"]) + "</span>"
                   + ("" if DRAFT else f'<p class="legal">{legal_line}</p>') + "</div></footer>")
css = (SRC / "site.css").read_text()
css = f":root{{{palette_css(site['palette'])}}}\n" + css
if PREVIEW:
    css += "\n" + (SRC / "preview.css").read_text()
js = (SRC / "site.js").read_text()
version = hashlib.sha256((css + js).encode()).hexdigest()[:10]

PAGES = {
    "index.html": ("/", "App Launch Studios: turn your audience into monthly income",
                   "We partner with creators to launch subscription apps. We build the app and run it, you promote it as the founder."),
    "privacy.html": ("/privacy/", "Privacy | App Launch Studios", "What applaunchstudios.com collects and who receives it."),
    "terms.html": ("/terms/", "Terms | App Launch Studios", "The terms for using applaunchstudios.com."),
    "404.html": (None, "Page not found | App Launch Studios", ""),
}


if DRAFT:  # these two need to say who runs the site
    del PAGES["privacy.html"], PAGES["terms.html"]
BASE = site["draft_url"].rstrip("/") if DRAFT else f"https://{site['domain']}"
PREFIX = re.sub(r"^https://[^/]+", "", BASE)


def head(path, title, desc):
    base = BASE
    out = ['<!DOCTYPE html>', '<html lang="en">', '<head>', '<meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width, initial-scale=1">', f"<title>{e(title)}</title>"]
    if PREVIEW or DRAFT or path is None:
        out.append('<meta name="robots" content="noindex">')
    if path:
        out += [f'<meta name="description" content="{e(desc)}">', f'<link rel="canonical" href="{base}{path}">',
                f'<meta property="og:title" content="{e(title)}">', f'<meta property="og:description" content="{e(desc)}">',
                '<meta property="og:type" content="website">', f'<meta property="og:url" content="{base}{path}">',
                f'<meta property="og:image" content="{base}/assets/og.png">', '<meta name="twitter:card" content="summary_large_image">']
    out += [f'<meta name="theme-color" content="{palettes[site["palette"]]["page"]}">',
            '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">', '<link rel="apple-touch-icon" href="/assets/touch-icon.png">',
            font_link(), f'<link rel="stylesheet" href="/assets/site.css?v={version}">']
    if path == "/":
        org = {"@context": "https://schema.org", "@type": "Organization", "name": site["name"], "url": base + "/", "description": desc}
        out.append(f'<script type="application/ld+json">{json.dumps(org)}</script>')
    return "\n".join(out + ["</head>"])


shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC / "assets", OUT / "assets")
(OUT / "assets/site.css").write_text(css)
(OUT / "assets/site.js").write_text(js)
p = palettes[site["palette"]]
(OUT / "assets/favicon.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="{p["panel"]}"/>'
    f'<circle cx="16" cy="13" r="6.5" fill="{p["hi"]}"/><path d="M7 25h18" stroke="{p["onpanel"]}" stroke-width="2.6" stroke-linecap="round"/></svg>')

for name, (path, title, desc) in PAGES.items():
    values = {**parts, "head": head(path, title, desc), "version": version}
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: values.get(m[1], m[0]), (SRC / name).read_text())
    left = re.findall(r"\{\{\w+\}\}", text)
    if left:
        sys.exit(f"{name}: unknown placeholders {left}")
    target = OUT / name if name in ("index.html", "404.html") else OUT / name[:-5] / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(re.sub(r'((?:src|href|poster)=")/(?!/)', rf"\1{PREFIX}/", text))
    for ref in re.findall(r'(?:src|href|poster|data-src)="(/[^"#?]*)', text):
        f = OUT / ref.lstrip("/")
        if not (f / "index.html" if ref.endswith("/") else f).exists() and name != "404.html" and ref not in ("/privacy/", "/terms/"):
            sys.exit(f"{name}: {ref} does not exist")

if DRAFT:
    (OUT / ".nojekyll").write_text("")
    if not PREFIX:
        (OUT / "CNAME").write_text(site["domain"] + "\n")
elif not PREVIEW:
    (OUT / "CNAME").write_text(site["domain"] + "\n")
    (OUT / ".nojekyll").write_text("")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: https://{site['domain']}/sitemap.xml\n")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>https://{site['domain']}{v[0]}</loc></url>" for v in PAGES.values() if v[0]) + "</urlset>\n")

hidden = [q[0] for q in data["faq"] if not q[1]]
print(f"Built {OUT.name}/ with {palettes[site['palette']]['name']}.")
if not all(t["name"] for t in data["team"]): print("Team shows roles only: names and photos are not in content.json yet.")
if missing: print("Missing before launch: " + ", ".join(missing))
if hidden: print("FAQ answers not confirmed (left off the published site): " + "; ".join(hidden))

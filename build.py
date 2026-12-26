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
e = lambda s: html.escape(str(s), quote=True)

# ---- what still has to come from a person
missing = [label for key, label in [
    ("calendly_url", "Calendly link"), ("contact_email", "contact email"),
    ("legal_name", "who runs the site"), ("legal_address", "their address")] if not site[key]]
if missing and not PREVIEW and not DRAFT:
    sys.exit("Not ready to publish. Still missing in src/site.json: " + ", ".join(missing))
todo = lambda text: f'<mark class="todo">{e(text)}</mark>'
field = lambda key, label: e(site[key]) if site[key] else todo(label)


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700&amp;family=JetBrains+Mono:wght@400&amp;display=swap">')
STAR = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0 9.4 6.6 16 8 9.4 9.4 8 16 6.6 9.4 0 8 6.6 6.6Z" fill="#FF5A1F"/></svg>'


# ---- pieces of the page
store = lambda c: f'https://apps.apple.com/app/id{c["id"]}'


def stat(x):
    gap = todo("Wanted here: " + x["missing"]) if PREVIEW and x.get("missing") else ""
    return f'<div class="stat {x.get("tone", "")}"><b>{e(x["n"])}</b><span>{e(x["l"])} {gap}</span></div>'


def phone(i, c):
    label = f'Show {c["name"]}' if i else f'Open {c["name"]} on the App Store'
    return (f'<button type="button" class="phone{"" if i else " on"}" style="--bg:{c["bg"]}" data-name="{e(c["name"])}" data-url="{store(c)}" aria-label="{e(label)}">'
            f'<span><img class="{c["fit"]}" src="/assets/cases/{c["img"]}" width="{c["w"]}" height="{c["h"]}" alt="" draggable="false"></span></button>')


def case(i, c):
    return (f'<article class="case{"" if i else " on"}"><div><ul class="tags mono"><li>{e(c["cat"])}</li><li>{e(c["r"])}</li></ul><h3>{e(c["name"])}</h3></div>'
            f'<div><p>{e(c["d"])}</p><div class="cta"><a class="btn white" href="{store(c)}">View on the App Store</a>'
            f'<a class="btn grey" href="#book">Build one like this</a></div></div></article>')


def member(t):
    if t["photo"]:
        face = f'<img class="face" src="/assets/team/{e(t["photo"])}" width="640" height="800" alt="" loading="lazy">'
    else:
        face = f'<div class="face none" aria-hidden="true">{e(t["name"][0])}</div>'
    return f'<li>{face}<div><h3>{e(t["name"])}</h3><p class="mono">{e(t["role"])}</p><p>{e(t["line"])}</p></div></li>'


ICON = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'
if site["calendly_url"]:
    booking = f'<iframe class="cal" src="{e(site["calendly_url"])}" title="Choose a time for your call" loading="lazy"></iframe>'
else:
    # Until there is a Calendly link: the visitor picks a time and it becomes an email to us. The published site never has this.
    booking = f'''<div class="cal" id="cal" data-email="{e(site["contact_email"])}" hidden><div class="cal-g">
<div class="cal-m"><div class="cal-h"><button type="button" id="cal-prev" aria-label="Previous month">{ICON("M15 18l-6-6 6-6")}</button><b id="cal-month" aria-live="polite"></b><button type="button" id="cal-next" aria-label="Next month">{ICON("M9 18l6-6-6-6")}</button></div>
<div class="cal-w mono" aria-hidden="true"><span>Mon</span><span>Tue</span><span>Wed</span><span>Thu</span><span>Fri</span><span>Sat</span><span>Sun</span></div>
<div class="cal-d" id="cal-days"></div><p class="fine">Times shown in UK time.</p></div>
<div class="cal-s"><b id="cal-day" aria-live="polite"></b><div class="slots" id="cal-slots"></div>
<form class="cal-f" id="cal-form" hidden><label>Your name<input id="cal-name" type="text" autocomplete="name" required></label><label>Link to your channel<input id="cal-link" type="text" inputmode="url" autocapitalize="none" spellcheck="false" required></label>
<button class="btn hot" type="submit">Ask for this time</button><p class="fine">This opens an email to us. We’ll reply to confirm.</p><p class="fine" id="cal-sent" role="status" hidden>No email opened? Write to {e(site["contact_email"])}.</p></form></div>
</div></div>'''

answers = [q for q in data["faq"] if q[1] or PREVIEW]
email = site["contact_email"]
contact_link = f'<a href="mailto:{e(email)}">{e(email)}</a>' if email else todo("contact email")
links = [("#about", "About"), ("#cases", "Cases"), ("#how", "How it works"), ("#calc", "Calculator"), ("#faq", "FAQ")]
COLS = ("On your own with AI", "With us")
n = len(data["cases"])

parts = {
    "niches": "".join(f'<li><span aria-hidden="true">{x[0]}</span>{e(x[1])}</li>' for x in data["niches"]),
    "icons": "".join(f'<img src="/assets/icons/{i}.webp" width="144" height="144" alt="">' for i in ("time-warp", "radio", "watch-faces", "resume")),
    "stats": "".join(map(stat, data["stats"])),
    "phones": "".join(phone(i, c) for i, c in enumerate(data["cases"])),
    "case_tabs": "".join(f'<button type="button" aria-pressed="{"false" if i else "true"}">{e(c["name"])}</button>' for i, c in enumerate(data["cases"])),
    "cases": "".join(case(i, c) for i, c in enumerate(data["cases"])),
    "case_total": f"{n:02}",
    "compare": "".join(f'<tr><th scope="row">{e(t)}</th>' + "".join(f'<td data-l="{l}">{e(x)}</td>' for l, x in zip(COLS, rest)) + "</tr>"
                       for t, *rest in data["compare"]),
    "team": "".join(map(member, data["team"])),
    "booking": booking,
    "faq": "".join(f'<details name="faq"{"" if i else " open"}><summary>{e(q)}</summary><p>{e(a) if a else todo("Answer to confirm. Hidden until it has one.")}</p></details>'
                   for i, (q, a) in enumerate(answers)),
    "legal_name": field("legal_name", "who runs the site"),
    "legal_address": field("legal_address", "their address"),
    "contact_link": contact_link,
    "name": e(site["name"]), "domain": e(site["domain"]), "updated": e(site["updated"]),
}
nav = "".join(f'<a href="/{h}">{t}</a>' for h, t in links)
parts["header"] = (f'<header class="top"><div class="pill"><a class="logo" href="/" aria-label="{e(site["name"])}, home">app {STAR} launch studios</a>'
                   f'<nav aria-label="Main">{nav}</nav><details class="menu"><summary aria-label="Menu">{ICON("M4 8h16M4 16h16")}</summary><nav aria-label="Menu">{nav}</nav></details></div>'
                   '<a class="btn" href="/#book">Let’s partner up</a></header>')
# legal_registration is for a company: "Registered in England and Wales, company number 12345678". UK companies have to
# show it, with the registered office, on their website. Leave it empty if a person runs the site.
registration = f' {e(site["legal_registration"])}.' if site["legal_registration"] else ""
legal_line = f'{e(site["name"])} is run by {parts["legal_name"]}.{registration} {parts["legal_address"]}'
parts["footer"] = ('<footer class="dark foot"><div><nav aria-label="Footer">'
                   + "".join(f'<a href="/{h}">{t}</a>' for h, t in links[2:]) + '<a href="/#book">Let’s partner up</a>'
                   + ("" if DRAFT else '<a href="/privacy/">Privacy</a><a href="/terms/">Terms</a>')
                   + f'</nav><span class="mono">© 2026 {e(site["name"])}</span>'
                   + ("" if DRAFT else f'<p class="legal">{legal_line}</p>') + f'</div><div class="word" aria-hidden="true">app{STAR}launch</div></footer>')
css = (SRC / "site.css").read_text()
if PREVIEW:
    css += "\n" + (SRC / "preview.css").read_text()
js = (SRC / "site.js").read_text()
version = hashlib.sha256((css + js).encode()).hexdigest()[:10]

PAGES = {
    "index.html": ("/", "App Launch Studios: turn your audience into monthly income",
                   "We build and run a subscription app for your community. You’re the founder and the face. We only earn when you earn."),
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
    out += [f'<meta name="theme-color" content="#F5F5F3">',
            '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">', '<link rel="apple-touch-icon" href="/assets/touch-icon.png">',
            FONTS, f'<link rel="stylesheet" href="/assets/site.css?v={version}">']
    if path == "/":
        org = {"@context": "https://schema.org", "@type": "Organization", "name": site["name"], "url": base + "/", "description": desc}
        out.append(f'<script type="application/ld+json">{json.dumps(org)}</script>')
    return "\n".join(out + ["</head>"])


# ---- /start/: the creator funnel. A page of its own, with its own look, kept out of search engines.
START_TITLE, START_DESC = "Let’s build an app for your audience", "Pick a niche, sketch your app and see what it could earn. Takes about two minutes."
start = {
    "start_head": "\n".join([f'<meta name="description" content="{e(START_DESC)}">', f'<meta property="og:title" content="{e(START_TITLE)}">',
        f'<meta property="og:description" content="{e(START_DESC)}">', '<meta property="og:type" content="website">',
        f'<meta property="og:url" content="{BASE}/start/">', f'<meta property="og:image" content="{BASE}/assets/og.png">',
        '<meta name="twitter:card" content="summary_large_image">', f'<link rel="icon" href="{PREFIX}/assets/favicon.svg" type="image/svg+xml">',
        f'<link rel="apple-touch-icon" href="{PREFIX}/assets/touch-icon.png">']),
    "start_footer": f'© 2026 {e(site["name"])}' + ("" if DRAFT else f' · <a href="{PREFIX}/privacy/">Privacy</a>'),
    "start_booking": json.dumps({"calendly": site["calendly_url"], "email": site["contact_email"]}),
}

shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC / "start", OUT / "start", ignore=shutil.ignore_patterns(".DS_Store"))
page = re.sub(r"\{\{(start_\w+)\}\}", lambda m: start[m[1]], (SRC / "start/index.html").read_text())
(OUT / "start/index.html").write_text(page)
shutil.copytree(SRC / "assets", OUT / "assets")
(OUT / "assets/site.css").write_text(css)
(OUT / "assets/site.js").write_text(js)
(OUT / "assets/favicon.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="#111113"/>'
    '<path transform="translate(5 5) scale(1.375)" d="M8 0 9.4 6.6 16 8 9.4 9.4 8 16 6.6 9.4 0 8 6.6 6.6Z" fill="#FF5A1F"/></svg>')

for name, (path, title, desc) in PAGES.items():
    values = {**parts, "head": head(path, title, desc), "version": version}
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: values.get(m[1], m[0]), re.sub(r"<!--.*?-->\n?", "", (SRC / name).read_text(), flags=re.S))  # comments stay out of the published page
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
print(f"Built {OUT.name}/.")
gaps = [x["missing"] for x in data["stats"] if x.get("missing")]
if gaps: print("Numbers still to come (other true ones stand in): " + ", ".join(gaps))
team_gaps = [(t["name"] or t["role"]) + ": " + ", ".join(k for k in ("name", "role", "photo") if not t[k]) for t in data["team"] if not all(t[k] for k in ("name", "role", "photo"))]
if team_gaps: print("Team still needs: " + "; ".join(team_gaps))
if missing: print("Missing before launch: " + ", ".join(missing))
if hidden: print("FAQ answers not confirmed (left off the published site): " + "; ".join(hidden))

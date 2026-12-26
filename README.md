# applaunchstudios.com

The website for App Launch Studios: a short funnel for creators. They pick a niche, sketch an app, see what it could
earn and book a call. Mostly opened on a phone. Static HTML, CSS and JavaScript, one Python build script, no dependencies.

It replaced the longer home page on 26 December 2026. That page is in the history: `git show 04639f2:src/index.html`.

```
src/home/             the home page and its pictures, copied to the root of the site
src/start.html        /start/, the funnel's first address: forwards to the home page and keeps #photo and the others
src/404.html, privacy.html, terms.html, pages.css
src/site.json         Calendly link, contact email, who runs the site
src/assets/           share image and touch icon, drawn by tools/make_images.py
tools/ratings.py      today's App Store ratings of our 20 apps
docs/                 GENERATED, what gets published. Don't edit by hand.
```

`/#photo`, `/#drawing` and `/#english` open a niche directly. `/` lets the visitor choose.

## Build

```bash
python3 build.py --preview   # preview/: missing items marked in yellow
python3 -m http.server 48732 --directory preview
python3 build.py --draft     # docs/: to show people before launch. Not in search engines, no privacy or terms yet
python3 build.py             # docs/: the real one. Refuses while src/site.json has gaps
```

## In src/home/index.html

- **Booking** follows `calendly_url` in `site.json`. Without it, the button opens an email to us with the time, channel
  and app details. With it, Calendly is embedded, and the app details are filled into its **second** question. In
  Calendly, make question 1 "Link to your channel" and question 2 "About your app" (several lines).
- **Team photos:** the third slot of each entry in `TEAM`, for example `'team/paul.jpg'`: square, 120 px or more.
- **Niches, ideas and app revenue:** `NICHES` and `APPS`. The revenue is an estimate from 30 November 2026.
- **Calculator:** `RATE`, `START` and `DIALS`.
- **Our numbers** (20+ apps, 8.5M+ downloads, 285K+ people a month): the same 20 apps, rounded down, read 17 December
  2026. Downloads are first-time App Store downloads since 2021. Someone with two of our apps counts twice in the monthly
  number. Refresh them before launch.

## Hosting

GitHub Pages, branch `main`, folder `/docs` (it carries `CNAME` and `.nojekyll`). The domain and its DNS are at Squarespace.

# applaunchstudios.com

The website for App Launch Studios: creators partner with us to launch subscription apps. Static HTML, CSS and
JavaScript, one Python build script, no dependencies. The design is the "Homepage redesign" mockup of 16 December 2026.

```
src/index.html        the page; privacy.html, terms.html and 404.html beside it
src/content.json      numbers, niches, cases, comparison, team, FAQ
src/site.json         Calendly link, contact email, who runs the site
src/site.css, site.js styles, phones on a ring, pinned steps, calculator, choosing a time
src/start/            the creator funnel at /start/, a page of its own (see below)
src/preview.css       the yellow marks, in the preview only
tools/make_images.py  share image and touch icon
tools/ratings.py      today's App Store ratings, to update content.json
docs/                 GENERATED, what gets published. Don't edit by hand.
```

## Build

```bash
python3 build.py --preview   # preview/: missing items marked in yellow
python3 -m http.server 48732 --directory preview
python3 build.py --draft     # docs/: to show people before launch. Not in search engines, no privacy or terms yet
python3 build.py             # docs/: the real one. Refuses while src/site.json has gaps
```

- **Numbers:** only ones we can show. `_reach` in `content.json` says where downloads and monthly users come from. A number
  with `missing` is a stand-in, marked in the preview.
- **Team:** `photo` is a 4:5 file in `src/assets/team/`. Without one the card shows an initial.
- **Booking:** with no `calendly_url`, choosing a time opens an email to us. With one, Calendly takes its place.
- **FAQ:** a question with an empty answer is left off the published page.
- **Cases:** add one to `cases`. The screen should be a full iPhone screenshot, about 640 wide. `"fit":"low"` is for one
  cut off below the status bar. Keep at least five: the row shows two on each
  side of the front one, running off the edges.
- **Hiding a section:** put it in an HTML comment in `src/`. Comments never reach the published page.
- **How it works** is pinned while you scroll from 1100 × 660 up. On smaller windows, or with reduced motion, it is a list.

## The creator funnel, /start/

For creators we contact. Mostly opened on a phone. `/start/` lets them choose a niche; `/start/#photo`, `#drawing` and
`#english` open one directly. It is `noindex` and not linked from the home page.

- **Booking** follows `calendly_url` too. Without it, the button opens an email to us with the time, channel and app
  details. With it, Calendly is embedded, and the app details are filled into its **second** question. In Calendly, make
  question 1 "Link to your channel" and question 2 "About your app" (several lines).
- **Team photos:** the third slot of each entry in `TEAM`, for example `'team/paul.jpg'`: square, 120 px or more.
- **Niches, ideas and app revenue:** `NICHES` and `APPS`. The revenue is an estimate from 30 November 2026.
- **Calculator:** `RATE`. Keep it the same as the calculator in `site.js`.

## Hosting

GitHub Pages, branch `main`, folder `/docs` (it carries `CNAME` and `.nojekyll`). The domain and its DNS are at Squarespace.

# applaunchstudios.com

The website for App Launch Studios: creators partner with us to launch subscription apps. Static HTML, CSS and
JavaScript, one Python build script, no dependencies. The design is the "Homepage redesign" mockup of 16 December 2026.

```
src/index.html        the page; privacy.html, terms.html and 404.html beside it
src/content.json      numbers, niches, cases, comparison, team, FAQ
src/site.json         Calendly link, contact email, who runs the site
src/site.css, site.js styles, phones on a ring, pinned steps, calculator, choosing a time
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

- **Numbers:** only ones we can show. The design wanted total users, monthly reach and number of niches; until we have
  them, a true App Store number stands in and `missing` in `content.json` says which. Replace `n` and `l`, delete `missing`.
- **Team:** `photo` is a 4:5 file in `src/assets/team/`. Without one the card shows an initial.
- **Booking:** with no `calendly_url`, choosing a time opens an email to us. With one, Calendly takes its place.
- **FAQ:** a question with an empty answer is left off the published page.
- **Cases:** add one to `cases`. The screen should be a full iPhone screenshot, about 640 wide. `"fit":"low"` is for one
  cut off below the status bar. The ring shows the front phone and one on each side.
- **How it works** is pinned while you scroll from 1100 × 660 up. On smaller windows, or with reduced motion, it is a list.

## Hosting

GitHub Pages, branch `main`, folder `/docs` (it carries `CNAME` and `.nojekyll`). The domain and its DNS are at Squarespace.

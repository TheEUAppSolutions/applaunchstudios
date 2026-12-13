# applaunchstudios.com

The website for App Launch Studios: creators partner with us to launch subscription apps. Static HTML, CSS and
JavaScript, one Python build script, no dependencies.

```
src/index.html        the page; privacy.html, terms.html and 404.html beside it
src/content.json      app wall, steps, comparison, team, FAQ
src/site.json         palette in use, Calendly link, contact email, company details
src/palettes.json     the colour directions we had; the site uses Darkroom
src/site.css, site.js styles, example app, calculator
src/preview.css       the yellow marks, in the preview only
tools/make_images.py  share image and touch icon in the current palette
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

- **Palette:** set `palette` in `src/site.json`, run `tools/make_images.py`, then build.
- **FAQ:** a question with an empty answer is left off the published page.
- **Team:** fill `name` and `photo` (a square file in `src/assets/team/`). With no name, the role is the heading.
- **App wall:** ratings are public US App Store numbers, with the month printed under the wall. Wall clips are screens
  from our own apps. To use an ad video instead, add an mp4 to `src/assets/wall/` and point `video` at it.

## Hosting

`docs/` works as it is on GitHub Pages (branch `main`, folder `/docs`; it carries `CNAME` and `.nojekyll`) or on
Firebase Hosting (`"public": "docs"`). The domain and its DNS are at Squarespace.

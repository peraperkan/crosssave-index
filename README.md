# CrossSave Index

Live: https://peraperkan.github.io/crosssave-index/

A static catalogue of **150 Steam games** that also run on Android via Google Play and carry save/progress between the two under one account. Seven partial cases and four exclusions are documented separately.

## What is here

- `index.html` — the site (hero, shortlist, 150-game grid, search/filter, detail dialogs, checked edge cases).
- `assets/` — CSS, JS, favicon, and locally cached store art (Steam capsules/heroes/screenshots, Google Play icons/feature images/screenshots).
- `data/games.json` — 161 game records: names, both store links, descriptions, genres, developers, release dates, images, sync mechanism, source URL.
- `report.md` — the full research report with sources.
- `scripts/build_site.py` — regenerates `index.html` from the data.
- `PRODUCT.md` / `DESIGN.md` — product truth and design tokens.

## Run locally

```bash
python3 -m http.server 8137
# open http://127.0.0.1:8137/
```

## Notes

- Checked 17 December 2026. Every Steam app ID and Google Play package was fetched while building the dataset.
- Neither store exposes a "cross-save" flag; this is a comprehensive sweep of discoverable titles, not a literal census.
- Store purchases, paid currency and DLC often do not transfer even when progress does.

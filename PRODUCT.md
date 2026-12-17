# PRODUCT.md — CrossSave Index

## Product truth
- **What it is:** a static catalogue of 150 Steam games that also run on Android via Google Play and carry save/progress between the two under one account. 7 partial cases and 4 excluded cases are documented separately.
- **Who it is for:** Petar, a PC-and-phone player who wants to start on Steam and continue on Android without grinding twice.
- **Primary job:** find a game that fits the genre/time/budget, then jump straight to its Steam or Google Play listing.
- **Data:** `/home/perkan/crosssave-site/data/games.json`, generated 17 Dec 2026 from the 20-subagent research sweep. Every game has a live Steam app ID and (except one excluded entry) a live Google Play package.
- **Sources:** Steam store API (descriptions, genres, developers, release date, screenshots), Google Play listings (descriptions, icon, feature image, screenshots), and the research report's per-game cross-save source link.
- **Non-goals:** user accounts, reviews, scraping at runtime, or claiming an exhaustive literal census of both stores.

## Success
- A visitor can search/filter 150 games and open a detail view in under 2 seconds.
- Every card has working Steam + Google Play links.
- Each detail view shows store descriptions and images from both stores, plus how the save crosses devices.
- Mobile layout works at 360–430 px with bottom navigation and 44 px touch targets.

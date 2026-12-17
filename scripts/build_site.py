#!/usr/bin/env python3
"""Generate the static CrossSave Index site."""
import json, html, re, os, hashlib

ROOT = "/home/perkan/crosssave-site"
DATA = os.path.join(ROOT, "data", "games.json")

def esc(s):
    return html.escape(str(s or ""), quote=True)

def shorten(s, n=160):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    if len(s) <= n:
        return s
    cut = s[:n]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(".,;:") + "…"

GROUP_ID = {
    "MMOs & shared-world games": "mmos",
    "Anime, gacha & live-service RPGs": "anime",
    "Card, strategy & tabletop": "card",
    "Indie, idle & puzzle": "indie",
    "Shooters & action": "shooters",
    "Racing, sports, fighting & music": "racing",
    "Party & social multiplayer": "party",
    "Edge cases": "edge",
}
GROUP_SHORT = {
    "MMOs & shared-world games": "MMOs & shared-world",
    "Anime, gacha & live-service RPGs": "Anime & gacha",
    "Card, strategy & tabletop": "Card & strategy",
    "Indie, idle & puzzle": "Indie & idle",
    "Shooters & action": "Shooters & action",
    "Racing, sports, fighting & music": "Racing & sports",
    "Party & social multiplayer": "Party & social",
    "Edge cases": "Edge cases",
}
CHIPS = [
    ("all", "All"),
    ("mmos", "MMOs"),
    ("anime", "Anime & gacha"),
    ("card", "Card & strategy"),
    ("indie", "Indie & idle"),
    ("shooters", "Shooters"),
    ("racing", "Racing & sports"),
    ("party", "Party & social"),
]
PICK_ORDER = [
    "Warframe", "Once Human", "Wuthering Waves", "Crashlands 2",
    "Melvor Idle", "Vampire Crawlers", "Stumble Guys", "Yu-Gi-Oh! Master Duel",
]
HERO_ORDER = [
    ("Warframe", "steam_shot_1"),
    ("Wuthering Waves", "steam_shot_2"),
    ("Once Human", "steam_capsule"),
    ("Stumble Guys", "steam_header"),
]
EDGE_REASON = {
    "By My Side": "Cross-save works only for the Classic edition on Steam ↔ Android; the default Unreal Edition 2.0 has separate saves.",
    "Dune: Imperium": "Local campaign saves stay on-device; only multiplayer matches and account-level progress travel.",
    "Root": "Dire Wolf account carries DLC and cross-play; local save/challenge sync is not officially documented.",
    "Soul Land: Awakening World": "The same 37Games account is used on both, but no first-party page explicitly documents Steam ↔ Android save sync.",
    "Undawn": "Uses Level Infinite Pass on both clients, but no dedicated cross-save FAQ was found.",
    "BlazBlue Entropy Effect": "Mobile added a one-time Save Transfer Code (PC ↔ mobile); no ongoing synchronisation.",
    "Don't Starve Together": "Klei account shares unlocks and characters; world cloud saves are Android-to-Android only.",
    "Catan Universe": "Account and purchases carry across devices, but saved scores are stored on-device; no progress sync.",
    "Dark December": "Google Play page returns 404 as of 17 Dec 2026; no live Android listing to pair with Steam.",
    "Ticket to Ride": "The Bubble account is for online play; saves are local and no cross-device save sync is documented.",
    "Tidewrack": "Steam shipped a cross-save update on 10 Oct 2026, but the Google Play listing still says “cross-save is not yet available” (checked 17 Dec 2026).",
}

EXT_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M7 7h10v10"/></svg>'
SEARCH_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'

def cover_of(g):
    im = g.get("images", {})
    for k in ("steam_capsule", "steam_header", "steam_shot_1"):
        if im.get(k):
            return im[k]
    return ""

def card(g, extra_class=""):
    slug = g["slug"]
    name = g["name"]
    im = g.get("images", {})
    cover = cover_of(g)
    icon = im.get("play_icon", "")
    group = g.get("group", "Edge cases")
    gid = GROUP_ID.get(group, "edge")
    glabel = GROUP_SHORT.get(group, group)
    genres = g.get("genres") or []
    meta = [glabel]
    if genres:
        meta.append(genres[0])
    elif g.get("is_free"):
        meta.append("Free to play")
    desc = shorten(g.get("steam_short") or g.get("play_short") or "", 168)
    search = " ".join([name, " ".join(genres), g.get("play_genre", ""), g.get("steam_short", ""), g.get("play_short", ""), (g.get("play_description") or "")[:2800], group, g.get("developers", [""])[0] if g.get("developers") else ""])
    search = re.sub(r"\s+", " ", search).strip().lower()[:3200]
    meta_html = "".join(f"<span>{esc(m)}</span>" for m in meta)
    play_link = ""
    if g.get("play_ok") is not False:
        play_link = f'<a class="store-link" href="{esc(g["play_url"])}" target="_blank" rel="noopener noreferrer">Google Play {EXT_SVG}</a>'
    return f'''<article class="game-card {extra_class}" data-slug="{esc(slug)}" data-group="{gid}" data-group-label="{esc(glabel)}" data-title="{esc(name.lower())}" data-search="{esc(search)}">
  <button class="card-media" type="button" data-open="{esc(slug)}" aria-label="Open details for {esc(name)}">
    <img class="cover" src="{esc(cover)}" alt="{esc(name)} — Steam store art" loading="lazy" width="616" height="353">
    {f'<span class="play-chip"><img src="{esc(icon)}" alt="" width="30" height="30"></span>' if icon else ''}
  </button>
  <div class="card-body">
    <h3><button class="card-title" type="button" data-open="{esc(slug)}">{esc(name)}</button></h3>
    <div class="card-meta">{meta_html}</div>
    <p class="card-desc">{esc(desc)}</p>
    <div class="card-links">
      <button class="text-link" type="button" data-open="{esc(slug)}" aria-label="Open details for {esc(name)}">Details</button>
      <span class="card-links-right">
        <a class="store-link" href="{esc(g["steam_url"])}" target="_blank" rel="noopener noreferrer" aria-label="Steam page for {esc(name)}">Steam {EXT_SVG}</a>
        {play_link.replace('>Google Play ', f' aria-label="Google Play page for {esc(name)}">Google Play ') if play_link else ''}
      </span>
    </div>
  </div>
</article>'''

def main():
    d = json.load(open(DATA))
    games = d["games"]
    by_name = {g["name"]: g for g in games}
    by_slug = {g["slug"]: g for g in games}
    # mark edge reasons + pick flags
    for g in games:
        if g["name"] in EDGE_REASON:
            g["edge_reason"] = EDGE_REASON[g["name"]]
        g["pick"] = g["name"] in PICK_ORDER and g["status"] == "verified"
    json.dump(d, open(DATA, "w"), ensure_ascii=False, indent=1)

    verified = [g for g in games if g["status"] == "verified"]
    # Keep deterministic A-Z input order
    verified.sort(key=lambda g: g["name"].lower())

    hero_tiles = []
    for name, key in HERO_ORDER:
        g = next((x for x in games if x["name"] == name), None)
        if not g:
            g = next((x for x in games if x["name"].startswith(name.split(":")[0])), None)
        if not g:
            continue
        im = g.get("images", {})
        src = im.get(key) or cover_of(g)
        if not src:
            continue
        hero_tiles.append(f'''<figure class="mosaic-tile"><img src="{esc(src)}" alt="{esc(g["name"])} — Steam store art" width="760" height="428" fetchpriority="high"><figcaption>{esc(g["name"])}</figcaption></figure>''')
    while len(hero_tiles) < 4:
        # fallback from other verified games
        for g in verified:
            if len(hero_tiles) >= 4: break
            src = cover_of(g)
            if src and all(src not in t for t in hero_tiles):
                hero_tiles.append(f'''<figure class="mosaic-tile"><img src="{esc(src)}" alt="{esc(g["name"])} — Steam store art" width="616" height="353" loading="lazy"><figcaption>{esc(g["name"])}</figcaption></figure>''')

    picks = [by_name[n] for n in PICK_ORDER if n in by_name and by_name[n]["status"] == "verified"]
    pick_html = "\n".join(card(g, "pick-card") for g in picks)
    grid_html = "\n".join(card(g) for g in verified)

    checked = [g for g in games if g["status"] != "verified"]
    checked.sort(key=lambda g: (0 if g["status"] == "partial" else 1, g["name"].lower()))
    checked_html = []
    for g in checked:
        status = g["status"]
        label = "Partial" if status == "partial" else "Excluded"
        reason = g.get("edge_reason") or g.get("notes") or g.get("mechanism") or ""
        cover = cover_of(g)
        play_link = ""
        if g.get("play_ok") is not False:
            play_link = f'<a class="store-link" href="{esc(g["play_url"])}" target="_blank" rel="noopener noreferrer">Google Play {EXT_SVG}</a>'
        checked_html.append(f'''<article class="checked-row">
  <button class="checked-thumb" type="button" data-open="{esc(g["slug"])}" aria-label="Open details for {esc(g["name"])}">
    <img src="{esc(cover)}" alt="{esc(g["name"])} — Steam store art" loading="lazy" width="616" height="353">
  </button>
  <div class="checked-body">
    <div class="checked-title"><h3>{esc(g["name"])}</h3><span class="status status--{status}">{label}</span></div>
    <p class="checked-reason">{esc(reason)}</p>
  </div>
  <div class="checked-links">
    <button class="text-link" type="button" data-open="{esc(g["slug"])}" aria-label="Open details for {esc(g["name"])}">Details</button>
    <a class="store-link" href="{esc(g["steam_url"])}" target="_blank" rel="noopener noreferrer" aria-label="Steam page for {esc(g["name"])}">Steam {EXT_SVG}</a>
    {play_link.replace('>Google Play ', f' aria-label="Google Play page for {esc(g["name"])}">Google Play ') if play_link else ''}
  </div>
</article>''')

    chips_html = "\n".join(
        f'<button class="chip" type="button" data-group="{gid}" aria-pressed="{str(gid == "all").lower()}">{esc(label)}</button>'
        for gid, label in CHIPS
    )

    counts = d["counts"]
    def asset_ver(rel):
        with open(os.path.join(ROOT, rel), "rb") as fh:
            return hashlib.sha1(fh.read()).hexdigest()[:8]
    css_ver = asset_ver("assets/style.css")
    js_ver = asset_ver("assets/app.js")
    head = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>CrossSave Index: Steam games you can continue on Android</title>
  <meta name="description" content="150 verified Steam games that carry your save to Android on Google Play. Search by genre, see store descriptions, images and direct links.">
  <meta name="theme-color" content="#090A0C">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700;800&family=Barlow:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="assets/style.css?v={css_ver}">
  <script defer src="assets/app.js?v={js_ver}"></script>
</head>
<body>
<a class="skip-link" href="#browse">Skip to the games</a>

<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="#top" aria-label="CrossSave Index, home">
      <span class="brand-mark" aria-hidden="true">CS</span>
      <span class="brand-name">CrossSave <span class="brand-sub">Index</span></span>
    </a>
    <nav class="top-nav" aria-label="Sections">
      <a href="#browse">Browse</a>
      <a href="#picks">Shortlist</a>
      <a href="#checked">Also checked</a>
      <a href="#about">About</a>
    </nav>
    <span class="top-note">150 verified · Dec 2026</span>
  </div>
</header>

<main id="top">
  <section class="hero" aria-labelledby="hero-title">
    <div class="hero-copy">
      <h1 id="hero-title">Play on Steam. Finish on Android.</h1>
      <p class="lede">A verified catalogue of 150 games whose saves carry across Steam and Google Play. Search by type, read both store descriptions, and see art from both stores before you commit.</p>
      <div class="hero-actions">
        <a class="btn" href="#browse">Browse the 150</a>
        <button class="btn btn-secondary" id="random-btn" type="button">Surprise me</button>
      </div>
      <p class="hero-footnote">Every verified game had a live Steam page and a live Google Play listing when the links were checked on 17 December 2026.</p>
    </div>
    <div class="hero-mosaic" aria-hidden="true">
      {''.join(hero_tiles)}
    </div>
  </section>

  <div class="index-strip" aria-label="Catalogue facts">
    <div class="strip-inner">
      <span><strong>{counts["verified"]}</strong> verified games</span>
      <span><strong>7</strong> game types</span>
      <span><strong>{counts["total"]}</strong> candidates checked</span>
      <span><strong>17 Dec 2026</strong> link check</span>
    </div>
  </div>

  <section class="section" id="picks" aria-labelledby="picks-title">
    <div class="section-inner">
      <div class="section-head">
        <h2 id="picks-title">Start here</h2>
        <p>Eight picks where the handoff is clean: deep RPGs, idle games, a card game, a party game. The full 150 is right below.</p>
      </div>
      <div class="rail" role="list">
        {pick_html}
      </div>
    </div>
  </section>

  <section class="section" id="browse" aria-labelledby="browse-title">
    <div class="section-inner">
      <div class="section-head">
        <h2 id="browse-title">All 150 games</h2>
        <p>Search by name, genre or store description. Filter by type. Every card links straight to Steam and Google Play.</p>
      </div>

      <div class="toolbar">
        <div class="search-wrap">
          {SEARCH_SVG}
          <input class="search-input" id="search" type="search" inputmode="search" autocomplete="off" spellcheck="false" placeholder="Search games, genres, descriptions…" aria-label="Search games">
        </div>
        <div class="filter-row">
          <div class="chips" role="group" aria-label="Filter by game type">
            {chips_html}
          </div>
          <label class="sort" for="sort">Sort
            <select id="sort">
              <option value="name">A to Z</option>
              <option value="za">Z to A</option>
              <option value="group">Type</option>
            </select>
          </label>
        </div>
        <noscript><p class="noscript">Search, filters and the detail view need JavaScript. Every game card below still links directly to both stores.</p></noscript>
      </div>

      <div class="result-bar" aria-live="polite">
        <span>Showing <strong id="result-count">{counts["verified"]}</strong> of {counts["verified"]} games</span>
        <span>Press / to search</span>
      </div>

      <div class="grid" id="grid">
        {grid_html}
      </div>
      <div class="empty-state" id="empty-state" hidden>
        <strong>No games match that.</strong>
        Try a different word, or clear the filter and browse all 150.
      </div>
    </div>
  </section>

  <section class="section" id="checked" aria-labelledby="checked-title">
    <div class="section-inner">
      <div class="section-head">
        <h2 id="checked-title">Also checked</h2>
        <p>Seven partial or one-way cases and four exclusions. They were examined against the same rule and did not make the verified 150.</p>
      </div>
      <div class="checked-list">
        {''.join(checked_html)}
      </div>
    </div>
  </section>

  <section class="section" id="about" aria-labelledby="about-title">
    <div class="section-inner">
      <div class="section-head">
        <h2 id="about-title">What this is</h2>
      </div>
      <div class="about-grid">
        <p class="about-lead">A catalogue built for one question: can I keep playing the same save on my phone?</p>
        <div class="prose">
          <h3>How a game qualifies</h3>
          <p>It has a live Steam page and a live Google Play listing for the same game, and its save, character, collection or account progression follows the same account between the Steam build and the Android build. Cross-play alone does not count.</p>
          <h3>What was checked</h3>
          <p>20 research subagents in two waves looked at 161 candidates: 150 verified, 7 partial, 4 excluded. Store URLs were fetched and matched on 17 December 2026; each game has a link to the source used for its cross-save claim.</p>
          <h3>The fine print</h3>
          <p>Neither store exposes a “cross-save” field, so this is a comprehensive sweep of discoverable games, not a literal census of every title. Live-service games change. Store purchases, paid currency and DLC often stay in the store where you bought them. When a game asks you to link on first launch, do that before creating a second profile — linking is usually not a merge.</p>
          <p><a href="report.md">Read the full research report (Markdown)</a></p>
        </div>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  <div class="footer-inner">
    <span class="footer-brand">CrossSave Index</span>
    <nav class="footer-nav" aria-label="Footer">
      <a href="#browse">Browse</a>
      <a href="#picks">Shortlist</a>
      <a href="#checked">Also checked</a>
      <a href="#about">About</a>
      <a href="report.md">Report</a>
    </nav>
    <span>Steam ↔ Android · checked 17 Dec 2026</span>
  </div>
</footer>

<nav class="bottom-nav" aria-label="Sections on mobile">
  <a href="#browse">
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>
    Browse
  </a>
  <a href="#picks">
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1-4.4-4.3 6.1-.9Z"/></svg>
    Shortlist
  </a>
  <a href="#checked">
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="m8 12 2.6 2.6L16 9"/></svg>
    Also checked
  </a>
  <a href="#about">
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.5v.1"/></svg>
    About
  </a>
</nav>

<dialog class="game-dialog" id="game-dialog" aria-labelledby="dialog-title">
  <div class="dialog-shell">
    <button class="dialog-close" id="dialog-close" type="button" aria-label="Close details" autofocus>
      <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>
    </button>
    <div id="dialog-content"></div>
  </div>
</dialog>

<dialog class="lightbox" id="lightbox" aria-label="Enlarged store image">
  <button class="lightbox-close" id="lightbox-close" type="button" aria-label="Close enlarged image">
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>
  </button>
  <img id="lightbox-img" src="assets/img/placeholder.svg" alt="">
</dialog>
</body>
</html>
'''
    open(os.path.join(ROOT, "index.html"), "w").write(head)
    print("wrote index.html", len(head), "bytes; verified cards", len(verified), "picks", len(picks), "checked", len(checked))

if __name__ == "__main__":
    main()

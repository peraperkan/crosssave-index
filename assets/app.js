(() => {
  'use strict';

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const norm = (s) => String(s ?? '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');

  const state = { q: '', group: 'all', sort: 'name' };
  const grid = $('#grid');
  const cards = grid ? $$('.game-card', grid) : [];
  const countEl = $('#result-count');
  const emptyEl = $('#empty-state');
  const searchEl = $('#search');
  const sortEl = $('#sort');
  const chips = $$('.chip[data-group]');
  const dialog = $('#game-dialog');
  const dialogContent = $('#dialog-content');
  const lightbox = $('#lightbox');
  const lightboxImg = $('#lightbox-img');
  const bodyRoot = document.documentElement;
  let games = new Map();
  let dataPromise = null;

  const GROUP_LABEL = {
    'MMOs & shared-world games': 'MMOs & shared-world',
    'Anime, gacha & live-service RPGs': 'Anime & gacha',
    'Card, strategy & tabletop': 'Card & strategy',
    'Indie, idle & puzzle': 'Indie & idle',
    'Shooters & action': 'Shooters & action',
    'Racing, sports, fighting & music': 'Racing & sports',
    'Party & social multiplayer': 'Party & social',
    'Edge cases': 'Edge cases'
  };

  function loadData() {
    if (!dataPromise) {
      dataPromise = fetch('data/games.json', { cache: 'force-cache' })
        .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
        .then((d) => {
          games = new Map((d.games || []).map((g) => [g.slug, g]));
          return d;
        })
        .catch((err) => {
          console.error('Could not load game data', err);
          dataPromise = null;
          throw err;
        });
    }
    return dataPromise;
  }

  function applyFilters() {
    const q = norm(state.q).trim();
    const terms = q ? q.split(/\s+/).filter(Boolean) : [];
    let shown = 0;
    for (const card of cards) {
      const groupOk = state.group === 'all' || card.dataset.group === state.group;
      const hay = norm(card.dataset.search || '');
      const qOk = !terms.length || terms.every((t) => hay.includes(t));
      const ok = groupOk && qOk;
      card.hidden = !ok;
      if (ok) shown++;
    }
    if (countEl) countEl.textContent = String(shown);
    if (emptyEl) emptyEl.hidden = shown !== 0;
  }

  function sortCards() {
    if (!grid) return;
    const mode = state.sort;
    const sorted = cards.slice().sort((a, b) => {
      if (mode === 'za') return b.dataset.title.localeCompare(a.dataset.title);
      if (mode === 'group') {
        const ga = a.dataset.groupLabel || '';
        const gb = b.dataset.groupLabel || '';
        const c = ga.localeCompare(gb);
        return c || a.dataset.title.localeCompare(b.dataset.title);
      }
      return a.dataset.title.localeCompare(b.dataset.title);
    });
    const frag = document.createDocumentFragment();
    for (const c of sorted) frag.appendChild(c);
    grid.appendChild(frag);
  }

  function setGroup(group) {
    state.group = group;
    chips.forEach((c) => c.setAttribute('aria-pressed', String(c.dataset.group === group)));
    applyFilters();
  }

  function mediaSrc(g, keys) {
    for (const k of keys) { if (g.images && g.images[k]) return g.images[k]; }
    return '';
  }

  function tagRow(g) {
    const tags = [];
    if (g.group) tags.push(GROUP_LABEL[g.group] || g.group);
    (g.genres || []).slice(0, 3).forEach((x) => tags.push(x));
    if (g.play_genre) tags.push('Play: ' + g.play_genre);
    return tags;
  }

  function renderDetail(g) {
    const hero = mediaSrc(g, ['steam_hero', 'steam_capsule', 'steam_header', 'steam_shot_1']);
    const icon = mediaSrc(g, ['play_icon']);
    const steamShots = ['steam_shot_1', 'steam_shot_2'].map((k) => g.images && g.images[k]).filter(Boolean);
    const playShots = ['play_feature', 'play_shot_1', 'play_shot_2'].map((k) => g.images && g.images[k]).filter(Boolean);
    const tags = tagRow(g);
    const bylineBits = [];
    if (g.developers && g.developers.length) bylineBits.push(g.developers.join(', '));
    if (g.release_date) bylineBits.push('Steam release: ' + g.release_date);
    if (g.is_free) bylineBits.push('Free to play');
    const status = g.status || 'verified';
    const statusLabel = status === 'verified' ? 'Verified' : status === 'partial' ? 'Partial' : 'Excluded';
    const playAvailable = g.play_ok !== false;

    const steamDesc = g.steam_short || 'No Steam description captured.';
    const playDesc = g.play_description || g.play_short || '';
    const playMore = playDesc.length > 520;
    // Detail copy is escaped field-by-field with esc() and comes from our own build artifact; no raw store HTML is injected.
    const mechanism = (g.mechanism || '').trim();
    let extraNotes = (g.notes || '').trim();
    if (extraNotes && norm(extraNotes) === norm(mechanism)) extraNotes = '';
    else if (extraNotes && mechanism && norm(extraNotes).includes(norm(mechanism))) {
      const at = extraNotes.toLowerCase().indexOf(mechanism.toLowerCase());
      if (at >= 0) extraNotes = (extraNotes.slice(0, at) + extraNotes.slice(at + mechanism.length)).replace(/^[\s.;:|—-]+/, '').trim();
    }
    if (extraNotes && norm(extraNotes) === norm(mechanism)) extraNotes = '';

    const steamShotsHtml = steamShots.length ? steamShots.map((src, i) => `
      <figure><img src="${esc(src)}" alt="${esc(g.name)} — Steam screenshot ${i + 1}" loading="lazy" width="760" height="428" data-lightbox="${esc(src)}" data-caption="${esc(g.name)} — Steam screenshot ${i + 1}"></figure>`).join('') : '';
    const playShotsHtml = playShots.length ? playShots.map((src, i) => `
      <figure><img src="${esc(src)}" alt="${esc(g.name)} — Google Play image ${i + 1}" loading="lazy" width="760" height="428" data-lightbox="${esc(src)}" data-caption="${esc(g.name)} — Google Play image ${i + 1}"></figure>`).join('') : '';

    dialogContent.innerHTML = `
      <div class="detail-hero"><img src="${esc(hero)}" alt="${esc(g.name)} — Steam store art"></div>
      <div class="detail-body">
        <div class="detail-head">
          <div>
            <p class="detail-group">${esc(GROUP_LABEL[g.group] || g.group || 'Game')} <span class="status status--${esc(status)}">${esc(statusLabel)}</span></p>
            <h2 class="detail-title" id="dialog-title">${esc(g.name)}</h2>
            <p class="detail-byline">${esc(bylineBits.join(' · '))}</p>
            <div class="detail-actions">
              <a class="btn" href="${esc(g.steam_url)}" target="_blank" rel="noopener noreferrer">Open in Steam</a>
              ${playAvailable ? `<a class="btn btn-secondary" href="${esc(g.play_url)}" target="_blank" rel="noopener noreferrer">Open in Google Play</a>` : '<span class="btn btn-secondary" aria-disabled="true">Google Play unavailable</span>'}
            </div>
          </div>
          ${icon ? `<img class="detail-icon" src="${esc(icon)}" alt="${esc(g.name)} — Google Play icon" width="84" height="84">` : ''}
        </div>

        <div class="sync-box">
          <h3>How the save follows you</h3>
          <p>${esc(mechanism || 'Account-linked cross-progression.')}</p>
          ${extraNotes ? `<p class="notes">${esc(extraNotes)}</p>` : ''}
          ${status !== 'verified' ? `<p class="notes">Why it is listed as ${esc(statusLabel.toLowerCase())}: this entry is kept as a checked edge case, not a main recommendation.</p>` : ''}
          <a href="${esc(g.source_url || g.steam_url)}" target="_blank" rel="noopener noreferrer">Source for this cross-save claim</a>
        </div>

        <div class="detail-stores">
          <section class="store-block" aria-labelledby="steam-store-heading">
            <h3 id="steam-store-heading">From the Steam store</h3>
            <div class="store-tags">${tags.map((t) => `<span>${esc(t)}</span>`).join('')}</div>
            <p class="store-desc">${esc(steamDesc)}</p>
            ${steamShotsHtml ? `<div class="shots">${steamShotsHtml}</div>` : ''}
          </section>
          <section class="store-block" aria-labelledby="play-store-heading">
            <h3 id="play-store-heading">From Google Play</h3>
            ${playAvailable ? `
              ${g.play_short ? `<p class="store-desc">${esc(g.play_short)}</p>` : ''}
              ${playMore ? `
                <details class="desc-more">
                  <summary>Read the full Google Play description</summary>
                  <p>${esc(playDesc)}</p>
                </details>` : playDesc ? `<p class="store-desc">${esc(playDesc)}</p>` : ''}
              ${playShotsHtml ? `<div class="shots">${playShotsHtml}</div>` : ''}
            ` : '<p class="store-desc">No live Google Play listing was captured for this checked entry.</p>'}
          </section>
        </div>
      </div>`;

    dialogContent.querySelectorAll('img[data-lightbox]').forEach((img) => {
      img.style.cursor = 'zoom-in';
      img.addEventListener('click', () => openLightbox(img.dataset.lightbox, img.dataset.caption));
    });
  }

  function openLightbox(src, caption) {
    if (!lightbox || !lightboxImg) return;
    lightboxImg.src = src;
    lightboxImg.alt = caption || '';
    lightbox.showModal();
  }

  async function openGame(slug, pushHash = true) {
    let data;
    try { data = await loadData(); } catch { return; }
    const g = data.games.find((x) => x.slug === slug) || games.get(slug);
    if (!g) return;
    renderDetail(g);
    if (!dialog.open) {
      dialog.showModal();
      bodyRoot.classList.add('modal-open');
    }
    const shell = dialog.querySelector('.dialog-shell');
    if (shell) shell.scrollTop = 0;
    dialog.dataset.slug = slug;
    if (pushHash) {
      history.replaceState(null, '', '#game/' + encodeURIComponent(slug));
    }
  }

  function closeDialog() {
    if (dialog.open) dialog.close();
    if (location.hash.startsWith('#game/')) history.replaceState(null, '', location.pathname + location.search);
  }

  function wire() {
    if (searchEl) {
      let t;
      searchEl.addEventListener('input', () => {
        clearTimeout(t);
        t = setTimeout(() => { state.q = searchEl.value; applyFilters(); }, 110);
      });
    }
    if (sortEl) {
      sortEl.addEventListener('change', () => {
        state.sort = sortEl.value;
        sortCards();
      });
    }
    chips.forEach((c) => c.addEventListener('click', () => setGroup(c.dataset.group)));
    $$('[data-open]').forEach((el) => {
      el.addEventListener('click', () => openGame(el.dataset.open));
    });
    const randomBtn = $('#random-btn');
    if (randomBtn) {
      randomBtn.addEventListener('click', () => {
        const list = Array.from(games.values()).filter((g) => g.status === 'verified');
        if (!list.length) return;
        const g = list[Math.floor(Math.random() * list.length)];
        openGame(g.slug);
      });
    }
    if (dialog) {
      dialog.addEventListener('click', (e) => {
        if (e.target === dialog) closeDialog();
      });
      dialog.addEventListener('close', () => {
        bodyRoot.classList.remove('modal-open');
        if (location.hash.startsWith('#game/')) history.replaceState(null, '', location.pathname + location.search);
      });
      const closeBtn = $('#dialog-close');
      if (closeBtn) closeBtn.addEventListener('click', closeDialog);
    }
    if (lightbox) {
      lightbox.addEventListener('click', () => lightbox.close());
    }
    // keyboard shortcut: / focuses search
    document.addEventListener('keydown', (e) => {
      if (e.key === '/' && searchEl && !dialog.open && document.activeElement !== searchEl && !/^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement || {}).tagName || '')) {
        e.preventDefault();
        searchEl.focus();
      }
    });

    // Active bottom-nav section.
    const navLinks = $$('.bottom-nav a');
    const sections = navLinks.map((a) => document.querySelector(a.getAttribute('href'))).filter(Boolean);
    if ('IntersectionObserver' in window && sections.length) {
      const io = new IntersectionObserver((entries) => {
        entries.forEach((en) => {
          if (!en.isIntersecting) return;
          navLinks.forEach((a) => {
            if (a.getAttribute('href') === '#' + en.target.id) a.setAttribute('aria-current', 'page');
            else a.removeAttribute('aria-current');
          });
        });
      }, { rootMargin: '-35% 0px -55% 0px', threshold: 0.01 });
      sections.forEach((s) => io.observe(s));
    }

    // Deep link on load.
    const h = decodeURIComponent(location.hash || '');
    if (h.startsWith('#game/')) {
      loadData().then(() => openGame(h.slice(6), false)).catch(() => {});
    }
    window.addEventListener('hashchange', () => {
      const hash = decodeURIComponent(location.hash || '');
      if (hash.startsWith('#game/')) {
        const slug = hash.slice(6);
        if (!dialog.open || !dialog.dataset.slug || dialog.dataset.slug !== slug) openGame(slug, false);
      }
    });
  }

  // Preload data so opening the first game is instant.
  loadData().catch(() => {});

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire);
  else wire();
})();

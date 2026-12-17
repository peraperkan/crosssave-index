# DESIGN.md — CrossSave Index

## Direction
Editorial archive meets arcade scoreboard: near-black ink, warm paper text, one acid-lime signal, Game-cover art carries the colour. Barlow Condensed display + Barlow body. No gradients on text, no glass cards, no emoji icons.

## Tokens
- ink `#090A0C`, ink-soft `#101317`, panel `#15181D`, panel-hover `#1B1F25`
- line `#2A3038`, line-strong `#3D4650`
- paper `#F4F0E6`, paper-dim `#C9C4B5`, muted `#A7AFB8`, muted-2 `#77818B`
- lime `#D7FF4A`, on-lime `#090A0C`, coral `#FF6B3D`, green `#7BE3A7`, amber `#FFC65C`, red `#FF7B72`
- page max `1420px`, gutter `clamp(1rem, 3.4vw, 2.75rem)`, header `68px`, bottom nav `64px`

## Type
- Display: Barlow Condensed 600–800, tight tracking, line-height .86–.95.
- Body: Barlow 400–600, 16px base, line-height 1.55.
- Labels/captions stay sentence case, untracked, body face, one step smaller.
- No eyebrow/kicker above headings. No all-caps tracked labels.

## Layout
- Max-width centred; desktop grid for 4 game columns at 1440, 3 at 1080, 2 at 720, 1 at 540.
- Hero: split copy + 2 x 2 mosaic of real Steam art; headline starts at 3.6rem and tops at 7.5rem. Headline, lede, primary action fit at 1280x800.
- Mobile: 64px bottom navigation (Browse, Shortlist, Also checked, About); top nav hidden; dialog becomes a bottom sheet.
- Cards are flat entries: image + text below, no panel-in-panel.

## Motion
- One authored page-load rise for hero copy + mosaic, transform/opacity only; exponential ease-out.
- Card image hover scale 1.025; all motion disabled under `prefers-reduced-motion`.
- No `transition: all`; no width/height/top/left animation.

## Accessibility
- 4.5:1 text contrast; visible `:focus-visible` lime outline; 44px targets; native `<dialog>` for detail; skip link; form labels; `aria-live` result count.

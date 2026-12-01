---
title: "Brand System & Site Architecture"
status: active
verified_at: 2026-12-01
description: "Complete architecture of boostao.ca, the four-pairing visual identity system, reusable asset labs, and Boostao Digital Studio Series 01."
covers:
  - "index.html"
  - "CNAME"
  - "assets/brand/**"
  - "assets/ui/**"
  - "assets/scenes/**"
  - "assets/effects/**"
  - "assets/objects/**"
  - "studio/**"
  - "wallpapers/**"
---

# Brand System & Site Architecture

`Boostao/boostao` is a static, zero-framework web platform deployed straight from `main:/` to **`https://boostao.ca/`** via GitHub Pages (bound via [CNAME](../../CNAME)). No Node build step or bundler is required to serve the site; every public page is self-contained HTML, CSS, and vanilla JS/ES modules.

## 1. Flagship Website (`index.html` — Tao's Workshop)

[index.html](../../index.html) delivers a single-page interactive scrollytelling tour through **Tao's Workshop**, paired with an adaptive fixed 60 px solid header (`.site-header`, crisp `2px` border rule) that switches surface palette and Tao's mark variant as the reader moves between rooms:

| Stop | Surface Ground | Pairing Expression | Narrative & Interactive Features |
| --- | --- | --- | --- |
| **Sky Overture & Stop 01 — Threshold** | Daylight Sky `#E2F2FD` | Daylight | Laurentian snowfall, snow-capped peak summit flag, sun-disc gust, glazed workshop door & doorbell |
| **Stop 02 — Connect** | Neon Vault `#05080F` | Midnight | *Midnight Tao* (`#121110` body, `#11AEED` outline & glasses), Enigma Steckerbrett rotor scramble & flowing neon packets |
| **Stop 03 — What We Do** | Sunlit Cream `#F2EFE9` | Daylight | Workbench with hand tools (`<= 5%` Wood `#9A7150` confined strictly here), try-square `90.00°` check, agentic rig, soaring paper glider |
| **Stop 04 — Validate** | Blueprint `#092338` | Blueprint | *Blueprint Tao* (`#7CE3FF` Glow outline drawing), CAD height gauge, inspection light-table scanbar, brass loupe & human sign-off |
| **Stop 05 — Sovereign & Supported** | CRT Light `#DFEAF3` | Cool Steel Daylight | Default Tao (`#11AEED` + `#FFFFFF` glasses), rainy Québec window, dual-CRT radar/oscilloscope consoles, 3-partner operator bar |
| **Closing Coda — Briefing Vault** | Tao Blue `#11AEED` | Signal | *Signal Tao* (`#121110` Charcoal body + `#11AEED` glasses), direct `info@boostao.ca` copy badge & `mailto:` briefing composer |

Supporting root files:
- **Favicons & PWA Metadata:** [favicon.svg](../../favicon.svg) (`32×32` Charcoal `#121110` rounded badge housing the canonical 24×24 Tao mark), `favicon-{16,32}x*.png`, `apple-touch-icon.png`, `android-chrome-{192,512}x*.png`, `safari-pinned-tab.svg`, `site.webmanifest`, `browserconfig.xml`, and `share.jpg` (`1200×630` Open Graph card).
- **Legal Pages:** [privacy.html](../../privacy.html) and [terms.html](../../terms.html) (styled via `assets/system.css`).
- **Legacy Static Assets (`www/`):** Original founder portraits (`bru.png`, `nic.png`, `born.png`) and earlier vector exports retained for backward link compatibility.

## 2. Visual Identity System (`assets/brand/`)

The canonical live reference is [assets/brand/brand-guide.html](../../assets/brand/brand-guide.html), extracted verbatim from `index.html`'s `:root` tokens. Its organizing idea is **"The brand is the range"**: one shared palette expressed through **four equal colour pairings** — never mixed inside a single surface, always chosen by context.

### The Four Equal Pairings

| Pairing | Primary Ground | Structure / Ink | Signal / Linework | Tao Variant | Best Context |
| --- | --- | --- | --- | --- | --- |
| **01 · Midnight** | Neon Vault `#05080F` | Charcoal `#121110`, Cream text `#F2EFE9` | Tao Blue `#11AEED`, Glow `#7CE3FF` | Charcoal `#121110` + `#11AEED` outline & glasses | AI/systems depth, dark heroes, technical UI |
| **02 · Daylight** | Sunlit Cream `#F2EFE9` + Sky `#E2F2FD` | Charcoal `#121110` text & rules | Tao Blue `#11AEED` shapes/CTAs; Tao Ink `#0974A3` text | Default `#11AEED` body + `#FFFFFF` glasses (no outline) | Default light surfaces, narrative, print & docs |
| **03 · Blueprint** | Blueprint `#092338` (Head `#081C2B`) | Cream text `#F2EFE9`, Glow Ice `#E8FAFF` | Glow `#7CE3FF` linework, Tao Deep `#0B82B5` fields | Outline-only `#7CE3FF` on `#092338` fill | Proposals, validation decks, formal docs |
| **04 · Signal** | Tao Blue `#11AEED` | Charcoal `#121110` text, rules & CTA | Hover `#38BFF3`, Pale `#5ED0FA` highlights | Charcoal `#121110` body + `#11AEED` glasses | Launches, bold banners, single high-impact CTA |

### Complete `:root` Palette & Proportion Rule

Recommended full-composition proportion (ranked largest to smallest):
- **55% Light Grounds:** Daylight Sky `#E2F2FD` (`35%`) + Sunlit Cream `#F2EFE9` (`20%`)
- **25% Dark Structure:** Charcoal `#121110` (`17%`) + Blueprint `#092338` (`8%`)
- **15% Primary Signal:** Tao Blue `#11AEED` (`15%`)
- **5% Secondary Material Tones:** Wood Lit `#9A7150` / Wood Shadow `#78553A` + Lamp Gold `#F5DFB0` (`<= 5%` max)

Additional official palette tokens:
- **Tao Blue Scale:** `#11AEED` (`--tao-blue`), `#5ED0FA` (`--tao-blue-pale`), `#0B82B5` (`--tao-blue-deep`), `#0974A3` (`--tao-blue-ink`), `#38BFF3` (`--tao-hover`), `#7CE3FF` (`--blueprint-glow`).
- **Additional Grounds:** Neon Vault `#05080F`, Lounge Dark `#141517`, CRT Light `#DFEAF3`, Cream Deep `#EAE4D8`.
- **Slate Ladder & Muted Ink:** Slate 900 `#181A1D`, 800 `#22252A`, 700 `#2E333A`, 500 `#68727D`, 300 `#CBD4DC`; Muted on Dark `#A3ABB3`, Muted on Light `#434C56`.

### Typography & Brand Kit Files

- **Display & Body (`Outfit`, weights `400–800`):** Headlines `700–800` with tight tracking (`-0.02em` to `-0.03em`); body `400–500` (`16–21px`, line-height `1.45–1.55`).
- **Technical Labels (`DM Mono`, weights `400–500`):** Uppercase section indices, eyebrows (`— PAIRING 02 · DAYLIGHT`), specs, hex tokens, and emails (`0.06–0.09em` tracking).
- **Kit Assets (`assets/brand/`):** [tao.svg](../../assets/brand/tao.svg) (canonical `24×24` vector), `tao-192.png`, [brand-guide.html](../../assets/brand/brand-guide.html), and [outlook-signature.html](../../assets/brand/outlook-signature.html) (Daylight-themed copyable team email signatures).

## 3. Reusable Web Asset & Interaction Labs (`assets/`)

`assets/` houses a modular zero-bundler design system (`assets/system.css`, `assets/system.js`, `assets/starter.html`) and standalone interactive visual labs (serve over HTTP, not `file://`, because modules use ESM imports):

| Directory | Contents | Entry / Index |
| --- | --- | --- |
| `assets/ui/` | 19 interactive UI fragments (`apps`, `calendar`, `chat`, `checklist`, `code`, `cursor`, `diff-review`, `doc`, `files`, `integrations`, `notify`, `pipeline-board`, `search`, `slider`, `stat`, `terminal-run`, `toggles`, `voice`, `window`) + `ui.js`, `cards.css` | `assets/ui/index.html`, `assets/ui/index.json` |
| `assets/scenes/` | 11 scroll/pointer software-page scenes (`descend-through-weather`, `dot-becomes-the-full-stop`, `fixed-hero-object`, `fly-into-the-shape`, `letter-bar-floods-the-ground`, `letter-physics`, `object-through-giant-type`, `parts-lock-into-the-whole`, `powers-of-ten-pullback`, `product-assembles-into-its-action`, `shaped-window-over-fixed-world`) | `assets/scenes/index.json`, `assets/scenes/_demo/` |
| `assets/effects/` | 25 procedural canvas/shader grounds (`aurora-curtains`, `bayer-dither`, `caustics`, `contour-lines`, `dotted-globe`, `fluted-glass`, `god-rays`, `halftone-screen`, `line-engraving`, `ridgeline`, etc.) taking colours from CSS palette vars | [assets/effects/README.md](../../assets/effects/README.md), `gallery.html`, `lab.html` |
| `assets/components/` | 19 composable `fx-*` feature components (`fx-avatar`, `fx-band`, `fx-bars`, `fx-button`, `fx-chart`, `fx-dither-object`, `fx-feature-card`, `fx-globe`, `fx-headline`, `fx-icon-tiles`, `fx-logos`, `fx-map`, `fx-photo`, `fx-pricing`, `fx-progress`, `fx-prompt`, `fx-search`, `fx-spotlight`, `fx-stat`, `fx-tabs`) | `assets/components/index.html`, `_lab.html` |
| `assets/objects/` | 3D code-modeled studio renders (`_print-core`, `print-{cards,cup,globe,lamp,wheel}`), JSON-composed `product-render/`, shader `photo-kit/` (`photo-halftone`, `photo-engraving`, `photo-dither`), and pointer-reactive `_scenes/` (`split-reveal`, `dither-sequence`, `dot-object`, `exploded-layers`, `product-turntable`) | `assets/objects/index.html` and subsystem READMEs |
| `assets/backgrounds/` | 16 CSS section & page grounds (`backgrounds.css`, `backgrounds.js`) with `check.mjs` / `pick.mjs` utilities | `assets/backgrounds/demo.html`, `index.json` |
| `assets/diagrams/`, `assets/layout/`, `assets/moments/`, `assets/motion/`, `assets/icons/` | Diagram presets, 9 hero layout archetypes (`check.mjs`, `deal.mjs`), 16 micro-narrative moments, CSS/JS motion primitives, and monochrome tech stack icons | Each directory's `index.json` / `demo.html` |

## 4. Boostao Digital Studio · Series 01 (`studio/` & `wallpapers/`)

Launched under tag **`studio-v1`** (`https://boostao.ca/studio/`, with [wallpapers/index.html](../../wallpapers/index.html) redirecting `/wallpapers/` -> `/studio/#wallpapers`), Digital Studio is a bilingual (EN/FR) public hub built on the five official Studio theme expressions (**Midnight**, **Daylight Cream**, **Daylight Sky**, **Blueprint**, **Signal**).

### Seven Collections

1. **Wallpapers (`#wallpapers`):** 8 original worlds × 5 themes × 5 resolutions (`3840×2160` 4K 16:9, `5120×2160` 5K 21:9, `3840×2400` Laptop 16:10, `2732×2048` iPad 4:3, `1440×3120` Mobile 9:19.5 = 200 PNGs) + 16 macOS Auto Light/Dark Dynamic `.heic` bundles (`cream-midnight` & `sky-blueprint`).
2. **Video Call Backdrops (`#backdrops`):** 6 Teams / Meet / Zoom backgrounds in 1080p & 4K, Standard & Mirrored (24 PNGs).
3. **Social & Dev Profile Kit (`#social`):** LinkedIn banners (`1584×396`), GitHub banners (`1280×640`), X/Bluesky headers (`1500×500`), and circular-safe Tao avatars (`1024×1024`) across all 5 themes (20 PNGs).
4. **Reaction & Sticker Pack (`#stickers`):** 12 transparent `512×512` PNG + SVG pairs tracked directly in git (`studio/stickers/`): `alpine-peak`, `boostao-pill`, `connect-hub`, `laurentian-moose`, `laurentian-spruce`, `paper-glider`, `tao-blue`, `tao-blueprint`, `tao-charcoal`, `tao-spark`, `validate-check`, `workshop-mug`.
5. **Developer Theme Pack (`#themes`):** 3 WCAG 2.1 AA+ themes (**Boostao Midnight**, **Boostao Blueprint**, **Boostao Daylight Cream**) for 5 developer tools (**VS Code**, **Ghostty**, **Warp**, **Alacritty**, **Kitty**), tracked directly in `studio/themes/` with manifest & README.
6. **Printable Studio Posters (`#posters`):** 4 gallery editions in `18×24"` (`5400×7200` @ 300 DPI) and `A3` (`3508×4961` @ 300 DPI) PNG + outlined 0-font print-ready PDFs.
7. **Smart Watchfaces (`#watchfaces`):** 4 native on-watch switchable styles (**Dark Tao Chrono**, **Stacked Runner**, **Alpine Minimal**, **Cockpit Telemetry**) compiled for **Garmin Forerunner 965** (`BoostaoWatch-fr965.prg`, 454×454 AMOLED + low-burn AOD), **Garmin Forerunner 955 / Solar** (`BoostaoWatch-fr955.prg`, 260×260 MIP), and **Amazfit Bip 6** (`BoostaoWatch-bip6.zab`, 390×450 squircle AMOLED), tracked directly in `studio/watchfaces/` with WebP previews.

### Git vs. GitHub Releases Distribution Split

- **Tracked in Git (served straight from GitHub Pages):** `studio/index.html`, `studio/web/` (lightweight WebP previews + unified `studio-manifest.json` & `studio-manifest.js`), `studio/stickers/`, `studio/themes/`, `studio/watchfaces/`, and deterministic Python/Shell builders in `studio/scripts/`.
- **Gitignored & Published via GitHub Releases (`studio-v1`):** `studio/out/` (4K/5K PNGs, HEICs, 300-DPI posters, 0-font PDFs), `studio/dist/` (58 curated ZIP/HEIC artifacts + `SHA256SUMS.txt`), `studio/proofs/`, and `studio/.cache/`. When previewing locally on `localhost`, `studio/index.html` automatically detects local `studio/dist/` and `studio/out/`.

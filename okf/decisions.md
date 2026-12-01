---
title: "Decisions"
status: active
verified_at: 2026-12-01
description: "Numbered architectural, visual-identity, distribution, and governance decisions for Boostao/boostao."
---

# Decisions — Boostao — Brand & Web Platform

Durable architectural choices, brand locks, and governance boundaries for `Boostao/boostao` (`https://boostao.ca/`). Never reuse or silently delete an accepted ID — mark superseded entries `Superseded by D-YY` and add a new sequential `### D-YY:` entry.

Allowed status values: `Proposed`, `Needs Client Sign-Off`, `Accepted`, `Deferred`, `Superseded by D-YY`.

### D-01: Static Zero-Framework GitHub Pages Architecture (`boostao.ca`)

- **Status:** Accepted
- **Date:** 2026-11-15
- **Owner / Sign-Off:** Nicolas Gauthier & Bruno Tremblay
- **Context:** Earlier versions of `boostao.ca` relied on R Markdown (`index.Rmd` + `site_libs/`) generation, adding toolchain fragility and heavy boilerplate for a marketing and brand site.
- **Decision:** Build and deploy `boostao.ca` directly from `main:/` on GitHub Pages (bound via `CNAME`) as zero-framework static HTML, CSS, and vanilla JS/ES modules (`index.html`, `studio/index.html`, `assets/`), with no frontend bundler or server runtime required.
- **Consequences:** Instant deploys on merge to `main`, trivial local preview via `python3 -m http.server`, zero npm vulnerability churn for the live site, and direct static serving of `blueprint/index.html` at `https://boostao.ca/blueprint/`.

### D-02: "The Brand Is the Range" — Four Equal Visual Pairings

- **Status:** Accepted
- **Date:** 2026-11-15
- **Owner / Sign-Off:** Nicolas Gauthier & Bruno Tremblay
- **Context:** A single light or dark palette could not simultaneously express Boostao's technical AI depth, human workshop craft, enterprise validation rigor, and bold launch announcements without drifting into ad-hoc one-off colours.
- **Decision:** Codify one shared `:root` palette in [assets/brand/brand-guide.html](../assets/brand/brand-guide.html) and [index.html](../index.html) organized into **four equal pairings** — **Midnight** (`#05080F`), **Daylight** (`#F2EFE9`/`#E2F2FD`), **Blueprint** (`#092338`), and **Signal** (`#11AEED`) — committing strictly to one pairing per surface/room (PR #6, `563c409`).
- **Consequences:** Every public page, Studio collection, Outlook signature, and Knowledge Base viewer theme derives directly from the same CSS custom properties, enforcing the 55% Light / 25% Dark / 15% Tao Blue / 5% Wood proportion guide.

### D-03: Canonical 24×24 Tao Mark & `Outfit` + `DM Mono` Typography Lock

- **Status:** Accepted
- **Date:** 2026-11-27
- **Owner / Sign-Off:** Bruno Tremblay & Nicolas Gauthier
- **Context:** Unifying the rebranded mascot across web favicons, interactive pages, email signatures, Digital Studio renders, and watchfaces required a single authoritative vector source and strict font enforcement to prevent drift or fallback fonts.
- **Decision:** Lock [assets/brand/tao.svg](../assets/brand/tao.svg) (`24×24` viewBox) as the sole Tao mark geometry, update all site favicons to match (`b0e5d0e`), enforce that solid Tao body is strictly `#11AEED` (Tao Blue) or `#121110` (Charcoal) — never Cream or White — and lock `Outfit` (display/body) + `DM Mono` (technical labels) across all brand outputs.
- **Consequences:** Every SVG asset, favicon, sticker, watchface, and generated Studio visual shares pixel-identical mark geometry and typographic voice; Signal surfaces switch Tao automatically to his Charcoal variant so he never disappears on Tao Blue.

### D-04: Tao's Workshop 5-Room Scrollytelling Narrative & Adaptive Header

- **Status:** Accepted
- **Date:** 2026-11-16
- **Owner / Sign-Off:** Nicolas Gauthier
- **Context:** Boostao needed a flagship web experience that demonstrates craft and systems engineering immediately rather than relying on generic agency templates.
- **Decision:** Structure [index.html](../index.html) as *Sky Overture* + 5 interactive workshop rooms (**Threshold**, **Connect**, **What We Do**, **Validate**, **Sovereign & Supported**) + **Signal Briefing Coda**, driven by an adaptive solid `2px`-bordered header that switches pairing palette and Tao's mark variant per room, with fluid ultrawide scaling and reduced-motion fallbacks (PR #4–#7).
- **Consequences:** Wood accents stay strictly confined to Room 03's workbench (`<= 5%`), every stop carries distinct interactive props, and `share.jpg` (`1200×630`) is refreshed from the Sky Overture whenever hero framing changes.

### D-05: Boostao Digital Studio Series 01 & Git-vs-Release Asset Split

- **Status:** Accepted
- **Date:** 2026-11-30
- **Owner / Sign-Off:** Bruno Tremblay & Nicolas Gauthier
- **Context:** Publishing 200 lossless 4K/5K wallpapers, 16 macOS Dynamic `.heic` bundles, 24 backdrops, 20 social banners, and 300-DPI gallery posters directly in git would bloat repository clone size and hit GitHub Pages soft limits.
- **Decision:** Launch bilingual (EN/FR) [studio/index.html](../studio/index.html) and the `/wallpapers/` redirect (`55bb4fd`, release `studio-v1`), keeping compact WebP previews, JSON/JS manifests, 12 stickers (`studio/stickers/`), 5-app developer themes (`studio/themes/`), and compiled Garmin/Amazfit watchfaces (`studio/watchfaces/`) in git while hosting heavy ZIP archives, `.heic` bundles, and `SHA256SUMS.txt` on GitHub Releases.
- **Consequences:** `studio/out/`, `studio/dist/`, `studio/proofs/`, and `studio/.cache/` remain gitignored; `studio/index.html` serves instant WebP previews and small downloads from Pages while resolving full-resolution downloads against `studio-v1` (or local `studio/dist/` during `localhost` preview).

### D-06: WCAG 2.1 AA+ Automated Contrast Gate for Developer Themes

- **Status:** Accepted
- **Date:** 2026-11-30
- **Owner / Sign-Off:** Bruno Tremblay
- **Context:** Hand-editing theme configs across 5 different tools (VS Code JSON, Ghostty key-value, Warp YAML, Alacritty TOML, Kitty conf) risks palette drift, syntax errors, and unreadable low-contrast syntax tokens.
- **Decision:** Generate all 15 theme files deterministically from official brand tokens in `studio/scripts/build_dev_themes.py`, running automated parser validation (JSON/TOML/YAML/Ghostty/Kitty) and WCAG 2.1 AA (`>= 4.5:1`) contrast checks for every primary text, UI chrome, chromatic ANSI, and syntax token.
- **Consequences:** Any palette edit that degrades readability below `4.5:1` fails fast at build time; verified baselines hold `17.46:1` (Midnight), `14.93:1` (Blueprint), and `16.44:1` (Daylight Cream) for primary text.

### D-07: Strict Unlisted Boundary for `merch/`

- **Status:** Accepted
- **Date:** 2026-11-28
- **Owner / Sign-Off:** Bruno Tremblay
- **Context:** Internal merchandise lookbooks and exploratory design artifacts live under `merch/` with `noindex, nofollow` and their own local agent/OKF files, and must remain isolated from public website navigation and public documentation.
- **Decision:** Keep `merch/` strictly unlisted (`noindex, nofollow`), never link it from public pages or root `okf/` / `blueprint/`, preserve `merch/` untouched in place, and add `"merch"` to `[paths].prune_dirs` in [okf.toml](../okf.toml) so root OKF hygiene scanning and the public viewer operate exclusively on public documentation.
- **Consequences:** Root `check-okf.py` runs cleanly with zero stray-markdown false positives on `merch/`, and `https://boostao.ca/blueprint/` is structurally prevented from indexing or surfacing any unlisted `merch/` material.

### D-08: Public Blueprint Knowledge Base at `https://boostao.ca/blueprint/`

- **Status:** Accepted
- **Date:** 2026-12-01
- **Owner / Sign-Off:** Bruno Tremblay
- **Context:** Contributors and AI coding agents need a single authoritative, versioned knowledge base for `boostao.ca`'s brand system, asset labs, and Studio build pipelines, plus a readable browser view published cleanly under the `boostao.ca` domain.
- **Decision:** Adopt `Boostao/blueprint` v1.0.0 (`core` tier + `cad-design` trait), vendor header-stamped `scripts/check-okf.py` and `scripts/build-okf-viewer.py`, configure `[viewer]` `output_dir = "blueprint"` (`theme = "blueprint"`), commit `blueprint/index.html` directly for zero-build GitHub Pages hosting at `https://boostao.ca/blueprint/`, and enforce hygiene + viewer parity in `.github/workflows/okf-hygiene.yml`.
- **Consequences:** `okf/` stays lean and machine-checked (`0 errors, 0 warnings`), `https://boostao.ca/blueprint/` ships automatically with `main:/`, and CI fails if `okf/` changes without regenerating `blueprint/index.html`.

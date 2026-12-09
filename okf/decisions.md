---
title: "Decisions"
status: active
verified_at: 2026-12-09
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
- **Decision:** Build and deploy `boostao.ca` directly from `main:/` on GitHub Pages (bound via `CNAME`) as zero-framework static HTML, CSS, and vanilla JS (`index.html`, `studio/index.html`, `assets/brand/`), with no frontend bundler or server runtime required.
- **Consequences:** Instant deploys on merge to `main`, trivial local preview via `python3 -m http.server`, zero npm vulnerability churn for the live site, and direct static serving of `blueprint/index.html` at `https://boostao.ca/blueprint/`.

### D-02: "The Brand Is the Range" — Four Equal Visual Pairings

- **Status:** Accepted
- **Date:** 2026-11-15
- **Owner / Sign-Off:** Nicolas Gauthier & Bruno Tremblay
- **Context:** A single light or dark palette could not simultaneously express Boostao's technical AI depth, human workshop craft, enterprise validation rigor, and bold launch announcements without drifting into ad-hoc one-off colours.
- **Decision:** Codify one shared `:root` palette in [assets/brand/brand-guide.html](../assets/brand/brand-guide.html), [assets/brand/tokens.json](../assets/brand/tokens.json), and [index.html](../index.html) organized into **four equal pairings** — **Midnight** (`#05080F`), **Daylight** (`#F2EFE9`/`#E2F2FD`), **Blueprint** (`#092338`), and **Signal** (`#11AEED`) — committing strictly to one pairing per surface/room (PR #6, `563c409`).
- **Consequences:** Every public page, Studio collection, Outlook signature, and Knowledge Base viewer theme derives directly from the same canonical tokens, enforcing the 55% Light / 25% Dark / 15% Tao Blue / 5% Wood proportion guide.

### D-03: Canonical 24×24 Tao Mark & `Outfit` + `DM Mono` Typography Lock

- **Status:** Accepted
- **Date:** 2026-11-27
- **Owner / Sign-Off:** Bruno Tremblay & Nicolas Gauthier
- **Context:** Unifying the rebranded mascot across web favicons, interactive pages, email signatures, Digital Studio renders, and watchfaces required a single authoritative vector source and strict font enforcement to prevent drift or fallback fonts.
- **Decision:** Lock [assets/brand/tao.svg](../assets/brand/tao.svg) and [assets/brand/tokens.json](../assets/brand/tokens.json) (`24×24` viewBox) as the sole Tao mark geometry, update all site favicons to match (`b0e5d0e`), enforce that solid Tao body is strictly `#11AEED` (Tao Blue) or `#121110` (Charcoal) — never Cream or White — and lock `Outfit` (display/body) + `DM Mono` (technical labels) across all brand outputs.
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
- **Context:** Publishing 200 lossless 4K/5K wallpapers, 16 macOS Dynamic `.heic` bundles, 24 backdrops, 20 social banners, 300-DPI gallery posters, and compiled watchface binaries directly in git bloats clone size and GitHub Pages storage.
- **Decision:** Launch bilingual (EN/FR) [studio/index.html](../studio/index.html) and the `/wallpapers/` redirect (`55bb4fd`, release `studio-v1`), keeping compact WebP previews, browser manifest `studio/web/studio-manifest.js`, 12 stickers (`studio/stickers/`), and 5-app developer themes (`studio/themes/`) in git while hosting heavy ZIP archives, `.heic` bundles, compiled watchfaces (`.prg`, `.zab`), and `SHA256SUMS.txt` on GitHub Releases (`studio-v1`, `studio-watchfaces-v1`).
- **Consequences:** `studio/out/`, `studio/dist/`, `studio/proofs/`, `studio/.cache/`, intermediate JSON manifests, and compiled watchface binaries remain gitignored; `studio/index.html` serves instant WebP previews from Pages while resolving heavy downloads against GitHub Releases (or local `studio/dist/` during `localhost` preview).

### D-06: WCAG 2.1 AA+ Automated Contrast Gate for Developer Themes

- **Status:** Accepted
- **Date:** 2026-11-30
- **Owner / Sign-Off:** Bruno Tremblay
- **Context:** Hand-editing theme configs across 5 different tools (VS Code JSON, Ghostty key-value, Warp YAML, Alacritty TOML, Kitty conf) risks palette drift, syntax errors, and unreadable low-contrast syntax tokens.
- **Decision:** Generate all 15 theme files deterministically from official brand tokens in `studio/scripts/build_dev_themes.py`, running automated parser validation (JSON/TOML/YAML/Ghostty/Kitty) and WCAG 2.1 AA (`>= 4.5:1`) contrast checks for every primary text, UI chrome, chromatic ANSI, and syntax token.
- **Consequences:** Any palette edit that degrades readability below `4.5:1` fails fast at build time; verified baselines hold `17.46:1` (Midnight), `14.93:1` (Blueprint), and `16.44:1` (Daylight Cream) for primary text.

### D-07: Unlisted Subtree Isolation for Internal Workspaces

- **Status:** Superseded by D-09
- **Date:** 2026-11-28
- **Owner / Sign-Off:** Bruno Tremblay
- **Context:** Earlier internal operational lookbooks and exploratory artifacts were kept in an unlisted (`noindex, nofollow`) subdirectory excluded via `okf.toml` `prune_dirs`.
- **Decision:** Rely on `noindex, nofollow` and root OKF pruning while keeping internal assets in the same repository.
- **Consequences:** Because `Boostao/boostao` is a public GitHub repository deployed on GitHub Pages, `noindex` cannot provide confidentiality; superseded by `D-09` moving internal workspaces to dedicated private repositories.

### D-08: Public Blueprint Knowledge Base at `https://boostao.ca/blueprint/`

- **Status:** Accepted
- **Date:** 2026-12-01
- **Owner / Sign-Off:** Bruno Tremblay
- **Context:** Contributors and AI coding agents need a single authoritative, versioned knowledge base for `boostao.ca`'s brand system and Studio build pipelines, plus a readable browser view published cleanly under the `boostao.ca` domain.
- **Decision:** Adopt `Boostao/blueprint` v1.0.0 (`core` tier + `cad-design` trait), vendor header-stamped `scripts/check-okf.py` and `scripts/build-okf-viewer.py`, configure `[viewer]` `output_dir = "blueprint"` (`theme = "blueprint"`), commit `blueprint/index.html` directly for zero-build GitHub Pages hosting at `https://boostao.ca/blueprint/`, and enforce hygiene + viewer parity in `.github/workflows/okf-hygiene.yml`.
- **Consequences:** `okf/` stays lean and machine-checked (`0 errors, 0 warnings`), `https://boostao.ca/blueprint/` ships automatically with `main:/`, and CI fails if `okf/` changes without regenerating `blueprint/index.html`.

### D-09: Public-Only Repository Hygiene, Canonical Brand Tokens & Release Watchfaces

- **Status:** Accepted
- **Date:** 2026-12-09
- **Owner / Sign-Off:** Bruno Tremblay & Nicolas Gauthier
- **Context:** A full cross-repo security and cohesion audit identified unused third-party template scaffolding under `assets/`, internal workspaces hosted inside this public repository, compiled watchface binaries churning in git history, hardcoded personal phone defaults in `outlook-signature.html`, and duplicated brand tokens across repos.
- **Decision:**
  1. Enforce a strict **public-only** scope for `Boostao/boostao`: move internal operational workspaces into private repositories and purge historical leaked files from public git history.
  2. Remove all unused third-party template files under `assets/` (retaining strictly `assets/brand/`), restyle `privacy.html` and `terms.html` inline in Boostao's Daylight identity, and wire direct navigation links across `index.html`, `/studio/`, and `/blueprint/`.
  3. Promote canonical brand primitives to [assets/brand/primitives.py](../assets/brand/primitives.py) (with commit-pinned, SHA-256 verified font downloads), publish [assets/brand/tokens.json](../assets/brand/tokens.json) as the single machine-readable token source, and promote [okf/concepts/design-ethos.md](concepts/design-ethos.md) into the public knowledge base.
  4. Distribute compiled watchface binaries (`.prg`, `.zab`) and `SHA256SUMS.txt` via GitHub Release `studio-watchfaces-v1`, keeping only lightweight WebP previews and install docs in git.
- **Consequences:** Tracked repo footprint drops by >90%, every public route matches Boostao's brand invariants, no internal operational material or personal phone defaults live in public git, and cross-repo tools share one canonical `assets/brand/tokens.json`.

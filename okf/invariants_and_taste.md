---
title: "Hard Invariants vs. Personal Taste"
status: active
verified_at: 2026-12-09
description: "Non-negotiable Boostao brand geometry, colour/contrast rules, Digital Studio tolerances, and public-repository hygiene boundaries separated from creative freedom."
covers:
  - "assets/brand/**"
  - "studio/scripts/**"
  - "studio/stickers/**"
  - "studio/themes/**"
  - "studio/watchfaces/**"
---

# Hard Invariants vs. Personal Taste — Boostao

Explicitly separating locked brand-asset geometry, WCAG contrast gates, print/release hygiene, and public-repository boundaries from creative iteration keeps every surface unmistakably Boostao while leaving designers and engineers free to explore. See [index.md](index.md), [present/brand_and_architecture.md](present/brand_and_architecture.md), [concepts/design-ethos.md](concepts/design-ethos.md), and [decisions.md](decisions.md) for governing context.

## Hard Brand, Asset & Public-Repo Invariants

These parameters **must not change** without explicit verification and a recorded `D-XX` decision in [decisions.md](decisions.md):

| Domain / Asset | Specification | Hard Tolerance / Rule | Verification Method |
| --- | --- | --- | --- |
| **Canonical Tao Mark Geometry** | [assets/brand/tao.svg](../assets/brand/tao.svg) & [assets/brand/tokens.json](../assets/brand/tokens.json) (`viewBox="0 0 24 24"`) | Use the exact canonical `<path>` and twin glasses `<rect>` geometry (`x=4.8`/`14`, `y=9.4`, `5.2×7.4`, `rx=2.6`, `stroke-width=2`). Never redraw, stretch, or substitute approximations. | Diff SVG path data against `assets/brand/tokens.json` |
| **Tao Mark Colour Rule** | Solid fill `#11AEED` (default) or `#121110` (Charcoal), or outline-only `#7CE3FF` (Blueprint) | **Never** render solid Tao in Cream (`#F2EFE9`) or White (`#FFFFFF`). On Signal `#11AEED` ground, Tao MUST switch to Charcoal `#121110` body (never blue-on-blue). | Visual inspection & `studio/scripts/palette.py` token audit |
| **Typography Lock** | `Outfit` (400–800) + `DM Mono` (400–500) | Headlines `Outfit 700–800` (`-0.02` to `-0.03em`), labels `DM Mono` uppercase (`0.06–0.09em`). Never fall back to generic sans in exported Studio/brand renders or legal pages. | FontConfig verification & rendered proof inspection |
| **Pinned & Verified Font Downloads** | [assets/brand/primitives.py](../assets/brand/primitives.py) (`FONT_URLS`, `FONT_SHA256`) | Runtime TTF downloads MUST pin exact upstream commit SHAs and verify SHA-256 checksums before moving into cache. | `python3 -c "import sys; sys.path.insert(0, 'studio/scripts'); import palette; palette.ensure_fonts()"` |
| **One Pairing per Surface** | Midnight (`#05080F`), Daylight (`#F2EFE9`/`#E2F2FD`), Blueprint (`#092338`), Signal (`#11AEED`) | Commit a page, card, deck, or room to **one** pairing; show the range *across* surfaces, never mixed inside one. | CSS `:root` / visual review against [brand-guide.html](../assets/brand/brand-guide.html) |
| **Web Text Contrast (WCAG AA+)** | Light ground blue text = Tao Ink `#0974A3`; Dark ground body text = Sunlit Cream `#F2EFE9` (never pure `#FFFFFF` body copy) | **Never** set body text in Tao Blue `#11AEED` on Cream `#F2EFE9` (`2.20:1`, fails AA). **Never** set body paragraphs in Cream on Tao Deep `#0B82B5` (`3.75:1`, large display only). | Contrast ratio calculation in [brand-guide.html](../assets/brand/brand-guide.html) |
| **Developer Theme Pack Contrast** | `studio/themes/` (VS Code, Ghostty, Warp, Alacritty, Kitty) across Midnight, Blueprint, Daylight Cream | Every primary text, UI chrome, chromatic ANSI, and syntax token MUST pass **WCAG 2.1 AA (`>= 4.5:1`)** (current baselines: Midnight `17.46:1` / min syntax `5.75:1`; Blueprint `14.93:1` / `6.58:1`; Daylight Cream `16.44:1` / `4.53:1`). | `python3 studio/scripts/build_dev_themes.py` (automated syntax + WCAG check) |
| **Material Accent Ceiling** | Wood (`#9A7150` / `#78553A`) & Lamp Gold (`#F5DFB0`) | Strictly `<= 5%` of composition. On `index.html`, Wood appears ONLY on Room 03's workbench & tool handles. | Visual & CSS audit |
| **Reaction & Sticker Pack Spec** | `studio/stickers/` (12 items) | Transparent `512×512` PNG paired 1:1 with clean SVG, locked to official brand hex tokens and canonical Tao geometry. | `studio/scripts/build_visual_packs.py --stickers` + file parity check |
| **Print Poster Export Spec** | `studio/out/` -> `studio-v1` GitHub Release | `18×24"` (`5400×7200` @ 300 DPI) and `A3` (`3508×4961` @ 300 DPI) PNG + outlined **0-font** print-ready PDFs (all glyphs converted to paths). | `studio/scripts/build_visual_packs.py --posters` + PDF font audit |
| **Git Binary Hygiene** | Gitignored heavy outputs: `studio/out/`, `studio/dist/`, `studio/proofs/`, `studio/.cache/`, `studio/watchfaces/*.{prg,zab}` | Never commit multi-MB 4K/5K masters, `.heic`, 300-DPI posters, compiled watchface binaries, or release ZIPs to git; publish them via GitHub Releases (`studio-v1`, `studio-watchfaces-v1`) with `SHA256SUMS.txt`. | `git status` & `.gitignore` check |
| **Public-Only Repository Scope** | `Boostao/boostao` (`https://boostao.ca/`) | Never commit internal vendor quotes, client invoices, personal phone numbers/addresses, secrets, or private operational workspaces to this public repository. Keep personal phone inputs blank by default in [outlook-signature.html](../assets/brand/outlook-signature.html). | Pre-commit grep & `python3 scripts/check-okf.py` |
| **Public Viewer Parity** | `blueprint/index.html` (`https://boostao.ca/blueprint/`) | Regenerate and commit `blueprint/index.html` whenever `okf/*.md` or `okf.toml` changes; zero JS console errors. | `.github/workflows/okf-hygiene.yml` parity check |

## Optional Personal Taste & Creative Freedom

Flexible choices that may be iterated freely provided every Hard Invariant above remains intact:

- **Workshop Room Easter Eggs & Micro-Interactions:** New playful triggers, particle bursts, ambient animations (always honouring `@media (prefers-reduced-motion: reduce)`), and copy refinements inside `index.html`.
- **Digital Studio Editions & Worlds:** New wallpaper worlds, poster compositions, sticker ideas, video call backdrop crops, and watchface styles (Series 02+), provided they use official `:root` tokens and canonical Tao geometry.
- **Additional Developer Tool Targets:** Adding new editor or terminal formats under `studio/themes/` (e.g., Zed, Neovim, iTerm2) as long as `build_dev_themes.py` verifies syntax and WCAG 2.1 AA+ contrast.
- **Bilingual Copy Polish:** Refining EN/FR phrasing in `studio/index.html` and companion READMEs while preserving parity between English and French labels.

## Pre-Release Asset & Web QA Checklist

- [ ] Canonical Tao `24×24` SVG path, colour rule (blue or charcoal only), and `Outfit` + `DM Mono` fonts verified on all new/updated surfaces
- [ ] Single pairing per surface and WCAG 2.1 AA+ contrast verified (`python3 studio/scripts/build_dev_themes.py` if themes touched)
- [ ] Local HTTP preview tested (`python3 -m http.server 8000`) at desktop, mobile, and ultrawide viewports with zero console errors and `prefers-reduced-motion` honoured
- [ ] Heavy generated Studio assets and compiled watchface binaries remain excluded from git, and `SHA256SUMS.txt` is regenerated before any GitHub Release upload
- [ ] Zero internal quotes, private operational artifacts, or personal phone defaults committed to this public repository
- [ ] `python3 scripts/check-okf.py` passes with 0 errors and 0 warnings, and `blueprint/index.html` is freshly regenerated via `python3 scripts/build-okf-viewer.py`

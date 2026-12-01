---
title: "Playbook"
status: active
verified_at: 2026-12-01
description: "Local preview, Digital Studio build & validation scripts, public viewer regeneration, GitHub Pages deployment, and access handoff for Boostao/boostao."
---

# Playbook — Boostao — Brand & Web Platform

## Prerequisites

- **Python `3.11+`** — Required for zero-dependency OKF hygiene checks (`scripts/check-okf.py`), static viewer builds (`scripts/build-okf-viewer.py`), local HTTP preview, and Studio scripts.
- **Digital Studio Python Dependencies (only when regenerating Studio assets):**
  - Core image/config tooling: `Pillow`, `numpy`, `PyYAML`, and SVG/FontConfig rasterizers (`cairosvg` / `rsvg-convert` / `fontconfig`, with `Outfit` + `DM Mono` fonts cached under gitignored `studio/.cache/fonts/`).
  - macOS Dynamic `.heic` generator: `uv` (runs isolated Python 3.12 with `pillow-heif` + `pillow`).
- **Optional Tooling:**
  - **Node.js `20+`** — For running asset-lab validators (`assets/layout/check.mjs`, `assets/backgrounds/check.mjs`) or packaging the VS Code theme extension (`npx @vscode/vsce package`).
  - **GitHub CLI (`gh`)** — Authenticated to `Boostao/boostao` when publishing `studio-v1` release assets.

## Local Web Preview

Serve the repository over HTTP (required for ES module imports in `assets/ui/`, `assets/scenes/`, `assets/effects/`, `assets/objects/`, and for `studio/index.html` manifest loading):

```bash
python3 -m http.server 8000
```

Key local URLs to verify:
- Flagship site: `http://localhost:8000/`
- Digital Studio & redirect: `http://localhost:8000/studio/` and `http://localhost:8000/wallpapers/`
- Visual Identity & Signatures: `http://localhost:8000/assets/brand/brand-guide.html` and `http://localhost:8000/assets/brand/outlook-signature.html`
- Public Knowledge Base Viewer: `http://localhost:8000/blueprint/`
- Asset Labs: `http://localhost:8000/assets/effects/gallery.html`, `/assets/ui/index.html`, `/assets/components/index.html`, `/assets/objects/index.html`

## Digital Studio Build & Validation Pipelines

Run only the pipeline(s) affected by your changes (all scripts are deterministic and read official brand tokens from `studio/scripts/palette.py`):

```bash
# 1. Developer Theme Pack (VS Code, Ghostty, Warp, Alacritty, Kitty)
#    Deterministically generates all 15 configs + manifest/README and runs syntax + WCAG 2.1 AA+ checks
python3 studio/scripts/build_dev_themes.py

# 2. Wallpapers (200 full-res 4K/5K/Laptop/iPad/Mobile PNGs in studio/out/ + WebP previews in studio/web/)
python3 studio/scripts/build_wallpapers.py

# 3. macOS Auto Light/Dark Dynamic .heic bundles (16 files in studio/out/)
uv run --python 3.12 --with pillow-heif --with pillow python studio/scripts/build_heic.py

# 4. Companion Visual Packs (12 Stickers in studio/stickers/, Social Kit, Backdrops, 300-DPI & 0-font PDF Posters)
python3 studio/scripts/build_visual_packs.py --all
# Or selective flags: --stickers --social --backdrops --posters

# 5. Package GitHub Release bundles (studio/dist/*.zip, *.heic, SHA256SUMS.txt) & refresh studio-manifest.{json,js}
python3 studio/scripts/package_release.py

# 6. Preview GitHub Release publish command safely (never mutates GitHub with --dry-run)
bash studio/scripts/publish_release.sh --dry-run
```

## OKF Hygiene & Public Viewer (`/blueprint/`) Workflow

Run these checks before every commit:

```bash
# 1. Verify OKF v0.3 structure, links, budgets, frontmatter, and zero leaks (must exit 0 with 0 warnings)
python3 scripts/check-okf.py

# 2. Rebuild https://boostao.ca/blueprint/ static HTML viewer whenever okf/ or okf.toml changes
python3 scripts/build-okf-viewer.py
```

`scripts/build-okf-viewer.py` reads `[viewer]` from [okf.toml](../okf.toml) (`output_dir = "blueprint"`, `theme = "blueprint"`) and writes `blueprint/index.html`. Commit the updated `blueprint/index.html` alongside any `okf/` edits; `.github/workflows/okf-hygiene.yml` checks both `check-okf.py` and viewer parity on every push and PR.

## Deployment (`https://boostao.ca/`)

- **Live Website & `/blueprint/`:** GitHub Pages serves directly from `Boostao/boostao` `main:/` with custom domain `boostao.ca` (declared in [CNAME](../CNAME)). Merging a PR into `main` publishes changes automatically with zero external build pipeline.
- **High-Resolution Studio Downloads:** After reviewing `studio/dist/` and `studio/dist/SHA256SUMS.txt`, publish release assets to tag `studio-v1` (or a new series tag) via `bash studio/scripts/publish_release.sh`.
- **Social Share Card:** Whenever Sky Overture framing in [index.html](../index.html) changes materially, refresh `share.jpg` (`1200×630`) so Open Graph / Twitter link cards stay current.

## Access, Secrets & Operational Handoff

No runtime secrets are required to build or serve `boostao.ca`. External administrative controls are managed outside git:

| Resource | Owner / System | Access / Retrieval Method | Notes |
| --- | --- | --- | --- |
| GitHub repo & Pages (`Boostao/boostao`) | Boostao GitHub org owners | Org role-based access (Settings -> Pages: `main:/`) | Custom domain `boostao.ca` + Enforce HTTPS |
| DNS (`boostao.ca`) | Boostao domain registrar | Registrar admin console (A/AAAA/CNAME to GitHub Pages) | Keep [CNAME](../CNAME) verbatim (`boostao.ca`) |
| GitHub Releases (`studio-v1`) | `Boostao/boostao` maintainers | `gh auth login` + `studio/scripts/publish_release.sh` | Verify `SHA256SUMS.txt` before upload |
| Public contact inbox (`info@boostao.ca`) | Boostao Microsoft 365 | Org mailbox admin | Target of `index.html` Briefing Coda `mailto:` form |

## Repository Conventions

- Follow [AGENTS.md](../AGENTS.md) for hard invariants, brand rules, and the strict unlisted `merch/` privacy boundary.
- Separate hard tolerances from aesthetic preferences in [invariants_and_taste.md](invariants_and_taste.md).
- Record durable architectural, brand, or distribution changes in [decisions.md](decisions.md) using sequential `D-XX` IDs.

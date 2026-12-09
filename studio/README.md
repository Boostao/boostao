# Boostao Digital Studio · Series 01

Public brand-grade digital studio for **[boostao.ca/studio/](https://boostao.ca/studio/)** (with `/wallpapers/` redirecting cleanly to `/studio/#wallpapers`).

Built strictly on Boostao's visual identity (`assets/brand/tokens.json` & `assets/brand/brand-guide.html`): **Outfit** + **DM Mono**, canonical `24×24` Tao geometry (solid body strictly `#11AEED` Tao Blue or `#121110` Charcoal — never Cream or White), and the five official theme expressions (**Midnight**, **Daylight Cream**, **Daylight Sky**, **Blueprint**, **Signal**).

---

## Collections

1. **Wallpapers (`#wallpapers`)** — 8 original worlds × 5 themes × 5 formats (`3840×2160` 4K 16:9, `5120×2160` 5K 21:9, `3840×2400` Laptop 16:10, `2732×2048` iPad 4:3, `1440×3120` Mobile 9:19.5) + 16 macOS Auto Light/Dark `.heic` dynamic bundles (`cream-midnight` & `sky-blueprint`).
2. **Video Call Backdrops (`#backdrops`)** — 6 Teams / Meet / Zoom backgrounds in 1080p & 4K, both Standard and Mirrored variants, softly depth-blurred behind a crisp upper-left Boostao mark.
3. **Social & Dev Profile Kit (`#social`)** — LinkedIn cover banners (`1584×396`), GitHub profile/org banners (`1280×640`), X / Bluesky headers (`1500×500`), and circular-safe Tao avatars (`1024×1024`) across all 5 themes.
4. **Reaction & Sticker Pack (`#stickers`)** — 12 crisp transparent 512×512 PNG + SVG stickers ready for Slack, Teams, and Discord (tracked directly in git under `studio/stickers/`).
5. **Developer Theme Pack (`#themes`)** — WCAG AA+ themes for **VS Code**, **Ghostty**, **Warp**, **Alacritty**, and **Kitty** in Boostao Midnight, Blueprint, and Daylight Cream (tracked directly in git under `studio/themes/`).
6. **Printable Studio Posters (`#posters`)** — 4 gallery-grade art posters in 18×24″ (`5400×7200` @ 300 DPI) & A3 (`3508×4961` @ 300 DPI) PNG + outlined 0-font print-ready PDFs.
7. **Smart Watchfaces (`#watchfaces`)** — 10 Garmin Connect IQ styles for **Garmin Forerunner 965** (454×454 AMOLED + burn-in-safe AOD) & **Forerunner 955 / Solar** (260×260 MIP), plus 4 native squircle AMOLED styles for **Amazfit Bip 6** (390×450 Zepp OS `.zab`) with on-watch style switching. Lightweight WebP previews live in `studio/watchfaces/previews/`; compiled binaries and `SHA256SUMS.txt` are distributed via GitHub Releases ([`studio-watchfaces-v1`](https://github.com/Boostao/boostao/releases/tag/studio-watchfaces-v1)).

---

## Directory Layout

| Path | Tracked in Git? | Purpose |
|---|---|---|
| `studio/index.html` | Yes | Public bilingual (EN/FR) showcase hub (`https://boostao.ca/studio/`) |
| `wallpapers/index.html` | Yes | Instant redirect from `https://boostao.ca/wallpapers/` → `/studio/#wallpapers` |
| `studio/web/` | Yes | Lightweight WebP previews + browser manifest `studio-manifest.js` |
| `studio/stickers/` | Yes | 12 compact PNG + SVG reaction stickers (direct download from GitHub Pages) |
| `studio/themes/` | Yes | VS Code, Ghostty, Warp, Alacritty, Kitty theme files (direct download from GitHub Pages) |
| `studio/watchfaces/` | Previews & docs | Watchface WebP previews & install guide (`.prg`/`.zab` binaries hosted on `studio-watchfaces-v1` release) |
| `studio/scripts/` | Yes | Deterministic build, HEIC, companion, theme, packaging & release scripts (importing `assets/brand/primitives.py`) |
| `studio/out/` | Ignored | Lossless 4K/5K PNGs, HEICs, 300-DPI posters, 0-font PDFs, backdrops, social kit |
| `studio/dist/` | Ignored | Curated ZIP release bundles, individual `.heic` files, and `SHA256SUMS.txt` |
| `studio/proofs/` | Ignored | Visual QA contact sheets |
| `studio/.cache/` | Ignored | SHA-256 verified Outfit / DM Mono fonts & FontConfig cache |

---

## Rebuilding Locally

```bash
# 1. Wallpapers (200 full-res PNGs + WebP previews)
python3 studio/scripts/build_wallpapers.py

# 2. macOS Auto Light/Dark Dynamic .heic bundles (16 files)
uv run --python 3.12 --with pillow-heif --with pillow python studio/scripts/build_heic.py

# 3. Companion Visual Packs (Stickers, Social Kit, Backdrops, 300-DPI & 0-font PDF Posters)
python3 studio/scripts/build_visual_packs.py

# 4. Developer Themes (VS Code, Ghostty, Warp, Alacritty, Kitty)
python3 studio/scripts/build_dev_themes.py

# 5. Package GitHub Release bundles (studio/dist/) & refresh studio-manifest.js
python3 studio/scripts/package_release.py
```

---

## Publishing a GitHub Release (`studio-v1` / `studio-watchfaces-v1`)

High-resolution ZIP packs, `.heic` files, and compiled watchface binaries are kept out of git and distributed via GitHub Releases (`https://github.com/Boostao/boostao/releases/tag/studio-v1` and `studio-watchfaces-v1`), while `studio/index.html` serves instant WebP previews, stickers, and developer themes straight from GitHub Pages (and auto-detects local `studio/dist/` + `studio/out/` when previewing on `localhost`).

Once you have reviewed `studio/dist/` and `studio/dist/SHA256SUMS.txt`, publish with:

```bash
bash studio/scripts/publish_release.sh
```

> **Note:** `publish_release.sh` is safe to inspect first; it supports `--dry-run` to preview the exact `gh release create` command without touching GitHub.

# Boostao Merch — Onboarding & Production Reference

> **Single source of truth** for humans (Bruno, François, Nicolas) and AI coding agents working on Boostao merchandise (`merch/mugs/` and `merch/apparels/`).

Unlisted internal lookbooks live on GitHub Pages (never linked from the public site and protected by `<meta name="robots" content="noindex, nofollow">`):

| Hub / Project | Live Review URL | Status |
|---|---|---|
| **Merch Hub** | `https://boostao.ca/merch/` | Active |
| **Coffee Mugs (22 Options)** | `https://boostao.ca/merch/mugs/` | Ordered (4imprint `#C141681`) |
| **Apparels (32 Sets)** | `https://boostao.ca/merch/apparels/` | Active (C'est Beau Corpo 2026) |
| **Official Brand Guide** | `https://boostao.ca/assets/brand/brand-guide.html` | Reference |

---

## 1. Quick Start for Fresh Clone & AI Agent Sessions

### System Requirements

Both builders (`merch/mugs/scripts/build.py` and `merch/apparels/scripts/build.py`) are self-contained Python scripts using standard Linux/macOS vector + image tooling:

- **Python 3.10+** with **`Pillow`** and **`numpy`** (`pip install pillow numpy`)
- **`rsvg-convert`** (`librsvg` — SVG → PNG & PDF rasterizer/converter)
- **`gs`** (`ghostscript` — strips embedded fonts into 100% outlined vector PDFs via `-dNoOutputFonts`)
- **`pdffonts`** (`poppler-utils` — verifies 0 embedded fonts in final supplier PDFs)

> **Automatic Font Caching:** `Outfit` (`Regular`, `Medium`, `SemiBold`, `Bold`, `ExtraBold`) and `DM Mono` (`Regular`, `Medium`) are downloaded automatically on first run into `.cache/fonts/` (and `merch/apparels/scripts/primitives.py` reuses `merch/mugs/.cache/fonts/` if already populated). A local `fonts.conf` is generated so `rsvg-convert` renders exact brand typography without touching system fonts.

### Exact Build & Verification Commands

Run all commands from the repository root (`/home/bruno/Work/boostao` or your local clone root):

```bash
# 1) Rebuild all 32 apparel sets (SVGs, outlined PDFs, 1024px mockups, proofs, WebP, manifest.{json,js})
python3 merch/apparels/scripts/build.py

# 2) Fast iteration on specific apparel option numbers or slugs
python3 merch/apparels/scripts/build.py --only 02 06
python3 merch/apparels/scripts/build.py --only 15-frameless-laurentian-tee

# 3) Regenerate ONLY the 4× primitives geometry QA plate (merch/apparels/proofs/primitives-qa.png)
python3 merch/apparels/scripts/build.py --qa

# 4) Rebuild all 22 coffee mug options (SVGs, outlined PDFs, 3D renders, proofs, WebP)
python3 merch/mugs/scripts/build.py
# Or refresh only lightweight WebP files from existing renders:
python3 merch/mugs/scripts/build.py --web-only
```

### Mandatory Pre-Push Verification Gates

Run both checks after every apparel build:

```bash
# Gate A — Verify 0 embedded fonts across EVERY generated apparel PDF (must print 0 failures)
python3 - <<'PY'
import subprocess
from pathlib import Path

pdfs = sorted(Path("merch/apparels/art").glob("*.pdf"))
bad = []
for p in pdfs:
    out = subprocess.check_output(["pdffonts", str(p)], text=True).strip().splitlines()
    if len(out) > 2:  # header + separator only = 0 fonts
        bad.append((p.name, len(out) - 2))
print(f"Checked {len(pdfs)} PDFs — {len(bad)} with embedded fonts")
for name, n in bad:
    print(f"  FAIL: {name} ({n} fonts)")
raise SystemExit(1 if bad else 0)
PY

# Gate B — Verify STRICT brand-only text rule across EVERY apparel SVG (ONLY "Boostao" allowed)
python3 - <<'PY'
import xml.etree.ElementTree as ET
from pathlib import Path

svgs = sorted(Path("merch/apparels/art").glob("*.svg"))
bad = []
for s in svgs:
    root = ET.parse(s).getroot()
    for el in root.iter():
        if el.tag.endswith("text"):
            txt = "".join(el.itertext()).strip()
            if txt and txt != "Boostao":
                bad.append((s.name, txt))
print(f"Checked {len(svgs)} SVGs — {len(bad)} non-Boostao text nodes")
for name, txt in bad:
    print(f"  FAIL: {name}: {txt!r}")
raise SystemExit(1 if bad else 0)
PY
```

### Copy-Pasteable Starter Prompt for a Fresh AI Agent Session

Paste this into a new coding agent session right after cloning `boostao`:

```text
Read `merch/AGENTS.md` and `merch/README.md` first before making any changes.
We are iterating on Boostao apparel merch (`merch/apparels/`, C'est Beau Corpo 2026, 50-unit 25+25 split).
Follow every non-negotiable brand & geometry rule in `merch/README.md`:
- Strictly brand-only text ("Boostao" only, or zero-text graphics).
- Never redraw Tao; never render Tao's body in cream/white; always reuse `merch/apparels/scripts/primitives.py`.
- Rebuild via `python3 merch/apparels/scripts/build.py`, visually inspect `merch/apparels/proofs/primitives-qa.png` and every affected proof card, verify 0 embedded fonts (`pdffonts`) and 0 non-Boostao `<text>` nodes, and keep `.gitignore`d heavy print/mockup/proof directories untracked.

Here is what I want to create / modify next:
<describe your new concepts, tweaks, or shortlisted edits here>
```

---

## 2. Repository Structure & Git Hygiene

This repository deploys directly to GitHub Pages (`boostao.ca`). Heavy print PDFs, full-res PNG renders, proof sheets, and font caches are **gitignored** and regenerated locally on demand via `build.py`.

```text
boostao/
├── .gitignore                        # Ignores merch/{mugs,apparels}/{art,mockups,proofs,.cache}/
├── assets/brand/
│   ├── brand-guide.html              # Official Boostao visual identity & 4 pairings
│   └── tao.svg                       # Canonical 24×24 Tao mark (never redraw)
└── merch/
    ├── AGENTS.md                     # Concise AI-agent auto-discovery entrypoint
    ├── README.md                     # This file (single source of truth)
    ├── index.html                    # Unlisted hub (noindex, nofollow)
    ├── mugs/                         # Project 1 — 4imprint #C141681 (Ordered)
    │   ├── index.html                # Unlisted mugs lookbook (22 options)
    │   ├── scripts/
    │   │   ├── build.py              # Self-contained mug generator
    │   │   └── blank_mug.jpg         # 1024×1024 studio blank
    │   ├── web/*.webp                # TRACKED: lightweight WebP previews
    │   └── art/, mockups/, proofs/, .cache/   # GITIGNORED (regenerate locally)
    └── apparels/                     # Project 2 — C'est Beau Corpo 2026 (Active)
        ├── index.html                # Unlisted apparels lookbook (manifest-driven)
        ├── scripts/
        │   ├── primitives.py         # Shared vector geometry, brand hexes & font metrics
        │   ├── batch1_fixed.py       # Batch 1 Polished (Options 01–08)
        │   ├── batch2_minimal_crests.py       # Batch 2 Minimal (Options 09–14)
        │   ├── batch2_alpine_quebec.py        # Batch 2 Alpine (Options 15–20)
        │   ├── batch2_glider_studio.py        # Batch 2 Glider (Options 21–26)
        │   ├── batch2_architectural_graphic.py # Batch 2 Architectural (Options 27–32)
        │   ├── build.py              # Dynamic builder, compositor, QA plate & manifest writer
        │   └── blanks/*.jpg          # 8 calibrated 1024×1024 studio garment blanks
        ├── web/
        │   ├── *.webp                # TRACKED: lightweight WebP previews & overviews
        │   ├── manifest.json         # TRACKED: full 32-set catalog metadata
        │   └── manifest.js           # TRACKED: window.BOOSTAO_APPAREL_MANIFEST for index.html
        └── art/, mockups/, proofs/, .cache/   # GITIGNORED (regenerate locally)
```

### Git & Deployment Rules

- **Tracked in Git:** `index.html`, `scripts/`, studio blanks (`*.jpg`), `web/*.webp`, `web/manifest.json`, `web/manifest.js`, `README.md`, `AGENTS.md`.
- **Never commit (`.gitignore`d):** `merch/{mugs,apparels}/art/`, `mockups/`, `proofs/`, `.cache/`.
- **Commit-to-`main` convention:** Commit clean, focused updates directly to `main` (e.g., `merch(apparels): ...`) so GitHub Pages updates `https://boostao.ca/merch/` immediately while staying lightweight.
- **Unlisted privacy rule:** Every `merch/**/*.html` page MUST retain `<meta name="robots" content="noindex, nofollow">` and must NOT be linked from the main `boostao.ca` navigation or sitemap.

---

## 3. Boostao Brand & Creative Rules (Non-Negotiable)

Reference sources: [`assets/brand/brand-guide.html`](../assets/brand/brand-guide.html) and [`assets/brand/tao.svg`](../assets/brand/tao.svg).

### Official Four Brand Pairings

Commit to **one pairing per garment/surface** — never muddy pairings together.

| Pairing | Vibe & Use Case | Exact Hex Tokens |
|---|---|---|
| **01 · Midnight** | Black + Blue — serious AI & systems depth | Vault `#05080F` · Charcoal `#121110` · Tao Blue `#11AEED` · Glow `#7CE3FF` · Cream type `#F2EFE9` |
| **02 · Daylight** | Cream + Blue — warm, human, print & workshop | Sunlit Cream `#F2EFE9` · Daylight Sky `#E2F2FD` · Charcoal `#121110` · Tao Blue `#11AEED` · Tao Ink `#0974A3` · Wood `#9A7150` (≤5%) |
| **03 · Blueprint** | Darker Blue — formal, CAD, validated | Blueprint `#092338` · Tao Deep `#0B82B5` · Glow `#7CE3FF` · Glow Ice `#E8FAFF` · Cream type `#F2EFE9` |
| **04 · Signal** | Electric Blue — bold launches, high punch | Tao Blue `#11AEED` · Hover `#38BFF3` · Pale `#5ED0FA` · Charcoal `#121110` |

### Tao Mark Integrity

- **Never redraw Tao.** Always import `tao_filled()` or `tao_outline()` from `merch/apparels/scripts/primitives.py` (extracted directly from `assets/brand/tao.svg` on its exact `24×24` viewBox; visual ink bounds `x=[2.62..21.38]`, `y=[2.40..21.55]`).
- **Never render Tao's body in Cream (`#F2EFE9`) or White (`#FFFFFF`).** Tao's solid body is always `TAO_BLUE` (`#11AEED`) or `CHARCOAL` (`#121110`).
- **Pill glasses** must always be crisp `WHITE` (`#FFFFFF`) or punched out cleanly with `glasses_stroke=None` (`evenodd` knockout showing the garment/ceramic beneath).
- Official outline variants (`tao_outline`) are permitted for Blueprint / single-thread line-stitch treatments.

### Strict Brand-Only Text Rule

- **`"Boostao"` is the ONLY text allowed on new merch designs** (set in `Outfit` ExtraBold `font-weight="800"`, tracking `-0.035em`), OR use **100% zero-text** pure icon/geometric graphics.
- **Forbidden copy:** No taglines, no GPS coordinates, no `"TAO'S WORKSHOP"`, no `"QC"` / `"MONTRÉAL"`, no room labels (`Study`, `Lounge`, `Connect`, `Validate`, `Launch`), no dates, and no URLs.

### Graphic Craft & Print Spec

- **Zero gradients** — flat spot colours only (built for screen printing & satin embroidery).
- **Architectural linework** — crisp geometric strokes (`~2px` / proportional stroke weights), generous breathing room, and optically aligned underline bars.
- **100% outlined PDFs** — every supplier PDF must pass `pdffonts` with **0 embedded fonts** (handled via Ghostscript `-dNoOutputFonts`).

### Team Taste Notes (What Landed vs. What Didn't)

- **Instant classics & top directions:**
  - **Option 01 (`Tao Pocket Crest`)** — quiet-luxury left-chest embroidery + clean back-neck Boostao bar. Immediate team favourite.
  - **Laurentian Alpine & Québec story (`02 Laurentian Workshop`, `06 Midnight Alpine Emblem`, Mugs `18–22`)** — faceted peaks, winter sun, spruce trees, and the subtle Parks-Québec **moose Easter egg** looking up in the sunlit valley.
  - **Nic's origami paper plane** — clean geometric glider (solid or outline), often gliding on a single clean dashed flight arc.
  - **Thick/thin aligned dual bar** — optically flush Tao Blue fat bar + thin hairline rule underneath Tao + Boostao.
- **Avoid:**
  - Cluttered multi-element graphics (early noisy versions of `Five Rooms` or overcrowded `Connect Circuit` traces).
  - Any extra text/copy beyond `"Boostao"`.
  - Unaligned underline bars that overhang or fall short of `"Boostao"`.

---

## 4. Project 1 — Coffee Mugs (`merch/mugs/` · Status: Ordered)

- **Supplier:** 4imprint Canada — [Monaco Ceramic Mug — 16 oz (`#C141681`)](https://www.4imprint.ca/product/C141681/Monaco-Ceramic-Mug-16-oz)
- **Blank Colourway:** Matte White exterior / Gloss Sky Blue interior & rim
- **Order Quantity:** 48 pcs (`$7.79/ea` base = `$373.92 CAD`)
- **Imprint Area & Location:** **`9.5" × 2.0"` Wrap** (centered opposite handle). **Always choose `Wrap`** instead of `Front + Add Back Location` — covers both sides for 1 location fee (**saves `$169.36`**).
- **Exact 4imprint Dropdown Spot Colours (matched in `merch/mugs/scripts/build.py`):**

| 4imprint Dropdown Name | Script Hex | Boostao Role |
|---|---|---|
| `Black (Standard)` | `#121110` | Charcoal text, linework & Signal Tao |
| `Process Blue` | `#0093D9` | Closest stock ink to Tao Blue (`#11AEED` / PMS 2995 C) |
| `Blue` | `#092338` | Deep navy (`#041E42`) matching Blueprint |
| `Imprint Color to Match Trim` | `#58A6E8` | Matches Gloss Sky Blue interior glaze (`$0` extra fee) |

- **48-Qty CAD Pricing Breakdown:**
  - **2-Colour Wrap:** `$373.92` base + `$130.00` (2× `$65` setup) + `$39.36` (`$0.82`/mug run) = **`$543.28 CAD`** (`$11.32`/mug)
  - **1-Colour Wrap:** `$373.92` base + `$65.00` setup = **`$438.92 CAD`** (`$9.14`/mug)
- **Batches 1–4 Overview (22 Options total):**
  - **Batch 1 (`01`–`06`):** Original studio concepts (`01 Daylight Classic`, `02 Tao Minimal` 1-col, `03 Validate Blueprint`, `04 Five Rooms Panorama`, `05 Sky Rim Monochrome` 1-col, `06 Workshop Spec Sheet`).
  - **Batch 2 (`07`–`11`):** First strict brand-only graphic editions (`07 Signal Circuit`, `08 Laurentian Horizon`, `09 Blueprint Geometry`, `10 Tao Signal Bands`, `11 Tao Optical Pattern`).
  - **Batch 3 (`12`–`17`):** Nic & Bruno team mashups (`12 Laurentian Signal`, `13 Glider Flight Path`, `14 Five Rooms Graphic`, `15 Alpine Band`, `16 Signal Pattern Band`, `17 Circuit Horizon`).
  - **Batch 4 (`18`–`22`):** Alpine swapped ribbon (thick Match-Trim Sky Blue bar over thin Blueprint Navy base) + 4 subtle Québec moose Easter egg editions (`18 Alpine Band · Sky Ribbon`, `19 Alpine · Sun Clearing Moose`, `20 Alpine · Valley Moose`, `21 Alpine · Moose & Glider`, `22 Alpine · Sky Moose Grove`).

---

## 5. Project 2 — Apparels (`merch/apparels/` · Status: Active / 32 Sets)

### Supplier & Quote Links

- **Supplier:** **C'est Beau Corpo 2026** (100% GOTS-certified organic cotton, knitted/cut/sewn in Canada, decorated locally in Québec)
- **Catalog PDF:** <https://cdn.shopify.com/s/files/1/0496/9637/4939/files/CATALOGUE-cestbeau-corpo-2026.pdf>
- **FAQ:** <https://cestbeau.co/pages/faq>
- **Quote Request Form:** <https://cestbeau.co/pages/soumission-merch>
- **Email:** `custom@cestbeau.co`

### 50-Unit MOQ (`25 + 25` Colour Split Tracks)

| Track | Blank Garment | 50-Unit Split | Supported Methods | Why This Split |
|---|---|---|---|---|
| **Track A (`tee`)** | **Oversized 190 GSM Tee** (100% GOTS organic cotton, Made in Canada) | `25 Naturel` (`#ECE5D5`, light) + `25 Gris Charbon` (`#3B3E41`, dark) | Broderie & Sérigraphie (190 GSM handles satin stitch cleanly without puckering, catalog p. 29) | Light + dark wardrobe versatility; works with identical Tao Blue + White setup OR 1-ink swap |
| **Track B (`crew`)** | **Heavyweight Crewneck / Ouaté** (Made in Québec/Canada) | `25 Bleu Marin` (`#11223E`, dark) + `25 Noir` (`#18191C`, dark) | Broderie & Sérigraphie | Both blanks are dark → **100% Identical Thread / Ink Setup** across all 50 units (zero changeover fees) |

### Production Setup Distinction

- **`100% Identical Setup` (`setup_same: True`):** Uses the exact same thread or ink colours on both garments in the `25+25` split — zero colour changeover or wash-up fee. Generates `<slug>-front.pdf` and `<slug>-back.pdf`.
- **`Same Screens · 1-Ink Swap` (`setup_same: False`):** Used on light+dark Oversized Tees where structural linework switches from dark (`Blueprint Navy #092338` or `Charcoal #121110` on Naturel) to light (`Sunlit Cream #F2EFE9` on Gris Charbon) while `Tao Blue #11AEED` stays identical. Same screens, minor wash-up fee. Generates `<slug>-{front,back}-{light,dark}.pdf`.

### Complete 32-Set Inventory Summary

#### Batch 1 · Core Collection Polished (`01`–`08` · `batch1_fixed.py`)

| # | Slug | Name | Category | Track | Method | Setup |
|---|---|---|---|---|---|---|
| `01` | `01-tao-pocket-crest` | Tao Pocket Crest | `minimal` | Tee | Broderie · 2 Threads | 100% Identical Setup |
| `02` | `02-laurentian-workshop` | Laurentian Workshop | `alpine` | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `03` | `03-five-rooms-blueprint` | Five Rooms Blueprint | `architectural` | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `04` | `04-signal-monolith` | Signal Monolith | `glider` | Tee | Sérigraphie · 2 Col | 100% Identical Setup |
| `05` | `05-workshop-crest` | Workshop Crest | `minimal` | Crew | Broderie · 3 Threads | 100% Identical Setup |
| `06` | `06-midnight-alpine-emblem` | Midnight Alpine Emblem | `alpine` | Crew | Broderie / Sérigraphie | 100% Identical Setup |
| `07` | `07-connect-circuit-blueprint` | Connect Circuit Blueprint | `architectural` | Crew | Sérigraphie · 2 Col | 100% Identical Setup |
| `08` | `08-daylight-studio-bold` | Daylight Studio Bold | `glider` | Crew | Broderie / Sérigraphie | 100% Identical Setup |

#### Batch 2 · Minimal & Pocket Crests (`09`–`14` · `batch2_minimal_crests.py`)

| # | Slug | Name | Track | Method | Setup |
|---|---|---|---|---|---|
| `09` | `09-tao-pocket-crew` | Tao Pocket Crew | Crew | Broderie · 3 Threads | 100% Identical Setup |
| `10` | `10-stacked-micro-crest` | Stacked Micro Crest | Tee | Broderie · 2 Threads | 100% Identical Setup |
| `11` | `11-glider-pocket-crest` | Glider Pocket Crest | Crew | Broderie · 3 Threads | 100% Identical Setup |
| `12` | `12-tao-line-stitch` | Tao Line Stitch | Tee | Broderie · 1 Thread | 100% Identical Setup |
| `13` | `13-flush-bar-pocket` | Flush Bar Pocket | Crew | Broderie · 4 Threads | 100% Identical Setup |
| `14` | `14-center-collar-tao` | Center Collar Tao | Tee | Broderie · 2 Threads | 100% Identical Setup |

#### Batch 2 · Alpine & Québec Editions (`15`–`20` · `batch2_alpine_quebec.py`)

| # | Slug | Name | Track | Method | Setup |
|---|---|---|---|---|---|
| `15` | `15-frameless-laurentian-tee` | Frameless Laurentian Tee | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `16` | `16-alpine-arch-crest` | Alpine Arch Crest | Crew | Sérigraphie · 2 Col | 100% Identical Setup |
| `17` | `17-moose-clearing-chest` | Moose Clearing Chest | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `18` | `18-ridgeline-panorama` | Ridgeline Panorama | Crew | Sérigraphie · 2 Col | 100% Identical Setup |
| `19` | `19-alpine-micro-crest` | Alpine Micro Crest | Tee | Broderie · 2 Threads | 100% Identical Setup |
| `20` | `20-winter-sun-moose-crew` | Winter Sun Moose Crew | Crew | Broderie · 2 Threads | 100% Identical Setup |

#### Batch 2 · Glider & Studio Lockups (`21`–`26` · `batch2_glider_studio.py`)

| # | Slug | Name | Track | Method | Setup |
|---|---|---|---|---|---|
| `21` | `21-glider-flight-loop` | Glider Flight Loop | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `22` | `22-studio-center-clean` | Studio Center Clean | Crew | Broderie · 2 Threads | 100% Identical Setup |
| `23` | `23-tao-signal-stack` | Tao Signal Stack | Tee | Sérigraphie · 2 Col | 100% Identical Setup |
| `24` | `24-origami-hero-back` | Origami Hero Back | Crew | Sérigraphie · 2 Col | 100% Identical Setup |
| `25` | `25-horizon-glider-chest` | Horizon Glider Chest | Tee | Broderie · 2 Threads | 100% Identical Setup |
| `26` | `26-stealth-glider-crew` | Stealth Glider Crew | Crew | Broderie · 3 Threads | 100% Identical Setup |

#### Batch 2 · Architectural & Graphic (`27`–`32` · `batch2_architectural_graphic.py`)

| # | Slug | Name | Track | Method | Setup |
|---|---|---|---|---|---|
| `27` | `27-five-icons-minimal` | Five Icons Minimal | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `28` | `28-tao-core-minimal` | Tao Core Minimal | Crew | Sérigraphie · 2 Col | 100% Identical Setup |
| `29` | `29-tao-optical-grid` | Tao Optical Grid | Tee | Sérigraphie · 2 Col | 100% Identical Setup |
| `30` | `30-blueprint-compass-crew` | Blueprint Compass | Crew | Sérigraphie · 2 Col | 100% Identical Setup |
| `31` | `31-monogram-frame-tee` | Monogram Frame | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `32` | `32-bauhaus-signal-crew` | Bauhaus Signal | Crew | Sérigraphie · 2 Col | 100% Identical Setup |

---

## 6. Apparel Artwork Factory Guide (`merch/apparels/scripts/`)

### Architecture & Pipeline

```text
primitives.py  ──▶  batch1_fixed.py + batch2_*.py  ──▶  build.py
 (Brand hexes,       (OPTIONS dicts + SVG builders       ├── art/*.{svg,pdf}      [0-font outlined PDFs]
  font metrics,       returning front/back tuples)       ├── mockups/*.png        [1024×1024 fabric-shaded]
  defect-free SVGs)                                      ├── proofs/*.png         [duo, flat, proof-card, overviews, primitives-qa.png]
                                                         ├── web/*.webp           [tracked lightweight previews]
                                                         └── web/manifest.{json,js} ──▶ merch/apparels/index.html
```

| File / Folder | Responsibility |
|---|---|
| `scripts/primitives.py` | Brand constants, font management, calibrated Outfit-ExtraBold measurement, Tao marks, zero-bleed paper planes, exact-occlusion alpine range, moose, pines, 5-room icons, corner brackets. |
| `scripts/batch1_fixed.py` | Batch 1 Polished builders + `OPTIONS` list (`01`–`08`). |
| `scripts/batch2_*.py` | Batch 2 themed modules (`minimal_crests`, `alpine_quebec`, `glider_studio`, `architectural_graphic`), each exporting an `OPTIONS` list (`09`–`32`). |
| `scripts/build.py` | Dynamically imports modules in `BATCH_MODULES`, renders SVGs → 0-font PDFs + PNGs, composites onto `blanks/*.jpg` with fold shading & embroidery stitch relief, renders presentation plates + `primitives-qa.png`, writes `web/manifest.json` & `web/manifest.js`. |
| `scripts/blanks/*.jpg` | 8 studio flat-lays (`{tee_naturel,tee_charbon,crew_navy,crew_noir}_{front,back}.jpg`) calibrated in `BLANK_GEOM` (`left_chest`, `center_chest`, `back_neck`, `full_back`). |
| `web/manifest.{json,js}` | Auto-generated catalog metadata loaded by `merch/apparels/index.html` (`window.BOOSTAO_APPAREL_MANIFEST`). Never edit by hand. |

### Verified `primitives.py` API Quick Reference

All SVG coordinates are in **points (`72 pt = 1 in`)** inside `svg_wrap(w_in, h_in, inner, defs="")`.

#### Brand Constants & Blank Definitions
- Palette: `TAO_BLUE`, `TAO_HOVER`, `TAO_PALE`, `TAO_DEEP`, `TAO_INK`, `GLOW`, `GLOW_ICE`, `CHARCOAL`, `VAULT`, `BLUEPRINT`, `CREAM`, `SKY`, `WHITE`
- Blanks & Tracks: `TEE_BLANK_LABEL`, `CREW_BLANK_LABEL`, `TEE_COLORS`, `CREW_COLORS`, `SWATCH_NATUREL`, `SWATCH_CHARBON`, `SWATCH_NAVY`, `SWATCH_NOIR`

#### Fonts & Calibrated Optical Typography
- `ensure_fonts() -> None` — downloads/copies `Outfit` + `DM Mono` TTFs and writes `.cache/fonts.conf`.
- `fc_env() -> dict` — returns `os.environ` copy with `FONTCONFIG_FILE` set.
- `pil_font(name: str, size: int) -> ImageFont.FreeTypeFont` — cached Pillow font loader.
- `default_letter_spacing(font_size: float) -> float` — Boostao display tracking (`-0.035 * font_size`).
- `measure_wordmark(text: str = "Boostao", font_size: float = 40.0, letter_spacing: float | None = None, font_file: str = "Outfit-ExtraBold.ttf") -> dict[str, float]` — returns calibrated `advance_w`, `ink_left_offset`, `ink_right_offset`, `ink_w`, `cap_h`, `desc_h`, `letter_spacing`, `font_size` (`< 0.7 pt` error vs `rsvg-convert` at `112 pt`).
- `solve_lockup_scale_for_width(target_w: float, tao_ratio: float = 1.16, gap_ratio: float = 0.28) -> tuple[float, float, float]` — solves exact `(tao_size, font_size, gap)` so Tao + Boostao spans `target_w` optically.

#### SVG Wrapper & Tao Mascot
- `svg_wrap(w_in: float, h_in: float, inner: str, defs: str = "") -> str`
- `tao_visual_bounds(x: float, y: float, size: float) -> tuple[float, float, float, float]` — exact optical `(left, top, right, bottom)`.
- `tao_filled(x: float, y: float, size: float, body_fill: str, glasses_stroke: str | None = WHITE) -> str` — pass `glasses_stroke=None` for transparent `evenodd` knockout.
- `tao_outline(x: float, y: float, size: float, stroke_col: str, stroke_w: float = 1.8) -> str` — Blueprint / single-thread outline variant.

#### Wordmarks & Optically Locked Lockups
- `boostao_wordmark(x: float, baseline_y: float, font_size: float, fill: str, letter_spacing: float | None = None, anchor: str = "start") -> str`
- `boostao_wordmark_bar(cx: float, baseline_y: float, font_size: float, text_col: str, bar_col: str = TAO_BLUE, bar_h: float | None = None, bar_gap: float | None = None, letter_spacing: float | None = None, rule_col: str | None = None, rule_h: float | None = None) -> tuple[str, dict[str, float]]` — centered wordmark + optically flush underline bar (and optional hairline `rule_col`).
- `boostao_lockup(x: float, y: float, tao_size: float, ink_col: str, accent_col: str = TAO_BLUE, glasses_col: str | None = WHITE, bar_style: str = "flush_pair", rule_col: str | None = None, font_size: float | None = None, letter_spacing: float | None = None, gap: float | None = None, tao_col: str | None = None, bar_h: float | None = None, rule_h: float | None = None) -> tuple[str, dict[str, float]]` — `x, y` is Tao's exact optical top-left; `bar_style` in `{"flush_pair", "single", "word_bar_full_rule", "none"}`.

#### Origami Paper Planes (Zero-Bleed)
- `paper_plane_outline(cx: float, cy: float, scale: float, angle_deg: float, main_col: str, accent_col: str, stroke_w: float = 2.0, show_keel: bool = True) -> str` (alias: `paper_plane_svg`) — inner fold lines clipped inside outer polygon via `<clipPath>` and painted underneath the unbroken outer stroke.
- `paper_plane_solid(cx: float, cy: float, scale: float, angle_deg: float, fill_col: str, fold_col: str | None = WHITE) -> str` — pure polygons with tapered interior fold wedge (`>= 1.95` local units nose clearance); pass `fold_col=None` for a transparent cutout.

#### Alpine, Nature & Architectural Icons
- `pine_tree(cx: float, base_y: float, h: float, fill: str) -> str`
- `moose_svg(x: float, baseline_y: float, height: float, fill: str, looking_up: bool = False, flip_x: bool = False) -> str`
- `alpine_scene(x: float, y: float, width: float, height: float, stroke_col: str, accent_col: str = TAO_BLUE, show_sun: bool = True, show_plane: bool = True, show_moose: bool = True, show_trees: bool = True, show_baseline: bool = True, stroke_w: float = 5.8, plane_scale: float | None = None) -> tuple[str, dict[str, float]]` — analytically occluded 3-peak range, uniform perpendicular-inset snow facets, guaranteed pine & moose clearances, single flight arc.
- `corner_brackets(x: float, y: float, w: float, h: float, length: float, stroke_col: str, stroke_w: float = 3.2, opacity: float = 0.85) -> str`
- `room_icon(name: str, cx: float, cy: float, size: float, main_col: str, accent_col: str = TAO_BLUE, stroke_w: float | None = None) -> str` — `name` in `{"study", "lounge", "connect", "validate", "launch"}` (zero text).

### How to Add a New Option or Batch

1. **Write a builder function** `art_NN_slug(variant: str) -> dict` returning exact inch dimensions, calibrated placement zone (`"left_chest"`, `"center_chest"`, `"back_neck"`, or `"full_back"`), and SVG string from `svg_wrap()`:
   ```python
   def art_33_example(variant: str) -> dict:
       # variant is "light" (Naturel) or "dark" (Charbon / Bleu Marin / Noir)
       front_svg = svg_wrap(1.75, 1.75, tao_filled(10, 10, 106, TAO_BLUE, WHITE))
       back_svg, _ = boostao_wordmark_bar(104.4, 30.0, 31.0, TAO_BLUE, TAO_BLUE)
       return {
           "front": (1.75, 1.75, "left_chest", front_svg),
           "back":  (2.90, 0.72, "back_neck", svg_wrap(2.90, 0.72, back_svg)),
       }
   ```
2. **Add an entry to `OPTIONS`** in an existing `batch*.py` or a new module registered in `BATCH_MODULES` inside `merch/apparels/scripts/build.py`:
   ```python
   {
       "num": "33",                          # Zero-padded unique number (controls sort order)
       "slug": "33-example-crest",           # Unique kebab-case slug (used for all filenames)
       "name": "Example Crest",              # Display title
       "sub": "Short one-line subtitle",     # Subtitle under card title
       "batch": 2,                           # Integer batch number (1, 2, ...)
       "category": "minimal",                # "minimal" | "alpine" | "glider" | "architectural"
       "track": "tee",                       # "tee" (TEE_COLORS) | "crew" (CREW_COLORS)
       "blank_label": TEE_BLANK_LABEL,       # TEE_BLANK_LABEL or CREW_BLANK_LABEL
       "method": "embroidery",               # "embroidery" | "screenprint"
       "method_label": "Broderie · 2 Threads",
       "setup_badge": "100% Identical Setup", # or "Same Screens · 1-Ink Swap"
       "setup_same": True,                   # True -> 1 PDF pair; False -> -light & -dark PDFs
       "hero_side": "front",                 # "front" | "back" (primary side in Duo showcase)
       "colors": TEE_COLORS,                 # TEE_COLORS or CREW_COLORS
       "swatches": [("Tao Blue Thread", TAO_BLUE), ("Crisp White Thread", WHITE)],
       "desc": "Card body description for team review.",
       "quote": "Ready-to-copy French quote brief for C'est Beau (custom@cestbeau.co).",
       "builder": art_33_example,
   }
   ```
3. **Register new modules (if adding a new file):** Add the module stem to `BATCH_MODULES` in `merch/apparels/scripts/build.py`. `load_all_options()` auto-discovers every present module, checks slug uniqueness, and sorts by `(int(num), slug)`.
4. **Rebuild:** Run `python3 merch/apparels/scripts/build.py --only 33` while iterating, then run a full `python3 merch/apparels/scripts/build.py` to refresh `web/manifest.json`, `web/manifest.js`, and all overview contact sheets. (`merch/apparels/index.html` renders dynamically from `web/manifest.js` — no manual HTML edits needed unless introducing a brand-new batch/category filter button.)

### Mandatory Visual QA & Geometry Gate

Every defect below occurred in early apparel drafts and is now **mathematically eliminated** by `primitives.py` and `build.py`. **Never ship a new option or primitive change without visually inspecting `merch/apparels/proofs/primitives-qa.png` AND every affected `proofs/<slug>-proof-card.png` + `proofs/<slug>-duo.png`!**

| Historical Defect | Root Cause | Permanent Engineering Fix |
|---|---|---|
| **Paper-plane inner fold bleed (outline)** | Inner fold strokes drew past the nose vertex or broke the outer contour | `paper_plane_outline()` clips inner folds with `<clipPath>` to the exact outer polygon and paints them *underneath* the outer stroke |
| **Paper-plane nose poke-through (solid)** | Round-capped fold stroke poked out past the sharp triangular nose | `paper_plane_solid()` uses pure polygons with a tapered interior fold wedge (`>= 1.95` local units clearance from nose edges) |
| **Alpine mountain slope crossings** | Secondary peaks drew full triangles overlapping the foreground hero peak | `alpine_scene()` computes analytical `_line_intersect()` T-junctions and pulls secondary slopes back `0.28 × stroke_w` with `butt` caps |
| **Pine-base & snow-facet intersections** | Pines and blue facets were placed by eye, colliding with slopes | Snow facets use perpendicular `_offset_line()` insets (`1.75 × stroke_w`); pines sit in verified clearance hollows (`>= 12 pt` clear); moose sits in open valley |
| **Colliding dashed zenith arcs** | Option `06` stacked a second decorative zenith arc across the flight path | `alpine_scene()` renders strictly **one** intentional flight arc |
| **Optically unbalanced underline bars** | Bars used rough guessed widths instead of real font ink bounds | `measure_wordmark()` + `boostao_lockup()` / `boostao_wordmark_bar()` calibrate Outfit-ExtraBold sidebearings (`< 0.7 pt` error vs `rsvg-convert`) |
| **Duo card swatch-pill overlaps** | Bottom-right 3–4 colour swatch pills collided with the centered secondary inset | `make_duo_showcase()` lifts the `232×232` inset (`ins_y = H - 108 - ins_h`), guaranteeing `34 px+` air gap above the bottom pill bar |
| **Overview card border clipping** | Pasted duo thumbnail slightly overlapped rounded card borders | `make_overview_grid()` masks thumbnails to a rounded inset and re-strokes the `3 px` outer card border on top |

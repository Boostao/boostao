---
type: How-To
title: Build, New Batches & QA Playbook
description: Fresh-clone environment setup, build commands, adding new batch modules (such as batch3_nic_*), mandatory technical QA gates, optional style gates, and Git/privacy hygiene.
tags: [howto, build, qa, pdffonts, git-hygiene, new-batch]
status: stable
generated: { by: "okf-author/antigravity", at: "2026-11-29T15:10:00Z" }
sources:
  - id: repo-gitignore
    resource: https://github.com/Boostao/boostao/blob/main/.gitignore
    title: Repository .gitignore rules for merch build outputs
    author: "team:boostao"
  - id: apparels-build-py
    resource: https://github.com/Boostao/boostao/blob/main/merch/apparels/scripts/build.py
    title: Apparel Builder CLI (merch/apparels/scripts/build.py)
    author: "human:bruno"
x-boostao-owner: "team:boostao"
---

Use this playbook after cloning `boostao` to build artwork locally, add your own merch batch module, run QA gates, and commit cleanly without polluting GitHub Pages.

---

# 1. Fresh-Clone System Requirements

Both builders ([`merch/mugs/scripts/build.py`](../../mugs/scripts/build.py) and [`merch/apparels/scripts/build.py`](../../apparels/scripts/build.py)[^apparels-build-py]) are self-contained Python scripts relying on standard Linux/macOS vector and image tools:

- **Python 3.10+** with **`Pillow`** and **`numpy`** (`pip install pillow numpy`)
- **`rsvg-convert`** (`librsvg` — SVG → PNG & PDF converter)
- **`gs`** (`ghostscript` — converts text to 100% outlined vector paths via `-dNoOutputFonts`)
- **`pdffonts`** (`poppler-utils` — verifies 0 embedded fonts in supplier PDFs)

> **Automatic Font Caching & macOS `PANGOCAIRO_BACKEND=fc` Lock:** `Outfit` (`Regular`, `Medium`, `SemiBold`, `Bold`, `ExtraBold`) and `DM Mono` (`Regular`, `Medium`) download automatically on first run into `.cache/fonts/` (and `merch/apparels/scripts/primitives.py` reuses `merch/mugs/.cache/fonts/` if already populated). A local `fonts.conf` is generated and `fc_env()` sets BOTH `FONTCONFIG_FILE` and `PANGOCAIRO_BACKEND=fc` so `rsvg-convert` uses FontConfig + our cached `Outfit` TTF identically on Linux and macOS (preventing macOS CoreText from silently falling back to Helvetica/Arial).

---

# 2. Exact Build Commands

Run all commands from the repository root:

```bash
# 1) Rebuild all apparel sets (SVGs, outlined PDFs, 1024px mockups, proofs, WebP, manifest.{json,js})
python3 merch/apparels/scripts/build.py

# 2) Fast iteration on specific apparel option numbers or slugs
python3 merch/apparels/scripts/build.py --only 02 06
python3 merch/apparels/scripts/build.py --only 15-frameless-laurentian-tee

# 3) Regenerate ONLY the 4× primitives geometry QA plate (merch/apparels/proofs/primitives-qa.png)
python3 merch/apparels/scripts/build.py --qa

# 4) Rebuild all 22 coffee mug options (SVGs, outlined PDFs, 3D renders, proofs, WebP)
python3 merch/mugs/scripts/build.py

# 5) Refresh only lightweight mug WebP files from existing renders
python3 merch/mugs/scripts/build.py --web-only
```

---

# 3. How to Add a New Batch Module (e.g., `batch3_nic_*.py`)

To explore new concepts without modifying Bruno's Batches 1–2 (`batch1_fixed.py`, `batch2_*.py`):

1. **Create a new module** under `merch/apparels/scripts/`, for example `merch/apparels/scripts/batch3_nic_explorations.py`.
2. **Write builder functions** `art_NN_slug(variant: str) -> dict` using `svg_wrap()` and [`primitives.py`](../../apparels/scripts/primitives.py) (see full API and `OPTIONS` schema in [Apparel Artwork Factory Reference](../reference/artwork-factory.md)):

```python
from primitives import (
    CREW_BLANK_LABEL, CREW_COLORS, TAO_BLUE, TEE_BLANK_LABEL, TEE_COLORS,
    WHITE, boostao_wordmark_bar, svg_wrap, tao_filled,
)

def art_33_example(variant: str) -> dict:
    # variant is "light" (Naturel) or "dark" (Charbon / Bleu Marin / Noir)
    front_svg = svg_wrap(1.75, 1.75, tao_filled(10, 10, 106, TAO_BLUE, WHITE))
    back_svg, _ = boostao_wordmark_bar(104.4, 30.0, 31.0, TAO_BLUE, TAO_BLUE)
    return {
        "front": (1.75, 1.75, "left_chest", front_svg),
        "back":  (2.90, 0.72, "back_neck", svg_wrap(2.90, 0.72, back_svg)),
    }

OPTIONS = [
    {
        "num": "33",
        "slug": "33-example-crest",
        "name": "Example Crest",
        "sub": "Short one-line subtitle",
        "batch": 3,
        "category": "minimal",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TEE_COLORS,
        "swatches": [("Tao Blue Thread", TAO_BLUE), ("Crisp White Thread", WHITE)],
        "desc": "Card body description for team review.",
        "quote": "Ready-to-copy French quote brief for C'est Beau (custom@cestbeau.co).",
        "builder": art_33_example,
    },
]
```

3. **Register the module stem** in `BATCH_MODULES` inside [`merch/apparels/scripts/build.py`](../../apparels/scripts/build.py). `load_all_options()` auto-discovers every listed module, validates slug uniqueness, and sorts by `(int(num), slug)`. `build.py` supports all 7 blank pairs (`tee_naturel`, `tee_charbon`, `tee_noir`, `tee_blanc`, `tee_signal`, `crew_navy`, `crew_noir`), 50-unit single-colourway options (`len(colors) == 1`), and front-only pieces (`"back": None` for a clean unprinted back).
4. **Iterate and rebuild:** Run `python3 merch/apparels/scripts/build.py --only 33` while refining, then run a full `python3 merch/apparels/scripts/build.py` to refresh [`web/manifest.json`](../../apparels/web/manifest.json), [`web/manifest.js`](../../apparels/web/manifest.js), and overview sheets. [`merch/apparels/index.html`](../../apparels/index.html) renders dynamically from `web/manifest.js` (no HTML edits needed unless adding a brand-new batch/category filter button).
5. **Bump cache-buster on `manifest.js`:** Whenever adding a batch, bump `?v=<count>` on `<script src="./web/manifest.js?v=...">` in [`merch/apparels/index.html`](../../apparels/index.html) (and [`nic-brief.html`](../../apparels/nic-brief.html) if applicable) so browsers with a cached `manifest.js` load the new sets immediately.

---

# 4. Pre-Push QA Gates

## Mandatory Technical Gates (Applies to Everyone)

### Technical Gate 1 — 0 Embedded Fonts Across All Supplier PDFs

Every generated PDF MUST pass `pdffonts` with **0 embedded fonts**:

```bash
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
```

### Technical Gate 2 — Brand-Font Invariant (`Outfit` Only for `"Boostao"`)

Every SVG `<text>` containing `"boostao"` (case-insensitive) MUST declare `font-family="Outfit"`. `build.py` enforces this automatically via `validate_svg_brand_font()` on every SVG render (raising `ValueError` on any violation), and `fc_env()` sets `PANGOCAIRO_BACKEND=fc` so macOS never falls back to Helvetica/Arial.

### Technical Gate 3 — Visual Geometry & Proof Inspection

Before shipping any new option or primitive edit, open and visually inspect:
1. `merch/apparels/proofs/primitives-qa.png` (check zero plane fold bleed, zero mountain crossings, clean clearances, flush underline bars).
2. Every affected `merch/apparels/proofs/<slug>-proof-card.png` and `merch/apparels/proofs/<slug>-duo.png`.

---

## Optional Style Gate (Bruno's Batches 1–2 Only)

> **Optional — Not Enforced on Nic's Batches:** Run this check only when enforcing Bruno's `"Boostao"`-only text preference on Batches 1–2 (`01`–`32`). Skip it (or filter to `01`–`32`) whenever exploring taglines, coordinates, French copy, or typographic experiments in Batch 3+! See [Brand Identity, Invariants & Creative Preferences](../concepts/brand-and-preferences.md).

```bash
python3 - <<'PY'
import xml.etree.ElementTree as ET
from pathlib import Path

# Scoped to Bruno's Batches 1-2 (options 01..32)
svgs = sorted(
    s for s in Path("merch/apparels/art").glob("*.svg")
    if s.name[:2].isdigit() and 1 <= int(s.name[:2]) <= 32
)
bad = []
for s in svgs:
    root = ET.parse(s).getroot()
    for el in root.iter():
        if el.tag.endswith("text"):
            txt = "".join(el.itertext()).strip()
            if txt and txt != "Boostao":
                bad.append((s.name, txt))
print(f"Checked {len(svgs)} Batch 1-2 SVGs — {len(bad)} non-Boostao text nodes")
for name, txt in bad:
    print(f"  FAIL: {name}: {txt!r}")
raise SystemExit(1 if bad else 0)
PY
```

---

# 5. Git & Unlisted Privacy Hygiene

This repository deploys directly to GitHub Pages (`boostao.ca`). Keep the repo lightweight and internal lookbooks unlisted:[^repo-gitignore]

- **Tracked in Git:** `merch/okf/`, `merch/README.md`, `merch/AGENTS.md`, `merch/**/index.html`, `merch/**/scripts/`, studio blanks (`*.jpg`), `merch/**/web/*.webp`, `merch/apparels/web/manifest.{json,js}`.
- **Never commit (`.gitignore`d in [`.gitignore`](../../../.gitignore)):** `merch/{mugs,apparels}/art/`, `mockups/`, `proofs/`, `.cache/`. Always verify with `git status` before committing.
- **Commit-to-`main` convention:** Push clean, focused commits to `main` (e.g., `merch(apparels): ...`) so `https://boostao.ca/merch/` updates immediately.
- **Unlisted privacy rule:** Every `merch/**/*.html` page MUST retain `<meta name="robots" content="noindex, nofollow">` and MUST NOT be linked from the main `boostao.ca` navigation or sitemap.

---

# Related Concepts

- [Apparel Artwork Factory Reference](../reference/artwork-factory.md) — Complete `primitives.py` API and `OPTIONS` schema.
- [Brand Identity, Invariants & Creative Preferences](../concepts/brand-and-preferences.md) — Hard invariants vs. Bruno's optional taste notes vs. Nic's creative freedom.
- [Apparels — C'est Beau Corpo 2026](../projects/apparels.md) and [Coffee Mugs — 4imprint #C141681](../projects/mugs.md) — Project specs and inventories.

---

[^repo-gitignore]: Repository `.gitignore` excluding generated merch print/mockup/proof/cache directories.
[^apparels-build-py]: Apparel builder CLI `merch/apparels/scripts/build.py`.

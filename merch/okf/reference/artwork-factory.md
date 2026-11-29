---
type: Reference
title: Apparel Artwork Factory Reference
description: Modular merch/apparels/scripts/ pipeline, verified primitives.py API, OPTIONS dictionary schema, manifest sync, and geometry QA defect catalogue.
tags: [reference, python, svg, primitives, pipeline, geometry-qa]
status: stable
generated: { by: "okf-author/antigravity", at: "2026-11-29T15:10:00Z" }
sources:
  - id: primitives-py
    resource: https://github.com/Boostao/boostao/blob/main/merch/apparels/scripts/primitives.py
    title: Apparel Vector Primitives (merch/apparels/scripts/primitives.py)
    author: "human:bruno"
  - id: build-py
    resource: https://github.com/Boostao/boostao/blob/main/merch/apparels/scripts/build.py
    title: Apparel Dynamic Builder (merch/apparels/scripts/build.py)
    author: "human:bruno"
x-boostao-owner: "team:boostao"
---

This reference documents the modular Python artwork factory under `merch/apparels/scripts/` that builds all print PDFs, garment mockups, proof sheets, WebP previews, and catalog manifests for [Apparels — C'est Beau Corpo 2026](../projects/apparels.md).

---

# Architecture & Pipeline

```text
primitives.py  ──▶  batch1_fixed.py + batch2_*.py (+ batch3_*)  ──▶  build.py
 (Brand hexes,       (OPTIONS dicts + SVG builders                    ├── art/*.{svg,pdf}        [0-font outlined PDFs]
  font metrics,       returning front/back tuples)                    ├── mockups/*.png          [1024×1024 fabric-shaded]
  defect-free SVGs)                                                   ├── proofs/*.png           [duo, flat, proof-card, overviews, primitives-qa.png]
                                                                      ├── web/*.webp             [tracked lightweight previews]
                                                                      └── web/manifest.{json,js} ──▶ merch/apparels/index.html
```

| File / Folder | Responsibility |
|---|---|
| [`merch/apparels/scripts/primitives.py`](../../apparels/scripts/primitives.py)[^primitives-py] | Brand constants, font management, calibrated Outfit-ExtraBold measurement, Tao marks, zero-bleed paper planes, exact-occlusion alpine range, moose, pines, 5-room icons, corner brackets. |
| [`merch/apparels/scripts/batch1_fixed.py`](../../apparels/scripts/batch1_fixed.py) | Batch 1 Polished builders + `OPTIONS` list (`01`–`08`). |
| [`merch/apparels/scripts/batch2_minimal_crests.py`](../../apparels/scripts/batch2_minimal_crests.py), [`batch2_alpine_quebec.py`](../../apparels/scripts/batch2_alpine_quebec.py), [`batch2_glider_studio.py`](../../apparels/scripts/batch2_glider_studio.py), [`batch2_architectural_graphic.py`](../../apparels/scripts/batch2_architectural_graphic.py) | Batch 2 themed modules, each exporting an `OPTIONS` list (`09`–`32`). |
| [`merch/apparels/scripts/batch3_nic_capsule.py`](../../apparels/scripts/batch3_nic_capsule.py) | Batch 3 — Nic's finalized 7-piece capsule (`33`–`39`) using single-colourway (`len(colors) == 1`) and front-only (`"back": None`) options. |
| [`merch/apparels/scripts/build.py`](../../apparels/scripts/build.py)[^build-py] | Dynamically imports modules in `BATCH_MODULES`, renders SVGs → 0-font PDFs + PNGs, supports both 25+25 dual-colourway and 50-unit single-colourway (`len(colors) == 1`) / front-only (`"back": None`) options, composites onto `blanks/*.jpg` with fold shading & embroidery stitch relief, renders presentation plates + `primitives-qa.png`, writes `web/manifest.json` & `web/manifest.js`. |
| `merch/apparels/scripts/blanks/*.jpg` | 14 studio flat-lays (7 pairs: `{tee_naturel,tee_charbon,tee_noir,tee_blanc,tee_signal,crew_navy,crew_noir}_{front,back}.jpg`) calibrated in `BLANK_GEOM` (`left_chest`, `center_chest`, `back_neck`, `full_back`). |
| [`merch/apparels/web/manifest.json`](../../apparels/web/manifest.json) & [`manifest.js`](../../apparels/web/manifest.js) | Auto-generated catalog metadata loaded by [`merch/apparels/index.html`](../../apparels/index.html) and [`nic-brief.html`](../../apparels/nic-brief.html) (`window.BOOSTAO_APPAREL_MANIFEST`). **Never edit by hand** — always regenerate via `build.py` and bump `?v=<count>` on the `<script src="./web/manifest.js?v=...">` tag when adding a batch. |

---

# Verified `primitives.py` API

All SVG coordinates are in **points (`72 pt = 1 in`)** inside `svg_wrap(w_in, h_in, inner, defs="")`[^primitives-py].

## Brand Constants & Blank Definitions

- **Palette:** `TAO_BLUE`, `TAO_HOVER`, `TAO_PALE`, `TAO_DEEP`, `TAO_INK`, `GLOW`, `GLOW_ICE`, `CHARCOAL`, `VAULT`, `BLUEPRINT`, `CREAM`, `SKY`, `WHITE`
- **Blanks & Tracks:** `TEE_BLANK_LABEL`, `CREW_BLANK_LABEL`, `TEE_COLORS`, `CREW_COLORS`, `SWATCH_NATUREL`, `SWATCH_CHARBON`, `SWATCH_NAVY`, `SWATCH_NOIR`

## Fonts & Calibrated Optical Typography

- `ensure_fonts() -> None` — downloads/copies `Outfit` + `DM Mono` TTFs (reusing `merch/mugs/.cache/fonts/` if populated) and writes `.cache/fonts.conf`.
- `fc_env() -> dict` — returns `os.environ` copy with `FONTCONFIG_FILE` set.
- `pil_font(name: str, size: int) -> ImageFont.FreeTypeFont` — cached Pillow font loader.
- `default_letter_spacing(font_size: float) -> float` — Boostao display tracking (`-0.035 * font_size`).
- `measure_wordmark(text: str = "Boostao", font_size: float = 40.0, letter_spacing: float | None = None, font_file: str = "Outfit-ExtraBold.ttf") -> dict[str, float]` — returns calibrated `advance_w`, `ink_left_offset`, `ink_right_offset`, `ink_w`, `cap_h`, `desc_h`, `letter_spacing`, `font_size` (`< 0.7 pt` error vs `rsvg-convert` at `112 pt`).
- `solve_lockup_scale_for_width(target_w: float, tao_ratio: float = 1.16, gap_ratio: float = 0.28) -> tuple[float, float, float]` — solves exact `(tao_size, font_size, gap)` so Tao + Boostao spans `target_w` optically.

## SVG Wrapper & Tao Mascot

- `svg_wrap(w_in: float, h_in: float, inner: str, defs: str = "") -> str`
- `tao_visual_bounds(x: float, y: float, size: float) -> tuple[float, float, float, float]` — exact optical `(left, top, right, bottom)`.
- `tao_filled(x: float, y: float, size: float, body_fill: str, glasses_stroke: str | None = WHITE) -> str` — pass `glasses_stroke=None` for transparent `evenodd` knockout.
- `tao_outline(x: float, y: float, size: float, stroke_col: str, stroke_w: float = 1.8) -> str` — Blueprint / single-thread outline variant.

## Wordmarks & Optically Locked Lockups

- `boostao_wordmark(x: float, baseline_y: float, font_size: float, fill: str, letter_spacing: float | None = None, anchor: str = "start") -> str`
- `boostao_wordmark_bar(cx: float, baseline_y: float, font_size: float, text_col: str, bar_col: str = TAO_BLUE, bar_h: float | None = None, bar_gap: float | None = None, letter_spacing: float | None = None, rule_col: str | None = None, rule_h: float | None = None) -> tuple[str, dict[str, float]]` — centered wordmark + optically flush underline bar (and optional hairline `rule_col`).
- `boostao_lockup(x: float, y: float, tao_size: float, ink_col: str, accent_col: str = TAO_BLUE, glasses_col: str | None = WHITE, bar_style: str = "flush_pair", rule_col: str | None = None, font_size: float | None = None, letter_spacing: float | None = None, gap: float | None = None, tao_col: str | None = None, bar_h: float | None = None, rule_h: float | None = None) -> tuple[str, dict[str, float]]` — `x, y` is Tao's exact optical top-left; `bar_style` in `{"flush_pair", "single", "word_bar_full_rule", "none"}`.

## Origami Paper Planes (Zero-Bleed)

- `paper_plane_outline(cx: float, cy: float, scale: float, angle_deg: float, main_col: str, accent_col: str, stroke_w: float = 2.0, show_keel: bool = True) -> str` (alias: `paper_plane_svg`) — inner fold lines clipped inside outer polygon via `<clipPath>` and painted underneath the unbroken outer stroke.
- `paper_plane_solid(cx: float, cy: float, scale: float, angle_deg: float, fill_col: str, fold_col: str | None = WHITE) -> str` — pure polygons with tapered interior fold wedge (`>= 1.95` local units nose clearance); pass `fold_col=None` for a transparent cutout.

## Alpine, Nature & Architectural Icons

- `pine_tree(cx: float, base_y: float, h: float, fill: str) -> str`
- `moose_svg(x: float, baseline_y: float, height: float, fill: str, looking_up: bool = False, flip_x: bool = False) -> str`
- `alpine_scene(x: float, y: float, width: float, height: float, stroke_col: str, accent_col: str = TAO_BLUE, show_sun: bool = True, show_plane: bool = True, show_moose: bool = True, show_trees: bool = True, show_baseline: bool = True, stroke_w: float = 5.8, plane_scale: float | None = None) -> tuple[str, dict[str, float]]` — analytically occluded 3-peak range, uniform perpendicular-inset snow facets, guaranteed pine & moose clearances, single flight arc.
- `corner_brackets(x: float, y: float, w: float, h: float, length: float, stroke_col: str, stroke_w: float = 3.2, opacity: float = 0.85) -> str`
- `room_icon(name: str, cx: float, cy: float, size: float, main_col: str, accent_col: str = TAO_BLUE, stroke_w: float | None = None) -> str` — `name` in `{"study", "lounge", "connect", "validate", "launch"}` (zero text).

---

# Schema

Each batch module exports an `OPTIONS` list of dictionaries with these fields[^build-py]:

| Key | Type | Description |
|---|---|---|
| `num` | `str` | Zero-padded unique number (controls sort order, e.g., `"33"`). |
| `slug` | `str` | Unique kebab-case slug used for all output filenames (e.g., `"33-example-crest"`). |
| `name` | `str` | Human-readable card title. |
| `sub` | `str` | Short one-line subtitle shown under the title. |
| `batch` | `int` | Batch number (`1`, `2`, `3`, ...). |
| `category` | `str` | Category tag (`"minimal"`, `"alpine"`, `"glider"`, `"architectural"`, or a new category if adding a filter). |
| `track` | `str` | `"tee"` (`TEE_COLORS`) or `"crew"` (`CREW_COLORS`). |
| `blank_label` | `str` | `TEE_BLANK_LABEL` or `CREW_BLANK_LABEL` (or custom blank label). |
| `method` | `str` | `"embroidery"` or `"screenprint"`. |
| `method_label` | `str` | Display badge (e.g., `"Broderie · 2 Threads"`, `"Sérigraphie · 2 Col"`). |
| `setup_badge` | `str` | `"100% Identical Setup"` or `"Same Screens · 1-Ink Swap"`. |
| `setup_same` | `bool` | `True` → 1 PDF pair (`-front`, `-back`); `False` → `-light` and `-dark` PDF pairs. |
| `hero_side` | `str` | `"front"` or `"back"` (primary side featured in Duo showcase). |
| `colors` | `list` | `TEE_COLORS`, `CREW_COLORS`, or a 1-element single-colourway list (e.g., `50× Noir`, `Blanc`, `Bleu Signal`, or `Bleu Marin` using `tee_noir`, `tee_blanc`, `tee_signal`, or `crew_navy` blanks). |
| `swatches` | `list[tuple[str, str]]` | Ink/thread swatch tuples `(label, hex)`. |
| `desc` | `str` | Card body description for team review. |
| `quote` | `str` | Ready-to-copy French quote brief for C'est Beau (`custom@cestbeau.co`). |
| `builder` | `callable` | `art_NN_slug(variant: str) -> dict` returning `{"front": (w_in, h_in, zone, svg), "back": (w_in, h_in, zone, svg) | None}` where `zone` is `"left_chest"`, `"center_chest"`, `"back_neck"`, or `"full_back"` (`"back": None` produces a front-only piece with a clean unprinted back blank). |

---

# Geometry QA Defect Catalogue (`primitives-qa.png`)

Every defect below occurred in early apparel drafts and is permanently eliminated by `primitives.py` and `build.py`. Visually verify `merch/apparels/proofs/primitives-qa.png` (`python3 merch/apparels/scripts/build.py --qa`) whenever touching geometry primitives:

| Historical Defect | Root Cause | Permanent Engineering Fix |
|---|---|---|
| **Paper-plane inner fold bleed (outline)** | Inner fold strokes drew past the nose vertex or broke the outer contour | `paper_plane_outline()` clips inner folds with `<clipPath>` to the exact outer polygon and paints them *underneath* the outer stroke |
| **Paper-plane nose poke-through (solid)** | Round-capped fold stroke poked out past the sharp triangular nose | `paper_plane_solid()` uses pure polygons with a tapered interior fold wedge (`>= 1.95` local units clearance from nose edges) |
| **Alpine mountain slope crossings** | Secondary peaks drew full triangles overlapping the foreground hero peak | `alpine_scene()` computes analytical `_line_intersect()` T-junctions and pulls secondary slopes back `0.28 × stroke_w` with `butt` caps |
| **Pine-base & snow-facet intersections** | Pines and blue facets were placed by eye, colliding with slopes | Snow facets use perpendicular `_offset_line()` insets (`1.75 × stroke_w`); pines sit in verified clearance hollows (`>= 12 pt` clear); moose sits in open valley |
| **Colliding dashed zenith arcs** | Early Option `06` stacked a second decorative zenith arc across the flight path | `alpine_scene()` renders strictly **one** intentional flight arc |
| **Optically unbalanced underline bars** | Bars used rough guessed widths instead of real font ink bounds | `measure_wordmark()` + `boostao_lockup()` / `boostao_wordmark_bar()` calibrate Outfit-ExtraBold sidebearings (`< 0.7 pt` error vs `rsvg-convert`) |
| **Duo card swatch-pill overlaps** | Bottom-right 3–4 colour swatch pills collided with the centered secondary inset | `make_duo_showcase()` lifts the `232×232` inset (`ins_y = H - 108 - ins_h`), guaranteeing `34 px+` air gap above the bottom pill bar |
| **Overview card border clipping** | Pasted duo thumbnail slightly overlapped rounded card borders | `make_overview_grid()` masks thumbnails to a rounded inset and re-strokes the `3 px` outer card border on top |

---

# Related Concepts

- [Build, New Batches & QA Playbook](../howto/build-and-qa.md) — Step-by-step instructions to add a new batch module and verify outputs.
- [Apparels — C'est Beau Corpo 2026](../projects/apparels.md) — Full 32-set inventory generated by this factory.
- [Brand Identity, Invariants & Creative Preferences](../concepts/brand-and-preferences.md) — Hard invariants enforced by `primitives.py`.

---

[^primitives-py]: Shared vector primitives module `merch/apparels/scripts/primitives.py`.
[^build-py]: Dynamic apparel builder script `merch/apparels/scripts/build.py`.

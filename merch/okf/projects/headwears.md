---
type: Project
title: Headwears — C'est Beau Corpo 2026 (Tuques)
description: Active winter headwear project with C'est Beau Corpo 2026: 25 ribbed cuffed tuque concepts on stocked Noir and Charbon blanks across Direct Embroidery (01–10), Sewn Woven Patches (11–19), and Fold-Over Woven Clip Tabs (20–25).
resource: https://boostao.ca/merch/headwears/
tags: [headwears, tuques, cest-beau, active, embroidery, patches, clip-tabs, moq-50]
status: stable
generated: { by: "okf-author/antigravity", at: "2026-11-30T17:18:00Z" }
sources:
  - id: cestbeau-catalog-2026
    resource: https://cdn.shopify.com/s/files/1/0496/9637/4939/files/CATALOGUE-cestbeau-corpo-2026.pdf
    title: C'est Beau Corpo 2026 Catalog PDF (p. 22 Headwears / Tuques)
    author: "team:boostao"
  - id: headwears-manifest
    resource: https://github.com/Boostao/boostao/blob/main/merch/headwears/web/manifest.json
    title: Generated 25-Set Headwears Manifest (merch/headwears/web/manifest.json)
    author: "team:boostao"
x-boostao-project-status: "in-review"
x-boostao-owner: "team:boostao"
---

Internal lookbook: [`merch/headwears/index.html`](../../headwears/index.html) (`https://boostao.ca/merch/headwears/`, manifest-driven, unlisted `noindex, nofollow`).
Generated catalog metadata: [`merch/headwears/web/manifest.json`](../../headwears/web/manifest.json)[^headwears-manifest] and [`merch/headwears/web/manifest.js`](../../headwears/web/manifest.js).
Factory script: [`merch/headwears/scripts/build.py`](../../headwears/scripts/build.py).

---

# Supplier & Blank Specs

- **Status:** **In Review** (`25` concepts across 3 C'est Beau decoration finishes — Track 4 of the 2026 Merch Drop, alongside Approved Tee `#65`, Approved Crewneck `#152`, and Ordered Mug `#19`)
- **Supplier:** **C'est Beau Corpo 2026** (Catalog p. 22 — Tuques / Headwears)[^cestbeau-catalog-2026]
- **Blank Garment:** **Ribbed Cuffed Tuque** (`1×1` rib knit cuff, local Québec decoration)
- **50-Unit Colour Split:** `25 Noir` (`#161719`) + `25 Charbon` (`#42464B`) — both stocked dark blanks → **`100% Identical Setup`** across all 50 units (zero thread/patch/label changeover fees!)
- **Quote Request Form:** <https://cestbeau.co/pages/soumission-merch> (`custom@cestbeau.co`)

---

# Creative & Brand Discipline (Hard Rules)

Every option in `merch/headwears/` (`01`–`25`) follows strict **Pure Brand & Québec Outdoor** discipline:

- **Zero Slogans / Zero Taglines:** Strictly NO `Think. Build. Launch.`, NO workshop taglines, NO city labels. Pure Tao mark, `Boostao` wordmark, origami glider, Laurentian peaks, pines, winter sun, and Québec moose motifs only.
- **Brand Wordmark Lock:** ALWAYS capital-`B` **`Boostao`** in official **`Outfit` (`Outfit-ExtraBold`)** — NEVER lowercase `boostao`, NEVER Helvetica fallback (`PANGOCAIRO_BACKEND=fc` + `validate_svg_brand_font()`).
- **Vertical Reading Lock:** Vertical `Boostao` (Option `23`) reads **top-to-bottom (`rotate(90)`)**.
- **Official Unmodified Tao Mark:** Imported directly from `merch/apparels/scripts/primitives.py` (`tao_filled` / `tao_outline`). Solid Tao body is always `TAO_BLUE` `#11AEED` (or `BLUEPRINT` `#092338` on Signal Blue tab `#22`) with `WHITE` glasses — NEVER cream/white solid Tao body.
- **Single-Fold Origami Glider:** Every paper plane uses `show_keel=False` (clean single fold stroke).
- **Manufacturability & Outlined PDFs:** Flat spot threads / woven colours only (zero gradients); `0` embedded fonts verified via `pdffonts` across all `merch/headwears/art/*.pdf` (heavy build folders `art/`, `mockups/`, `proofs/` remain `.gitignore`d while `web/` is tracked).

---

# Three Decoration Finishes (C'est Beau p. 22)

| Track | Finish | Options | Placement Zones | Overview Sheet |
|---|---|---|---|---|
| **Track 1** | **Direct Cuff Embroidery** (`Broderie`) | `01`–`10` (10 sets) | `cuff_center`, `cuff_left`, `cuff_back_center` (#10 dual) | [`track1-embroidery-overview.webp`](../../headwears/web/track1-embroidery-overview.webp) |
| **Track 2** | **Sewn Woven / Embroidered Patches** (`Merrow Edge`) | `11`–`19` (9 sets) | `cuff_center` (sits cleanly on top of rib knit with merrow border) | [`track2-patches-overview.webp`](../../headwears/web/track2-patches-overview.webp) |
| **Track 3** | **Fold-Over Woven Clip Tabs** (`Cuff Edge`) | `20`–`25` (6 sets) | `cuff_edge_left` (clamped over bottom edge of cuff) | [`track3-clip-tabs-overview.webp`](../../headwears/web/track3-clip-tabs-overview.webp) |

Full 25-concept contact sheet: [`all-headwears-overview.webp`](../../headwears/web/all-headwears-overview.webp).

---

# Complete 25-Concept Inventory

## Track 1 · Direct Cuff Embroidery (`01`–`10` · [`track1_embroidery.py`](../../headwears/scripts/track1_embroidery.py))

| # | Slug | Name | Zone | Spec / Highlights |
|---|---|---|---|---|
| `01` | `01-micro-tao-center-cuff` | Micro Tao Center Cuff | `cuff_center` | `1.15" × 1.15"` raw Tao (`TAO_BLUE` + `WHITE`), 2 threads |
| `02` | `02-bold-tao-center-cuff` | Bold Tao Center Cuff | `cuff_center` | `1.55" × 1.55"` confident raw Tao, 2 threads |
| `03` | `03-offset-tao-side-cuff` | Offset Tao Side Cuff | `cuff_left` | `1.20" × 1.20"` asymmetric wearer's-left cuff raw Tao, 2 threads |
| `04` | `04-outline-tao-line-stitch` | Outline Tao Line Stitch | `cuff_center` | `1.45" × 1.45"` 1-thread electric `TAO_BLUE` `tao_outline`, 1 thread |
| `05` | `05-boostao-wordmark-cuff` | Boostao Wordmark Cuff | `cuff_center` | `3.20" × 0.85"` pure `Boostao` (`CREAM` `Outfit-ExtraBold`), 1 thread |
| `06` | `06-boostao-flush-bar-cuff` | Boostao Flush Bar Cuff | `cuff_center` | `3.20" × 1.05"` `Boostao` (`CREAM`) + flush `TAO_BLUE` bar, 2 threads |
| `07` | `07-boostao-double-bar-cuff` | Boostao Double Bar Cuff | `cuff_center` | `3.20" × 1.15"` `Boostao` (`CREAM`) + paired `TAO_BLUE` & `GLOW` bars, 3 threads |
| `08` | `08-tao-boostao-lockup-cuff` | Tao + Boostao Lockup Cuff | `cuff_center` | `3.60" × 1.00"` horizontal `boostao_lockup`, 3 threads |
| `09` | `09-origami-glider-cuff` | Origami Glider Center Cuff | `cuff_center` | `1.80" × 1.15"` single-fold origami glider (`CREAM` + `TAO_BLUE`), zero text, 2 threads |
| `10` | `10-tao-front-boostao-back-cuff` | Micro Tao Front + Boostao Back Cuff | `cuff_center` + `cuff_back_center` | Winter sibling to Approved Crewneck `#152` (`1.20"` Tao front + `2.65"` `Boostao`/bar back), 3 threads |

## Track 2 · Sewn Woven / Embroidered Cuff Patches (`11`–`19` · [`track2_patches.py`](../../headwears/scripts/track2_patches.py))

| # | Slug | Name | Dimensions | Spec / Highlights |
|---|---|---|---|---|
| `11` | `11-arch65-portal-patch` | Arch-65 Portal Woven Patch | `1.75" × 2.10"` | Miniature woven tribute to Approved Tee `#65` (night arch, sun, twin peaks, pines, moose, glider) |
| `12` | `12-tao-square-patch-noir` | Tao Square Patch (Noir) | `1.65" × 1.65"` | Matte `#121110` square patch, `CREAM` merrow border, centered raw Tao |
| `13` | `13-tao-square-patch-navy` | Tao Square Patch (Blueprint Navy) | `1.65" × 1.65"` | Deep `#092338` square patch, `TAO_BLUE` merrow border + `CREAM` keyline, centered raw Tao |
| `14` | `14-boostao-rect-bar-patch` | Boostao Rectangular Bar Patch | `2.75" × 1.15"` | Horizontal `#121110` woven patch, `CREAM` border, `Boostao` + flush `TAO_BLUE` bar |
| `15` | `15-tao-boostao-badge-patch` | Tao + Boostao Horizontal Badge | `2.95" × 1.20"` | Horizontal `#092338` woven badge, `TAO_BLUE` merrow edge, official horizontal lockup |
| `16` | `16-laurentian-diamond-patch` | Laurentian Diamond Patch | `1.95" × 1.95"` | Rotated `#092338` diamond patch, `CREAM` merrow edge, twin peaks + pine + `TAO_BLUE` sun |
| `17` | `17-circular-alpine-moose-seal` | Circular Alpine Moose Seal | `1.90" × 1.90"` | Round `#121110` woven seal, `CREAM`/`TAO_BLUE` rings, mountain ridge + Québec moose + sun |
| `18` | `18-circular-tao-monogram-seal` | Circular Tao Monogram Seal | `1.80" × 1.80"` | Round `#092338` woven seal, `CREAM`/`TAO_BLUE` rings, centered raw Tao |
| `19` | `19-glider-flight-crest-patch` | Glider Flight Crest Patch | `2.25" × 1.35"` | Horizontal `#121110` woven patch, `CREAM` merrow border, 1-fold glider over two-peak ridgeline |

## Track 3 · Fold-Over Woven Clip Tabs (`20`–`25` · [`track3_clip_tabs.py`](../../headwears/scripts/track3_clip_tabs.py))

| # | Slug | Name | Dimensions | Spec / Highlights |
|---|---|---|---|---|
| `20` | `20-tao-clip-tab-dark` | Tao Square Clip Tab (Noir) | `1.05" × 1.05"` | Matte `#121110` fold-over cuff-edge tag, `TAO_BLUE` trim + centered raw Tao |
| `21` | `21-tao-clip-tab-cream` | Tao Square Clip Tab (Cream) | `1.05" × 1.05"` | `CREAM` `#F2EFE9` fold-over edge tag, dark woven border + centered raw Tao |
| `22` | `22-tao-clip-tab-signal` | Tao Signal Blue Clip Tab | `1.05" × 1.05"` | Electric `TAO_BLUE` `#11AEED` fold-over tag carrying `#092338` Blueprint Navy Tao (`WHITE` glasses) |
| `23` | `23-boostao-vertical-edge-tab` | Boostao Vertical Edge Tab | `0.78" × 1.65"` | Tall slim `#121110` fold-over tab with top-to-bottom (`+90°`) `Boostao` (`CREAM`) + vertical `TAO_BLUE` bar |
| `24` | `24-boostao-horizontal-edge-tab` | Boostao Horizontal Cuff Tab | `1.95" × 0.78"` | Sleek horizontal `#092338` fold-over edge label, centered `Boostao` (`CREAM`) + `TAO_BLUE` edge stripe |
| `25` | `25-glider-micro-clip-tab` | Glider Micro Clip Tab | `1.10" × 1.00"` | Stealth matte `#121110` fold-over tag with crisp `CREAM` + `TAO_BLUE` 1-fold glider, zero text |

---

# Related Concepts

- [Apparels — C'est Beau Corpo 2026](apparels.md) — Production-approved Tee `#65` and Crewneck `#152` (paired directly with Tuque `#10` & `#11`).
- [Coffee Mugs — 4imprint #C141681](mugs.md) — Ordered Option `#19` (`Alpine · Sun Clearing Moose`).
- [Brand Identity, Invariants & Creative Preferences](../concepts/brand-and-preferences.md) — Hard technical and brand-asset invariants shared across all merch tracks.
- [Build, New Batches & QA Playbook](../howto/build-and-qa.md) — Rebuild and zero-font PDF verification workflow (`python3 merch/headwears/scripts/build.py`).

---

[^cestbeau-catalog-2026]: C'est Beau Corpo 2026 wholesale/corporate catalog PDF (p. 22 Headwears / Tuques).
[^headwears-manifest]: Auto-generated 25-set headwears manifest (`merch/headwears/web/manifest.json`).

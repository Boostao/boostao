---
type: Project
title: Headwears — C'est Beau Corpo 2026 (Tuques)
description: Active winter headwear project with C'est Beau Corpo 2026: 50 ribbed cuffed tuque concepts on stocked Noir and Charbon blanks across Batch 1 (01–25) and Batch 2 · Team Feedback (26–50: Dark Tao blue-eye clip tabs, Rect 14 + Tao woven labels, Branded outdoor seals, and Offset #03/#08/#10 clean evolutions).
resource: https://boostao.ca/merch/headwears/
tags: [headwears, tuques, cest-beau, active, embroidery, patches, clip-tabs, dark-tao, moq-50]
status: stable
generated: { by: "okf-author/antigravity", at: "2026-11-30T18:10:00Z" }
sources:
  - id: cestbeau-catalog-2026
    resource: https://cdn.shopify.com/s/files/1/0496/9637/4939/files/CATALOGUE-cestbeau-corpo-2026.pdf
    title: C'est Beau Corpo 2026 Catalog PDF (p. 22 Headwears / Tuques)
    author: "team:boostao"
  - id: headwears-manifest
    resource: https://github.com/Boostao/boostao/blob/main/merch/headwears/web/manifest.json
    title: Generated 50-Set Headwears Manifest (merch/headwears/web/manifest.json)
    author: "team:boostao"
x-boostao-project-status: "in-review"
x-boostao-owner: "team:boostao"
---

Internal lookbook: [`merch/headwears/index.html`](../../headwears/index.html) (`https://boostao.ca/merch/headwears/`, manifest-driven, defaults to `Batch 2 · Team Feedback (25)`, unlisted `noindex, nofollow`).
Generated catalog metadata: [`merch/headwears/web/manifest.json`](../../headwears/web/manifest.json)[^headwears-manifest] and [`merch/headwears/web/manifest.js`](../../headwears/web/manifest.js).
Factory script: [`merch/headwears/scripts/build.py`](../../headwears/scripts/build.py) (supports mixed front/back `back_method` compositing and horizontal cuff clamping `<= 824px`).

---

# Supplier & Blank Specs

- **Status:** **RFQ Submitted / Candidate Locked (`#29 · Signal Dark Tao Tab Solo` on pure `Noir`)** (`50` concepts across Batch 1 `01`–`25` + Batch 2 · Team Feedback `26`–`50` — Track 4 of the 2026 Merch Drop, alongside Approved Tee `#65`, Approved Crewneck `#152`, and Ordered Mug `#19`)
- **Supplier:** **C'est Beau Corpo 2026** (Catalog p. 22 — Tuques / Headwears)[^cestbeau-catalog-2026]
- **Blank Garment:** **Ribbed Cuffed Tuque** (`1×1` rib knit cuff, local Québec decoration)
- **RFQ Colour & Spec Update (2026-12-04):** Converged on **50× pure `Noir`** (`#161719`) with **Option `#29` (`Woven Clip Tab · Cuff Edge`)** — high-density soft damask woven fold-over tab (`Signal Tao Blue #11AEED` ground + `Dark Charcoal #121110` Tao + matching Tao Blue top-stitching), preferred over square merrow-edge patches for its integrated retail feel and maximum contrast on Noir. *(Original `25 Noir + 25 Charbon` identical-setup split remains available if desired.)*
- **Quote Request Form:** <https://cestbeau.co/pages/soumission-merch> (`custom@cestbeau.co`)

---

# Team Feedback Findings (Driving Batch 2 · Options 26–50)

Following Batch 1 (`01`–`25`) review in Microsoft Teams, Bruno, Nic, and François converged on clear direction for Batch 2 (`26`–`50`):

1. **Nic's #1 Vote (`#22` + `#10`):** *"22 avec le fix sur dark tao avec genre boostao comme 10 en arriere ce serait mon vote"* → realized directly in **`#26`** (Signal Dark Tao clip tab front + Cream `Boostao`/bar embroidery back) plus 100% étiquette/dual-tab variants (`#27`, `#28`, `#30`, `#31`, `#33`).
2. **Dark Tao Blue-Eye Lock:** *"elle avec dark tao est vraiment nice, ca prendrait **dark tao blue eye** par contre"* → every Dark Tao (`#121110` Charcoal or `#092338` Blueprint Navy silhouette) in Batch 2 (`26`–`31`, `33`, `36`–`39`, `45`, `50`) uses **Tao Blue `#11AEED` eyes/glasses** — NEVER white eyes on Dark Tao.
3. **Étiquette / Woven Label Preference over Direct Knit Embroidery:** Bruno (*"j'aime mieux un étiquette, ça fuck moins ta tuque"*) — sewn woven clip tabs and woven labels/patches sit cleanly over chunky `1×1` ribbed knit without puckering or knit distortion.
4. **Rect `#14` + Tao & `#03` Offset Placement:** Nic (*"j'hais pas 14 non plus, mais j'aimerais ca avoir tao"* + *"il est plus décalé a droite sur 03 plutôt que centré"*) → Track 2B (`34`–`39`) merges `#14` with Tao / Dark Tao across center and wearer's-left (`cuff_left`) placements; Track 2D (`46`–`50`) brings `#03` offset placement to `#10` and `#08`.
5. **Unmistakable `Boostao` Branding on `#17` & `#11` Seals:** Nic (*"17 est belle aussi, mais on sait pas que c'Est boostao vraiment"*) → Track 2C (`40`–`45`) integrates crisp `Boostao` / Tao branding into circular Alpine Moose seals and Arch-65 patches.
6. **Option `#09` Standalone Glider Rejected:** Both Nic and François passed on the standalone paper-plane glider on tuques → **ZERO gliders** anywhere in Batch 2 (`26`–`50`).

---

# Creative & Brand Discipline (Hard Rules)

Every option in `merch/headwears/` (`01`–`50`) follows strict **Pure Brand & Québec Outdoor** discipline:

- **Zero Slogans / Zero Taglines:** Strictly NO `Think. Build. Launch.`, NO workshop taglines, NO city labels. Pure Tao mark, `Boostao` wordmark, Laurentian peaks, pines, winter sun, and Québec moose motifs only (zero standalone gliders in Batch 2).
- **Brand Wordmark Lock:** ALWAYS capital-`B` **`Boostao`** in official **`Outfit` (`Outfit-ExtraBold`)** — NEVER lowercase `boostao`, NEVER Helvetica fallback (`PANGOCAIRO_BACKEND=fc` + `validate_svg_brand_font()`).
- **Vertical Reading Lock:** Vertical `Boostao` (Option `23`) reads **top-to-bottom (`rotate(90)`)**.
- **Official Unmodified Tao Mark:** Imported directly from `merch/apparels/scripts/primitives.py` (`tao_filled` / `tao_outline`). Light-on-dark Tao uses `TAO_BLUE` `#11AEED` body + `WHITE` glasses; **Dark Tao** (`#121110` or `#092338` body on Signal Blue `#11AEED` or Cream `#F2EFE9` grounds) uses **`TAO_BLUE` `#11AEED` glasses/eyes** (Batch 2 standard).
- **Mixed Front/Back Finishes:** `build.py` supports `back_method` (`"embroidery"` | `"patch"` | `"clip_tab"`) independent of front `method`, rendering realistic knit-sink embroidery, merrow-edge woven patches, or fold-over cuff-edge clip tabs per side.
- **Manufacturability & Outlined PDFs:** Flat spot threads / woven colours only (zero gradients); `0` embedded fonts verified via `pdffonts` across all `merch/headwears/art/*.pdf` (heavy build folders `art/`, `mockups/`, `proofs/` remain `.gitignore`d while `web/` is tracked).

---

# Overview Contact Sheets & Tracks

| Batch / Track | Scope | Options | Overview Sheet |
|---|---|---|---|
| **All 50 Collection** | Complete Batch 1 + Batch 2 catalog | `01`–`50` (50 sets) | [`all-headwears-overview.webp`](../../headwears/web/all-headwears-overview.webp) |
| **Batch 2 · Team Feedback** | All 4 Team Feedback tracks combined | `26`–`50` (25 sets) | [`batch2-headwears-overview.webp`](../../headwears/web/batch2-headwears-overview.webp) |
| **Batch 2A · Dark Tao Tabs** | Signal/Cream/Noir clip tabs + mixed back combos | `26`–`33` (8 sets) | [`batch2-darktao-tabs-overview.webp`](../../headwears/web/batch2-darktao-tabs-overview.webp) |
| **Batch 2B · Rect 14 + Tao** | Sewn rectangular & square woven labels with Tao | `34`–`39` (6 sets) | [`batch2-rect-labels-overview.webp`](../../headwears/web/batch2-rect-labels-overview.webp) |
| **Batch 2C · Branded Seals** | `#17` Alpine Moose & `#11` Arch-65 branded with Boostao | `40`–`45` (6 sets) | [`batch2-branded-seals-overview.webp`](../../headwears/web/batch2-branded-seals-overview.webp) |
| **Batch 2D · Offset Clean** | `#03` / `#08` / `#10` offset embroidery & étiquette editions | `46`–`50` (5 sets) | [`batch2-offset-clean-overview.webp`](../../headwears/web/batch2-offset-clean-overview.webp) |
| **Batch 1 · Initial** | Full Batch 1 exploration (Tracks 1–3) | `01`–`25` (25 sets) | [`batch1-headwears-overview.webp`](../../headwears/web/batch1-headwears-overview.webp) |
| **Track 1 (B1)** | Direct Cuff Embroidery (`Broderie`) | `01`–`10` (10 sets) | [`track1-embroidery-overview.webp`](../../headwears/web/track1-embroidery-overview.webp) |
| **Track 2 (B1)** | Sewn Woven / Embroidered Patches (`Merrow Edge`) | `11`–`19` (9 sets) | [`track2-patches-overview.webp`](../../headwears/web/track2-patches-overview.webp) |
| **Track 3 (B1)** | Fold-Over Woven Clip Tabs (`Cuff Edge`) | `20`–`25` (6 sets) | [`track3-clip-tabs-overview.webp`](../../headwears/web/track3-clip-tabs-overview.webp) |

---

# Batch 2 · Team Feedback Inventory (`26`–`50`)

## Batch 2A · Dark Tao Clip Tabs + Back Boostao Combos (`26`–`33` · [`batch2_darktao_tabs.py`](../../headwears/scripts/batch2_darktao_tabs.py))

| # | Slug | Name | Front / Back Finish | Spec / Highlights |
|---|---|---|---|---|
| `26` | `26-signal-dark-tao-tab-back-bar` | Signal Dark Tao Tab + Back Boostao Bar | `clip_tab` + `embroidery` | **Nic's #1 vote:** `1.05"` Signal Blue clip tab (`#121110` Tao + `#11AEED` blue eyes) + `2.65"` back Cream `Boostao`/bar |
| `27` | `27-signal-dark-tao-tab-back-label` | Signal Dark Tao Tab + Back Woven Label | `clip_tab` + `patch` | **100% étiquette hybrid:** Signal Dark Tao clip tab + `2.65" × 0.92"` matte Noir sewn woven back label (`Boostao`/bar) |
| `28` | `28-navy-dark-tao-tab-back-tab` | Navy Dark Tao Tab + Back Edge Tab | `clip_tab` + `clip_tab` | Signal Blue front clip tab (`#092338` Navy Tao + `#11AEED` blue eyes) + `1.95"` Navy `cuff_edge_center` back edge tab |
| `29` | `29-signal-dark-tao-tab-solo` | Signal Dark Tao Tab (Blue Eyes · Solo) | `clip_tab` (clean back) | Pure fixed `#22` solo: `1.05"` Signal Blue clip tab with `#121110` Dark Tao + `#11AEED` blue eyes |
| `30` | `30-signal-dark-tao-bold-back-clean` | Bold Dark Tao Tab + Clean Back Boostao | `clip_tab` + `embroidery` | Bolder `1.22"` Signal Dark Tao clip tab + pure `2.55"` Cream `Boostao` wordmark embroidered on back (no bar) |
| `31` | `31-cream-dark-tao-tab-back-bar` | Cream Dark Tao Tab + Back Boostao Bar | `clip_tab` + `embroidery` | High-contrast `1.05"` Cream clip tab (`#121110` Tao + electric `#11AEED` blue eyes) + back `Boostao`/bar |
| `32` | `32-noir-tao-tab-back-label` | Noir Tao Clip Tab (#20) + Back Label | `clip_tab` + `patch` | Evolution of `#20`: matte Noir clip tab (`TAO_BLUE` Tao + `WHITE` glasses) + matte Noir back woven label |
| `33` | `33-framed-signal-dark-tao-dual-tabs` | Framed Signal Dark Tao + Back Noir Tab | `clip_tab` + `clip_tab` | `1.10" × 1.12"` Noir-framed Signal Dark Tao clip tab + `1.85"` matte Noir back `cuff_edge_center` edge tab |

## Batch 2B · Rect 14 + Tao Woven Labels (`34`–`39` · [`batch2_rect_labels.py`](../../headwears/scripts/batch2_rect_labels.py))

| # | Slug | Name | Zone & Size | Spec / Highlights |
|---|---|---|---|---|
| `34` | `34-rect14-tao-lockup-center` | Rect 14 + Tao Lockup Label (Center) | `cuff_center` · `2.95" × 1.15"` | Direct `#14` upgrade with `TAO_BLUE` Tao (`WHITE` glasses) beside `CREAM` `Boostao` + flush `TAO_BLUE` bar |
| `35` | `35-rect14-tao-lockup-offset` | Rect 14 + Tao Lockup Label (Offset Side) | `cuff_left` · `2.65" × 1.05"` | Compact asymmetric wearer's-left woven label merging `#14` + `#08` + `#03` |
| `36` | `36-rect14-dark-tao-split-center` | Rect 14 Dark Tao Signal Split (Center) | `cuff_center` · `2.95" × 1.12"` | Two-panel woven étiquette: Signal Blue left square (`#121110` Dark Tao + `#11AEED` blue eyes) + matte Noir `Boostao` |
| `37` | `37-rect14-dark-tao-split-offset` | Rect 14 Dark Tao Split (Offset Side) | `cuff_left` · `2.55" × 0.98"` | Compact asymmetric wearer's-left two-panel Signal Dark Tao (`#11AEED` blue eyes) + matte Noir `Boostao` |
| `38` | `38-rect14-cream-dark-tao-label` | Rect 14 Cream Ground + Dark Tao | `cuff_center` · `2.85" × 1.10"` | Sunlit Cream woven twill label, `#121110` stitched border, Dark Tao (`#11AEED` blue eyes) + `#121110` `Boostao`/bar |
| `39` | `39-signal-dark-tao-patch-back-label` | Signal Dark Tao Square Patch + Back Label | `cuff_left` + `cuff_back_center` | `1.48"` Signal Blue square sewn patch (`#121110` Dark Tao + `#11AEED` blue eyes) + `2.65"` matte Noir back woven label |

## Batch 2C · Branded Outdoor Seals & Patches (`40`–`45` · [`batch2_branded_seals.py`](../../headwears/scripts/batch2_branded_seals.py))

| # | Slug | Name | Zone & Size | Spec / Highlights |
|---|---|---|---|---|
| `40` | `40-alpine-moose-boostao-seal-noir` | Circular Alpine Moose + Boostao Seal (Noir) | `cuff_center` · `2.05" × 2.05"` | Direct `#17` upgrade on matte `#121110` disc: Laurentian peaks + Québec moose + sun above bold `CREAM` `Boostao` |
| `41` | `41-alpine-moose-boostao-seal-navy` | Circular Alpine Moose + Boostao Seal (Navy) | `cuff_center` · `2.05" × 2.05"` | Deep `#092338` Blueprint Navy disc, alpine moose + sun, `TAO_BLUE` horizon divider + bold `CREAM` `Boostao` |
| `42` | `42-alpine-moose-tao-crest-seal` | Circular Alpine Moose + Tao Crest Seal | `cuff_center` · `2.05" × 2.05"` | Matte `#121110` disc with peaks + moose upper hemisphere above mini official `TAO_BLUE` Tao + `CREAM` `Boostao` lockup |
| `43` | `43-alpine-seal-front-boostao-back` | Alpine Moose Seal (#17) + Back Boostao Label | `cuff_center` + `cuff_back_center` | Uncluttered `1.90"` `#17` circular alpine moose seal front + `2.55" × 0.88"` matte Noir `Boostao`/bar woven back label |
| `44` | `44-arch65-branded-boostao-patch` | Arch-65 Branded Boostao Portal Patch | `cuff_center` · `1.85" × 2.18"` | Vertical `#65` alpine/pines/moose/sun arch patch grounded on a matte `#121110` nameplate carrying `CREAM` `Boostao` |
| `45` | `45-dark-tao-peaks-split-seal` | Circular Dark Tao & Peaks Split Seal | `cuff_center` · `2.00" × 2.00"` | Upper matte `#121110` peaks + sun, lower Signal Blue `#11AEED` half carrying `#121110` Dark Tao (`#11AEED` eyes) + `Boostao` |

## Batch 2D · Offset `#03`/`#08`/`#10` Clean Evolutions (`46`–`50` · [`batch2_offset_clean.py`](../../headwears/scripts/batch2_offset_clean.py))

| # | Slug | Name | Finish & Zone | Spec / Highlights |
|---|---|---|---|---|
| `46` | `46-offset-tao-front-boostao-back` | Offset Tao Front (#03) + Boostao Back (#10) | `embroidery` · `cuff_left` + back | Exact merge Nic asked for: `1.20"` raw Tao offset on wearer's left + `2.65"` `CREAM` `Boostao`/bar back embroidery |
| `47` | `47-offset-tao-patch-boostao-back` | Offset Tao Micro Patch + Back Boostao Label | `patch` · `cuff_left` + back | Bruno's 100% étiquette edition of `#46`: `1.38"` matte Noir Tao square patch + `2.65"` matte Noir `Boostao`/bar back label |
| `48` | `48-offset-tao-boostao-lockup` | Offset Tao + Boostao Lockup (#08 × #03) | `embroidery` · `cuff_left` | `3.00" × 0.86"` official horizontal `boostao_lockup` embroidered off-center on wearer's left, clean back |
| `49` | `49-lockup08-slim-noir-label` | Lockup #08 Slim Woven Label (Center) | `patch` · `cuff_center` | Bruno's étiquette edition of `#08`: `3.20" × 1.02"` matte `#121110` slim label with fine `TAO_BLUE` border + centered lockup |
| `50` | `50-offset-signal-dark-tao-patch` | Offset Signal Dark Tao Mini Badge | `patch` · `cuff_left` | Solo `1.32"` Signal Blue square sewn patch (`#121110` merrow + Dark Charcoal Tao & `#11AEED` blue eyes), clean back |

---

# Batch 1 · Initial 25-Concept Inventory (`01`–`25`)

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
[^headwears-manifest]: Auto-generated 50-set headwears manifest (`merch/headwears/web/manifest.json`).

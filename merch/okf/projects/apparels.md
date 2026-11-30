---
type: Project
title: Apparels — C'est Beau Corpo 2026
description: Active apparel project with C'est Beau Corpo 2026, 50-unit MOQ tracks, Production-Approved selections (#65 Tee & #152 Crewneck), setup distinctions, and full 152-set inventory across Batches 1–8.
resource: https://boostao.ca/merch/apparels/
tags: [apparels, cest-beau, active, approved, embroidery, screenprint, moq-50]
status: stable
generated: { by: "okf-author/antigravity", at: "2026-11-30T01:35:00Z" }
updated: "2026-11-30T17:20:00Z"
sources:
  - id: cestbeau-catalog-2026
    resource: https://cdn.shopify.com/s/files/1/0496/9637/4939/files/CATALOGUE-cestbeau-corpo-2026.pdf
    title: C'est Beau Corpo 2026 Catalog PDF
    author: "team:boostao"
  - id: cestbeau-faq
    resource: https://cestbeau.co/pages/faq
    title: C'est Beau Corpo FAQ
    author: "team:boostao"
  - id: apparels-manifest
    resource: https://github.com/Boostao/boostao/blob/main/merch/apparels/web/manifest.json
    title: Generated 152-Set Apparel Manifest (merch/apparels/web/manifest.json)
    author: "human:bruno"
x-boostao-project-status: "production-approved"
x-boostao-owner: "team:boostao"
---

Internal lookbook: [`merch/apparels/index.html`](../../apparels/index.html) (`https://boostao.ca/merch/apparels/`, manifest-driven, unlisted `noindex, nofollow`).
Production-approved filter view: `merch/apparels/?filter=approved` (`approved-production-overview.webp`).
Generated catalog metadata: [`merch/apparels/web/manifest.json`](../../apparels/web/manifest.json)[^apparels-manifest] and [`merch/apparels/web/manifest.js`](../../apparels/web/manifest.js).

---

# Production-Approved Selections (Locked)

Two apparel sets are officially **Approved for Production Run** with C'est Beau Corpo 2026 (both flagged `approved: true`, `approved_label: "APPROVED · PRODUCTION"` in `manifest.json` / `manifest.js` and showcased on [`merch/index.html`](../../index.html)):

| Track | Option | Name | Blank & Split | Method | Artwork Summary |
|---|---|---|---|---|---|
| **T-Shirt** | **`#65`** (`65-noir-cropped-arch-window`) | **Noir Cropped Arch Window** | Oversized 190 GSM Tee (`50× Noir`, stocked) | Sérigraphie · 2 Col (`Sunlit Cream` + `Tao Blue`) | `1.65"` raw Tao left chest + `8.40" × 11.20"` vertical arch window (sun, single-fold glider, twin peaks, pines, moose) + `+90°` top-to-bottom `Boostao` (`Outfit-ExtraBold`) |
| **Crewneck** | **`#152`** (`152-micro-tao-pocket-crew`) | **Micro Tao Pocket Crew** | Heavyweight Crewneck (`25 Bleu Marin` + `25 Noir`, stocked, 100% Identical Setup) | Broderie · 3 Threads (`Tao Blue`, `White`, `Sunlit Cream`) | Exact `#142` front (`1.35" × 1.35"` left-chest micro Tao) + exact `#09` back neck (`2.90" × 0.72"` `Boostao` in `Cream` `Outfit-ExtraBold` + optically flush `Tao Blue` datum bar) |

---

# Supplier & Quote Links

- **Status:** **Production-Approved (`#65` Tee & `#152` Crewneck)** (`152` total sets across Batches 1–8; Batch 8 = Production Crewneck `#152`; Batch 7 = 40-set Finalist Refinements `109`–`148`; Batch 6 = 40-set expansion `67`–`106`; Batch 5 = Nic's Noir `64`–`66`, Title-Case `107`–`108` & Rect-116 refinements `149`–`151`; Batch 4 = Team Convergence `40`–`63`; Batch 3 = Nic's 7-piece capsule `33`–`39` in [`nic-brief.html`](../../apparels/nic-brief.html))
- **Supplier:** **C'est Beau Corpo 2026** — 100% GOTS-certified organic cotton, knitted/cut/sewn in Canada, decorated locally in Québec[^cestbeau-catalog-2026]
- **Catalog PDF:** <https://cdn.shopify.com/s/files/1/0496/9637/4939/files/CATALOGUE-cestbeau-corpo-2026.pdf>
- **FAQ:** <https://cestbeau.co/pages/faq>[^cestbeau-faq]
- **Quote Request Form:** <https://cestbeau.co/pages/soumission-merch>
- **Email:** `custom@cestbeau.co`

---

# 50-Unit MOQ (`25 + 25` Colour Split Tracks)

Batches 1–2 are structured around two `50`-unit MOQ tracks (contributors are welcome to explore additional C'est Beau Corpo 2026 blanks/colours in new batches — see [Open Creative Sandbox](../concepts/brand-and-preferences.md#4-open-creative-sandbox-for-nic-and-any-teammate)):

| Track | Blank Garment | 50-Unit Split | Supported Methods | Why This Split |
|---|---|---|---|---|
| **Track A (`tee`)** | **Oversized 190 GSM Tee** (100% GOTS organic cotton, Made in Canada) | `25 Naturel` (`#ECE5D5`, light) + `25 Gris Charbon` (`#3B3E41`, dark) | Broderie & Sérigraphie (190 GSM handles satin stitch cleanly without puckering, catalog p. 29[^cestbeau-catalog-2026]) | Light + dark wardrobe versatility; works with identical Tao Blue + White setup OR 1-ink swap |
| **Track B (`crew`)** | **Heavyweight Crewneck / Ouaté** (Made in Québec/Canada) | `25 Bleu Marin` (`#11223E`, dark) + `25 Noir` (`#18191C`, dark) | Broderie & Sérigraphie | Both blanks are dark → **100% Identical Thread / Ink Setup** across all 50 units (zero changeover fees) |

---

# Production Setup Distinction

- **`100% Identical Setup` (`setup_same: True`):** Uses the exact same thread or ink colours on both garments in the `25+25` split — zero colour changeover or wash-up fee. Generates `<slug>-front.pdf` and `<slug>-back.pdf`.
- **`Same Screens · 1-Ink Swap` (`setup_same: False`):** Used on light+dark Oversized Tees where structural linework switches from dark (`Blueprint Navy #092338` or `Charcoal #121110` on Naturel) to light (`Sunlit Cream #F2EFE9` on Gris Charbon) while `Tao Blue #11AEED` stays identical. Same screens, minor wash-up fee. Generates `<slug>-{front,back}-{light,dark}.pdf`.

---

# Complete 152-Set Inventory (Batches 1–8)

## Batch 1 · Core Collection Polished (`01`–`08` · [`batch1_fixed.py`](../../apparels/scripts/batch1_fixed.py))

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

## Batch 2 · Minimal & Pocket Crests (`09`–`14` · [`batch2_minimal_crests.py`](../../apparels/scripts/batch2_minimal_crests.py))

| # | Slug | Name | Track | Method | Setup |
|---|---|---|---|---|---|
| `09` | `09-tao-pocket-crew` | Tao Pocket Crew | Crew | Broderie · 3 Threads | 100% Identical Setup |
| `10` | `10-stacked-micro-crest` | Stacked Micro Crest | Tee | Broderie · 2 Threads | 100% Identical Setup |
| `11` | `11-glider-pocket-crest` | Glider Pocket Crest | Crew | Broderie · 3 Threads | 100% Identical Setup |
| `12` | `12-tao-line-stitch` | Tao Line Stitch | Tee | Broderie · 1 Thread | 100% Identical Setup |
| `13` | `13-flush-bar-pocket` | Flush Bar Pocket | Crew | Broderie · 4 Threads | 100% Identical Setup |
| `14` | `14-center-collar-tao` | Center Collar Tao | Tee | Broderie · 2 Threads | 100% Identical Setup |

## Batch 2 · Alpine & Québec Editions (`15`–`20` · [`batch2_alpine_quebec.py`](../../apparels/scripts/batch2_alpine_quebec.py))

| # | Slug | Name | Track | Method | Setup |
|---|---|---|---|---|---|
| `15` | `15-frameless-laurentian-tee` | Frameless Laurentian Tee | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `16` | `16-alpine-arch-crest` | Alpine Arch Crest | Crew | Sérigraphie · 2 Col | 100% Identical Setup |
| `17` | `17-moose-clearing-chest` | Moose Clearing Chest | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `18` | `18-ridgeline-panorama` | Ridgeline Panorama | Crew | Sérigraphie · 2 Col | 100% Identical Setup |
| `19` | `19-alpine-micro-crest` | Alpine Micro Crest | Tee | Broderie · 2 Threads | 100% Identical Setup |
| `20` | `20-winter-sun-moose-crew` | Winter Sun Moose Crew | Crew | Broderie · 2 Threads | 100% Identical Setup |

## Batch 2 · Glider & Studio Lockups (`21`–`26` · [`batch2_glider_studio.py`](../../apparels/scripts/batch2_glider_studio.py))

| # | Slug | Name | Track | Method | Setup |
|---|---|---|---|---|---|
| `21` | `21-glider-flight-loop` | Glider Flight Loop | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `22` | `22-studio-center-clean` | Studio Center Clean | Crew | Broderie · 2 Threads | 100% Identical Setup |
| `23` | `23-tao-signal-stack` | Tao Signal Stack | Tee | Sérigraphie · 2 Col | 100% Identical Setup |
| `24` | `24-origami-hero-back` | Origami Hero Back | Crew | Sérigraphie · 2 Col | 100% Identical Setup |
| `25` | `25-horizon-glider-chest` | Horizon Glider Chest | Tee | Broderie · 2 Threads | 100% Identical Setup |
| `26` | `26-stealth-glider-crew` | Stealth Glider Crew | Crew | Broderie · 3 Threads | 100% Identical Setup |

## Batch 2 · Architectural & Graphic (`27`–`32` · [`batch2_architectural_graphic.py`](../../apparels/scripts/batch2_architectural_graphic.py))

| # | Slug | Name | Track | Method | Setup |
|---|---|---|---|---|---|
| `27` | `27-five-icons-minimal` | Five Icons Minimal | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `28` | `28-tao-core-minimal` | Tao Core Minimal | Crew | Sérigraphie · 2 Col | 100% Identical Setup |
| `29` | `29-tao-optical-grid` | Tao Optical Grid | Tee | Sérigraphie · 2 Col | 100% Identical Setup |
| `30` | `30-blueprint-compass-crew` | Blueprint Compass | Crew | Sérigraphie · 2 Col | 100% Identical Setup |
| `31` | `31-monogram-frame-tee` | Monogram Frame | Tee | Sérigraphie · 2 Col | Same Screens · 1-Ink Swap |
| `32` | `32-bauhaus-signal-crew` | Bauhaus Signal | Crew | Sérigraphie · 2 Col | 100% Identical Setup |

## Batch 3 · Nic's Finalized Capsule (`33`–`39` · [`batch3_nic_capsule.py`](../../apparels/scripts/batch3_nic_capsule.py))

Dedicated colleagues brief: [`merch/apparels/nic-brief.html`](../../apparels/nic-brief.html) & [`merch/apparels/NIC-PROPOSAL-BRIEF.md`](../../apparels/NIC-PROPOSAL-BRIEF.md). Focused 7-piece capsule on stocked `Noir`, `Blanc`, and `Bleu Marin` blanks plus 1 `Bleu Signal` wildcard:

| # | Slug | Name | Lane | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `33` | `33-laurentian-editorial-tee` | Laurentian Editorial | Back-Hero Tee | `50× Noir` (Stocked) | Sérigraphie · 3 Col | Noir Stocked Setup |
| `34` | `34-cream-stacked-monument-tee` | Cream Stacked Monument | Back-Hero Tee | `50× Noir` (Stocked) | Sérigraphie · 2 Col | Noir 2-Ink Setup |
| `35` | `35-signal-giant-black-tao-tee` | Signal Giant Black Tao | Back-Hero Tee | `50× Bleu Signal` (Confirm Dye) | Sérigraphie · 1 Col | 1-Ink Pure Signal |
| `36` | `36-cream-offset-boostao-front` | Cream Offset Boostao Front | Front-Hero Tee | `50× Noir` (Stocked) | Sérigraphie · 2 Col | Front-Only 2-Ink |
| `37` | `37-cream-sun-spruces-front` | Cream Sun & Spruces Front | Front-Hero Tee | `50× Noir` (Stocked) | Sérigraphie · 2 Col | Front-Only 2-Ink Knockout |
| `38` | `38-blanc-midnight-window-front` | Blanc Midnight Window Front | Front-Hero Tee | `50× Blanc` (Stocked) | Sérigraphie · 2 Col | Front-Only 2-Ink Blanc |
| `39` | `39-blueprint-clean-crewneck` | Blueprint Clean Crewneck | Clean Crewneck | `50× Bleu Marin` (Stocked) | Broderie · 3 Col | Front-Only Embroidery |

## Batch 4 · Team Convergence (`40`–`63`)

Built directly from Bruno, Nic, and François's Teams feedback: clean executive-casual **`Bleu Marin` Heavyweight Crewnecks** (`40`–`45`), bold **`Noir` Oversized 190 GSM Tees** across `THINK. BUILD. LAUNCH.` typography (`46`–`51`), Laurentian & Alpine zero-city-label editions (`52`–`57`), and bold statement/geometric graphics (`58`–`63`). Overview sheet: [`batch4-overview.webp`](../../apparels/web/batch4-overview.webp).

### Track 1 · Bleu Marin Crewnecks (`40`–`45` · [`batch4_navy_crewnecks.py`](../../apparels/scripts/batch4_navy_crewnecks.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `40` | `40-navy-studio-center-tao` | Navy Studio Center Tao | `minimal` | `50× Bleu Marin` | Broderie · 3 Threads | 50× Bleu Marin Setup |
| `41` | `41-navy-double-bar-tao` | Navy Double Bar Tao | `minimal` | `50× Bleu Marin` | Broderie · 4 Threads | 50× Bleu Marin Setup |
| `42` | `42-navy-center-wordmark-tao` | Navy Center Wordmark Tao | `minimal` | `50× Bleu Marin` | Broderie · 3 Threads | 50× Bleu Marin Setup |
| `43` | `43-navy-pocket-tao-tbl-neck` | Navy Pocket Tao & TBL Neck | `tbl` | `50× Bleu Marin` | Broderie · 3 Threads | 50× Bleu Marin Setup |
| `44` | `44-navy-stacked-chest-clean` | Navy Stacked Chest Clean | `minimal` | `50× Bleu Marin` | Broderie · 3 Threads | Front-Only Embroidery |
| `45` | `45-navy-left-crest-outline-tao` | Navy Left Crest Outline Tao | `minimal` | `50× Bleu Marin` | Broderie · 4 Threads | 50× Bleu Marin Setup |

### Track 2 · Noir THINK. BUILD. LAUNCH. Tees (`46`–`51` · [`batch4_noir_tbl.py`](../../apparels/scripts/batch4_noir_tbl.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `46` | `46-noir-tbl-pure-type` | Noir TBL Pure Type | `tbl` | `50× Noir` | Sérigraphie · 2 Col | Noir 2-Ink Pure |
| `47` | `47-noir-tbl-tao-hero` | Noir TBL + Raw Tao | `tbl` | `50× Noir` | Sérigraphie · 3 Col | Noir 3-Ink Crisp |
| `48` | `48-noir-tbl-glider-arc` | Noir TBL Glider Arc | `tbl` | `50× Noir` | Sérigraphie · 2 Col | Noir 2-Ink Dynamic |
| `49` | `49-noir-tbl-horizontal-band` | Noir TBL Shoulder Band | `tbl` | `50× Noir` | Sérigraphie · 2 Col | Noir 2-Ink Editorial |
| `50` | `50-noir-tbl-five-icons` | Noir Five Icons × TBL | `tbl` | `50× Noir` | Sérigraphie · 2 Col | 3-Partner Synthesis |
| `51` | `51-noir-tbl-front-hero` | Noir TBL Front Hero | `tbl` | `50× Noir` | Sérigraphie · 2 Col | Front-Only 2-Ink |

### Track 3 · Noir Laurentian & Alpine Tees (`52`–`57` · [`batch4_noir_laurentian.py`](../../apparels/scripts/batch4_noir_laurentian.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `52` | `52-noir-laurentian-33-clean` | Noir Laurentian Editorial | `alpine` | `50× Noir` | Sérigraphie · 3 Col | Noir Stocked · 3-Ink |
| `53` | `53-noir-laurentian-tbl-back` | Noir Alpine Manifesto | `alpine` | `50× Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `54` | `54-noir-alpine-sun-arch` | Noir Alpine Sun Arch | `alpine` | `50× Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `55` | `55-noir-winter-sun-peak` | Noir Winter Sun Peak | `alpine` | `50× Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `56` | `56-noir-alpine-hatched-back` | Noir Hatched Alpine | `alpine` | `50× Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `57` | `57-noir-laurentian-chest-hero` | Noir Laurentian Chest Hero | `alpine` | `50× Noir` | Sérigraphie · 3 Col | Front-Hero + Back-Neck Tao |

### Track 4 · Noir Bold Statement & Geometric Tees (`58`–`63` · [`batch4_noir_bold.py`](../../apparels/scripts/batch4_noir_bold.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `58` | `58-noir-gros-boostao-front` | Gros BOOSTAO Front | `glider` | `50× Noir` | Sérigraphie · 2 Col | Noir 2-Ink Setup |
| `59` | `59-noir-gros-boostao-back` | Gros BOOSTAO Back | `glider` | `50× Noir` | Sérigraphie · 2 Col | Noir 2-Ink Setup |
| `60` | `60-noir-five-icons-noir` | Five Icons Noir | `architectural` | `50× Noir` | Sérigraphie · 2 Col | Noir 2-Ink Setup |
| `61` | `61-noir-giant-tao-back` | Monumental Raw Tao | `minimal` | `50× Noir` | Sérigraphie · 3 Col | Noir 3-Ink Setup |
| `62` | `62-noir-offset-boostao-glider` | Offset Boostao Glider | `glider` | `50× Noir` | Sérigraphie · 2 Col | Noir 2-Ink Setup |
| `63` | `63-noir-glider-tbl-back` | Origami Glider · TBL | `glider` | `50× Noir` | Sérigraphie · 2 Col | Noir 2-Ink Setup |

## Batch 5 · Nic's Noir Streetwear (`64`–`66`, `107`–`108`, `149`–`151` · [`batch5_nic_iterations.py`](../../apparels/scripts/batch5_nic_iterations.py))

Featured in [`nic-brief.html`](../../apparels/nic-brief.html) (15 Finalists):

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `64` | `64-noir-tbl-centered-glider` | Noir TBL Centered + Glider | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Centered |
| `65` | `65-noir-cropped-arch-window` | **Noir Cropped Arch Window (★ APPROVED · PRODUCTION)** | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Arch |
| `66` | `66-noir-cropped-tao-window` | Noir Cropped Tao Window | `architectural` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Poster |
| `107` | `107-noir-tbl-64-titlecase` | Noir TBL 64 · Title Case | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Title Case |
| `108` | `108-noir-poster-94-titlecase` | Noir Poster 94 · Title Case | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Poster |
| `149` | `149-rect116-shared-blue-wall` | Rect 116 · Shared Blue Wall | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Rect |
| `150` | `150-rect116-no-bar-cream` | Rect 116 · Clean No-Bar | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Rect |
| `151` | `151-rect116-no-bar-blue` | Rect 116 · Tao Blue Boostao | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Rect |

## Batch 6 · Complete Expansion (`67`–`106`)

40-set expansion directly answering Bruno & Nic's Teams feedback: refined Option 65 vertical/arch portals with zero mountain/pine-trunk crossings (`67`–`74`), razor-clipped cropped Tao architectural windows (`75`–`82`), clean Québec outdoor/alpine editorial tees (`83`–`90`), refined Option 64 & lowercase `THINK. BUILD. LAUNCH.` conference tees with single-fold `show_keel=False` gliders (`91`–`98`), and ultra-clean `Bleu Marin` front-only crewnecks + minimal `Noir` tees (`99`–`106`). Overview sheet: [`batch6-overview.webp`](../../apparels/web/batch6-overview.webp).

### Track 1 · Arch & Vertical Windows (`67`–`74` · [`batch6_arch_vertical.py`](../../apparels/scripts/batch6_arch_vertical.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `67` | `67-arch-65-refined-caps` | Arch 65 Refined · CAPS | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Arch |
| `68` | `68-arch-window-lowercase` | Arch Window · Lowercase | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Arch |
| `69` | `69-arch-window-titlecase` | Arch Window · Title Case | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Arch |
| `70` | `70-merrell-night-lowercase` | Merrell Night · Lowercase | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Rect |
| `71` | `71-arch-hatched-peaks` | Arch Hatched Peaks · Title Case | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Hatch |
| `72` | `72-rect-snowcap-vertical` | Chamfered Snowcap · CAPS | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Sépaq |
| `73` | `73-arch-layered-ridges` | Arch Layered Ridges · Lowercase | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Ridges |
| `74` | `74-tall-sky-horizon-arch` | Tall Sky Horizon · Title Case | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Portal |

### Track 2 · Cropped Tao Windows (`75`–`82` · [`batch6_tao_windows.py`](../../apparels/scripts/batch6_tao_windows.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `75` | `75-tao-window-lowercase` | Tao Window Lowercase | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Window |
| `76` | `76-tao-window-titlecase` | Tao Window Titlecase | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Window |
| `77` | `77-tao-window-vertical-lower` | Tao Window Vertical Lower | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Vertical |
| `78` | `78-tao-arch-portal` | Tao Arch Portal | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Arch |
| `79` | `79-tao-side-peek-window` | Tao Side-Peek Window | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Peek |
| `80` | `80-tao-two-pane-glider` | Tao Two-Pane Glider | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink 2-Pane |
| `81` | `81-tao-circle-aperture` | Tao Circle Aperture | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Aperture |
| `82` | `82-tao-double-frame-lower` | Tao Double-Frame Lower | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Gallery |

### Track 3 · Outdoor & Alpine Editorial (`83`–`90` · [`batch6_outdoor_alpine.py`](../../apparels/scripts/batch6_outdoor_alpine.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `83` | `83-patagonia-patch-lower` | Patagonia Patch Lowercase | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `84` | `84-alpine-circle-crest` | Alpine Circle Crest | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `85` | `85-open-laurentian-lower` | Open Laurentian Lowercase | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `86` | `86-crescent-nocturne-alpine` | Crescent Nocturne Alpine | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `87` | `87-minimal-ridgeline-lower` | Minimal Ridgeline Lowercase | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `88` | `88-diamond-trail-crest` | Diamond Trail Crest | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `89` | `89-tall-poster-stamp-tao` | Tall Poster Stamp Tao | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `90` | `90-moose-horizon-band-lower` | Moose Horizon Band Lowercase | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |

### Track 4 · Conference THINK. BUILD. LAUNCH. (`91`–`98` · [`batch6_conference_tbl.py`](../../apparels/scripts/batch6_conference_tbl.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `91` | `91-conf-64-refined-glider` | Conf 64 Refined Glider | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Conf |
| `92` | `92-lowercase-tbl-glider` | Lowercase TBL + Glider | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Lower |
| `93` | `93-vertical-boostao-tbl` | Vertical boostao · TBL | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Spine |
| `94` | `94-framed-conf-poster-tbl` | Framed Conf Poster · TBL | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Poster |
| `95` | `95-alpine-crown-tbl` | Alpine Crown · TBL | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Alpine |
| `96` | `96-gros-lowercase-boostao-tbl` | Gros Lowercase boostao | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Gros |
| `97` | `97-monumental-tao-tbl` | Monumental Tao · TBL | `tbl` | `50 Noir` | Sérigraphie · 3 Col | Noir 3-Ink Icon |
| `98` | `98-stepped-diagonal-tbl` | Stepped Diagonal · TBL | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Swiss |

### Track 5 · Clean Minimal Crests & Crewnecks (`99`–`106` · [`batch6_clean_minimal.py`](../../apparels/scripts/batch6_clean_minimal.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `99` | `99-navy-crew-lower-center` | Navy Crew Lower Center | `minimal` | `50 Bleu Marin` | Broderie · 2 Threads | Front-Only Embroidery |
| `100` | `100-navy-crew-tao-lower-center` | Navy Crew Tao Lower Center | `minimal` | `50 Bleu Marin` | Broderie · 3 Threads | Front-Only Embroidery |
| `101` | `101-navy-crew-lower-doublebar` | Navy Crew Lower Double Bar | `minimal` | `50 Bleu Marin` | Broderie · 3 Threads | Front-Only Embroidery |
| `102` | `102-navy-crew-raw-tao-only` | Navy Crew Raw Tao Only | `minimal` | `50 Bleu Marin` | Broderie · 2 Threads | Front-Only Embroidery |
| `103` | `103-navy-crew-arch-micro` | Navy Crew Arch Micro | `minimal` | `50 Bleu Marin` | Broderie · 2 Threads | Front-Only Embroidery |
| `104` | `104-navy-crew-caps-center` | Navy Crew CAPS Center | `minimal` | `50 Bleu Marin` | Broderie · 3 Threads | Front-Only Embroidery |
| `105` | `105-noir-tee-lower-monolith` | Noir Tee Lower Monolith | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Setup |
| `106` | `106-noir-tee-vertical-spine` | Noir Tee Vertical Spine | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Setup |

## Batch 7 · Finalist Refinements (`109`–`148`)

40-set finalist refinement wave locked to strict team consensus: ALWAYS capital-`B` `Boostao` in true `Outfit-ExtraBold` (zero lowercase `boostao`), `+90°` top-to-bottom vertical `Boostao` alignment with razor-even parallel spacing, single-fold `show_keel=False` gliders, zero mountain/pine slope crossings, Title Case `Think. Build. Launch.` conference typography, and 100% clean-back `Bleu Marin` embroidered crewnecks. Overview sheet: [`batch7-overview.webp`](../../apparels/web/batch7-overview.webp).

### Track 1 · 65/73 Arch Mastery (`109`–`116` · [`batch7_arch65_mastery.py`](../../apparels/scripts/batch7_arch65_mastery.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `109` | `109-arch65-dual-facets` | Arch 65 · Dual Facets | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Arch |
| `110` | `110-arch73-reworked-ridges` | Arch 73 · Reworked Ridges | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Ridges |
| `111` | `111-arch65-hatched-peaks` | Arch 65 · Hatched Peaks | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Hatch |
| `112` | `112-arch65-snowcap-peaks` | Arch 65 · Snowcap Peaks | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Sépaq |
| `113` | `113-arch65-crescent-night` | Arch 65 · Crescent Night | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Night |
| `114` | `114-arch65-wide-clearing` | Arch 65 · Wide Clearing | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Wide |
| `115` | `115-arch65-topo-contours` | Arch 65 · Topo Contours | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Topo |
| `116` | `116-rect65-merrell-frame` | Rect 65 · Merrell Frame | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Rect |

### Track 2 · 81/84 Circle Portals (`117`–`124` · [`batch7_circles_portals.py`](../../apparels/scripts/batch7_circles_portals.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `117` | `117-circle81-tao-master` | Circle 81 · Tao Master | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Circle |
| `118` | `118-circle81-vertical-boostao` | Circle 81 · Vertical Boostao | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Vertical |
| `119` | `119-circle81-double-ring` | Circle 81 · Double Ring | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Gallery |
| `120` | `120-circle81-tao-glider-sky` | Circle 81 · Tao & Glider Sky | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Split |
| `121` | `121-circle84-alpine-master` | Circle 84 · Alpine Master | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Alpine |
| `122` | `122-circle84-layered-ridges` | Circle 84 · Layered Ridges | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Ridges |
| `123` | `123-circle84-vertical-boostao` | Circle 84 · Vertical Boostao | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Vertical |
| `124` | `124-circle84-hatched-crescent` | Circle 84 · Hatched Crescent | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Engraved |

### Track 3 · 94/64 Title Case Conference TBL (`125`–`132` · [`batch7_conf94_titlecase.py`](../../apparels/scripts/batch7_conf94_titlecase.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `125` | `125-conf108-double-frame` | Conf 108 Double Frame | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Double |
| `126` | `126-conf107-tao-crown` | Conf 107 Tao Crown | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Crown |
| `127` | `127-conf94-arch-frame` | Conf 94 Arch Frame · TBL | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Arch |
| `128` | `128-conf94-vertical-boostao` | Conf 94 · Vertical Boostao | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Spine |
| `129` | `129-conf94-open-brackets` | Conf 94 Open Brackets | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Open |
| `130` | `130-conf94-alpine-split` | Conf 94 Alpine Split | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Split |
| `131` | `131-conf-pure-titlecase` | Conf Pure Title Case | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Pure |
| `132` | `132-conf-framed-tao-titlecase` | Framed Tao · Title Case TBL | `tbl` | `50 Noir` | Sérigraphie · 2 Col | Noir 2-Ink Icon |

### Track 4 · Outdoor & Alpine Editorial Refined (`133`–`140` · [`batch7_outdoor_refined.py`](../../apparels/scripts/batch7_outdoor_refined.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `133` | `133-open-laurentian-layered` | Open Laurentian Layered | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `134` | `134-patagonia-badge-boostao` | Patagonia Badge Boostao | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `135` | `135-crowned-arch-boostao` | Crowned Arch Boostao | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `136` | `136-semicircle-dome-boostao` | Semicircle Dome Boostao | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `137` | `137-two-pane-alpine-tao-vert` | Two-Pane Alpine Tao Vert | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `138` | `138-minimal-skyline-boostao` | Minimal Skyline Boostao | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `139` | `139-tao66-vertical-boostao` | Tao 66 Vertical Boostao | `minimal` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |
| `140` | `140-moose-valley-poster` | Moose Valley Poster | `alpine` | `50 Noir` | Sérigraphie · 2 Col | Noir Stocked · 2-Ink |

### Track 5 · Bleu Marin Crewneck Finalists (`141`–`148` · [`batch7_navy_finalists.py`](../../apparels/scripts/batch7_navy_finalists.py))

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `141` | `141-navy-101-capital-doublebar` | Navy 101 Capital Double Bar | `minimal` | `50 Bleu Marin` | Broderie · 3 Threads | Front-Only Embroidery |
| `142` | `142-navy-102-micro-tao` | Navy 102 Micro Tao | `minimal` | `50 Bleu Marin` | Broderie · 2 Threads | Front-Only Embroidery |
| `143` | `143-navy-102-bold-tao` | Navy 102 Bold Tao | `minimal` | `50 Bleu Marin` | Broderie · 2 Threads | Front-Only Embroidery |
| `144` | `144-navy-102-outline-tao` | Navy 102 Outline Tao | `minimal` | `50 Bleu Marin` | Broderie · 1 Thread | Front-Only Embroidery |
| `145` | `145-navy-center-clean-nobar` | Navy Center Clean No-Bar | `minimal` | `50 Bleu Marin` | Broderie · 3 Threads | Front-Only Embroidery |
| `146` | `146-navy-tao-flush-bar` | Navy Tao Flush Bar | `minimal` | `50 Bleu Marin` | Broderie · 2 Threads | Front-Only Embroidery |
| `147` | `147-navy-boostao-single-bar` | Navy Boostao Single Bar | `minimal` | `50 Bleu Marin` | Broderie · 2 Threads | Front-Only Embroidery |
| `148` | `148-navy-crest-title-tbl` | Navy Crest Title TBL | `tbl` | `50 Bleu Marin` | Broderie · 3 Threads | Front-Only Embroidery |

## Batch 8 · Production Crewneck (`152` · [`batch8_production.py`](../../apparels/scripts/batch8_production.py))

Production-locked Crewneck combining Option `#142`'s `1.35"` micro raw Tao left-chest embroidery with Option `#09`'s `2.90" × 0.72"` back-neck `Boostao` (`Sunlit Cream` `Outfit-ExtraBold`) + optically flush `Tao Blue` datum bar on the `25 Bleu Marin + 25 Noir` stocked Heavyweight Crewneck split. Approved showcase sheet: [`approved-production-overview.webp`](../../apparels/web/approved-production-overview.webp).

| # | Slug | Name | Category | Blank | Method | Setup |
|---|---|---|---|---|---|---|
| `152` | `152-micro-tao-pocket-crew` | **Micro Tao Pocket Crew (★ APPROVED · PRODUCTION)** | `minimal` | `25 Bleu Marin + 25 Noir` (Stocked) | Broderie · 3 Threads | 100% Identical Setup |

---

# Related Concepts

- [Apparel Artwork Factory Reference](../reference/artwork-factory.md) — Modular Python architecture, `primitives.py` API, and `OPTIONS` schema behind all 152 sets.
- [Headwears — C'est Beau Corpo 2026 (Tuques)](headwears.md) — 25 ribbed cuffed tuque concepts pairing directly with Approved Tee `#65` and Approved Crewneck `#152`.
- [Coffee Mugs — 4imprint #C141681](mugs.md) — Ordered Option `#19` (`Alpine · Sun Clearing Moose`).
- [Build, New Batches & QA Playbook](../howto/build-and-qa.md) — How to iterate with `--only`, add Batch 3+ modules, and run QA checks.
- [Brand Identity, Invariants & Creative Preferences](../concepts/brand-and-preferences.md) — Hard technical/asset invariants vs. Bruno's Batches 1–2 taste notes vs. Nic's creative freedom.

---

[^cestbeau-catalog-2026]: C'est Beau Corpo 2026 wholesale/corporate catalog PDF.
[^cestbeau-faq]: C'est Beau Corpo FAQ (`cestbeau.co/pages/faq`).
[^apparels-manifest]: Auto-generated 152-set apparel manifest (`merch/apparels/web/manifest.json`).

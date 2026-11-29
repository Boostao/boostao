---
type: Project
title: Apparels — C'est Beau Corpo 2026
description: Active apparel project with C'est Beau Corpo 2026, 50-unit MOQ 25+25 colour split tracks, setup distinctions, and full 32-set inventory across Batches 1–2.
resource: https://boostao.ca/merch/apparels/
tags: [apparels, cest-beau, active, embroidery, screenprint, moq-50]
status: stable
generated: { by: "okf-author/antigravity", at: "2026-11-29T15:10:00Z" }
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
    title: Generated 32-Set Apparel Manifest (merch/apparels/web/manifest.json)
    author: "human:bruno"
x-boostao-project-status: "active"
x-boostao-owner: "team:boostao"
---

Internal lookbook: [`merch/apparels/index.html`](../../apparels/index.html) (`https://boostao.ca/merch/apparels/`, manifest-driven, unlisted `noindex, nofollow`).
Generated catalog metadata: [`merch/apparels/web/manifest.json`](../../apparels/web/manifest.json)[^apparels-manifest] and [`merch/apparels/web/manifest.js`](../../apparels/web/manifest.js).

---

# Supplier & Quote Links

- **Status:** **Active** (`39` sets across Batches 1–3; Batch 3 = Nic's finalized 7-piece colleagues proposal in [`nic-brief.html`](../../apparels/nic-brief.html))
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

# Complete 32-Set Inventory (Batches 1–2)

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

---

# Related Concepts

- [Apparel Artwork Factory Reference](../reference/artwork-factory.md) — Modular Python architecture, `primitives.py` API, and `OPTIONS` schema behind all 32 sets.
- [Build, New Batches & QA Playbook](../howto/build-and-qa.md) — How to iterate with `--only`, add Batch 3+ modules, and run QA checks.
- [Brand Identity, Invariants & Creative Preferences](../concepts/brand-and-preferences.md) — Hard technical/asset invariants vs. Bruno's Batches 1–2 taste notes vs. Nic's creative freedom.

---

[^cestbeau-catalog-2026]: C'est Beau Corpo 2026 wholesale/corporate catalog PDF.
[^cestbeau-faq]: C'est Beau Corpo FAQ (`cestbeau.co/pages/faq`).
[^apparels-manifest]: Auto-generated 32-set apparel manifest (`merch/apparels/web/manifest.json`).

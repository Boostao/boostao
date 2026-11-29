---
type: Project
title: Coffee Mugs — 4imprint #C141681
description: Ordered 16 oz ceramic mug project (4imprint Canada #C141681), wrap imprint constraints, spot ink mappings, CAD pricing, and 22-option inventory across Batches 1–4.
resource: https://boostao.ca/merch/mugs/
tags: [mugs, 4imprint, ordered, ceramic, wrap-print]
status: stable
generated: { by: "okf-author/antigravity", at: "2026-11-29T15:10:00Z" }
sources:
  - id: 4imprint-c141681
    resource: https://www.4imprint.ca/product/C141681/Monaco-Ceramic-Mug-16-oz
    title: 4imprint Canada — Monaco Ceramic Mug 16 oz (#C141681)
    author: "team:boostao"
  - id: mugs-builder
    resource: https://github.com/Boostao/boostao/blob/main/merch/mugs/scripts/build.py
    title: Boostao Mugs Builder Script (merch/mugs/scripts/build.py)
    author: "human:bruno"
x-boostao-project-status: "ordered"
x-boostao-owner: "team:boostao"
---

Internal lookbook: [`merch/mugs/index.html`](../../mugs/index.html) (`https://boostao.ca/merch/mugs/`, unlisted `noindex, nofollow`).
Generator script: [`merch/mugs/scripts/build.py`](../../mugs/scripts/build.py).

---

# Supplier & Product Specs

- **Status:** **Ordered**
- **Supplier:** 4imprint Canada — [Monaco Ceramic Mug — 16 oz (`#C141681`)](https://www.4imprint.ca/product/C141681/Monaco-Ceramic-Mug-16-oz)[^4imprint-c141681]
- **Blank Colourway:** Matte White exterior / Gloss Sky Blue interior & rim
- **Order Quantity:** `48 pcs` (`$7.79/ea` base = `$373.92 CAD`)
- **Imprint Area & Location:** **`9.5" × 2.0"` Wrap** (centered opposite handle).
  - **Ordering Rule:** Always choose **`Wrap`** instead of `Front + Add Back Location` — covers both sides for 1 location fee (**saves `$169.36 CAD`**).

---

# Exact 4imprint Dropdown Spot Colours

Matched directly in [`merch/mugs/scripts/build.py`](../../mugs/scripts/build.py):[^mugs-builder]

| 4imprint Dropdown Name | Script Hex | Boostao Role |
|---|---|---|
| `Black (Standard)` | `#121110` | Charcoal text, linework & Signal Tao |
| `Process Blue` | `#0093D9` | Closest stock ink to Tao Blue (`#11AEED` / PMS 2995 C) |
| `Blue` | `#092338` | Deep navy (`#041E42`) matching Blueprint |
| `Imprint Color to Match Trim` | `#58A6E8` | Matches Gloss Sky Blue interior glaze (`$0` extra fee) |

---

# 48-Qty CAD Pricing Breakdown

| Print Configuration | Base (`48 × $7.79`) | Setup Fees | Run Charge | Total (CAD) | Unit Cost |
|---|---|---|---|---|---|
| **2-Colour Wrap** | `$373.92` | `$130.00` (`2 × $65`) | `$39.36` (`$0.82`/mug) | **`$543.28 CAD`** | `$11.32`/mug |
| **1-Colour Wrap** | `$373.92` | `$65.00` (`1 × $65`) | `$0.00` | **`$438.92 CAD`** | `$9.14`/mug |

---

# Complete 22-Option Inventory (Batches 1–4)

- **Batch 1 (`01`–`06`) — Original Studio Concepts:**
  - `01 Daylight Classic`
  - `02 Tao Minimal` (1-colour)
  - `03 Validate Blueprint`
  - `04 Five Rooms Panorama`
  - `05 Sky Rim Monochrome` (1-colour)
  - `06 Workshop Spec Sheet`
- **Batch 2 (`07`–`11`) — First Brand-Only Graphic Editions:**
  - `07 Signal Circuit`
  - `08 Laurentian Horizon`
  - `09 Blueprint Geometry`
  - `10 Tao Signal Bands`
  - `11 Tao Optical Pattern`
- **Batch 3 (`12`–`17`) — Nic & Bruno Team Mashups:**
  - `12 Laurentian Signal`
  - `13 Glider Flight Path`
  - `14 Five Rooms Graphic`
  - `15 Alpine Band`
  - `16 Signal Pattern Band`
  - `17 Circuit Horizon`
- **Batch 4 (`18`–`22`) — Alpine Swapped Ribbon & Québec Moose Easter Egg Editions:**
  - Thick `Imprint Color to Match Trim` Sky Blue bar over thin Blueprint Navy base + 4 subtle Parks-Québec moose variants:
  - `18 Alpine Band · Sky Ribbon`
  - `19 Alpine · Sun Clearing Moose`
  - `20 Alpine · Valley Moose`
  - `21 Alpine · Moose & Glider`
  - `22 Alpine · Sky Moose Grove`

---

# Related Concepts

- [Brand Identity, Invariants & Creative Preferences](../concepts/brand-and-preferences.md) — Tao integrity and Bruno's optional taste notes reflected in Batches 2–4.
- [Build, New Batches & QA Playbook](../howto/build-and-qa.md) — Exact rebuild commands (`python3 merch/mugs/scripts/build.py` and `--web-only`).
- [Apparels — C'est Beau Corpo 2026](apparels.md) — Active follow-on merch project carrying forward motifs (like Laurentian Alpine and the glider) onto garments.

---

[^4imprint-c141681]: 4imprint Canada product listing for Monaco Ceramic Mug 16 oz (`#C141681`).
[^mugs-builder]: Local generator script `merch/mugs/scripts/build.py`.

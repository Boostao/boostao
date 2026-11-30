---
type: Concept
title: Brand Identity, Invariants & Creative Preferences
description: Official Boostao visual identity, hard technical and brand-asset invariants, Bruno's optional Batches 1–2 taste notes, and Nic's open creative sandbox.
resource: https://boostao.ca/assets/brand/brand-guide.html
tags: [brand, invariants, preferences, creative-freedom, tao]
status: stable
generated: { by: "okf-author/antigravity", at: "2026-11-29T15:10:00Z" }
sources:
  - id: brand-guide
    resource: https://boostao.ca/assets/brand/brand-guide.html
    title: Boostao Official Brand Guide
    author: "team:boostao"
  - id: tao-svg
    resource: https://github.com/Boostao/boostao/blob/main/assets/brand/tao.svg
    title: Canonical 24x24 Tao SVG Mark
    author: "team:boostao"
x-boostao-owner: "team:boostao"
---

This document deliberately separates **non-negotiable technical and brand-asset invariants** (which protect production quality and the official Tao mark) from **personal creative taste** (which belongs to each designer and batch).

---

# 1. Official Boostao Visual Identity Reference

Canonical repo files: [`assets/brand/brand-guide.html`](../../../assets/brand/brand-guide.html)[^brand-guide] and [`assets/brand/tao.svg`](../../../assets/brand/tao.svg)[^tao-svg].

## Official Four Brand Pairings

| Pairing | Vibe & Use Case | Exact Hex Tokens |
|---|---|---|
| **01 · Midnight** | Black + Blue — serious AI & systems depth | Vault `#05080F` · Charcoal `#121110` · Tao Blue `#11AEED` · Glow `#7CE3FF` · Cream type `#F2EFE9` |
| **02 · Daylight** | Cream + Blue — warm, human, print & workshop | Sunlit Cream `#F2EFE9` · Daylight Sky `#E2F2FD` · Charcoal `#121110` · Tao Blue `#11AEED` · Tao Ink `#0974A3` · Wood `#9A7150` (≤5%) |
| **03 · Blueprint** | Darker Blue — formal, CAD, validated | Blueprint `#092338` · Tao Deep `#0B82B5` · Glow `#7CE3FF` · Glow Ice `#E8FAFF` · Cream type `#F2EFE9` |
| **04 · Signal** | Electric Blue — bold launches, high punch | Tao Blue `#11AEED` · Hover `#38BFF3` · Pale `#5ED0FA` · Charcoal `#121110` |

## Brand Typography

- **Display / Wordmark:** `Outfit` (`Regular`, `Medium`, `SemiBold`, `Bold`, `ExtraBold` `font-weight="800"`, default display tracking `-0.035em`).
- **Technical / Mono:** `DM Mono` (`Regular`, `Medium`).
- Both font families are downloaded and cached automatically on first build by [`merch/apparels/scripts/primitives.py`](../../apparels/scripts/primitives.py) and [`merch/mugs/scripts/build.py`](../../mugs/scripts/build.py).

---

# 2. Hard Technical & Brand-Asset Invariants (Applies to Everyone)

These rules protect the official Boostao logo geometry, print/embroidery manufacturability, and repository privacy. Every batch and every contributor (Bruno, Nic, François, or AI agents) MUST satisfy them:

1. **Tao mark geometry integrity:**
   - **Never redraw Tao.** Always source from [`assets/brand/tao.svg`](../../../assets/brand/tao.svg)[^tao-svg] or import `tao_filled()` / `tao_outline()` from [`merch/apparels/scripts/primitives.py`](../../apparels/scripts/primitives.py) (exact `24×24` viewBox; visual ink bounds `x=[2.62..21.38]`, `y=[2.40..21.55]`).
   - **Never render Tao's solid body in Cream (`#F2EFE9`) or White (`#FFFFFF`).** Tao's solid fill is always `TAO_BLUE` (`#11AEED`) or `CHARCOAL` (`#121110`).
   - **Pill glasses:** Keep crisp `WHITE` (`#FFFFFF`) or clean `evenodd` knockout (`glasses_stroke=None`) showing the garment/ceramic beneath.
   - Official outline variants (`tao_outline`) are permitted for Blueprint or single-thread line-stitch treatments.
2. **Boostao wordmark brand-font integrity (`Outfit` only + cross-platform `PANGOCAIRO_BACKEND=fc`):**
   - Every SVG `<text>` node containing `"boostao"` (case-insensitive: `Boostao`, `BOOSTAO`, `boostao`) MUST declare `font-family="Outfit"` — never `DM Mono`, Helvetica, or Arial. Enforced automatically at render time by `validate_svg_brand_font()` in [`merch/apparels/scripts/build.py`](../../apparels/scripts/build.py).
   - Both [`merch/apparels/scripts/primitives.py`](../../apparels/scripts/primitives.py) (`fc_env()`) and [`merch/mugs/scripts/build.py`](../../mugs/scripts/build.py) (`fc_env()`) MUST set `PANGOCAIRO_BACKEND=fc` alongside `FONTCONFIG_FILE` so macOS `rsvg-convert` always uses FontConfig + our cached `Outfit` TTF instead of silently falling back to macOS CoreText Helvetica.
3. **Manufacturable spot-colour artwork:**
   - **Zero gradients** — flat spot colours only (built for screen printing, satin embroidery, and ceramic wrap printing).
   - **Respect supplier imprint & embroidery constraints** — see [Coffee Mugs](../projects/mugs.md) (`9.5" × 2.0"` wrap) and [Apparels](../projects/apparels.md) (C'est Beau Corpo 2026 50-unit MOQ, 190 GSM Tee & Heavyweight Crewneck zones).
4. **100% outlined supplier PDFs:**
   - Every generated print PDF MUST contain **0 embedded fonts** (verified via `pdffonts`, produced via Ghostscript `-dNoOutputFonts`). See [Build, New Batches & QA Playbook](../howto/build-and-qa.md).
5. **Zero geometric artefacts:**
   - Reuse verified primitives in [`primitives.py`](../../apparels/scripts/primitives.py) when using Tao, paper planes, alpine peaks, moose, pines, or calibrated wordmark underline bars — never introduce plane inner-fold bleed, nose poke-through, crossing mountain slopes, or colliding strokes. See the defect catalogue in [Apparel Artwork Factory Reference](../reference/artwork-factory.md).
   - Always visually inspect `merch/apparels/proofs/primitives-qa.png` and every new/modified proof card before shipping.
6. **Git & unlisted privacy hygiene:**
   - Never commit `.gitignore`d heavy outputs (`art/`, `mockups/`, `proofs/`, `.cache/`).
   - Retain `<meta name="robots" content="noindex, nofollow">` on every `merch/**/*.html` page and never link `merch/` from public `boostao.ca` navigation or sitemap.

---

# 3. Bruno's Personal Taste Notes (Batches 1–2 — Optional Reference)

> **Attribution (`human:bruno`):** The preferences below reflect **Bruno's personal taste** used to art-direct Mugs Batches 1–4 and Apparels Batches 1–2 (`01`–`32`). Keep them intact when editing Bruno's existing Batches 1–2, **but do NOT treat them as mandatory rules for Nic's or other teammates' new batches.**

- **Brand-only copy preference (Bruno's batches):** Bruno prefers strictly `"Boostao"` (in `Outfit` ExtraBold) or **100% zero-text** pure icon/geometric graphics — avoiding taglines, GPS coordinates, `"TAO'S WORKSHOP"`, `"QC"` / `"MONTRÉAL"`, room labels (`Study`, `Lounge`, `Connect`, `Validate`, `Launch`), dates, or URLs.
- **One brand pairing per garment:** Bruno commits to a single official pairing (`Midnight`, `Daylight`, `Blueprint`, or `Signal`) per garment rather than mixing pairings.
- **Architectural minimal craft:** Crisp geometric strokes (`~2px` / proportional weights), generous breathing room, and optically flush underline bars (`boostao_lockup()` / `boostao_wordmark_bar()`).
- **Directions that landed strongly for Bruno:**
  - **`01-tao-pocket-crest` (`Tao Pocket Crest`)** — quiet-luxury left-chest embroidery + clean back-neck Boostao bar.
  - **Laurentian Alpine & Québec story (`02`, `06`, Mugs `18`–`22`)** — faceted peaks, winter sun, spruce trees, and the subtle Parks-Québec **moose Easter egg** looking up in the sunlit valley.
  - **Nic's origami paper plane** — clean geometric glider (solid or outline), gliding on a single clean dashed flight arc.
  - **Thick/thin aligned dual bar** — optically flush Tao Blue fat bar + thin hairline rule underneath Tao + Boostao.
- **What Bruno avoids in his batches:** Cluttered multi-element graphics (early noisy `Five Rooms` or overcrowded `Connect Circuit` traces), extra copy beyond `"Boostao"`, and unaligned underline bars that overhang or fall short of `"Boostao"`.

---

# 4. Open Creative Sandbox for Nic (and Any Teammate)

**Bruno's note to Nic:** *"Set up your own preferences for brand and taste — Batches 1–2 are mine, and you are completely free to explore."*

You have full creative freedom to explore new directions in your own batches without being constrained by Section 3:

- **Copy & typography:** Try taglines, bilingual French/English phrases, coordinates, `"Montréal"` / `"Québec"`, monospace `DM Mono` callouts, typographic layouts, or bold back-print statements — whatever feels right to you.
- **Style & motifs:** Explore streetwear-forward graphics, illustration styles, retro patches, tonal monochrome, oversized type, new emblems, or fresh takes on the paper plane and Tao (while keeping Tao's official geometry and body-colour invariant from Section 2).
- **Blanks & colourways:** Explore other garments or colourways in the [C'est Beau Corpo 2026 catalog](https://cdn.shopify.com/s/files/1/0496/9637/4939/files/CATALOGUE-cestbeau-corpo-2026.pdf) (hoodies, caps, totes, other tee/crewneck shades) alongside or instead of Track A (`Naturel` + `Gris Charbon`) and Track B (`Bleu Marin` + `Noir`).
- **How to persist your own preferences cleanly:**
  1. **Record your own taste profile (optional):** Create `merch/okf/concepts/preferences-nic.md` (valid OKF v0.3 frontmatter with `type: Concept`) describing your taste, favourite motifs, copy rules, and blank picks, and link it from [`merch/okf/index.md`](../index.md). Your AI agent will load your preferences automatically in future sessions.
  2. **Isolate new concepts in your own batch module:** Create e.g. `merch/apparels/scripts/batch3_nic_*.py` and register it in `BATCH_MODULES` inside [`merch/apparels/scripts/build.py`](../../apparels/scripts/build.py) — Bruno's `batch1_fixed.py` and `batch2_*.py` remain untouched. See [Build, New Batches & QA Playbook](../howto/build-and-qa.md).
  3. **Use only the universal Technical QA Gates:** Run `pdffonts` (0 embedded fonts) and visual proof inspection. Skip Bruno's optional `"Boostao"`-only SVG text check whenever you are exploring copy/taglines.

---

[^brand-guide]: Boostao Official Brand Guide (`assets/brand/brand-guide.html`).
[^tao-svg]: Canonical 24×24 Tao SVG mark (`assets/brand/tao.svg`).

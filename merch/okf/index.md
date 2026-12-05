---
okf_version: "0.3"
title: Boostao Merch Knowledge Bundle
description: Supplier specs, artwork factory reference, brand invariants, production approvals, and creative exploration guidelines for Boostao merchandise (coffee mugs, apparels, and headwears). Use this bundle before designing, building, or reviewing any Boostao merch.
x-boostao-owner: "team:boostao"
x-boostao-repo: "https://github.com/Boostao/boostao"
---

# Boostao Merch Knowledge Bundle

This [Open Knowledge Format (OKF v0.3)](https://okf.md/spec/) bundle is the single source of truth for humans (Bruno, François, Nicolas) and AI coding agents working on Boostao merchandise under `merch/`.

> **Creative Freedom Principle:** This bundle separates **Hard Technical & Brand-Asset Invariants** (official Tao mark geometry, print/embroidery manufacturability, 0-font outlined PDFs, zero geometric defects, Git & unlisted privacy hygiene) from **Bruno's Personal Taste Notes (Batches 1–2)**. Nic — and any teammate — is explicitly encouraged to define their own brand taste, copy, typography, motifs, or blank choices in new batches.

# Concepts & Brand

* [Brand Identity, Invariants & Creative Preferences](concepts/brand-and-preferences.md) - Official Boostao visual identity, hard technical and brand-asset invariants, Bruno's optional Batches 1–2 taste notes, and Nic's open creative sandbox.
* [Boostao Design Ethos, Vibe & Craft Mentality (Physical + Digital)](concepts/design-ethos.md) - The shared creative soul, retail-over-swag philosophy, playful animation restraint, hardware/fabric empathy, and sister-colorway elasticity forged by Nic, Bruno, and François.
* [Nic's Creative Direction & Brand-Range Preferences (Batch 3+)](concepts/preferences-nic.md) - Nic's taste profile expanding Options 27, 22, and 15/16/20 across Blueprint, Signal, Daylight, Midnight, and cross-pairing blends.

# Projects

* [Coffee Mugs — 4imprint #C141681](projects/mugs.md) - Approved & ordered 16 oz ceramic mug project (Option `#19 · Alpine Sun Clearing Moose`, 48 pcs, 4imprint Canada #C141681), wrap imprint constraints, spot ink mappings, CAD pricing, and 30-option inventory across Batches 1–5.
* [Apparels — C'est Beau Corpo 2026](projects/apparels.md) - Production-approved apparel project with C'est Beau Corpo 2026 (Approved: Tee `#65` & Crewneck `#152`), 50-unit MOQ colour split tracks, setup distinctions, and full 152-set inventory across Batches 1–8.
* [Headwears — C'est Beau Corpo 2026 (Tuques)](projects/headwears.md) - In-review winter headwear project with C'est Beau Corpo 2026: 50 ribbed cuffed tuque concepts on stocked Noir + Charbon blanks across Batch 1 (`01`–`25`) and Batch 2 · Team Feedback (`26`–`50`: Dark Tao blue-eye clip tabs, Rect 14 + Tao woven labels, Branded outdoor seals, and Offset `#03`/`#08`/`#10` clean evolutions), enforcing strict pure-brand & Québec outdoor discipline (zero slogans).

# Technical Reference

* [Apparel Artwork Factory Reference](reference/artwork-factory.md) - Modular merch/apparels/scripts/ pipeline, verified primitives.py API, OPTIONS dictionary schema, manifest sync, and geometry QA defect catalogue.

# How-To & QA

* [Build, New Batches & QA Playbook](howto/build-and-qa.md) - Fresh-clone environment setup, build commands, adding new batch modules (such as batch3_nic_*), mandatory technical QA gates, optional style gates, and Git/privacy hygiene.

# Bundle History

* [Bundle Update Log](log.md) - Chronological record of knowledge updates and merch milestones.

---

# Starter Prompt for a Fresh AI Agent Session

Copy and paste this after cloning `boostao` to launch a clean, vendor-neutral agent session (works in Claude Code, Codex, Cursor, Antigravity, or any agent that reads Markdown):

```text
Read `merch/okf/index.md` first and traverse the linked OKF v0.3 concepts before editing anything under `merch/`:
1. `merch/okf/concepts/brand-and-preferences.md` (hard invariants vs. Bruno's optional taste notes vs. my own creative sandbox)
2. `merch/okf/projects/apparels.md` (or `projects/mugs.md`)
3. `merch/okf/reference/artwork-factory.md` and `merch/okf/howto/build-and-qa.md`

Enforce every Hard Technical & Brand-Asset Invariant:
- Never redraw Tao; import `tao_filled()` / `tao_outline()` from `merch/apparels/scripts/primitives.py` (or use `assets/brand/tao.svg`), and keep Tao's solid body in Tao Blue or Charcoal (never Cream/White).
- Zero gradients (flat spot colours / satin threads only) and 100% outlined PDFs (0 embedded fonts via `pdffonts`).
- Build on verified primitives, visually inspect `merch/apparels/proofs/primitives-qa.png` and affected proof cards, and keep `.gitignore`d outputs (`art/`, `mockups/`, `proofs/`, `.cache/`) untracked.

Treat Bruno's Batches 1–2 taste notes as optional reference only — I am free to explore my own preferences for copy, style, typography, motifs, or other C'est Beau Corpo 2026 blanks/colours in my own batch module (e.g., `batch3_nic_*.py`) without altering existing batches.

Here is my creative direction / what I want to build next:
<describe your preferences, concepts, copy, blanks, or edits here>
```

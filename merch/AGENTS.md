# Boostao Merch — AI Agent Entrypoint

Before editing anything under `merch/`, **start at [`merch/okf/index.md`](./okf/index.md)** — our vendor-neutral **Open Knowledge Format (OKF v0.3)** knowledge bundle containing supplier specs, brand invariants, `primitives.py` reference, and build/QA playbooks.

## Hard Technical & Brand-Asset Invariants (Applies to Everyone)

1. **Protect Tao mark geometry & body colour:** Never redraw Tao — source from [`assets/brand/tao.svg`](../assets/brand/tao.svg) or import `tao_filled()` / `tao_outline()` from [`merch/apparels/scripts/primitives.py`](./apparels/scripts/primitives.py). Never render Tao's solid body in Cream or White (always Tao Blue `#11AEED` or Charcoal `#121110`); keep pill glasses crisp White or `evenodd` knockout.
2. **Protect Boostao brand font (`Outfit` only, cross-platform FontConfig lock):** Every SVG `<text>` containing `"Boostao"` (any casing: `Boostao`, `BOOSTAO`, `boostao`) MUST declare `font-family="Outfit"` (enforced automatically by `validate_svg_brand_font()` in [`merch/apparels/scripts/build.py`](./apparels/scripts/build.py)). Never let `rsvg-convert` fall back to Helvetica/Arial on macOS — `fc_env()` in both [`primitives.py`](./apparels/scripts/primitives.py) and [`merch/mugs/scripts/build.py`](./mugs/scripts/build.py) sets `PANGOCAIRO_BACKEND=fc` alongside `FONTCONFIG_FILE`.
3. **Manufacturable flat spot-colour artwork:** Zero gradients (flat spot inks / satin threads only) and respect supplier imprint/embroidery limits ([mugs](./okf/projects/mugs.md), [apparels](./okf/projects/apparels.md)).
4. **Zero geometric artefacts & verified primitives:** Reuse [`primitives.py`](./apparels/scripts/primitives.py) when using Tao, paper planes, alpine peaks, moose, pines, or optically calibrated underline bars — never introduce plane inner-fold bleed, nose poke-through, or crossing mountain slopes.
5. **Run mandatory technical QA gates:** Rebuild via `python3 merch/apparels/scripts/build.py` (or `merch/mugs/scripts/build.py`), visually inspect `merch/apparels/proofs/primitives-qa.png` and every affected proof card, and verify **0 embedded fonts** across all supplier PDFs via `pdffonts`.
6. **Respect Git & unlisted privacy hygiene:** Never commit `.gitignore`d heavy outputs (`art/`, `mockups/`, `proofs/`, `.cache/`); retain `<meta name="robots" content="noindex, nofollow">` on every `merch/**/*.html` page; never link `merch/` from public `boostao.ca` navigation or sitemap.

## Creative Freedom vs. Bruno's Optional Taste Notes

- **Bruno's Batches 1–2 preferences** (e.g., `"Boostao"`-only text, Pocket Crest, Laurentian Alpine & Québec moose, paper plane, single brand pairing per garment) are documented as **optional reference** in [`merch/okf/concepts/brand-and-preferences.md`](./okf/concepts/brand-and-preferences.md). Keep them when editing Bruno's Batches 1–2 (`01`–`32`), **not** as hard rules for teammates.
- **Nic and other teammates are free to explore** their own preferences for copy/taglines, typography, motifs, styles, or additional C'est Beau Corpo 2026 blanks/colours in new batch modules (e.g., `merch/apparels/scripts/batch3_nic_*.py`) — and can optionally save their own taste profile in `merch/okf/concepts/preferences-<name>.md`.

# Boostao Merch

> **Knowledge & Onboarding Hub:** All Boostao merch specifications, brand invariants, artwork factory APIs, and QA playbooks live in our **Open Knowledge Format (OKF v0.3)** bundle at **[`merch/okf/index.md`](./okf/index.md)**.
> AI coding agents auto-discover [`merch/AGENTS.md`](./AGENTS.md) and traverse `merch/okf/` directly.

## Live Internal Lookbooks

Unlisted review hubs on GitHub Pages (never linked from public `boostao.ca` navigation and protected by `<meta name="robots" content="noindex, nofollow">`):

| Hub / Project | Live Review URL | Status | OKF Reference |
|---|---|---|---|
| **Merch Hub** | `https://boostao.ca/merch/` | Active | [`okf/index.md`](./okf/index.md) |
| **Coffee Mugs (22 Options)** | `https://boostao.ca/merch/mugs/` | Ordered (4imprint `#C141681`) | [`okf/projects/mugs.md`](./okf/projects/mugs.md) |
| **Apparels (32 Sets)** | `https://boostao.ca/merch/apparels/` | Active (C'est Beau Corpo 2026) | [`okf/projects/apparels.md`](./okf/projects/apparels.md) |
| **Official Brand Guide** | `https://boostao.ca/assets/brand/brand-guide.html` | Reference | [`okf/concepts/brand-and-preferences.md`](./okf/concepts/brand-and-preferences.md) |

---

## Creative Freedom for the Team

[`merch/okf/concepts/brand-and-preferences.md`](./okf/concepts/brand-and-preferences.md) cleanly separates:

1. **Hard Technical & Brand-Asset Invariants** (applies to everyone): official Tao SVG geometry (never redraw; never Cream/White body), flat spot colours / zero gradients, 0-font outlined PDFs (`pdffonts`), zero geometric artefacts, and `.gitignore` / `noindex, nofollow` hygiene.
2. **Bruno's Personal Taste Notes (Batches 1–2 — Optional Reference):** Bruno's aesthetic for Mugs 1–4 and Apparels 1–2 (`Boostao`-only copy, Pocket Crest, Laurentian Alpine, paper plane, Québec moose).
3. **Open Creative Sandbox for Nic (and Any Teammate):** Free to define your own taste for copy, typography, style, motifs, or other C'est Beau Corpo 2026 blanks/colours in your own batch module (e.g., `merch/apparels/scripts/batch3_nic_*.py`) without touching existing batches.

---

## Quick Start

Requires Python 3.10+ (`pillow`, `numpy`), `rsvg-convert`, `gs` (Ghostscript), and `pdffonts` (`poppler-utils`). Run from the repository root:

```bash
# Rebuild all apparel sets, mockups, proofs, WebP & manifest.{json,js}
python3 merch/apparels/scripts/build.py

# Fast iteration on specific options or regenerate the 4× primitives QA plate
python3 merch/apparels/scripts/build.py --only 02 06
python3 merch/apparels/scripts/build.py --qa

# Rebuild all 22 coffee mugs (or refresh WebP previews only)
python3 merch/mugs/scripts/build.py
python3 merch/mugs/scripts/build.py --web-only
```

Full setup instructions, new-batch walkthroughs, QA scripts, and copy-pasteable AI agent starter prompts live in:

- **[`merch/okf/index.md`](./okf/index.md)** — Bundle root manifest & starter prompt for a fresh AI agent session
- **[`merch/okf/concepts/brand-and-preferences.md`](./okf/concepts/brand-and-preferences.md)** — Brand pairings, hard invariants, Bruno's taste notes, and Nic's exploration sandbox
- **[`merch/okf/projects/mugs.md`](./okf/projects/mugs.md)** — Coffee mugs specs, ink mappings, pricing & 22-option inventory
- **[`merch/okf/projects/apparels.md`](./okf/projects/apparels.md)** — Apparels specs, 25+25 tracks, setup types & 32-set inventory
- **[`merch/okf/reference/artwork-factory.md`](./okf/reference/artwork-factory.md)** — `primitives.py` API, `OPTIONS` schema, `manifest.{json,js}` & QA defect catalogue
- **[`merch/okf/howto/build-and-qa.md`](./okf/howto/build-and-qa.md)** — Fresh-clone setup, adding `batch3_*` modules, QA gates & Git hygiene
- **[`merch/okf/log.md`](./okf/log.md)** — Chronological bundle changelog

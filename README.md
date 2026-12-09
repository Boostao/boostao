# Boostao — Brand & Web Platform

Public website, official visual identity system, and Digital Studio for **[Boostao](https://boostao.ca/)** (*Tao's Workshop* · AI Systems & Custom Software, Québec).

Deployed directly as a static zero-framework site on GitHub Pages (`main:/` -> `https://boostao.ca/`).

## Public Surfaces

| Path | Live URL | Description |
| --- | --- | --- |
| [index.html](index.html) | `https://boostao.ca/` | 5-room interactive *Tao's Workshop* scrollytelling website & Signal briefing coda |
| [studio/index.html](studio/index.html) | `https://boostao.ca/studio/` | Bilingual (EN/FR) Boostao Digital Studio · Series 01 (wallpapers, backdrops, social kit, stickers, dev themes, posters, watchfaces) |
| [wallpapers/index.html](wallpapers/index.html) | `https://boostao.ca/wallpapers/` | Canonical redirect to `/studio/#wallpapers` |
| [assets/brand/brand-guide.html](assets/brand/brand-guide.html) | `https://boostao.ca/assets/brand/brand-guide.html` | Interactive Visual Identity & 4-Pairing Colour Palette Guide |
| [assets/brand/outlook-signature.html](assets/brand/outlook-signature.html) | `https://boostao.ca/assets/brand/outlook-signature.html` | Team Outlook email signature kit |
| [assets/brand/tokens.json](assets/brand/tokens.json) | `https://boostao.ca/assets/brand/tokens.json` | Canonical machine-readable brand palette & 24×24 Tao SVG path tokens |
| `blueprint/index.html` | `https://boostao.ca/blueprint/` | Self-contained static OKF v0.3 Knowledge Base Viewer |
| [privacy.html](privacy.html) / [terms.html](terms.html) | `https://boostao.ca/privacy.html`, `/terms.html` | Public privacy notice and terms of use |

## Prerequisites

- **Python `3.11+`** — Required for offline OKF checks (`scripts/check-okf.py`), viewer generation (`scripts/build-okf-viewer.py`), local static HTTP preview, and Digital Studio build scripts.
- **Digital Studio generators (optional):** Pillow, NumPy, PyYAML, CairoSVG/FontConfig, and `uv` (for `pillow-heif` macOS Dynamic `.heic` bundles). See [studio/README.md](studio/README.md) and [okf/playbook.md](okf/playbook.md).

## Local Preview & Verification

```bash
# Serve locally over HTTP
python3 -m http.server 8000

# Validate OKF v0.3 knowledge base hygiene
python3 scripts/check-okf.py

# Rebuild https://boostao.ca/blueprint/ viewer after editing okf/
python3 scripts/build-okf-viewer.py

# Rebuild & WCAG-verify Developer Theme Pack
python3 studio/scripts/build_dev_themes.py
```

## Documentation & Governance

- [AGENTS.md](AGENTS.md) — Contributor & AI agent instructions, hard invariants, and verification commands
- [okf/index.md](okf/index.md) — Knowledge base manifest, public route map, and Starter Prompt
- [okf/present/brand_and_architecture.md](okf/present/brand_and_architecture.md) — Brand visual system, site architecture, and Digital Studio map
- [okf/concepts/design-ethos.md](okf/concepts/design-ethos.md) — Shared design ethos, interaction restraint, hardware empathy, and anti-patterns
- [okf/invariants_and_taste.md](okf/invariants_and_taste.md) — Hard brand/asset invariants vs. creative freedom and QA checklist
- [okf/decisions.md](okf/decisions.md) — Numbered architectural decisions (`D-01`–`D-09`)
- [okf/playbook.md](okf/playbook.md) — Local preview, Studio build pipelines, deployment, and handoff

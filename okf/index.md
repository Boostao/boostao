---
okf_version: "0.3"
title: "Boostao — Brand & Web Knowledge Base"
description: "Canonical public knowledge map, visual identity invariants, architecture, decisions, and operating playbook for boostao.ca and Boostao Digital Studio."
---

# Boostao — Brand & Web Knowledge Base

Canonical public knowledge entry point for **`Boostao/boostao`**, deployed directly from `main:/` to **`https://boostao.ca/`** on GitHub Pages.

This knowledge base — and its published static viewer at **`https://boostao.ca/blueprint/`** — documents **only** the public Boostao web platform: the flagship *Tao's Workshop* website, the official visual identity system (`assets/brand/`), the reusable UI/scene/effect/object labs (`assets/`), and **Boostao Digital Studio · Series 01** (`studio/` and `wallpapers/`).

> [!IMPORTANT]
> **Unlisted Workspace Boundary:** The `merch/` subtree is strictly unlisted (`noindex, nofollow`), never linked from public navigation or sitemaps, and excluded from root OKF scanning in `okf.toml`. Root `okf/` and `blueprint/index.html` must never surface internal `merch/` notes, proofs, or operational details.

## Knowledge Map

| Document | Purpose |
| --- | --- |
| [present/brand_and_architecture.md](present/brand_and_architecture.md) | Public site routes, 5-room scrollytelling architecture, 4-pairing colour system, `assets/` labs, and Digital Studio Series 01 inventory |
| [invariants_and_taste.md](invariants_and_taste.md) | Hard brand geometry, Tao mark rules, typography lock, WCAG AA+ contrast gates, release asset hygiene, and unlisted privacy guardrails vs. creative freedom |
| [decisions.md](decisions.md) | Numbered architectural & brand decisions (`D-01`–`D-08`), trade-offs, and ownership |
| [playbook.md](playbook.md) | Local HTTP preview, Digital Studio build & validation scripts, `/blueprint/` regeneration, GitHub Pages deployment, and handoff |

- Contributor & AI agent rules: [AGENTS.md](../AGENTS.md)
- Public repository overview: [README.md](../README.md)
- Digital Studio catalog guide: [studio/README.md](../studio/README.md)

## Public Route Map (`https://boostao.ca/`)

| Route | Source File | Role |
| --- | --- | --- |
| `/` | [index.html](../index.html) | Flagship 5-room *Tao's Workshop* scrollytelling website & Signal briefing coda |
| `/studio/` | [studio/index.html](../studio/index.html) | Bilingual (EN/FR) Boostao Digital Studio · Series 01 showcase & downloads |
| `/wallpapers/` | [wallpapers/index.html](../wallpapers/index.html) | Instant canonical redirect to `/studio/#wallpapers` |
| `/assets/brand/brand-guide.html` | [assets/brand/brand-guide.html](../assets/brand/brand-guide.html) | Live interactive Visual Identity & `:root` colour palette reference |
| `/assets/brand/outlook-signature.html` | [assets/brand/outlook-signature.html](../assets/brand/outlook-signature.html) | Team Outlook email signature kit |
| `/blueprint/` | `blueprint/index.html` | Published static HTML viewer built from `okf/` |
| `/privacy.html`, `/terms.html` | [privacy.html](../privacy.html), [terms.html](../terms.html) | Public privacy notice and terms of use |

## Starter Prompt

```text
You are working on Boostao/boostao (public website at https://boostao.ca/, brand system, asset labs, and Digital Studio Series 01). Before proposing or making changes:
1. Read in order: `AGENTS.md`, `okf/index.md`, `okf/present/brand_and_architecture.md`, `okf/invariants_and_taste.md`, `okf/decisions.md`, and `okf/playbook.md`.
2. Respect all Hard Invariants:
   - Never alter the canonical 24x24 Tao SVG mark (`assets/brand/tao.svg`); solid Tao body is strictly #11AEED (Tao Blue) or #121110 (Charcoal), never Cream or White.
   - Lock `Outfit` + `DM Mono`, commit to one of the four equal pairings (Midnight, Daylight, Blueprint, Signal) per surface, and enforce WCAG 2.1 AA+ contrast (`#0974A3` Tao Ink for blue text on light grounds; never `#11AEED` text on Cream).
   - Keep `merch/` strictly unlisted (`noindex, nofollow`): never link it from public pages or leak internal `merch/` content into root `okf/` or `blueprint/`.
   - Keep heavy generated Studio masters (`studio/out/`, `studio/dist/`, `studio/proofs/`, `studio/.cache/`) out of git.
3. Verify before finishing: run `python3 scripts/check-okf.py`, regenerate `blueprint/index.html` via `python3 scripts/build-okf-viewer.py` if any `okf/` doc changed, and run `python3 studio/scripts/build_dev_themes.py` if themes changed.

Task: <describe your task here>
```

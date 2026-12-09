# AGENTS.md — Boostao — Brand & Web Platform

## Purpose

`Boostao/boostao` hosts the public **Boostao** web presence (`https://boostao.ca/`), deployed directly from `main:/` on GitHub Pages. It contains:

- **Public Website (`index.html`, `privacy.html`, `terms.html`)** — Zero-framework interactive 5-room *Tao's Workshop* scrollytelling experience (`Sky Overture` -> Stops `01`–`05` -> `Signal` Briefing Coda) plus brand-styled legal pages.
- **Official Visual Identity (`assets/brand/`)** — Canonical `24×24` Tao SVG mark (`tao.svg`), machine-readable tokens (`tokens.json`), shared vector primitives (`primitives.py`), interactive brand guide (`brand-guide.html`), and team Outlook email signature kit (`outlook-signature.html`).
- **Boostao Digital Studio · Series 01 (`studio/`, `wallpapers/`)** — Public bilingual (EN/FR) hub (`https://boostao.ca/studio/`) distributing wallpapers, video call backdrops, social profile kits, 12 Slack/Teams/Discord stickers, WCAG AA+ developer themes (VS Code, Ghostty, Warp, Alacritty, Kitty), 300-DPI gallery posters, and native Garmin/Amazfit watchface previews (compiled binaries hosted on GitHub Releases).
- **Public Knowledge Base Viewer (`blueprint/index.html`)** — Self-contained static HTML viewer generated from `okf/` and served at `https://boostao.ca/blueprint/`.

Keep this file crisp (`< 24 KB`); push deep specifications into `okf/`.

## Knowledge Routing

Read [okf/index.md](okf/index.md) first, then follow the relevant document below:

<!-- blueprint:routing:start -->
| Need | Canonical Document |
| --- | --- |
| Knowledge map & starter prompt | [okf/index.md](okf/index.md) |
| Brand system, site routes & Digital Studio | [okf/present/brand_and_architecture.md](okf/present/brand_and_architecture.md) |
| Design ethos, craft mentality & anti-patterns | [okf/concepts/design-ethos.md](okf/concepts/design-ethos.md) |
| Hard brand/asset invariants vs. creative freedom | [okf/invariants_and_taste.md](okf/invariants_and_taste.md) |
| Decisions (`D-XX`) & sign-offs | [okf/decisions.md](okf/decisions.md) |
| Local preview, studio builds, QA & deployment | [okf/playbook.md](okf/playbook.md) |
<!-- blueprint:routing:end -->

- OKF curation & wave-boundary protocol: [.agents/skills/okf-curator/SKILL.md](.agents/skills/okf-curator/SKILL.md)
- Local workstation paths & sibling repos: optional gitignored `.agents.local.md` (never commit personal home paths)

## Hard Invariants

- **Strict Public-Only Repository Scope:** `Boostao/boostao` is a public GitHub repository deployed straight to `https://boostao.ca/`. NEVER commit internal vendor quotes, client invoices, personal phone numbers/addresses, or private operational workspaces into this repository — host internal/private workspaces in dedicated private repositories.
- **Canonical Tao Mark & Brand Range:** Use the exact `24×24` SVG geometry in [assets/brand/tao.svg](assets/brand/tao.svg) and [assets/brand/tokens.json](assets/brand/tokens.json) (solid body strictly `#11AEED` Tao Blue or `#121110` Charcoal — never Cream or White), lock `Outfit` + `DM Mono`, and commit to one of the four equal pairings (**Midnight**, **Daylight**, **Blueprint**, **Signal**) per surface. See [okf/invariants_and_taste.md](okf/invariants_and_taste.md).
- **Zero Heavy Masters or Compiled Binaries in Git:** Keep generated 4K/5K wallpaper PNGs, macOS `.heic` bundles, 300-DPI posters, release ZIPs, intermediate JSON manifests, and compiled watchface binaries (`.prg`, `.zab`) out of git; publish release bundles via GitHub Releases (`studio-v1`, `studio-watchfaces-v1`) with `SHA256SUMS.txt`.
- **Keep `/blueprint/` in Sync:** Whenever `okf/*.md` or `okf.toml` changes, regenerate `blueprint/index.html` (`python3 scripts/build-okf-viewer.py`) and commit it alongside the doc edits.
- **In-place truth:** Update living docs under `okf/` in place when contracts or architecture change; use wave-boundary curation during parallel agent worktree runs.
- **Zero stray markdown:** Keep active docs inside `okf/` and historical snapshots under `archive/` (or `okf/history/`). Root `okf.toml` prunes `blueprint/`.
- **Zero secrets or personal paths:** Never commit `.env` files, private keys, personal phone defaults, or workstation home paths.
- **Single agent source of truth:** Keep `CLAUDE.md` (`@AGENTS.md`) and `.github/copilot-instructions.md` as thin pointers to this file.

## Stack Guardrails

<!-- blueprint:traits:start -->
- **CAD / Hardware / Artwork Proof QA (`cad-design`):** Strictly separate hard dimensional, geometry, contrast, print/bleed, and brand-token invariants from optional creative taste in [okf/invariants_and_taste.md](okf/invariants_and_taste.md). Verify SVG mark geometry, typography (`Outfit` + `DM Mono`), WCAG 2.1 AA+ contrast, and asset export parity on every release, and keep heavy binary artifacts out of git.
<!-- blueprint:traits:end -->

## Validation

```bash
# Regenerate & WCAG-validate Developer Theme Pack (when editing studio/themes/ or studio/scripts/build_dev_themes.py)
python3 studio/scripts/build_dev_themes.py

# Regenerate static public Knowledge Base viewer (https://boostao.ca/blueprint/) after editing okf/
python3 scripts/build-okf-viewer.py
```

<!-- blueprint:validation:start -->
```bash
python3 scripts/check-okf.py
```
<!-- blueprint:validation:end -->

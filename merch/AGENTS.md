# Boostao Merch — AI Agent Entrypoint

Before editing anything under `merch/`, **read [`merch/README.md`](./README.md) in full** — it is the single source of truth for both projects (`mugs/` ordered via 4imprint `#C141681`, `apparels/` active via C'est Beau Corpo 2026), exact brand hexes, `primitives.py` API, and workflows.

## 5 Non-Negotiable Rules
1. **Strict brand-only text:** `"Boostao"` (Outfit ExtraBold) is the ONLY text allowed on new merch designs — or pure zero-text graphics. Zero taglines, coordinates, room labels, or `"TAO'S WORKSHOP"`.
2. **Protect Tao & brand palette:** Never redraw Tao (import `tao_filled`/`tao_outline` from `merch/apparels/scripts/primitives.py`); never render Tao's body in cream/white; zero gradients; commit to one official pairing (`Midnight`, `Daylight`, `Blueprint`, or `Signal`).
3. **Use verified geometry primitives:** Build apparel art exclusively on `merch/apparels/scripts/primitives.py` (`paper_plane_{outline,solid}`, `alpine_scene`, `boostao_lockup`, `boostao_wordmark_bar`, `moose_svg`, `room_icon`) — never hand-code ad-hoc planes, peaks, or guessed underline widths.
4. **Run all QA gates before committing:** Rebuild via `python3 merch/apparels/scripts/build.py`, visually inspect `merch/apparels/proofs/primitives-qa.png` and every affected proof card, and verify **0 embedded fonts** (`pdffonts`) + **0 non-Boostao `<text>` nodes** across all generated art.
5. **Respect Git & privacy hygiene:** Never commit `.gitignore`d heavy outputs (`art/`, `mockups/`, `proofs/`, `.cache/`); keep `<meta name="robots" content="noindex, nofollow">` on all `merch/**/*.html` pages; never link `merch/` from the public site.

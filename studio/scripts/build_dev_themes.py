#!/usr/bin/env python3
"""
Boostao Digital Studio — Official Developer Theme Pack Generator & Validator.

Deterministically builds and validates all 3 official Boostao developer themes:
  1. Boostao Midnight        (Dark — Vault #05080F, Cream #F2EFE9, Tao Blue #11AEED, Glow #7CE3FF)
  2. Boostao Blueprint       (Dark Prussian Blue — Blueprint #092338, Glow Ice #E8FAFF, Glow #7CE3FF)
  3. Boostao Daylight Cream  (Warm Light — Sunlit Cream #F2EFE9, Charcoal #121110, Tao Ink #0974A3)

Target apps:
  - VS Code    (studio/themes/vscode/)
  - Ghostty    (studio/themes/ghostty/)
  - Warp       (studio/themes/warp/)
  - Alacritty  (studio/themes/alacritty/)
  - Kitty      (studio/themes/kitty/)
Plus:
  - studio/themes/README.md
  - studio/themes/manifest.json

Every generated config file is syntax-verified (JSON / TOML / YAML / Ghostty / Kitty)
and WCAG 2.1 contrast-verified (>= 4.5:1 AA for primary text, UI text, chromatic ANSI,
and every syntax token).
"""
from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path
from typing import Any

import yaml

# Import official Boostao brand hex tokens (single source of truth)
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from palette import (  # noqa: E402
    BLUEPRINT,
    BLUEPRINT_HEAD,
    BLUEPRINT_MID,
    CHARCOAL,
    CREAM,
    CREAM_DEEP,
    CREAM_WARM,
    GLOW,
    GLOW_ICE,
    LAMP,
    MUTED_DARK,
    MUTED_LIGHT,
    SKY_DEEP,
    SLATE_300,
    SLATE_700,
    SLATE_800,
    SLATE_900,
    STUDIO_DIR,
    TAO_BLUE,
    TAO_DEEP,
    TAO_HOVER,
    TAO_INK,
    TAO_PALE,
    VAULT,
    WHITE,
    WOOD_LIT,
    WOOD_SHADOW,
)

THEMES_DIR = STUDIO_DIR / "themes"
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
HEX_ALPHA_RE = re.compile(r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")


# ---------------------------------------------------------------------------
# WCAG 2.1 Contrast Utilities
# ---------------------------------------------------------------------------

def relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected 6-digit hex color, got {hex_color!r}")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    lin = [
        v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        for v in (r, g, b)
    ]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_ratio(fg: str, bg: str) -> float:
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def wcag_grade(ratio: float) -> str:
    if ratio >= 7.0:
        return "AAA"
    if ratio >= 4.5:
        return "AA"
    if ratio >= 3.0:
        return "AA-Large"
    return "FAIL"


# ---------------------------------------------------------------------------
# Official 3 Boostao Developer Palettes
# Strictly harmonious: Tao blues, ice blues, oceanic teals, spruce greens,
# warm lamp-gold/wood ambers, crisp coral-rust errors, muted dusk-indigo ANSI.
# Zero generic neon purple/pink clashes.
# ---------------------------------------------------------------------------

MIDNIGHT_SURFACE = "#0C121D"

DEV_THEMES: list[dict[str, Any]] = [
    {
        "id": "midnight",
        "slug": "boostao-midnight",
        "warp_slug": "boostao_midnight",
        "name": "Boostao Midnight",
        "name_en": "Boostao Midnight",
        "name_fr": "Boostao Minuit",
        "pairing": "Pairing 01 · Midnight",
        "mode": "dark",
        "vscode_ui_theme": "vs-dark",
        "warp_details": "darker",
        "tagline_en": "Near-black Vault ground with warm Cream text, Tao Blue signals, and Glow highlights.",
        "tagline_fr": "Fond Coffre quasi noir, texte Crème chaleureux, signal Bleu Tao et éclats Glow.",
        "ui": {
            "bg": VAULT,                # #05080F
            "surface": MIDNIGHT_SURFACE, # #0C121D
            "elevated": CHARCOAL,       # #121110
            "panel_bg": "#080D16",
            "input_bg": "#0A101B",
            "border": "#1D2430",
            "border_strong": SLATE_700, # #2E333A
            "fg": CREAM,                # #F2EFE9
            "fg_muted": MUTED_DARK,     # #A3ABB3
            "accent": TAO_BLUE,         # #11AEED
            "accent_fg": VAULT,         # #05080F
            "accent_hover": TAO_HOVER,  # #38BFF3
            "accent_text": TAO_PALE,    # #5ED0FA
            "accent_text_surface": GLOW, # #7CE3FF
            "accent_secondary": GLOW,   # #7CE3FF
            "accent_deep": TAO_DEEP,    # #0B82B5
            "cursor": TAO_BLUE,         # #11AEED
            "cursor_text": VAULT,       # #05080F
            "vi_cursor": GLOW,          # #7CE3FF
            "selection_bg": "#143550",
            "selection_fg": CREAM,      # #F2EFE9
            "line_highlight": "#0C1524",
            "hover_bg": "#131C2B",
            "gutter_fg": "#727E8C",
            "gutter_active_fg": GLOW,   # #7CE3FF
            "tab_active_bg": VAULT,     # #05080F
            "tab_active_fg": CREAM,     # #F2EFE9
            "tab_inactive_bg": MIDNIGHT_SURFACE, # #0C121D
            "tab_inactive_fg": MUTED_DARK,       # #A3ABB3
            "tab_border_top": TAO_BLUE, # #11AEED
            "status_bg": CHARCOAL,      # #121110
            "status_fg": CREAM,         # #F2EFE9
            "title_bg": CHARCOAL,       # #121110
            "title_fg": CREAM,          # #F2EFE9
            "badge_bg": TAO_BLUE,       # #11AEED
            "badge_fg": VAULT,          # #05080F
            "search_bg": GLOW,          # #7CE3FF
            "search_fg": VAULT,         # #05080F
            "search_focus_bg": LAMP,    # #F5DFB0
            "search_focus_fg": VAULT,   # #05080F
        },
        "syntax": {
            "comment": "#7D8B99",       # Muted Slate (5.75:1)
            "keyword": TAO_BLUE,        # #11AEED Tao Blue (7.92:1)
            "storage": TAO_HOVER,       # #38BFF3 Tao Hover (9.65:1)
            "operator": TAO_PALE,       # #5ED0FA Tao Pale (11.33:1)
            "function": GLOW,           # #7CE3FF Glow (13.63:1)
            "type": "#4AD4C6",          # Oceanic Teal (11.00:1)
            "string": "#78C99B",        # Laurentian Spruce (10.14:1)
            "number": LAMP,             # #F5DFB0 Lamp Gold (15.33:1)
            "constant": "#E8B878",      # Warm Sunlit Amber (11.03:1)
            "property": "#A8DCFA",      # Ice Blue (13.63:1)
            "variable": CREAM,          # #F2EFE9 Cream (17.46:1)
            "parameter": SLATE_300,     # #CBD4DC Slate 300 (13.08:1)
            "punctuation": MUTED_DARK,  # #A3ABB3 Muted Dark (8.62:1)
            "tag": TAO_PALE,            # #5ED0FA Tao Pale (11.33:1)
            "attribute": "#E8B878",     # Warm Amber (11.03:1)
            "error": "#F07A65",         # Coral-Rust (7.32:1)
            "warning": "#EBB96A",       # Sunlit Ochre (11.14:1)
            "info": TAO_PALE,           # #5ED0FA Tao Pale (11.33:1)
            "diff_add": "#66C28F",      # Spruce Add (9.23:1)
            "diff_mod": "#E8B878",      # Amber Mod (11.03:1)
            "diff_del": "#F07A65",      # Coral-Rust Del (7.32:1)
        },
        "ansi": {
            "black": SLATE_900,         # #181A1D
            "red": "#F07A65",           # Coral-Rust
            "green": "#78C99B",         # Spruce
            "yellow": "#E8B878",        # Warm Amber
            "blue": TAO_BLUE,           # #11AEED
            "magenta": "#96ACE0",       # Dusk Fjord Indigo
            "cyan": "#4AD4C6",          # Oceanic Teal
            "white": CREAM,             # #F2EFE9
            "bright_black": "#7D8B99",  # Muted Slate
            "bright_red": "#FF9A87",    # Light Coral-Rust
            "bright_green": "#9BE0B8",  # Spruce Mist
            "bright_yellow": LAMP,      # #F5DFB0 Lamp Gold
            "bright_blue": TAO_PALE,    # #5ED0FA
            "bright_magenta": "#B8C9F2", # Pale Fjord Indigo
            "bright_cyan": GLOW,        # #7CE3FF
            "bright_white": WHITE,      # #FFFFFF
        },
        "swatches": [
            {"name": "Neon Vault", "kind": "surface", "role_en": "Background", "role_fr": "Fond", "hex": VAULT},
            {"name": "Midnight Surface", "kind": "surface", "role_en": "Panels & Chrome", "role_fr": "Panneaux", "hex": MIDNIGHT_SURFACE},
            {"name": "Sunlit Cream", "kind": "text", "role_en": "Primary Text", "role_fr": "Texte principal", "hex": CREAM},
            {"name": "Tao Blue", "kind": "text", "role_en": "Keywords & Signal", "role_fr": "Mots-clés & Signal", "hex": TAO_BLUE},
            {"name": "Blueprint Glow", "kind": "text", "role_en": "Functions", "role_fr": "Fonctions", "hex": GLOW},
            {"name": "Oceanic Teal", "kind": "text", "role_en": "Types & Classes", "role_fr": "Types & Classes", "hex": "#4AD4C6"},
            {"name": "Spruce Green", "kind": "text", "role_en": "Strings", "role_fr": "Chaînes", "hex": "#78C99B"},
            {"name": "Lamp Gold", "kind": "text", "role_en": "Numbers", "role_fr": "Nombres", "hex": LAMP},
        ],
    },
    {
        "id": "blueprint",
        "slug": "boostao-blueprint",
        "warp_slug": "boostao_blueprint",
        "name": "Boostao Blueprint",
        "name_en": "Boostao Blueprint",
        "name_fr": "Boostao Bleu Plan",
        "pairing": "Pairing 03 · Blueprint",
        "mode": "dark",
        "vscode_ui_theme": "vs-dark",
        "warp_details": "darker",
        "tagline_en": "Deep Prussian Blueprint ground with Glow Ice typography, drafting linework, and warm Cream notes.",
        "tagline_fr": "Fond Bleu Plan profond, texte Glace Glow, tracés techniques et touches Crème.",
        "ui": {
            "bg": BLUEPRINT,            # #092338
            "surface": BLUEPRINT_HEAD,  # #081C2B
            "elevated": BLUEPRINT_MID,  # #0E3250
            "panel_bg": "#071928",
            "input_bg": "#061624",
            "border": "#164061",
            "border_strong": "#225882",
            "fg": GLOW_ICE,             # #E8FAFF
            "fg_muted": "#86B8D4",      # Blueprint Muted
            "accent": GLOW,             # #7CE3FF
            "accent_fg": BLUEPRINT_HEAD, # #081C2B
            "accent_hover": "#A5EEFF",
            "accent_text": GLOW,        # #7CE3FF
            "accent_text_surface": GLOW, # #7CE3FF
            "accent_secondary": TAO_BLUE, # #11AEED
            "accent_deep": TAO_DEEP,    # #0B82B5
            "cursor": GLOW,             # #7CE3FF
            "cursor_text": BLUEPRINT_HEAD, # #081C2B
            "vi_cursor": LAMP,          # #F5DFB0
            "selection_bg": "#154970",
            "selection_fg": GLOW_ICE,   # #E8FAFF
            "line_highlight": BLUEPRINT_MID, # #0E3250
            "hover_bg": "#113859",
            "gutter_fg": "#71A3C2",
            "gutter_active_fg": GLOW,   # #7CE3FF
            "tab_active_bg": BLUEPRINT, # #092338
            "tab_active_fg": GLOW_ICE,  # #E8FAFF
            "tab_inactive_bg": BLUEPRINT_HEAD, # #081C2B
            "tab_inactive_fg": "#86B8D4",
            "tab_border_top": GLOW,     # #7CE3FF
            "status_bg": BLUEPRINT_HEAD, # #081C2B
            "status_fg": GLOW_ICE,      # #E8FAFF
            "title_bg": BLUEPRINT_HEAD, # #081C2B
            "title_fg": GLOW_ICE,       # #E8FAFF
            "badge_bg": TAO_BLUE,       # #11AEED
            "badge_fg": "#051420",
            "search_bg": GLOW,          # #7CE3FF
            "search_fg": BLUEPRINT_HEAD, # #081C2B
            "search_focus_bg": LAMP,    # #F5DFB0
            "search_focus_fg": BLUEPRINT_HEAD, # #081C2B
        },
        "syntax": {
            "comment": "#7EB0CE",       # Drafting Muted (6.87:1)
            "keyword": GLOW,            # #7CE3FF Glow (10.91:1)
            "storage": TAO_HOVER,       # #38BFF3 Tao Hover (7.72:1)
            "operator": TAO_PALE,       # #5ED0FA Tao Pale (9.07:1)
            "function": TAO_PALE,       # #5ED0FA Tao Pale (9.07:1)
            "type": "#5CE0D2",          # Glacier Teal (9.97:1)
            "string": "#86D4A6",        # Spruce Mist (9.15:1)
            "number": LAMP,             # #F5DFB0 Lamp Gold (12.27:1)
            "constant": "#F0C181",      # Sunlit Amber (9.66:1)
            "property": CREAM,          # #F2EFE9 Cream (13.98:1)
            "variable": GLOW_ICE,       # #E8FAFF Glow Ice (14.93:1)
            "parameter": "#C5E5F5",     # Ice Parameter (11.77:1)
            "punctuation": "#86B8D4",   # Blueprint Muted (7.50:1)
            "tag": GLOW,                # #7CE3FF Glow (10.91:1)
            "attribute": LAMP,          # #F5DFB0 Lamp Gold (12.27:1)
            "error": "#F48874",         # Coral-Rust (6.58:1)
            "warning": "#F0C181",       # Sunlit Amber (9.66:1)
            "info": GLOW,               # #7CE3FF Glow (10.91:1)
            "diff_add": "#7AD19D",      # Spruce Add (8.73:1)
            "diff_mod": "#F0C181",      # Amber Mod (9.66:1)
            "diff_del": "#F48874",      # Coral-Rust Del (6.58:1)
        },
        "ansi": {
            "black": "#061521",         # Deep Blueprint
            "red": "#F48874",           # Coral-Rust
            "green": "#86D4A6",         # Spruce Mist
            "yellow": "#F0C181",        # Sunlit Amber
            "blue": TAO_BLUE,           # #11AEED
            "magenta": "#A6BCEB",       # Fjord Slate Indigo
            "cyan": "#5CE0D2",          # Glacier Teal
            "white": CREAM,             # #F2EFE9
            "bright_black": "#7EB0CE",  # Blueprint Muted
            "bright_red": "#FFA696",    # Light Coral
            "bright_green": "#A8E8C2",  # Bright Spruce
            "bright_yellow": LAMP,      # #F5DFB0 Lamp Gold
            "bright_blue": TAO_PALE,    # #5ED0FA
            "bright_magenta": "#C5D5F7", # Pale Fjord Indigo
            "bright_cyan": GLOW,        # #7CE3FF
            "bright_white": GLOW_ICE,   # #E8FAFF
        },
        "swatches": [
            {"name": "Blueprint", "kind": "surface", "role_en": "Background", "role_fr": "Fond", "hex": BLUEPRINT},
            {"name": "Blueprint Head", "kind": "surface", "role_en": "Panels & Chrome", "role_fr": "Panneaux", "hex": BLUEPRINT_HEAD},
            {"name": "Glow Ice", "kind": "text", "role_en": "Primary Text", "role_fr": "Texte principal", "hex": GLOW_ICE},
            {"name": "Blueprint Glow", "kind": "text", "role_en": "Keywords & Grid", "role_fr": "Mots-clés & Grille", "hex": GLOW},
            {"name": "Tao Pale", "kind": "text", "role_en": "Functions", "role_fr": "Fonctions", "hex": TAO_PALE},
            {"name": "Glacier Teal", "kind": "text", "role_en": "Types & Classes", "role_fr": "Types & Classes", "hex": "#5CE0D2"},
            {"name": "Spruce Mist", "kind": "text", "role_en": "Strings", "role_fr": "Chaînes", "hex": "#86D4A6"},
            {"name": "Sunlit Cream", "kind": "text", "role_en": "Warm Type", "role_fr": "Texte chaud", "hex": CREAM},
        ],
    },
    {
        "id": "daylight-cream",
        "slug": "boostao-daylight-cream",
        "warp_slug": "boostao_daylight_cream",
        "name": "Boostao Daylight Cream",
        "name_en": "Boostao Daylight Cream",
        "name_fr": "Boostao Crème Jour",
        "pairing": "Pairing 02 · Daylight",
        "mode": "light",
        "vscode_ui_theme": "vs",
        "warp_details": "lighter",
        "tagline_en": "Warm Sunlit Cream paper ground with Charcoal ink, Tao Ink blues, and subtle Wood workbench detail.",
        "tagline_fr": "Fond papier Crème Jour, encre Charbon, bleus Encre Tao et discrets accents Bois d'établi.",
        "ui": {
            "bg": CREAM,                # #F2EFE9
            "surface": CREAM_DEEP,      # #EAE4D8
            "elevated": CREAM_WARM,     # #E4DDD0
            "panel_bg": "#ECE7DC",
            "input_bg": "#F9F7F2",
            "border": "#D5CEC2",
            "border_strong": WOOD_LIT,  # #9A7150 (sparingly for workbench structure)
            "fg": CHARCOAL,             # #121110
            "fg_muted": MUTED_LIGHT,    # #434C56
            "accent": TAO_BLUE,         # #11AEED (non-text accent / buttons with Charcoal text!)
            "accent_fg": CHARCOAL,      # #121110 (7.57:1 on Tao Blue)
            "accent_hover": TAO_HOVER,  # #38BFF3
            "accent_text": TAO_INK,     # #0974A3 (4.53:1 on Cream!)
            "accent_text_surface": "#08648D", # 5.04:1 on Cream Deep
            "accent_secondary": WOOD_LIT, # #9A7150
            "accent_deep": TAO_INK,     # #0974A3
            "cursor": TAO_INK,          # #0974A3 (crisp AA cursor on Cream)
            "cursor_text": CREAM,       # #F2EFE9
            "vi_cursor": WOOD_SHADOW,   # #78553A
            "selection_bg": SKY_DEEP,   # #C7E3F8
            "selection_fg": CHARCOAL,   # #121110
            "line_highlight": CREAM_DEEP, # #EAE4D8
            "hover_bg": CREAM_WARM,     # #E4DDD0
            "gutter_fg": "#56606B",     # 5.58:1 on Cream
            "gutter_active_fg": CHARCOAL, # #121110
            "tab_active_bg": CREAM,     # #F2EFE9
            "tab_active_fg": CHARCOAL,  # #121110
            "tab_inactive_bg": CREAM_DEEP, # #EAE4D8
            "tab_inactive_fg": MUTED_LIGHT, # #434C56
            "tab_border_top": TAO_BLUE, # #11AEED
            "status_bg": CREAM_DEEP,    # #EAE4D8
            "status_fg": CHARCOAL,      # #121110
            "title_bg": CREAM_DEEP,     # #EAE4D8
            "title_fg": CHARCOAL,       # #121110
            "badge_bg": TAO_BLUE,       # #11AEED
            "badge_fg": CHARCOAL,       # #121110
            "search_bg": SKY_DEEP,      # #C7E3F8
            "search_fg": CHARCOAL,      # #121110
            "search_focus_bg": LAMP,    # #F5DFB0
            "search_focus_fg": CHARCOAL, # #121110
        },
        "syntax": {
            "comment": "#56606B",       # Slate Comment (5.58:1)
            "keyword": TAO_INK,         # #0974A3 Tao Ink (4.53:1)
            "storage": "#08648D",       # Deep Tao Ink (5.56:1)
            "operator": TAO_INK,        # #0974A3 Tao Ink (4.53:1)
            "function": "#0B5D8A",      # Deep Azure (6.21:1)
            "type": "#0F6E6A",          # Oceanic Teal Dark (5.29:1)
            "string": "#236B48",        # Forest Spruce (5.60:1)
            "number": WOOD_SHADOW,      # #78553A Wood Shadow (5.79:1)
            "constant": "#8A531E",      # Cedar Amber (5.48:1)
            "property": "#1F5475",      # Deep Slate Blue (7.08:1)
            "variable": CHARCOAL,       # #121110 Charcoal (16.44:1)
            "parameter": "#34424E",     # Deep Slate (9.18:1)
            "punctuation": MUTED_LIGHT, # #434C56 Slate (7.60:1)
            "tag": TAO_INK,             # #0974A3 Tao Ink (4.53:1)
            "attribute": WOOD_SHADOW,   # #78553A Wood Shadow (5.79:1)
            "error": "#B53827",         # Coral-Rust Dark (5.14:1)
            "warning": "#8C5812",       # Warm Ochre (5.20:1)
            "info": TAO_INK,            # #0974A3 Tao Ink (4.53:1)
            "diff_add": "#236B48",      # Forest Spruce (5.60:1)
            "diff_mod": "#8A531E",      # Cedar Amber (5.48:1)
            "diff_del": "#B53827",      # Coral-Rust Dark (5.14:1)
        },
        "ansi": {
            "black": CHARCOAL,          # #121110
            "red": "#B53827",           # Coral-Rust Dark
            "green": "#236B48",         # Forest Spruce
            "yellow": "#8A531E",        # Cedar Amber
            "blue": TAO_INK,            # #0974A3 Tao Ink
            "magenta": "#46578A",       # Dusk Indigo Dark
            "cyan": "#0F6E6A",          # Oceanic Teal Dark
            "white": CREAM_WARM,        # #E4DDD0
            "bright_black": MUTED_LIGHT, # #434C56
            "bright_red": "#9E2B1C",    # Deep Coral-Rust
            "bright_green": "#195739",  # Deep Spruce
            "bright_yellow": WOOD_SHADOW, # #78553A
            "bright_blue": "#0B5D8A",   # Deep Azure
            "bright_magenta": "#354675", # Deep Dusk Indigo
            "bright_cyan": "#0A5956",   # Deep Oceanic Teal
            "bright_white": "#FAF8F4",  # Paper White
        },
        "swatches": [
            {"name": "Sunlit Cream", "kind": "surface", "role_en": "Background", "role_fr": "Fond", "hex": CREAM},
            {"name": "Cream Deep", "kind": "surface", "role_en": "Panels & Chrome", "role_fr": "Panneaux", "hex": CREAM_DEEP},
            {"name": "Charcoal", "kind": "text", "role_en": "Primary Ink", "role_fr": "Encre principale", "hex": CHARCOAL},
            {"name": "Tao Ink", "kind": "text", "role_en": "Keywords & Links", "role_fr": "Mots-clés & Liens", "hex": TAO_INK},
            {"name": "Tao Blue", "kind": "accent", "role_en": "UI Accents", "role_fr": "Accents UI", "hex": TAO_BLUE},
            {"name": "Oceanic Teal", "kind": "text", "role_en": "Types & Classes", "role_fr": "Types & Classes", "hex": "#0F6E6A"},
            {"name": "Forest Spruce", "kind": "text", "role_en": "Strings", "role_fr": "Chaînes", "hex": "#236B48"},
            {"name": "Wood Accent", "kind": "accent", "role_en": "Workbench Detail", "role_fr": "Détail établi", "hex": WOOD_LIT},
        ],
    },
]

ANSI_ORDER = [
    "black",
    "red",
    "green",
    "yellow",
    "blue",
    "magenta",
    "cyan",
    "white",
    "bright_black",
    "bright_red",
    "bright_green",
    "bright_yellow",
    "bright_blue",
    "bright_magenta",
    "bright_cyan",
    "bright_white",
]

APPS_META = [
    {
        "id": "vscode",
        "name": "VS Code",
        "kind": "editor",
        "install_hint_en": "Copy studio/themes/vscode/ into ~/.vscode/extensions/boostao-themes/ and select Boostao in Color Theme.",
        "install_hint_fr": "Copiez studio/themes/vscode/ dans ~/.vscode/extensions/boostao-themes/ puis choisissez Boostao dans Thème de couleur.",
    },
    {
        "id": "ghostty",
        "name": "Ghostty",
        "kind": "terminal",
        "install_hint_en": "Copy into ~/.config/ghostty/themes/ and add `theme = boostao-midnight` to ~/.config/ghostty/config.",
        "install_hint_fr": "Copiez dans ~/.config/ghostty/themes/ et ajoutez `theme = boostao-midnight` dans ~/.config/ghostty/config.",
    },
    {
        "id": "warp",
        "name": "Warp",
        "kind": "terminal",
        "install_hint_en": "Copy into ~/.warp/themes/ and select under Settings → Appearance → Themes.",
        "install_hint_fr": "Copiez dans ~/.warp/themes/ puis sélectionnez sous Réglages → Apparence → Thèmes.",
    },
    {
        "id": "alacritty",
        "name": "Alacritty",
        "kind": "terminal",
        "install_hint_en": "Copy into ~/.config/alacritty/themes/ and import in alacritty.toml under `[general] import = [...]`.",
        "install_hint_fr": "Copiez dans ~/.config/alacritty/themes/ puis importez dans alacritty.toml sous `[general] import = [...]`.",
    },
    {
        "id": "kitty",
        "name": "Kitty",
        "kind": "terminal",
        "install_hint_en": "Copy into ~/.config/kitty/themes/ and add `include themes/boostao-midnight.conf` to kitty.conf.",
        "install_hint_fr": "Copiez dans ~/.config/kitty/themes/ et ajoutez `include themes/boostao-midnight.conf` dans kitty.conf.",
    },
]


# ---------------------------------------------------------------------------
# Generators per Target Application
# ---------------------------------------------------------------------------

def build_vscode_theme(theme: dict[str, Any]) -> dict[str, Any]:
    ui = theme["ui"]
    sx = theme["syntax"]
    ansi = theme["ansi"]
    is_light = theme["mode"] == "light"

    # Translucent overlays derived cleanly from theme colors
    sel_hi = f"{ui['selection_bg']}99" if not is_light else "#11AEED26"
    word_hi = "#11AEED24" if not is_light else "#0974A31C"
    word_hi_strong = "#7CE3FF33" if not is_light else "#0974A330"
    find_bg = "#7CE3FF44" if not is_light else "#11AEED40"
    find_hi = "#11AEED29" if not is_light else "#11AEED22"
    indent_bg = "#1A2535" if theme["id"] == "midnight" else ("#123857" if theme["id"] == "blueprint" else "#DFD8CA")
    indent_active = "#2C4259" if theme["id"] == "midnight" else ("#215B87" if theme["id"] == "blueprint" else "#B8AEA0")
    diff_add_bg = "#66C28F22" if not is_light else "#236B481C"
    diff_del_bg = "#F07A6524" if not is_light else "#B538271A"
    diff_add_line = "#66C28F14" if not is_light else "#236B4812"
    diff_del_line = "#F07A6516" if not is_light else "#B5382712"
    scroll_bg = "#A3ABB333" if not is_light else "#434C5629"
    scroll_hover = "#A3ABB355" if not is_light else "#434C5647"
    scroll_active = "#11AEED88" if not is_light else "#0974A366"
    shadow = "#00000080" if not is_light else "#12111022"
    list_active_bg = "#13344D" if theme["id"] == "midnight" else ("#154970" if theme["id"] == "blueprint" else "#D3EBF9")
    list_inactive_bg = "#102133" if theme["id"] == "midnight" else ("#103756" if theme["id"] == "blueprint" else "#E2DDD2")
    bracket_bg = "#11AEED2B" if not is_light else "#11AEED29"

    colors = {
        # Base
        "focusBorder": ui["accent"],
        "foreground": ui["fg"],
        "disabledForeground": ui["fg_muted"],
        "widget.shadow": shadow,
        "selection.background": ui["selection_bg"],
        "descriptionForeground": ui["fg_muted"],
        "errorForeground": sx["error"],
        "icon.foreground": ui["fg_muted"],
        # Window
        "window.activeBorder": ui["border_strong"],
        "window.inactiveBorder": ui["border"],
        # Text
        "textLink.foreground": ui["accent_text"],
        "textLink.activeForeground": ui["accent_text_surface"],
        "textCodeBlock.background": ui["surface"],
        "textBlockQuote.background": ui["surface"],
        "textBlockQuote.border": ui["accent"],
        "textPreformat.foreground": sx["function"],
        # Buttons & Badges
        "button.background": ui["accent"],
        "button.foreground": ui["accent_fg"],
        "button.hoverBackground": ui["accent_hover"],
        "button.secondaryBackground": ui["elevated"],
        "button.secondaryForeground": ui["fg"],
        "button.secondaryHoverBackground": ui["hover_bg"],
        "badge.background": ui["badge_bg"],
        "badge.foreground": ui["badge_fg"],
        # Inputs & Dropdowns
        "dropdown.background": ui["input_bg"],
        "dropdown.border": ui["border"],
        "dropdown.foreground": ui["fg"],
        "input.background": ui["input_bg"],
        "input.border": ui["border"],
        "input.foreground": ui["fg"],
        "input.placeholderForeground": ui["fg_muted"],
        "inputOption.activeBorder": ui["accent"],
        "inputOption.activeBackground": list_active_bg,
        "inputOption.activeForeground": ui["fg"],
        # Scrollbars & Progress
        "scrollbar.shadow": shadow,
        "scrollbarSlider.background": scroll_bg,
        "scrollbarSlider.hoverBackground": scroll_hover,
        "scrollbarSlider.activeBackground": scroll_active,
        "progressBar.background": ui["accent"],
        # Lists & Trees
        "list.activeSelectionBackground": list_active_bg,
        "list.activeSelectionForeground": ui["fg"],
        "list.inactiveSelectionBackground": list_inactive_bg,
        "list.inactiveSelectionForeground": ui["fg"],
        "list.hoverBackground": ui["hover_bg"],
        "list.focusOutline": ui["accent"],
        "list.highlightForeground": ui["accent_text_surface"],
        "list.errorForeground": sx["error"],
        "list.warningForeground": sx["warning"],
        # Activity Bar
        "activityBar.background": ui["surface"],
        "activityBar.foreground": ui["fg"],
        "activityBar.inactiveForeground": ui["fg_muted"],
        "activityBar.border": ui["border"],
        "activityBar.activeBorder": ui["accent"],
        "activityBarBadge.background": ui["badge_bg"],
        "activityBarBadge.foreground": ui["badge_fg"],
        # Side Bar
        "sideBar.background": ui["surface"],
        "sideBar.foreground": ui["fg"],
        "sideBar.border": ui["border"],
        "sideBarTitle.foreground": ui["fg"],
        "sideBarSectionHeader.background": ui["surface"],
        "sideBarSectionHeader.foreground": ui["fg_muted"],
        "sideBarSectionHeader.border": ui["border"],
        # Editor Groups & Tabs
        "editorGroup.border": ui["border"],
        "editorGroupHeader.tabsBackground": ui["surface"],
        "editorGroupHeader.tabsBorder": ui["border"],
        "tab.activeBackground": ui["tab_active_bg"],
        "tab.activeForeground": ui["tab_active_fg"],
        "tab.activeBorderTop": ui["tab_border_top"],
        "tab.unfocusedActiveBorderTop": ui["border_strong"],
        "tab.inactiveBackground": ui["tab_inactive_bg"],
        "tab.inactiveForeground": ui["tab_inactive_fg"],
        "tab.border": ui["border"],
        "tab.hoverBackground": ui["hover_bg"],
        # Editor
        "editor.background": ui["bg"],
        "editor.foreground": ui["fg"],
        "editorLineNumber.foreground": ui["gutter_fg"],
        "editorLineNumber.activeForeground": ui["gutter_active_fg"],
        "editorCursor.foreground": ui["cursor"],
        "editorCursor.background": ui["cursor_text"],
        "editor.selectionBackground": ui["selection_bg"],
        "editor.inactiveSelectionBackground": sel_hi,
        "editor.selectionHighlightBackground": sel_hi,
        "editor.wordHighlightBackground": word_hi,
        "editor.wordHighlightStrongBackground": word_hi_strong,
        "editor.findMatchBackground": find_bg,
        "editor.findMatchHighlightBackground": find_hi,
        "editor.findMatchBorder": ui["accent"],
        "editor.lineHighlightBackground": ui["line_highlight"],
        "editor.lineHighlightBorder": "#00000000",
        "editorIndentGuide.background1": indent_bg,
        "editorIndentGuide.activeBackground1": indent_active,
        "editorRuler.foreground": indent_bg,
        "editorBracketMatch.background": bracket_bg,
        "editorBracketMatch.border": ui["accent"],
        "editorBracketHighlight.foreground1": sx["keyword"],
        "editorBracketHighlight.foreground2": sx["type"],
        "editorBracketHighlight.foreground3": sx["constant"],
        "editorBracketHighlight.foreground4": sx["string"],
        "editorError.foreground": sx["error"],
        "editorWarning.foreground": sx["warning"],
        "editorInfo.foreground": sx["info"],
        "editorHint.foreground": sx["type"],
        # Gutter & Diff
        "editorGutter.addedBackground": sx["diff_add"],
        "editorGutter.modifiedBackground": sx["diff_mod"],
        "editorGutter.deletedBackground": sx["diff_del"],
        "diffEditor.insertedTextBackground": diff_add_bg,
        "diffEditor.removedTextBackground": diff_del_bg,
        "diffEditor.insertedLineBackground": diff_add_line,
        "diffEditor.removedLineBackground": diff_del_line,
        # Widgets & Peek
        "editorWidget.background": ui["surface"],
        "editorWidget.border": ui["border_strong"],
        "editorSuggestWidget.background": ui["surface"],
        "editorSuggestWidget.border": ui["border_strong"],
        "editorSuggestWidget.foreground": ui["fg"],
        "editorSuggestWidget.selectedBackground": list_active_bg,
        "editorSuggestWidget.highlightForeground": ui["accent_text_surface"],
        "editorHoverWidget.background": ui["surface"],
        "editorHoverWidget.border": ui["border_strong"],
        "peekView.border": ui["accent"],
        "peekViewEditor.background": ui["panel_bg"],
        "peekViewResult.background": ui["surface"],
        "peekViewTitle.background": ui["surface"],
        "peekViewTitleLabel.foreground": ui["fg"],
        # Panel
        "panel.background": ui["panel_bg"],
        "panel.border": ui["border"],
        "panelTitle.activeBorder": ui["accent"],
        "panelTitle.activeForeground": ui["fg"],
        "panelTitle.inactiveForeground": ui["fg_muted"],
        # Status Bar & Title Bar
        "statusBar.background": ui["status_bg"],
        "statusBar.foreground": ui["status_fg"],
        "statusBar.border": ui["border"],
        "statusBar.debuggingBackground": ui["accent"],
        "statusBar.debuggingForeground": ui["accent_fg"],
        "statusBar.noFolderBackground": ui["status_bg"],
        "statusBarItem.hoverBackground": ui["hover_bg"],
        "statusBarItem.remoteBackground": ui["accent"],
        "statusBarItem.remoteForeground": ui["accent_fg"],
        "titleBar.activeBackground": ui["title_bg"],
        "titleBar.activeForeground": ui["title_fg"],
        "titleBar.inactiveBackground": ui["surface"],
        "titleBar.inactiveForeground": ui["fg_muted"],
        "titleBar.border": ui["border"],
        # Breadcrumbs
        "breadcrumb.foreground": ui["fg_muted"],
        "breadcrumb.focusForeground": ui["fg"],
        "breadcrumb.activeSelectionForeground": ui["accent_text"],
        # Git Decorations
        "gitDecoration.addedResourceForeground": sx["diff_add"],
        "gitDecoration.modifiedResourceForeground": sx["diff_mod"],
        "gitDecoration.deletedResourceForeground": sx["diff_del"],
        "gitDecoration.untrackedResourceForeground": sx["diff_add"],
        "gitDecoration.ignoredResourceForeground": ui["fg_muted"],
        "gitDecoration.conflictingResourceForeground": sx["error"],
        # Integrated Terminal
        "terminal.background": ui["bg"],
        "terminal.foreground": ui["fg"],
        "terminalCursor.foreground": ui["cursor"],
        "terminalCursor.background": ui["cursor_text"],
        "terminal.selectionBackground": ui["selection_bg"],
        "terminal.ansiBlack": ansi["black"],
        "terminal.ansiRed": ansi["red"],
        "terminal.ansiGreen": ansi["green"],
        "terminal.ansiYellow": ansi["yellow"],
        "terminal.ansiBlue": ansi["blue"],
        "terminal.ansiMagenta": ansi["magenta"],
        "terminal.ansiCyan": ansi["cyan"],
        "terminal.ansiWhite": ansi["white"],
        "terminal.ansiBrightBlack": ansi["bright_black"],
        "terminal.ansiBrightRed": ansi["bright_red"],
        "terminal.ansiBrightGreen": ansi["bright_green"],
        "terminal.ansiBrightYellow": ansi["bright_yellow"],
        "terminal.ansiBrightBlue": ansi["bright_blue"],
        "terminal.ansiBrightMagenta": ansi["bright_magenta"],
        "terminal.ansiBrightCyan": ansi["bright_cyan"],
        "terminal.ansiBrightWhite": ansi["bright_white"],
    }

    semantic_token_colors = {
        "comment": {"foreground": sx["comment"], "fontStyle": "italic"},
        "keyword": sx["keyword"],
        "function": sx["function"],
        "method": sx["function"],
        "class": sx["type"],
        "interface": sx["type"],
        "type": sx["type"],
        "struct": sx["type"],
        "enum": sx["type"],
        "enumMember": sx["constant"],
        "namespace": sx["type"],
        "variable": sx["variable"],
        "variable.readonly": sx["constant"],
        "parameter": sx["parameter"],
        "property": sx["property"],
        "string": sx["string"],
        "number": sx["number"],
        "operator": sx["operator"],
        "decorator": sx["constant"],
        "macro": sx["storage"],
    }

    token_colors = [
        {
            "name": "Comments",
            "scope": ["comment", "punctuation.definition.comment"],
            "settings": {"foreground": sx["comment"], "fontStyle": "italic"},
        },
        {
            "name": "Keywords & Control Flow",
            "scope": [
                "keyword",
                "keyword.control",
                "keyword.operator.new",
                "keyword.operator.expression",
                "keyword.operator.logical",
            ],
            "settings": {"foreground": sx["keyword"]},
        },
        {
            "name": "Storage & Modifiers",
            "scope": ["storage", "storage.type", "storage.modifier"],
            "settings": {"foreground": sx["storage"]},
        },
        {
            "name": "Operators",
            "scope": ["keyword.operator", "punctuation.accessor"],
            "settings": {"foreground": sx["operator"]},
        },
        {
            "name": "Functions & Methods",
            "scope": [
                "entity.name.function",
                "meta.function-call entity.name.function",
                "support.function",
                "meta.method-call",
            ],
            "settings": {"foreground": sx["function"]},
        },
        {
            "name": "Types, Classes & Interfaces",
            "scope": [
                "entity.name.type",
                "entity.name.class",
                "entity.name.namespace",
                "entity.other.inherited-class",
                "support.type",
                "support.class",
                "meta.type.annotation",
            ],
            "settings": {"foreground": sx["type"]},
        },
        {
            "name": "Strings",
            "scope": [
                "string",
                "string.quoted",
                "string.template",
                "punctuation.definition.string",
            ],
            "settings": {"foreground": sx["string"]},
        },
        {
            "name": "String Escapes & Regex",
            "scope": ["constant.character.escape", "string.regexp"],
            "settings": {"foreground": sx["constant"]},
        },
        {
            "name": "Numbers & Units",
            "scope": ["constant.numeric", "keyword.other.unit"],
            "settings": {"foreground": sx["number"]},
        },
        {
            "name": "Constants & Booleans",
            "scope": [
                "constant.language",
                "constant.other",
                "variable.other.constant",
                "variable.other.enummember",
            ],
            "settings": {"foreground": sx["constant"]},
        },
        {
            "name": "Variables",
            "scope": ["variable", "variable.other.readwrite"],
            "settings": {"foreground": sx["variable"]},
        },
        {
            "name": "Parameters",
            "scope": ["variable.parameter"],
            "settings": {"foreground": sx["parameter"]},
        },
        {
            "name": "Properties & Object Keys",
            "scope": [
                "variable.other.property",
                "variable.other.object.property",
                "meta.object-literal.key",
                "support.type.property-name",
            ],
            "settings": {"foreground": sx["property"]},
        },
        {
            "name": "Punctuation & Delimiters",
            "scope": [
                "punctuation.separator",
                "punctuation.terminator",
                "punctuation.section",
                "meta.brace",
            ],
            "settings": {"foreground": sx["punctuation"]},
        },
        {
            "name": "HTML / XML / JSX Tags",
            "scope": ["entity.name.tag", "punctuation.definition.tag"],
            "settings": {"foreground": sx["tag"]},
        },
        {
            "name": "HTML / JSX Attributes",
            "scope": ["entity.other.attribute-name"],
            "settings": {"foreground": sx["attribute"]},
        },
        {
            "name": "CSS Selectors & Properties",
            "scope": [
                "entity.other.attribute-name.class.css",
                "entity.other.attribute-name.id.css",
            ],
            "settings": {"foreground": sx["type"]},
        },
        {
            "name": "JSON & YAML Keys",
            "scope": [
                "support.type.property-name.json",
                "entity.name.tag.yaml",
                "support.type.property-name.toml",
            ],
            "settings": {"foreground": sx["property"]},
        },
        {
            "name": "Markdown Headings",
            "scope": ["markup.heading", "entity.name.section.markdown"],
            "settings": {"foreground": sx["keyword"], "fontStyle": "bold"},
        },
        {
            "name": "Markdown Bold",
            "scope": ["markup.bold"],
            "settings": {"foreground": sx["constant"], "fontStyle": "bold"},
        },
        {
            "name": "Markdown Italic",
            "scope": ["markup.italic"],
            "settings": {"foreground": sx["property"], "fontStyle": "italic"},
        },
        {
            "name": "Markdown Inline Code",
            "scope": ["markup.inline.raw", "markup.fenced_code.block"],
            "settings": {"foreground": sx["string"]},
        },
        {
            "name": "Markdown Links",
            "scope": ["markup.underline.link", "string.other.link.title"],
            "settings": {"foreground": sx["function"]},
        },
        {
            "name": "Markdown Quotes",
            "scope": ["markup.quote"],
            "settings": {"foreground": sx["comment"], "fontStyle": "italic"},
        },
        {
            "name": "Diff Inserted",
            "scope": ["markup.inserted", "meta.diff.header.to-file"],
            "settings": {"foreground": sx["diff_add"]},
        },
        {
            "name": "Diff Changed",
            "scope": ["markup.changed"],
            "settings": {"foreground": sx["diff_mod"]},
        },
        {
            "name": "Diff Deleted",
            "scope": ["markup.deleted", "meta.diff.header.from-file"],
            "settings": {"foreground": sx["diff_del"]},
        },
        {
            "name": "Invalid & Errors",
            "scope": ["invalid", "invalid.illegal"],
            "settings": {"foreground": sx["error"], "fontStyle": "underline"},
        },
    ]

    return {
        "$schema": "vscode://schemas/color-theme",
        "name": theme["name"],
        "type": theme["mode"],
        "semanticHighlighting": True,
        "colors": colors,
        "semanticTokenColors": semantic_token_colors,
        "tokenColors": token_colors,
    }


def build_vscode_package_json() -> dict[str, Any]:
    return {
        "name": "boostao-themes",
        "displayName": "Boostao Official Themes",
        "description": (
            "Official Boostao developer colour themes — Midnight, Blueprint, and "
            "Daylight Cream. Crafted from boostao.ca visual identity with WCAG AA+ readability."
        ),
        "version": "1.0.0",
        "publisher": "boostao",
        "license": "MIT",
        "engines": {"vscode": "^1.80.0"},
        "categories": ["Themes"],
        "keywords": [
            "boostao",
            "theme",
            "color-theme",
            "dark",
            "light",
            "midnight",
            "blueprint",
            "daylight",
            "cream",
        ],
        "homepage": "https://boostao.ca/studio/#themes",
        "repository": {
            "type": "git",
            "url": "https://github.com/Boostao/boostao",
        },
        "contributes": {
            "themes": [
                {
                    "label": t["name"],
                    "uiTheme": t["vscode_ui_theme"],
                    "path": f"./{t['slug']}-color-theme.json",
                }
                for t in DEV_THEMES
            ]
        },
    }


def build_ghostty_theme(theme: dict[str, Any]) -> str:
    ui = theme["ui"]
    ansi = theme["ansi"]
    lines = [
        f"# {theme['name']} — Official Boostao Theme ({theme['pairing']})",
        "# https://boostao.ca/studio/#themes",
        "",
    ]
    for idx, key in enumerate(ANSI_ORDER):
        lines.append(f"palette = {idx}={ansi[key]}")
    lines.extend(
        [
            f"background = {ui['bg']}",
            f"foreground = {ui['fg']}",
            f"cursor-color = {ui['cursor']}",
            f"cursor-text = {ui['cursor_text']}",
            f"selection-background = {ui['selection_bg']}",
            f"selection-foreground = {ui['selection_fg']}",
            "",
        ]
    )
    return "\n".join(lines)


def build_warp_theme(theme: dict[str, Any]) -> str:
    ui = theme["ui"]
    ansi = theme["ansi"]
    warp_accent = ui["accent_text"] if theme["mode"] == "light" else ui["accent"]
    lines = [
        f"# {theme['name']} — Official Boostao Theme ({theme['pairing']})",
        "# https://boostao.ca/studio/#themes",
        f"name: {theme['name']}",
        f"accent: '{warp_accent}'",
        f"cursor: '{ui['cursor']}'",
        f"background: '{ui['bg']}'",
        f"foreground: '{ui['fg']}'",
        f"details: {theme['warp_details']}",
        "terminal_colors:",
        "  normal:",
        f"    black: '{ansi['black']}'",
        f"    red: '{ansi['red']}'",
        f"    green: '{ansi['green']}'",
        f"    yellow: '{ansi['yellow']}'",
        f"    blue: '{ansi['blue']}'",
        f"    magenta: '{ansi['magenta']}'",
        f"    cyan: '{ansi['cyan']}'",
        f"    white: '{ansi['white']}'",
        "  bright:",
        f"    black: '{ansi['bright_black']}'",
        f"    red: '{ansi['bright_red']}'",
        f"    green: '{ansi['bright_green']}'",
        f"    yellow: '{ansi['bright_yellow']}'",
        f"    blue: '{ansi['bright_blue']}'",
        f"    magenta: '{ansi['bright_magenta']}'",
        f"    cyan: '{ansi['bright_cyan']}'",
        f"    white: '{ansi['bright_white']}'",
        "",
    ]
    return "\n".join(lines)


def build_alacritty_theme(theme: dict[str, Any]) -> str:
    ui = theme["ui"]
    ansi = theme["ansi"]
    lines = [
        f"# {theme['name']} — Official Boostao Theme ({theme['pairing']})",
        "# https://boostao.ca/studio/#themes",
        "",
        "[colors.primary]",
        f'background = "{ui["bg"]}"',
        f'foreground = "{ui["fg"]}"',
        f'dim_foreground = "{ui["fg_muted"]}"',
        f'bright_foreground = "{ansi["bright_white"]}"',
        "",
        "[colors.cursor]",
        f'text = "{ui["cursor_text"]}"',
        f'cursor = "{ui["cursor"]}"',
        "",
        "[colors.vi_mode_cursor]",
        f'text = "{ui["cursor_text"]}"',
        f'cursor = "{ui["vi_cursor"]}"',
        "",
        "[colors.search.matches]",
        f'foreground = "{ui["search_fg"]}"',
        f'background = "{ui["search_bg"]}"',
        "",
        "[colors.search.focused_match]",
        f'foreground = "{ui["search_focus_fg"]}"',
        f'background = "{ui["search_focus_bg"]}"',
        "",
        "[colors.hints.start]",
        f'foreground = "{ui["search_focus_fg"]}"',
        f'background = "{ui["search_focus_bg"]}"',
        "",
        "[colors.hints.end]",
        f'foreground = "{ui["accent_fg"]}"',
        f'background = "{ui["accent"]}"',
        "",
        "[colors.selection]",
        f'text = "{ui["selection_fg"]}"',
        f'background = "{ui["selection_bg"]}"',
        "",
        "[colors.normal]",
        f'black = "{ansi["black"]}"',
        f'red = "{ansi["red"]}"',
        f'green = "{ansi["green"]}"',
        f'yellow = "{ansi["yellow"]}"',
        f'blue = "{ansi["blue"]}"',
        f'magenta = "{ansi["magenta"]}"',
        f'cyan = "{ansi["cyan"]}"',
        f'white = "{ansi["white"]}"',
        "",
        "[colors.bright]",
        f'black = "{ansi["bright_black"]}"',
        f'red = "{ansi["bright_red"]}"',
        f'green = "{ansi["bright_green"]}"',
        f'yellow = "{ansi["bright_yellow"]}"',
        f'blue = "{ansi["bright_blue"]}"',
        f'magenta = "{ansi["bright_magenta"]}"',
        f'cyan = "{ansi["bright_cyan"]}"',
        f'white = "{ansi["bright_white"]}"',
        "",
    ]
    return "\n".join(lines)


def build_kitty_theme(theme: dict[str, Any]) -> str:
    ui = theme["ui"]
    ansi = theme["ansi"]
    sx = theme["syntax"]
    lines = [
        "# vim:ft=kitty",
        f"## name: {theme['name']}",
        "## author: Boostao (https://boostao.ca/studio/#themes)",
        "## license: MIT",
        f"## blurb: {theme['tagline_en']}",
        "",
        f"foreground              {ui['fg']}",
        f"background              {ui['bg']}",
        f"selection_foreground    {ui['selection_fg']}",
        f"selection_background    {ui['selection_bg']}",
        "",
        f"cursor                  {ui['cursor']}",
        f"cursor_text_color       {ui['cursor_text']}",
        "",
        f"url_color               {ui['accent_text']}",
        "",
        f"active_border_color     {ui['accent']}",
        f"inactive_border_color   {ui['border']}",
        f"bell_border_color       {sx['warning']}",
        "",
        f"wayland_titlebar_color  {ui['surface']}",
        f"macos_titlebar_color    {ui['surface']}",
        "",
        f"active_tab_foreground   {ui['accent_fg']}",
        f"active_tab_background   {ui['accent']}",
        f"inactive_tab_foreground {ui['tab_inactive_fg']}",
        f"inactive_tab_background {ui['tab_inactive_bg']}",
        f"tab_bar_background      {ui['surface']}",
        "",
        f"mark1_foreground        {ui['search_fg']}",
        f"mark1_background        {ui['search_bg']}",
        f"mark2_foreground        {ui['search_focus_fg']}",
        f"mark2_background        {ui['search_focus_bg']}",
        f"mark3_foreground        {ui['accent_fg']}",
        f"mark3_background        {ui['accent']}",
        "",
        "# The 16 terminal colors",
    ]
    pair_labels = [
        ("black", 0, 8),
        ("red", 1, 9),
        ("green", 2, 10),
        ("yellow", 3, 11),
        ("blue", 4, 12),
        ("magenta", 5, 13),
        ("cyan", 6, 14),
        ("white", 7, 15),
    ]
    for name, n_idx, b_idx in pair_labels:
        lines.append(f"# {name}")
        lines.append(f"color{n_idx:<2d} {ansi[name]}")
        lines.append(f"color{b_idx:<2d} {ansi['bright_' + name]}")
    lines.append("")
    return "\n".join(lines)


def build_readme(wcag_summary: dict[str, dict[str, Any]]) -> str:
    rows = []
    for t in DEV_THEMES:
        w = wcag_summary[t["id"]]
        rows.append(
            f"| **{t['name']}** | `{t['mode']}` | `{t['ui']['bg']}` | `{t['ui']['fg']}` "
            f"| `{t['ui']['accent']}` | **{w['fg_bg_ratio']:.2f}:1** (AAA) "
            f"| **{w['min_syntax_ratio']:.2f}:1** (AA+) |"
        )
    table = "\n".join(rows)

    return f"""# Boostao Developer Theme Pack · Pack de thèmes développeur Boostao

Official colour themes crafted from the [Boostao visual identity](https://boostao.ca/studio/#themes) — **Midnight**, **Blueprint**, and **Daylight Cream** — for **VS Code**, **Ghostty**, **Warp**, **Alacritty**, and **Kitty**.

Thèmes officiels issus de l'identité visuelle **Boostao** — **Minuit**, **Bleu Plan** et **Crème Jour** — pour **VS Code**, **Ghostty**, **Warp**, **Alacritty** et **Kitty**.

---

## Palettes & WCAG 2.1 Verification

Every primary text, UI chrome, and syntax token passes **WCAG 2.1 AA (≥ 4.5:1)** on its ground.

| Theme | Mode | Ground | Foreground | Signal | Text Contrast | Min Syntax Contrast |
| --- | --- | --- | --- | --- | --- | --- |
{table}

---

## Installation · Guide d'installation

### 1. VS Code (`vscode/`)

**Local install / Installation locale (macOS & Linux):**

```bash
mkdir -p ~/.vscode/extensions/boostao-themes
cp -R vscode/* ~/.vscode/extensions/boostao-themes/
```

Then reload VS Code (`Cmd/Ctrl + Shift + P` → **Preferences: Color Theme** → choose **Boostao Midnight**, **Boostao Blueprint**, or **Boostao Daylight Cream**).

*Package as `.vsix` (optional):* `cd vscode && npx @vscode/vsce package`

---

### 2. Ghostty (`ghostty/`)

```bash
mkdir -p ~/.config/ghostty/themes
cp ghostty/boostao-* ~/.config/ghostty/themes/
```

Add to `~/.config/ghostty/config`:

```ini
theme = boostao-midnight
# or: boostao-blueprint | boostao-daylight-cream
# Auto light/dark (macOS/Linux):
# theme = dark:boostao-midnight,light:boostao-daylight-cream
```

---

### 3. Warp (`warp/`)

```bash
mkdir -p ~/.warp/themes
cp warp/boostao_*.yaml ~/.warp/themes/
```

*(Windows: copy into `%AppData%\\warp\\Warp\\data\\themes\\`)*

Open Warp → **Settings → Appearance → Themes** and pick **Boostao Midnight**, **Boostao Blueprint**, or **Boostao Daylight Cream**.

---

### 4. Alacritty (`alacritty/`)

```bash
mkdir -p ~/.config/alacritty/themes
cp alacritty/boostao-*.toml ~/.config/alacritty/themes/
```

Import in `~/.config/alacritty/alacritty.toml`:

```toml
[general]
import = ["~/.config/alacritty/themes/boostao-midnight.toml"]
# or: boostao-blueprint.toml | boostao-daylight-cream.toml
```

---

### 5. Kitty (`kitty/`)

```bash
mkdir -p ~/.config/kitty/themes
cp kitty/boostao-*.conf ~/.config/kitty/themes/
```

Include in `~/.config/kitty/kitty.conf`:

```conf
include themes/boostao-midnight.conf
# or: themes/boostao-blueprint.conf | themes/boostao-daylight-cream.conf
```

---

## Regenerating & Validating

All files in this folder are deterministically built and validated (JSON / TOML / YAML / Ghostty / Kitty syntax + WCAG contrast checks) by:

```bash
python3 studio/scripts/build_dev_themes.py
```

*Boostao · Tao's Workshop · Québec — Français & English · [boostao.ca/studio/#themes](https://boostao.ca/studio/#themes)*
"""


# ---------------------------------------------------------------------------
# Validation Suite (Syntax + WCAG 2.1 Contrast)
# ---------------------------------------------------------------------------

def validate_wcag(theme: dict[str, Any]) -> dict[str, Any]:
    ui = theme["ui"]
    sx = theme["syntax"]
    ansi = theme["ansi"]
    bg = ui["bg"]
    surface = ui["surface"]
    errors: list[str] = []
    checks: dict[str, float] = {}

    def require(label: str, fg: str, ground: str, min_ratio: float) -> float:
        r = round(contrast_ratio(fg, ground), 2)
        checks[label] = r
        if r < min_ratio:
            errors.append(
                f"[{theme['id']}] {label} ({fg} on {ground}) = {r:.2f}:1 < {min_ratio}:1"
            )
        return r

    fg_bg = require("ui.fg_on_bg", ui["fg"], bg, 7.0)
    require("ui.fg_on_surface", ui["fg"], surface, 7.0)
    require("ui.fg_muted_on_bg", ui["fg_muted"], bg, 4.5)
    require("ui.fg_muted_on_surface", ui["fg_muted"], surface, 4.5)
    require("ui.accent_fg_on_accent", ui["accent_fg"], ui["accent"], 4.5)
    require("ui.accent_text_on_bg", ui["accent_text"], bg, 4.5)
    require("ui.accent_text_on_surface", ui["accent_text_surface"], surface, 4.5)
    require("ui.selection_fg_on_bg", ui["selection_fg"], ui["selection_bg"], 4.5)
    require("ui.cursor_text_on_cursor", ui["cursor_text"], ui["cursor"], 4.5)
    require("ui.status_fg_on_bg", ui["status_fg"], ui["status_bg"], 7.0)
    require("ui.gutter_fg_on_bg", ui["gutter_fg"], bg, 4.5)
    require("ui.search_fg_on_bg", ui["search_fg"], ui["search_bg"], 4.5)
    require("ui.search_focus_fg_on_bg", ui["search_focus_fg"], ui["search_focus_bg"], 4.5)

    syntax_ratios: list[float] = []
    for token_name, token_hex in sx.items():
        r = require(f"syntax.{token_name}", token_hex, bg, 4.5)
        syntax_ratios.append(r)

    # Chromatic ANSI foreground colors + muted bright_black must clear 4.5:1 on bg
    ansi_fg_keys = [
        "red",
        "green",
        "yellow",
        "blue",
        "magenta",
        "cyan",
        "bright_black",
        "bright_red",
        "bright_green",
        "bright_yellow",
        "bright_blue",
        "bright_magenta",
        "bright_cyan",
    ]
    if theme["mode"] == "dark":
        ansi_fg_keys.extend(["white", "bright_white"])
    else:
        ansi_fg_keys.append("black")

    ansi_ratios: list[float] = []
    for k in ansi_fg_keys:
        r = require(f"ansi.{k}", ansi[k], bg, 4.5)
        ansi_ratios.append(r)

    if errors:
        raise ValueError("WCAG contrast check failed:\n  " + "\n  ".join(errors))

    return {
        "fg_bg_ratio": fg_bg,
        "comment_bg_ratio": checks["syntax.comment"],
        "min_syntax_ratio": min(syntax_ratios),
        "max_syntax_ratio": max(syntax_ratios),
        "min_ansi_ratio": min(ansi_ratios),
        "all_pass_aa": True,
        "checks": checks,
    }


def validate_ghostty_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    seen_palette: set[int] = set()
    seen_keys: set[str] = set()
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError(f"{path}:{lineno}: invalid Ghostty line: {raw!r}")
        key, val = [part.strip() for part in line.split("=", 1)]
        if key == "palette":
            idx_s, hex_v = [part.strip() for part in val.split("=", 1)]
            idx = int(idx_s)
            if not (0 <= idx <= 15) or not HEX_RE.match(hex_v):
                raise ValueError(f"{path}:{lineno}: invalid palette entry: {raw!r}")
            seen_palette.add(idx)
        else:
            if not HEX_RE.match(val):
                raise ValueError(f"{path}:{lineno}: invalid hex for {key}: {val!r}")
            seen_keys.add(key)
    required = {
        "background",
        "foreground",
        "cursor-color",
        "cursor-text",
        "selection-background",
        "selection-foreground",
    }
    if seen_palette != set(range(16)):
        raise ValueError(f"{path}: missing Ghostty palette indices: {set(range(16)) - seen_palette}")
    if not required.issubset(seen_keys):
        raise ValueError(f"{path}: missing Ghostty keys: {required - seen_keys}")


def validate_warp_file(path: Path) -> None:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: YAML root must be a mapping")
    for key in ("name", "accent", "cursor", "background", "foreground", "details", "terminal_colors"):
        if key not in data:
            raise ValueError(f"{path}: missing Warp key {key!r}")
    for key in ("accent", "cursor", "background", "foreground"):
        if not HEX_RE.match(str(data[key])):
            raise ValueError(f"{path}: invalid hex for {key}: {data[key]!r}")
    if data["details"] not in ("darker", "lighter"):
        raise ValueError(f"{path}: invalid details {data['details']!r}")
    if contrast_ratio(data["accent"], data["background"]) < 4.5:
        raise ValueError(f"{path}: Warp accent {data['accent']} fails AA on {data['background']}")
    if contrast_ratio(data["foreground"], data["background"]) < 7.0:
        raise ValueError(f"{path}: Warp foreground {data['foreground']} fails AAA on {data['background']}")
    tc = data["terminal_colors"]
    for group in ("normal", "bright"):
        for cname in ("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"):
            val = tc[group][cname]
            if not HEX_RE.match(str(val)):
                raise ValueError(f"{path}: invalid hex for {group}.{cname}: {val!r}")


def validate_alacritty_file(path: Path) -> None:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    colors = data.get("colors", {})
    for section in ("primary", "cursor", "selection", "normal", "bright"):
        if section not in colors:
            raise ValueError(f"{path}: missing [colors.{section}]")
    for group in ("normal", "bright"):
        for cname in ("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"):
            val = colors[group][cname]
            if not HEX_RE.match(str(val)):
                raise ValueError(f"{path}: invalid hex for colors.{group}.{cname}: {val!r}")


def validate_kitty_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    seen: dict[str, str] = {}
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 2:
            raise ValueError(f"{path}:{lineno}: invalid Kitty directive: {raw!r}")
        k, v = parts
        if not HEX_RE.match(v):
            raise ValueError(f"{path}:{lineno}: invalid Kitty hex for {k}: {v!r}")
        seen[k] = v
    required = {
        "foreground",
        "background",
        "selection_foreground",
        "selection_background",
        "cursor",
        "cursor_text_color",
        "url_color",
        "active_tab_foreground",
        "active_tab_background",
        *(f"color{i}" for i in range(16)),
    }
    missing = required - set(seen.keys())
    if missing:
        raise ValueError(f"{path}: missing Kitty keys: {sorted(missing)}")


def validate_vscode_dir(vscode_dir: Path) -> None:
    pkg_path = vscode_dir / "package.json"
    pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
    themes = pkg.get("contributes", {}).get("themes", [])
    if len(themes) != len(DEV_THEMES):
        raise ValueError(f"{pkg_path}: expected {len(DEV_THEMES)} themes, found {len(themes)}")
    for entry in themes:
        tpath = (vscode_dir / entry["path"]).resolve()
        if not tpath.exists():
            raise ValueError(f"{pkg_path}: theme file missing: {entry['path']}")
        tdata = json.loads(tpath.read_text(encoding="utf-8"))
        for k, v in tdata["colors"].items():
            if not HEX_ALPHA_RE.match(str(v)):
                raise ValueError(f"{tpath}: invalid VS Code color {k}={v!r}")
        if not tdata.get("tokenColors"):
            raise ValueError(f"{tpath}: empty tokenColors")


# ---------------------------------------------------------------------------
# Main Build Pipeline
# ---------------------------------------------------------------------------

def write_text(path: Path, content: str) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    return path.stat().st_size


def main() -> None:
    vscode_dir = THEMES_DIR / "vscode"
    ghostty_dir = THEMES_DIR / "ghostty"
    warp_dir = THEMES_DIR / "warp"
    alacritty_dir = THEMES_DIR / "alacritty"
    kitty_dir = THEMES_DIR / "kitty"

    # 1. Validate WCAG contrast ratios before emitting
    wcag_summary: dict[str, dict[str, Any]] = {}
    for theme in DEV_THEMES:
        wcag_summary[theme["id"]] = validate_wcag(theme)

    # 2. Generate all 5 app formats for each theme
    manifest_themes: list[dict[str, Any]] = []
    generated_files: list[Path] = []

    for theme in DEV_THEMES:
        slug = theme["slug"]
        warp_slug = theme["warp_slug"]
        w = wcag_summary[theme["id"]]

        # VS Code theme JSON
        vscode_path = vscode_dir / f"{slug}-color-theme.json"
        vscode_bytes = write_text(
            vscode_path, json.dumps(build_vscode_theme(theme), indent=2, ensure_ascii=False) + "\n"
        )
        generated_files.append(vscode_path)

        # Ghostty
        ghostty_path = ghostty_dir / slug
        ghostty_bytes = write_text(ghostty_path, build_ghostty_theme(theme))
        generated_files.append(ghostty_path)

        # Warp
        warp_path = warp_dir / f"{warp_slug}.yaml"
        warp_bytes = write_text(warp_path, build_warp_theme(theme))
        generated_files.append(warp_path)

        # Alacritty
        alacritty_path = alacritty_dir / f"{slug}.toml"
        alacritty_bytes = write_text(alacritty_path, build_alacritty_theme(theme))
        generated_files.append(alacritty_path)

        # Kitty
        kitty_path = kitty_dir / f"{slug}.conf"
        kitty_bytes = write_text(kitty_path, build_kitty_theme(theme))
        generated_files.append(kitty_path)

        # Enrich swatches with exact contrast against theme bg
        swatches = []
        for sw in theme["swatches"]:
            r = round(contrast_ratio(sw["hex"], theme["ui"]["bg"]), 2)
            if sw["kind"] == "surface":
                grade = "Surface"
            elif sw["kind"] == "accent":
                grade = "UI Accent"
            else:
                grade = wcag_grade(r)
            swatches.append(
                {
                    **sw,
                    "contrast_on_bg": r,
                    "wcag": grade,
                }
            )

        manifest_themes.append(
            {
                "id": theme["id"],
                "slug": slug,
                "name": theme["name"],
                "name_en": theme["name_en"],
                "name_fr": theme["name_fr"],
                "pairing": theme["pairing"],
                "mode": theme["mode"],
                "tagline_en": theme["tagline_en"],
                "tagline_fr": theme["tagline_fr"],
                "ui": theme["ui"],
                "syntax": theme["syntax"],
                "ansi": theme["ansi"],
                "swatches": swatches,
                "wcag": {
                    "fg_bg_ratio": w["fg_bg_ratio"],
                    "comment_bg_ratio": w["comment_bg_ratio"],
                    "min_syntax_ratio": w["min_syntax_ratio"],
                    "max_syntax_ratio": w["max_syntax_ratio"],
                    "min_ansi_ratio": w["min_ansi_ratio"],
                    "all_pass_aa": w["all_pass_aa"],
                },
                "files": {
                    "vscode": {
                        "path": f"themes/vscode/{vscode_path.name}",
                        "rel_path": f"vscode/{vscode_path.name}",
                        "filename": vscode_path.name,
                        "bytes": vscode_bytes,
                    },
                    "ghostty": {
                        "path": f"themes/ghostty/{ghostty_path.name}",
                        "rel_path": f"ghostty/{ghostty_path.name}",
                        "filename": ghostty_path.name,
                        "bytes": ghostty_bytes,
                    },
                    "warp": {
                        "path": f"themes/warp/{warp_path.name}",
                        "rel_path": f"warp/{warp_path.name}",
                        "filename": warp_path.name,
                        "bytes": warp_bytes,
                    },
                    "alacritty": {
                        "path": f"themes/alacritty/{alacritty_path.name}",
                        "rel_path": f"alacritty/{alacritty_path.name}",
                        "filename": alacritty_path.name,
                        "bytes": alacritty_bytes,
                    },
                    "kitty": {
                        "path": f"themes/kitty/{kitty_path.name}",
                        "rel_path": f"kitty/{kitty_path.name}",
                        "filename": kitty_path.name,
                        "bytes": kitty_bytes,
                    },
                },
            }
        )

    # 3. VS Code package.json
    pkg_path = vscode_dir / "package.json"
    pkg_bytes = write_text(
        pkg_path, json.dumps(build_vscode_package_json(), indent=2, ensure_ascii=False) + "\n"
    )
    generated_files.append(pkg_path)

    # 4. README.md
    readme_path = THEMES_DIR / "README.md"
    readme_bytes = write_text(readme_path, build_readme(wcag_summary))
    generated_files.append(readme_path)

    # 5. manifest.json
    manifest = {
        "schema_version": "1.0",
        "pack_name_en": "Boostao Developer Theme Pack",
        "pack_name_fr": "Pack de thèmes développeur Boostao",
        "theme_count": len(manifest_themes),
        "app_count": len(APPS_META),
        "apps": APPS_META,
        "themes": manifest_themes,
        "shared_files": {
            "vscode_package": {
                "path": "themes/vscode/package.json",
                "rel_path": "vscode/package.json",
                "filename": "package.json",
                "bytes": pkg_bytes,
            },
            "readme": {
                "path": "themes/README.md",
                "rel_path": "README.md",
                "filename": "README.md",
                "bytes": readme_bytes,
            },
        },
    }
    manifest_path = THEMES_DIR / "manifest.json"
    write_text(manifest_path, json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    generated_files.append(manifest_path)

    # 6. Validate every generated file syntax & structure
    validate_vscode_dir(vscode_dir)
    for theme in DEV_THEMES:
        validate_ghostty_file(ghostty_dir / theme["slug"])
        validate_warp_file(warp_dir / f"{theme['warp_slug']}.yaml")
        validate_alacritty_file(alacritty_dir / f"{theme['slug']}.toml")
        validate_kitty_file(kitty_dir / f"{theme['slug']}.conf")
    # Re-parse manifest.json to guarantee strict JSON
    parsed_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert len(parsed_manifest["themes"]) == 3

    # 7. Print verification summary
    total_bytes = sum(p.stat().st_size for p in generated_files)
    print(f"Generated & validated {len(generated_files)} files in {THEMES_DIR} ({total_bytes:,} bytes total)")
    print("-" * 78)
    for theme in DEV_THEMES:
        w = wcag_summary[theme["id"]]
        print(
            f"  {theme['name']:<24s} | fg/bg {w['fg_bg_ratio']:5.2f}:1 (AAA) "
            f"| comment {w['comment_bg_ratio']:4.2f}:1 "
            f"| min syntax {w['min_syntax_ratio']:4.2f}:1 "
            f"| min ANSI {w['min_ansi_ratio']:4.2f}:1 | PASS"
        )
    print("-" * 78)
    print("Parsers verified: JSON (VS Code + manifest), TOML (Alacritty), YAML (Warp), Ghostty, Kitty")


if __name__ == "__main__":
    main()

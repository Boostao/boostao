#!/usr/bin/env python3
"""
Boostao Digital Studio — Official 5-Theme Colour System & Brand Invariants.

Grounded 100% in assets/brand/tokens.json and assets/brand/brand-guide.html.
Enforces every non-negotiable Tao mark and typography invariant across all digital outputs.
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

SCRIPTS_DIR = Path(__file__).resolve().parent
STUDIO_DIR = SCRIPTS_DIR.parent
REPO_ROOT = STUDIO_DIR.parent

OUT_DIR = STUDIO_DIR / "out"
PROOFS_DIR = STUDIO_DIR / "proofs"
DIST_DIR = STUDIO_DIR / "dist"
WEB_DIR = STUDIO_DIR / "web"
CACHE_DIR = STUDIO_DIR / ".cache"
FONTS_DIR = CACHE_DIR / "fonts"
FONTS_CONF = CACHE_DIR / "fonts.conf"

# Import canonical Boostao primitives from assets/brand/primitives.py
if str(REPO_ROOT / "assets" / "brand") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "assets" / "brand"))

from primitives import (  # noqa: E402
    BRAND_TOKENS,
    TAO_BODY,
    TAO_GLASSES_KNOCKOUT,
    MOOSE_STANDING,
    MOOSE_LOOKING_UP,
    FONT_URLS,
    FONT_SHA256,
    download_verified_font,
    tao_filled,
    tao_outline,
    tao_visual_bounds,
    boostao_wordmark,
    boostao_lockup,
    measure_wordmark,
    paper_plane_outline,
    paper_plane_solid,
    pine_tree,
    moose_svg,
    corner_brackets,
    room_icon,
    _line_intersect,
    _offset_line,
    _move_toward,
)

# ---------------------------------------------------------------------------
# Official Boostao Hex Tokens (loaded from assets/brand/tokens.json)
# ---------------------------------------------------------------------------

_PAL = BRAND_TOKENS["palette"]

TAO_BLUE = _PAL["tao_blue"]
TAO_HOVER = _PAL["tao_hover"]
TAO_PALE = _PAL["tao_pale"]
TAO_DEEP = _PAL["tao_deep"]
TAO_INK = _PAL["tao_ink"]
GLOW = _PAL["glow"]
GLOW_ICE = _PAL["glow_ice"]

VAULT = _PAL["vault"]
CHARCOAL = _PAL["charcoal"]
LOUNGE = _PAL["lounge"]
BLUEPRINT = _PAL["blueprint"]
BLUEPRINT_HEAD = _PAL["blueprint_head"]
BLUEPRINT_MID = _PAL["blueprint_mid"]

CREAM = _PAL["cream"]
CREAM_DEEP = _PAL["cream_deep"]
CREAM_WARM = _PAL["cream_warm"]
SKY = _PAL["sky"]
CRT = _PAL["crt"]
SKY_DEEP = _PAL["sky_deep"]
WHITE = _PAL["white"]

SLATE_900 = _PAL["slate_900"]
SLATE_800 = _PAL["slate_800"]
SLATE_700 = _PAL["slate_700"]
SLATE_500 = _PAL["slate_500"]
SLATE_300 = _PAL["slate_300"]
MUTED_DARK = _PAL["muted_dark"]
MUTED_LIGHT = _PAL["muted_light"]

WOOD_LIT = _PAL["wood_lit"]
WOOD_SHADOW = _PAL["wood_shadow"]
LAMP = _PAL["lamp"]


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgb_to_hex(r: float, g: float, b: float) -> str:
    return "#{:02X}{:02X}{:02X}".format(
        max(0, min(255, int(round(r)))),
        max(0, min(255, int(round(g)))),
        max(0, min(255, int(round(b)))),
    )


def mix_hex(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    return rgb_to_hex(r1 + (r2 - r1) * t, g1 + (g2 - g1) * t, b1 + (b2 - b1) * t)


# ---------------------------------------------------------------------------
# Five Official Theme Palettes (Midnight, Cream, Sky, Blueprint, Signal)
# Every theme strictly protects Tao invariants:
#   tao_body is ALWAYS TAO_BLUE (#11AEED) or CHARCOAL (#121110) — NEVER Cream/White!
# ---------------------------------------------------------------------------

THEMES: dict[str, dict] = {
    "midnight": {
        "id": "midnight",
        "name_en": "Midnight",
        "name_fr": "Minuit",
        "pairing": "Pairing 01 · Midnight",
        "mode": "dark",
        "swatch": VAULT,
        "swatch_accent": TAO_BLUE,
        # Sky / atmospheric gradient stops (top -> mid -> horizon -> deep ground)
        "sky_top": "#03060C",
        "sky_mid": "#071020",
        "sky_horizon": "#0D243C",
        "bg": VAULT,
        "surface": "#0C121D",
        # Depth ridge layers (far -> near)
        "ridge_far": "#0B192B",
        "ridge_mid": "#0F243D",
        "ridge_near": "#142D47",
        "ridge_fg": "#070B12",
        # Mist & glow
        "mist": "#11AEED",
        "mist_soft": "#7CE3FF",
        "sun_core": "#E8FAFF",
        "sun_glow": "#11AEED",
        "aurora_a": "#11AEED",
        "aurora_b": "#7CE3FF",
        "aurora_c": "#0B82B5",
        # Ink, linework, accents
        "ink": CREAM,
        "ink_soft": "#9CB4C8",
        "accent": TAO_BLUE,
        "accent_bright": GLOW,
        "accent_deep": TAO_DEEP,
        "grid_line": "#7CE3FF",
        "facet_fill": TAO_BLUE,
        "facet_alt": "#0D7DB0",
        "wood": None,
        # Canonical Tao rendering (INVARIANT: body is TAO_BLUE or CHARCOAL only)
        "tao_body": TAO_BLUE,
        "tao_glasses": WHITE,
        "tao_outline": GLOW,
        "grain_sigma": 2.4,
    },
    "cream": {
        "id": "cream",
        "name_en": "Daylight Cream",
        "name_fr": "Crème Jour",
        "pairing": "Pairing 02 · Daylight",
        "mode": "light",
        "swatch": CREAM,
        "swatch_accent": TAO_INK,
        "sky_top": "#ECE6DA",
        "sky_mid": "#F2EFE9",
        "sky_horizon": "#F8F5EE",
        "bg": CREAM,
        "surface": "#EAE4D8",
        "ridge_far": "#D7E4EC",
        "ridge_mid": "#A8C6D9",
        "ridge_near": "#4E7D98",
        "ridge_fg": CHARCOAL,
        "mist": "#F6F3EC",
        "mist_soft": "#D9ECF9",
        "sun_core": "#11AEED",
        "sun_glow": "#5ED0FA",
        "aurora_a": "#11AEED",
        "aurora_b": "#5ED0FA",
        "aurora_c": "#0974A3",
        "ink": CHARCOAL,
        "ink_soft": MUTED_LIGHT,
        "accent": TAO_BLUE,
        "accent_bright": TAO_HOVER,
        "accent_deep": TAO_INK,
        "grid_line": "#0974A3",
        "facet_fill": TAO_BLUE,
        "facet_alt": TAO_INK,
        "wood": WOOD_LIT,
        "tao_body": TAO_BLUE,
        "tao_glasses": WHITE,
        "tao_outline": CHARCOAL,
        "grain_sigma": 2.6,
    },
    "sky": {
        "id": "sky",
        "name_en": "Daylight Sky",
        "name_fr": "Ciel Jour",
        "pairing": "Pairing 02 · Daylight Sky",
        "mode": "light",
        "swatch": SKY,
        "swatch_accent": TAO_BLUE,
        "sky_top": "#C8E5FA",
        "sky_mid": "#E2F2FD",
        "sky_horizon": "#F3F9FE",
        "bg": SKY,
        "surface": CRT,
        "ridge_far": "#B8D9F0",
        "ridge_mid": "#7CB4D8",
        "ridge_near": "#2B6A94",
        "ridge_fg": CHARCOAL,
        "mist": "#F2F9FE",
        "mist_soft": "#9DD6F9",
        "sun_core": "#FFFFFF",
        "sun_glow": "#38BFF3",
        "aurora_a": "#11AEED",
        "aurora_b": "#0974A3",
        "aurora_c": "#5ED0FA",
        "ink": CHARCOAL,
        "ink_soft": "#344A5C",
        "accent": TAO_BLUE,
        "accent_bright": TAO_HOVER,
        "accent_deep": TAO_INK,
        "grid_line": "#0974A3",
        "facet_fill": TAO_BLUE,
        "facet_alt": TAO_DEEP,
        "wood": None,
        "tao_body": CHARCOAL,
        "tao_glasses": WHITE,
        "tao_outline": CHARCOAL,
        "grain_sigma": 2.0,
    },
    "blueprint": {
        "id": "blueprint",
        "name_en": "Blueprint",
        "name_fr": "Bleu Plan",
        "pairing": "Pairing 03 · Blueprint",
        "mode": "dark",
        "swatch": BLUEPRINT,
        "swatch_accent": GLOW,
        "sky_top": "#061726",
        "sky_mid": BLUEPRINT,
        "sky_horizon": "#0F3654",
        "bg": BLUEPRINT,
        "surface": BLUEPRINT_HEAD,
        "ridge_far": "#0D2F4A",
        "ridge_mid": "#114063",
        "ridge_near": "#15517C",
        "ridge_fg": "#071B2B",
        "mist": "#5ED0FA",
        "mist_soft": "#7CE3FF",
        "sun_core": GLOW_ICE,
        "sun_glow": "#38BFF3",
        "aurora_a": "#7CE3FF",
        "aurora_b": "#11AEED",
        "aurora_c": "#0B82B5",
        "ink": GLOW_ICE,
        "ink_soft": "#86B8D4",
        "accent": GLOW,
        "accent_bright": GLOW_ICE,
        "accent_deep": TAO_DEEP,
        "grid_line": GLOW,
        "facet_fill": TAO_DEEP,
        "facet_alt": TAO_BLUE,
        "wood": None,
        "tao_body": TAO_BLUE,
        "tao_glasses": WHITE,
        "tao_outline": GLOW,
        "grain_sigma": 2.2,
    },
    "signal": {
        "id": "signal",
        "name_en": "Signal",
        "name_fr": "Signal",
        "pairing": "Pairing 04 · Signal",
        "mode": "vivid",
        "swatch": TAO_BLUE,
        "swatch_accent": CHARCOAL,
        "sky_top": "#0C9CD8",
        "sky_mid": TAO_BLUE,
        "sky_horizon": "#45C7F7",
        "bg": TAO_BLUE,
        "surface": TAO_HOVER,
        "ridge_far": "#0B8CC3",
        "ridge_mid": "#096D9A",
        "ridge_near": "#074B6B",
        "ridge_fg": CHARCOAL,
        "mist": "#7CE3FF",
        "mist_soft": "#E8FAFF",
        "sun_core": CREAM,
        "sun_glow": "#9EEBFF",
        "aurora_a": "#E8FAFF",
        "aurora_b": "#7CE3FF",
        "aurora_c": "#085B82",
        "ink": CHARCOAL,
        "ink_soft": "#083044",
        "accent": CHARCOAL,
        "accent_bright": CREAM,
        "accent_deep": "#075375",
        "grid_line": CHARCOAL,
        "facet_fill": CHARCOAL,
        "facet_alt": "#075375",
        "wood": None,
        # On Signal (#11AEED) ground, Tao MUST be CHARCOAL (#121110) with crisp WHITE glasses!
        "tao_body": CHARCOAL,
        "tao_glasses": WHITE,
        "tao_outline": CHARCOAL,
        "grain_sigma": 2.0,
    },
}

THEME_ORDER = ["midnight", "cream", "sky", "blueprint", "signal"]

# Target screen formats (width, height, layout_kind)
FORMATS: dict[str, dict] = {
    "desktop-4k": {
        "id": "desktop-4k",
        "w": 3840,
        "h": 2160,
        "ratio": "16:9",
        "layout": "landscape",
        "label_en": "Desktop 4K (16:9)",
        "label_fr": "Bureau 4K (16:9)",
        "res": "3840 × 2160",
    },
    "ultrawide-5k": {
        "id": "ultrawide-5k",
        "w": 5120,
        "h": 2160,
        "ratio": "21:9",
        "layout": "ultrawide",
        "label_en": "Ultrawide 5K (21:9)",
        "label_fr": "Ultra-large 5K (21:9)",
        "res": "5120 × 2160",
    },
    "laptop-16x10": {
        "id": "laptop-16x10",
        "w": 3840,
        "h": 2400,
        "ratio": "16:10",
        "layout": "laptop",
        "label_en": "Laptop / MacBook (16:10)",
        "label_fr": "Portable / MacBook (16:10)",
        "res": "3840 × 2400",
    },
    "tablet-ipad": {
        "id": "tablet-ipad",
        "w": 2732,
        "h": 2048,
        "ratio": "4:3",
        "layout": "tablet",
        "label_en": "Tablet / iPad (4:3)",
        "label_fr": "Tablette / iPad (4:3)",
        "res": "2732 × 2048",
    },
    "mobile": {
        "id": "mobile",
        "w": 1440,
        "h": 3120,
        "ratio": "9:19.5",
        "layout": "portrait",
        "label_en": "Mobile Vertical (9:19.5)",
        "label_fr": "Mobile Vertical (9:19,5)",
        "res": "1440 × 3120",
    },
}

FORMAT_ORDER = ["desktop-4k", "ultrawide-5k", "laptop-16x10", "tablet-ipad", "mobile"]


def ensure_fonts() -> None:
    """Ensure SHA-256 verified Outfit + DM Mono TTFs and a FontConfig lock file exist for rsvg-convert."""
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    for fname, url in FONT_URLS.items():
        download_verified_font(fname, url, FONTS_DIR / fname)
    FONTS_CONF.write_text(
        '<?xml version="1.0"?>\n'
        '<!DOCTYPE fontconfig SYSTEM "fonts.dtd">\n'
        "<fontconfig>\n"
        f"  <dir>{FONTS_DIR}</dir>\n"
        "  <dir>/usr/share/fonts</dir>\n"
        f"  <cachedir>{CACHE_DIR / 'fc'}</cachedir>\n"
        "</fontconfig>\n",
        encoding="utf-8",
    )


def fc_env() -> dict[str, str]:
    ensure_fonts()
    env = os.environ.copy()
    env["FONTCONFIG_FILE"] = str(FONTS_CONF)
    env["PANGOCAIRO_BACKEND"] = "fc"
    return env


def validate_tao_invariant(theme: dict) -> None:
    """Enforce Boostao Hard Invariant #1: Tao solid body is NEVER Cream or White."""
    body = theme["tao_body"].upper()
    if body not in (TAO_BLUE, CHARCOAL):
        raise ValueError(f"Brand invariant violation: tao_body={body} (must be {TAO_BLUE} or {CHARCOAL})")

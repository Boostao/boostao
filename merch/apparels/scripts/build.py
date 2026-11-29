#!/usr/bin/env python3
"""
Boostao Apparel Merch Builder — C'est Beau Corpo 2026 Local Blanks
  • Track A: Oversized 190 GSM Tee (25 Naturel + 25 Gris Charbon, Made in Canada)
  • Track B: Heavyweight Crewneck / Ouaté (25 Bleu Marin + 25 Noir, Made in Québec/Canada)

Self-contained generator script. Run from anywhere:
    python3 merch/apparels/scripts/build.py

Outputs:
  - merch/apparels/art/*.svg, *.pdf       (gitignored: print/embroidery vector art & outlined PDFs)
  - merch/apparels/mockups/*.png          (gitignored: full-res 1024x1024 studio garment renders)
  - merch/apparels/proofs/*.png           (gitignored: full-res 1920x1320 proof plates & overviews)
  - merch/apparels/web/*.webp             (tracked in Git: lightweight web assets for boostao.ca/merch/apparels/)

Requirements: python3 (Pillow, numpy), rsvg-convert, gs (Ghostscript).
Fonts (Outfit & DM Mono) are auto-cached into merch/apparels/.cache/fonts/ on first run.
"""
import argparse
import math
import os
import shutil
import subprocess
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SCRIPTS_DIR = Path(__file__).resolve().parent
APPARELS_DIR = SCRIPTS_DIR.parent
BLANKS_DIR = SCRIPTS_DIR / "blanks"
CACHE_DIR = APPARELS_DIR / ".cache"
FONTS_DIR = CACHE_DIR / "fonts"
RASTER_DIR = CACHE_DIR / "raster"
FONTS_CONF = CACHE_DIR / "fonts.conf"

ART_DIR = APPARELS_DIR / "art"
MOCKUPS_DIR = APPARELS_DIR / "mockups"
PROOFS_DIR = APPARELS_DIR / "proofs"
WEB_DIR = APPARELS_DIR / "web"

FONT_URLS = {
    "Outfit-Regular.ttf": "https://github.com/Outfitio/Outfit-Fonts/raw/main/fonts/ttf/Outfit-Regular.ttf",
    "Outfit-Medium.ttf": "https://github.com/Outfitio/Outfit-Fonts/raw/main/fonts/ttf/Outfit-Medium.ttf",
    "Outfit-SemiBold.ttf": "https://github.com/Outfitio/Outfit-Fonts/raw/main/fonts/ttf/Outfit-SemiBold.ttf",
    "Outfit-Bold.ttf": "https://github.com/Outfitio/Outfit-Fonts/raw/main/fonts/ttf/Outfit-Bold.ttf",
    "Outfit-ExtraBold.ttf": "https://github.com/Outfitio/Outfit-Fonts/raw/main/fonts/ttf/Outfit-ExtraBold.ttf",
    "DMMono-Regular.ttf": "https://github.com/googlefonts/dm-mono/raw/main/exports/DMMono-Regular.ttf",
    "DMMono-Medium.ttf": "https://github.com/googlefonts/dm-mono/raw/main/exports/DMMono-Medium.ttf",
}

# Boostao official palette (from assets/brand/brand-guide.html)
TAO_BLUE = "#11AEED"
TAO_PALE = "#5ED0FA"
TAO_DEEP = "#0B82B5"
TAO_INK = "#0974A3"
GLOW = "#7CE3FF"
GLOW_ICE = "#E8FAFF"
CHARCOAL = "#121110"
BLUEPRINT = "#092338"
CREAM = "#F2EFE9"
WHITE = "#FFFFFF"

# Garment swatch preview hexes
SWATCH_NATUREL = "#ECE5D5"
SWATCH_CHARBON = "#3B3E41"
SWATCH_NAVY = "#11223E"
SWATCH_NOIR = "#18191C"

# Official Tao body path (from assets/brand/tao.svg, 24x24 viewBox)
TAO_BODY = (
    "M5.4 2.4c-1.38.02-2.48 1.14-2.48 2.52 0 1.12.74 2.11 1.81 2.42"
    "C3.37 8.91 2.62 10.91 2.62 12.99c0 4.73 3.83 8.56 8.56 8.56h1.64"
    "c4.73 0 8.56-3.83 8.56-8.56 0-2.08-.75-4.08-2.11-5.65"
    " 1.07-.31 1.81-1.3 1.81-2.42 0-1.39-1.13-2.52-2.52-2.52"
    "s-2.52 1.13-2.52 2.52c0 .04 0 .09 0 .13"
    "-1.02-.42-2.11-.63-3.22-.63h-.64c-1.11 0-2.2.21-3.22.63"
    " 0-.04 0-.09 0-.13 0-1.39-1.13-2.52-2.52-2.52-.01 0-.02 0-.03 0z"
)

TAO_GLASSES_KNOCKOUT = (
    " M7.4 8.4 A3.6 3.6 0 0 1 11.0 12.0 L11.0 14.2 A3.6 3.6 0 0 1 3.8 14.2 L3.8 12.0 A3.6 3.6 0 0 1 7.4 8.4 Z"
    " M7.4 10.4 A1.6 1.6 0 0 1 9.0 12.0 L9.0 14.2 A1.6 1.6 0 0 1 5.8 14.2 L5.8 12.0 A1.6 1.6 0 0 1 7.4 10.4 Z"
    " M16.6 8.4 A3.6 3.6 0 0 1 20.2 12.0 L20.2 14.2 A3.6 3.6 0 0 1 13.0 14.2 L13.0 12.0 A3.6 3.6 0 0 1 16.6 8.4 Z"
    " M16.6 10.4 A1.6 1.6 0 0 1 18.2 12.0 L18.2 14.2 A1.6 1.6 0 0 1 15.0 14.2 L15.0 12.0 A1.6 1.6 0 0 1 16.6 10.4 Z"
)

# Parks-Québec geometric moose silhouettes (36x30 viewBox, facing right, hooves at y=29.0)
MOOSE_STANDING = (
    "M 5.2 29.0 L 6.3 22.8 L 4.8 18.6 "
    "C 3.6 16.8 3.6 14.2 5.4 13.0 "
    "C 8.2 12.2 11.4 11.4 14.8 9.7 "
    "C 16.8 8.8 18.6 8.8 20.4 9.6 "
    "L 21.0 8.0 "
    "C 19.2 7.8 17.0 7.2 15.2 5.4 "
    "C 14.5 4.7 14.4 3.5 15.2 3.2 "
    "C 15.9 3.0 16.5 4.2 17.3 4.8 "
    "C 17.1 3.4 17.4 1.9 18.3 1.7 "
    "C 19.1 1.6 19.3 3.2 19.6 4.4 "
    "C 20.1 3.1 20.9 1.9 21.8 2.0 "
    "C 22.5 2.1 22.3 3.8 22.1 5.0 "
    "C 22.8 4.2 23.7 3.7 24.4 4.1 "
    "C 24.7 4.7 23.7 6.0 22.4 7.0 "
    "L 22.5 9.2 "
    "L 24.5 9.6 L 28.4 10.6 C 29.8 11.0 30.3 12.1 29.7 13.1 "
    "C 29.1 14.1 27.6 14.2 25.8 13.6 L 24.0 13.6 "
    "C 23.8 14.9 23.0 15.6 22.4 15.0 C 22.0 14.6 21.9 14.2 21.5 14.7 "
    "C 21.2 16.4 20.9 17.8 21.4 19.6 "
    "L 23.4 29.0 L 21.7 29.0 L 19.6 20.4 "
    "L 18.7 29.0 L 17.0 29.0 L 17.5 19.6 "
    "C 14.6 19.5 12.2 19.0 10.0 18.6 "
    "L 11.2 29.0 L 9.5 29.0 L 8.2 21.4 "
    "L 6.9 29.0 Z"
)

MOOSE_LOOKING_UP = (
    "M 5.2 29.0 L 6.3 22.8 L 4.8 18.6 "
    "C 3.6 16.8 3.6 14.2 5.4 13.0 "
    "C 8.2 12.2 11.4 11.4 14.8 9.7 "
    "C 16.6 8.8 18.2 8.4 19.6 8.5 "
    "L 19.3 6.9 "
    "C 17.4 7.3 15.2 7.2 13.2 5.9 "
    "C 12.3 5.3 12.0 4.2 12.7 3.7 "
    "C 13.4 3.4 14.2 4.4 15.1 4.8 "
    "C 14.7 3.4 14.7 1.9 15.6 1.5 "
    "C 16.4 1.2 16.8 2.8 17.3 4.0 "
    "C 17.6 2.6 18.2 1.3 19.1 1.2 "
    "C 19.8 1.2 19.9 2.9 19.9 4.2 "
    "C 20.5 3.3 21.3 2.6 22.0 2.9 "
    "C 22.4 3.5 21.6 5.0 20.6 6.2 "
    "L 21.5 7.8 "
    "L 23.4 7.2 L 27.1 5.9 C 28.6 5.4 29.7 6.1 29.6 7.3 "
    "C 29.5 8.5 28.2 9.4 26.3 9.9 L 24.4 10.6 "
    "C 24.3 11.9 23.5 12.8 22.8 12.3 C 22.3 12.0 22.1 12.2 21.8 13.6 "
    "C 21.4 15.6 21.0 17.5 21.4 19.6 "
    "L 23.4 29.0 L 21.7 29.0 L 19.6 20.4 "
    "L 18.7 29.0 L 17.0 29.0 L 17.5 19.6 "
    "C 14.6 19.5 12.2 19.0 10.0 18.6 "
    "L 11.2 29.0 L 9.5 29.0 L 8.2 21.4 "
    "L 6.9 29.0 Z"
)

# Per-blank studio flat-lay placement calibration (1024x1024 studio images)
# Coordinates in pixels: px_per_in converts physical inches (SVG pts / 72) to canvas px
BLANK_GEOM = {
    "tee_naturel_front": {
        "file": "tee_naturel_front.jpg",
        "is_dark": False,
        "px_per_in": 25.0,
        "center_x": 506,
        "left_chest": (602, 344),   # Wearer's left chest (viewer's right), top-center anchor
        "center_chest": (506, 352), # Center chest anchor (top-center)
    },
    "tee_naturel_back": {
        "file": "tee_naturel_back.jpg",
        "is_dark": False,
        "px_per_in": 25.0,
        "center_x": 506,
        "back_neck": (506, 224),    # 1.4" below back collar rib
        "full_back": (506, 286),    # Full editorial back top-center
    },
    "tee_charbon_front": {
        "file": "tee_charbon_front.jpg",
        "is_dark": True,
        "px_per_in": 25.0,
        "center_x": 516,
        "left_chest": (612, 352),
        "center_chest": (516, 358),
    },
    "tee_charbon_back": {
        "file": "tee_charbon_back.jpg",
        "is_dark": True,
        "px_per_in": 25.0,
        "center_x": 516,
        "back_neck": (516, 232),
        "full_back": (516, 294),
    },
    "crew_navy_front": {
        "file": "crew_navy_front.jpg",
        "is_dark": True,
        "px_per_in": 22.8,
        "center_x": 514,
        "left_chest": (602, 350),
        "center_chest": (514, 360),
    },
    "crew_navy_back": {
        "file": "crew_navy_back.jpg",
        "is_dark": True,
        "px_per_in": 22.8,
        "center_x": 514,
        "back_neck": (514, 238),
        "full_back": (514, 292),
    },
    "crew_noir_front": {
        "file": "crew_noir_front.jpg",
        "is_dark": True,
        "px_per_in": 23.4,
        "center_x": 512,
        "left_chest": (602, 330),
        "center_chest": (512, 344),
    },
    "crew_noir_back": {
        "file": "crew_noir_back.jpg",
        "is_dark": True,
        "px_per_in": 23.4,
        "center_x": 512,
        "back_neck": (512, 208),
        "full_back": (512, 272),
    },
}


# ---------------------------------------------------------------------------
# Environment & Fonts
# ---------------------------------------------------------------------------

def ensure_fonts() -> None:
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    mugs_fonts = APPARELS_DIR.parent / "mugs" / ".cache" / "fonts"
    for fname, url in FONT_URLS.items():
        dst = FONTS_DIR / fname
        if not dst.exists() or dst.stat().st_size < 10_000:
            sibling = mugs_fonts / fname
            if sibling.exists() and sibling.stat().st_size > 10_000:
                shutil.copy2(sibling, dst)
            else:
                print(f"  ↓ Downloading font {fname}...")
                urllib.request.urlretrieve(url, dst)
    FONTS_CONF.write_text(
        '<?xml version="1.0"?>\n'
        '<!DOCTYPE fontconfig SYSTEM "fonts.dtd">\n'
        "<fontconfig>\n"
        f"  <dir>{FONTS_DIR}</dir>\n"
        "  <dir>/usr/share/fonts</dir>\n"
        f"  <cachedir>{CACHE_DIR / 'fc'}</cachedir>\n"
        "</fontconfig>\n"
    )


def fc_env() -> dict:
    env = os.environ.copy()
    env["FONTCONFIG_FILE"] = str(FONTS_CONF)
    return env


def pil_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS_DIR / name), size)


# ---------------------------------------------------------------------------
# SVG Primitives (1 inch = 72 pt)
# ---------------------------------------------------------------------------

def svg_wrap(w_in: float, h_in: float, inner: str) -> str:
    w_pt = round(w_in * 72.0, 2)
    h_pt = round(h_in * 72.0, 2)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{w_in:.3f}in" height="{h_in:.3f}in" '
        f'viewBox="0 0 {w_pt} {h_pt}">\n'
        f"{inner}\n</svg>\n"
    )


def tao_filled(x: float, y: float, size: float, body_fill: str, glasses_stroke: str | None = WHITE) -> str:
    """Official Tao mark on 24x24 grid. If glasses_stroke is None, punches transparent evenodd knockout."""
    s = size / 24.0
    if glasses_stroke is None:
        return (
            f'<g transform="translate({x:.2f},{y:.2f}) scale({s:.5f})">'
            f'<path fill-rule="evenodd" d="{TAO_BODY}{TAO_GLASSES_KNOCKOUT}" fill="{body_fill}"/>'
            f"</g>"
        )
    return (
        f'<g transform="translate({x:.2f},{y:.2f}) scale({s:.5f})">'
        f'<path d="{TAO_BODY}" fill="{body_fill}"/>'
        f'<rect x="4.8" y="9.4" width="5.2" height="7.4" rx="2.6" fill="none" stroke="{glasses_stroke}" stroke-width="2"/>'
        f'<rect x="14" y="9.4" width="5.2" height="7.4" rx="2.6" fill="none" stroke="{glasses_stroke}" stroke-width="2"/>'
        f"</g>"
    )


def paper_plane_svg(cx: float, cy: float, scale: float, angle_deg: float, main_col: str, accent_col: str) -> str:
    """Crisp geometric paper glider (Nic's favorite motif)."""
    return (
        f'<g transform="translate({cx:.2f},{cy:.2f}) rotate({angle_deg:.1f}) scale({scale:.4f})">'
        f'<polygon points="-16,-8 18,0 -12,10 -8,1" fill="none" stroke="{main_col}" '
        f'stroke-width="2.1" stroke-linejoin="round"/>'
        f'<line x1="-8" y1="1" x2="15" y2="0" stroke="{accent_col}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<line x1="-10" y1="3.2" x2="-4" y2="7.2" stroke="{accent_col}" stroke-width="1.6" stroke-linecap="round"/>'
        f"</g>"
    )


def paper_plane_solid(cx: float, cy: float, scale: float, angle_deg: float, fill_col: str, fold_col: str) -> str:
    """Solid crisp geometric paper plane with fold cutout — ideal for small embroidery/monolith."""
    return (
        f'<g transform="translate({cx:.2f},{cy:.2f}) rotate({angle_deg:.1f}) scale({scale:.4f})">'
        f'<polygon points="-16,-9 19,0 -13,10 -7,1" fill="{fill_col}"/>'
        f'<line x1="-7" y1="1" x2="17" y2="0" stroke="{fold_col}" stroke-width="2.0" stroke-linecap="round"/>'
        f"</g>"
    )


def pine_tree(cx: float, base_y: float, h: float, fill: str) -> str:
    w = h * 0.46
    top_y = base_y - h
    t1_b = base_y - h * 0.48
    t2_t = base_y - h * 0.68
    t2_b = base_y - h * 0.14
    tw = max(2.2, h * 0.11)
    return (
        f'<polygon points="{cx:.1f},{top_y:.1f} {cx - w*0.74:.1f},{t1_b:.1f} {cx + w*0.74:.1f},{t1_b:.1f}" fill="{fill}"/>'
        f'<polygon points="{cx:.1f},{t2_t:.1f} {cx - w:.1f},{t2_b:.1f} {cx + w:.1f},{t2_b:.1f}" fill="{fill}"/>'
        f'<rect x="{cx - tw/2:.1f}" y="{t2_b - 1:.1f}" width="{tw:.1f}" height="{base_y - t2_b + 1:.1f}" fill="{fill}"/>'
    )


def moose_svg(x: float, baseline_y: float, height: float, fill: str, looking_up: bool = False, flip_x: bool = False) -> str:
    s = height / 29.0
    path = MOOSE_LOOKING_UP if looking_up else MOOSE_STANDING
    if flip_x:
        w = 31.0 * s
        return (
            f'<g transform="translate({x + w:.2f},{baseline_y - height:.2f}) scale({-s:.5f},{s:.5f})">'
            f'<path d="{path}" fill="{fill}"/></g>'
        )
    return (
        f'<g transform="translate({x:.2f},{baseline_y - height:.2f}) scale({s:.5f})">'
        f'<path d="{path}" fill="{fill}"/></g>'
    )


# ---------------------------------------------------------------------------
# THE 8 BATCH-1 APPAREL DESIGNS
# Each returns: {"front": (w_in, h_in, zone, svg), "back": (w_in, h_in, zone, svg)}
# For 1-ink swap options, variant="light" (Naturel) or "dark" (Gris Charbon)
# ---------------------------------------------------------------------------

def art_01_tao_pocket_crest(variant: str) -> dict:
    """01 — Oversized Tee: Quiet luxury embroidery. 100% IDENTICAL threads on Naturel & Charbon."""
    # Front left chest: 1.75" x 1.75" crisp Tao emblem (Tao Blue + White glasses)
    fw, fh = 1.75, 1.75
    front = svg_wrap(fw, fh, tao_filled(10, 10, 106, TAO_BLUE, WHITE))

    # Back neck yoke: 2.9" x 0.72" clean Boostao + thick Tao Blue bar
    bw, bh = 2.9, 0.72
    back = svg_wrap(
        bw, bh,
        f'<text x="{bw*36:.1f}" y="30" text-anchor="middle" font-family="Outfit" font-weight="800" '
        f'font-size="31" letter-spacing="-1.0" fill="{TAO_BLUE}">Boostao</text>'
        f'<rect x="36" y="38.5" width="136.8" height="4.8" rx="2.4" fill="{TAO_BLUE}"/>'
    )
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_02_laurentian_workshop(variant: str) -> dict:
    """02 — Oversized Tee: Alpine + Paper Plane + Moose back print + thick-bar chest lockup."""
    ink = BLUEPRINT if variant == "light" else CREAM
    accent = TAO_BLUE
    glasses = WHITE if variant == "light" else BLUEPRINT  # Wait: on dark tee, white/cream glasses inside Tao Blue!
    glasses = WHITE

    # Front Left Chest: 3.7" x 1.15" (Tao + Boostao + thick Tao Blue bar + thin ink base)
    fw, fh = 3.7, 1.15
    front = svg_wrap(
        fw, fh,
        tao_filled(8, 12, 46, accent, glasses)
        + f'<text x="64" y="47" font-family="Outfit" font-weight="800" font-size="38" '
          f'letter-spacing="-1.3" fill="{ink}">Boostao</text>'
        + f'<rect x="10" y="64" width="166" height="6.2" rx="3.1" fill="{accent}"/>'
        + f'<rect x="10" y="75" width="246" height="2.2" rx="1.1" fill="{ink}"/>'
    )

    # Back Full Editorial Print: 10.2" x 11.2" (734.4 x 806.4 pt)
    bw, bh = 10.2, 11.2
    W, H = bw * 72, bh * 72
    # Architectural framed Alpine scene
    fx, fy, fw_b, fh_b = 42, 34, W - 84, 520  # 650 x 520 frame
    base_y = fy + fh_b - 28  # 526

    # Sun + paper plane flight arc inside frame
    parts = [
        # Outer frame + architectural corner registration ticks
        f'<rect x="{fx}" y="{fy}" width="{fw_b}" height="{fh_b}" rx="12" fill="none" stroke="{ink}" stroke-width="5.5"/>',
        # Top header bar inside frame
        f'<line x1="{fx}" y1="{fy+48}" x2="{fx+fw_b}" y2="{fy+48}" stroke="{ink}" stroke-width="3.2"/>',
        f'<text x="{fx+24}" y="{fy+31}" font-family="DM Mono" font-weight="500" font-size="16" letter-spacing="2.4" fill="{ink}">LAURENTIAN WORKSHOP · QC</text>',
        f'<text x="{fx+fw_b-24}" y="{fy+31}" text-anchor="end" font-family="DM Mono" font-weight="500" font-size="16" letter-spacing="1.8" fill="{accent}">46.81°N · 71.21°W</text>',

        # Winter sun in Tao Blue
        f'<circle cx="{fx+148}" cy="{fy+148}" r="42" fill="{accent}"/>',

        # Paper plane soaring over the peaks
        f'<path d="M {fx+196} {fy+204} Q {fx+318} {fy+128} {fx+450} {fy+144}" fill="none" stroke="{accent}" '
        f'stroke-width="3.5" stroke-dasharray="10,9" stroke-linecap="round"/>',
        paper_plane_svg(fx + 494, fy + 142, 2.55, -14, ink, accent),

        # Far secondary peak (left-mid, occluded cleanly behind hero peak at x=fx+244)
        f'<polyline points="{fx+32},{base_y} {fx+156},{fy+240} {fx+232},{fy+362}" fill="none" stroke="{ink}" '
        f'stroke-width="5.2" stroke-linejoin="round" stroke-linecap="round"/>',
        # Shaded facet on left peak
        f'<polygon points="{fx+162},{fy+262} {fx+216},{fy+354} {fx+186},{base_y-10} {fx+148},{base_y-10}" fill="{accent}"/>',

        # Hero central alpine peak (clean open valley floor between x=fx+240..420)
        f'<polyline points="{fx+188},{base_y} {fx+374},{fy+168} {fx+556},{base_y}" fill="none" stroke="{ink}" '
        f'stroke-width="6.0" stroke-linejoin="round" stroke-linecap="round"/>',
        # Bold faceted Tao Blue snow/shadow plane inside right half of hero peak
        f'<polygon points="{fx+382},{fy+190} {fx+538},{base_y-10} {fx+436},{base_y-10}" fill="{accent}"/>',

        # Right shoulder ridge
        f'<polyline points="{fx+488},{base_y-68} {fx+562},{fy+288} {fx+626},{base_y}" fill="none" stroke="{ink}" '
        f'stroke-width="4.6" stroke-linejoin="round" stroke-linecap="round"/>',

        # Subtle spruce clusters flanking the sunlit valley clearing
        pine_tree(fx + 74, base_y, 76, ink),
        pine_tree(fx + 114, base_y, 58, ink),
        pine_tree(fx + 548, base_y, 82, ink),
        pine_tree(fx + 592, base_y, 62, ink),

        # Subtle Québec moose Easter egg standing cleanly in open sunlit valley clearing looking up at the plane!
        moose_svg(fx + 306, base_y, 64, ink, looking_up=True),

        # Crisp ground baseline inside frame
        f'<line x1="{fx+22}" y1="{base_y+2}" x2="{fx+fw_b-22}" y2="{base_y+2}" stroke="{ink}" stroke-width="4.5" stroke-linecap="round"/>',

        # Bold architectural lockup below frame
        tao_filled(fx + 4, fy + fh_b + 38, 102, accent, glasses),
        f'<text x="{fx+126}" y="{fy+fh_b+116}" font-family="Outfit" font-weight="800" font-size="108" '
        f'letter-spacing="-3.8" fill="{ink}">Boostao</text>',

        # Signature thick Tao Blue ribbon + full-width thin ink anchor
        f'<rect x="{fx}" y="{fy+fh_b+156}" width="420" height="16" rx="8" fill="{accent}"/>',
        f'<rect x="{fx+436}" y="{fy+fh_b+156}" width="214" height="16" rx="8" fill="none" stroke="{ink}" stroke-width="3.5"/>',
        f'<text x="{fx+543}" y="{fy+fh_b+169}" text-anchor="middle" font-family="DM Mono" font-weight="500" font-size="14" letter-spacing="2.2" fill="{ink}">TAO\'S WORKSHOP</text>',
        f'<rect x="{fx}" y="{fy+fh_b+188}" width="{fw_b}" height="5.5" rx="2.75" fill="{ink}"/>',
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_03_five_rooms_blueprint(variant: str) -> dict:
    """03 — Oversized Tee: Swiss architectural 5-Rooms floorplan poster back + index chest."""
    ink = CHARCOAL if variant == "light" else CREAM
    accent = TAO_BLUE

    # Front Left Chest: 3.5" x 1.0"
    fw, fh = 3.5, 1.0
    front = svg_wrap(
        fw, fh,
        tao_filled(6, 10, 46, accent, WHITE)
        + f'<text x="64" y="34" font-family="Outfit" font-weight="800" font-size="28" letter-spacing="-0.8" fill="{ink}">Boostao</text>'
        + f'<text x="65" y="53" font-family="DM Mono" font-weight="500" font-size="12" letter-spacing="1.6" fill="{accent}">01—05 · WORKSHOP</text>'
    )

    # Back: 10.2" x 11.4" Swiss Grid Poster (734.4 x 820.8 pt)
    bw, bh = 10.2, 11.4
    W = bw * 72
    mx = 42
    cw = W - 2 * mx  # 650.4

    def room_box(x, y, w, h, num, name, sub, icon_svg):
        return (
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" fill="none" stroke="{ink}" stroke-width="4.2"/>'
            f'<text x="{x+20:.1f}" y="{y+34:.1f}" font-family="DM Mono" font-weight="500" font-size="17" letter-spacing="1.8" fill="{accent}">{num}</text>'
            f'<line x1="{x+20:.1f}" y1="{y+46:.1f}" x2="{x+w-20:.1f}" y2="{y+46:.1f}" stroke="{ink}" stroke-width="2" opacity="0.45"/>'
            f'{icon_svg}'
            f'<text x="{x+20:.1f}" y="{y+h-44:.1f}" font-family="Outfit" font-weight="800" font-size="28" letter-spacing="-0.6" fill="{ink}">{name}</text>'
            f'<text x="{x+20:.1f}" y="{y+h-20:.1f}" font-family="DM Mono" font-weight="400" font-size="13.5" letter-spacing="1.2" fill="{ink}">{sub}</text>'
        )

    gap = 18
    # Row 1: 2 wide boxes (01 STUDY, 02 LOUNGE)
    r1_y, r1_h = 166, 214
    r1_w = (cw - gap) / 2  # 316.2
    # Row 2: 2 wide boxes (03 CONNECT, 04 VALIDATE)
    r2_y, r2_h = r1_y + r1_h + gap, 214
    # Row 3: 1 full-width hero box (05 LAUNCH)
    r3_y, r3_h = r2_y + r2_h + gap, 140

    # Icons centered nicely in each module
    ic1_x, ic1_y = mx + r1_w - 86, r1_y + 108
    icon_study = (
        f'<polygon points="{ic1_x-36},{ic1_y+26} {ic1_x+36},{ic1_y+26} {ic1_x-36},{ic1_y-38}" fill="none" stroke="{accent}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<polygon points="{ic1_x-22},{ic1_y+14} {ic1_x+8},{ic1_y+14} {ic1_x-22},{ic1_y-14}" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linejoin="round"/>'
        f'<circle cx="{ic1_x+24}" cy="{ic1_y-22}" r="9" fill="{accent}"/>'
    )

    ic2_x, ic2_y = mx + r1_w + gap + r1_w - 86, r1_y + 108
    icon_lounge = (
        f'<rect x="{ic2_x-30}" y="{ic2_y-12}" width="46" height="38" rx="7" fill="none" stroke="{accent}" stroke-width="4.2"/>'
        f'<path d="M {ic2_x+16} {ic2_y-3} C {ic2_x+34} {ic2_y-3} {ic2_x+34} {ic2_y+19} {ic2_x+16} {ic2_y+19}" fill="none" stroke="{accent}" stroke-width="4.2"/>'
        f'<path d="M {ic2_x-14} {ic2_y-22} Q {ic2_x-18} {ic2_y-32} {ic2_x-12} {ic2_y-40}" fill="none" stroke="{ink}" stroke-width="3.2" stroke-linecap="round"/>'
        f'<path d="M {ic2_x+2} {ic2_y-22} Q {ic2_x-2} {ic2_y-32} {ic2_x+4} {ic2_y-40}" fill="none" stroke="{ink}" stroke-width="3.2" stroke-linecap="round"/>'
    )

    ic3_x, ic3_y = mx + r1_w - 86, r2_y + 108
    icon_connect = (
        f'<circle cx="{ic3_x}" cy="{ic3_y}" r="14" fill="{accent}"/>'
        f'<line x1="{ic3_x-40}" y1="{ic3_y}" x2="{ic3_x-14}" y2="{ic3_y}" stroke="{ink}" stroke-width="3.6"/>'
        f'<line x1="{ic3_x+14}" y1="{ic3_y}" x2="{ic3_x+40}" y2="{ic3_y}" stroke="{ink}" stroke-width="3.6"/>'
        f'<polyline points="{ic3_x-26},{ic3_y-30} {ic3_x-10},{ic3_y-14}" fill="none" stroke="{accent}" stroke-width="3.6"/>'
        f'<polyline points="{ic3_x+10},{ic3_y+14} {ic3_x+26},{ic3_y+30}" fill="none" stroke="{accent}" stroke-width="3.6"/>'
        f'<circle cx="{ic3_x-44}" cy="{ic3_y}" r="5.5" fill="none" stroke="{ink}" stroke-width="3.2"/>'
        f'<circle cx="{ic3_x+44}" cy="{ic3_y}" r="5.5" fill="none" stroke="{ink}" stroke-width="3.2"/>'
        f'<circle cx="{ic3_x-30}" cy="{ic3_y-34}" r="5.5" fill="{accent}"/>'
        f'<circle cx="{ic3_x+30}" cy="{ic3_y+34}" r="5.5" fill="{accent}"/>'
    )

    ic4_x, ic4_y = mx + r1_w + gap + r1_w - 86, r2_y + 108
    icon_validate = (
        f'<circle cx="{ic4_x-6}" cy="{ic4_y-6}" r="28" fill="none" stroke="{accent}" stroke-width="4.4"/>'
        f'<line x1="{ic4_x+15}" y1="{ic4_y+15}" x2="{ic4_x+34}" y2="{ic4_y+34}" stroke="{ink}" stroke-width="5.4" stroke-linecap="round"/>'
        f'<polyline points="{ic4_x-18},{ic4_y-6} {ic4_x-8},{ic4_y+5} {ic4_x+9},{ic4_y-15}" fill="none" stroke="{ink}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    ic5_x, ic5_y = mx + cw - 120, r3_y + 72
    icon_launch = (
        f'<path d="M {ic5_x-150} {ic5_y+26} Q {ic5_x-80} {ic5_y+18} {ic5_x-34} {ic5_y-2}" fill="none" stroke="{accent}" stroke-width="3.5" stroke-dasharray="9,8" stroke-linecap="round"/>'
        + paper_plane_svg(ic5_x + 12, ic5_y - 6, 2.6, -15, ink, accent)
    )

    parts = [
        # Top architectural header
        tao_filled(mx, 36, 78, accent, WHITE),
        f'<text x="{mx+96}" y="96" font-family="Outfit" font-weight="800" font-size="78" letter-spacing="-2.8" fill="{ink}">Boostao</text>',
        f'<text x="{mx+cw}" y="68" text-anchor="end" font-family="DM Mono" font-weight="500" font-size="16" letter-spacing="2.0" fill="{accent}">TAO\'S WORKSHOP</text>',
        f'<text x="{mx+cw}" y="94" text-anchor="end" font-family="DM Mono" font-weight="400" font-size="15" letter-spacing="1.6" fill="{ink}">05 ROOMS · QUÉBEC</text>',
        f'<rect x="{mx}" y="132" width="260" height="10" rx="5" fill="{accent}"/>',
        f'<rect x="{mx+274}" y="135.5" width="{cw-274:.1f}" height="3.2" fill="{ink}"/>',

        room_box(mx, r1_y, r1_w, r1_h, "ROOM 01", "STUDY", "FRAME THE PROBLEM", icon_study),
        room_box(mx + r1_w + gap, r1_y, r1_w, r1_h, "ROOM 02", "LOUNGE", "ALIGN THE TEAM", icon_lounge),
        room_box(mx, r2_y, r1_w, r2_h, "ROOM 03", "CONNECT", "WIRE AI &amp; SYSTEMS", icon_connect),
        room_box(mx + r1_w + gap, r2_y, r1_w, r2_h, "ROOM 04", "VALIDATE", "PROVE IN REAL LIFE", icon_validate),
        room_box(mx, r3_y, cw, r3_h, "ROOM 05", "LAUNCH", "SHIP TO PRODUCTION · BOOSTAO.CA", icon_launch),

        # Bottom datum rule
        f'<rect x="{mx}" y="{r3_y+r3_h+24}" width="{cw}" height="5.5" rx="2.75" fill="{accent}"/>',
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_04_signal_monolith(variant: str) -> dict:
    """04 — Oversized Tee: Brand-only Signal Monolith. 100% IDENTICAL 2-colour setup (Tao Blue + White)!"""
    # Front Center-Chest Hero: 8.8" x 2.7" — Framed official Tao Blue mark (ears clearly visible!) + Boostao + monolith bar
    fw, fh = 8.8, 2.7
    front = svg_wrap(
        fw, fh,
        # Architectural Tao Blue outline frame housing the unmistakable official Tao mark (ears + white glasses!)
        f'<rect x="24" y="20" width="118" height="118" rx="22" fill="none" stroke="{TAO_BLUE}" stroke-width="5.5"/>'
        + tao_filled(37, 33, 92, TAO_BLUE, WHITE)
        # Bold Boostao wordmark in electric Tao Blue
        + f'<text x="162" y="114" font-family="Outfit" font-weight="800" font-size="112" '
          f'letter-spacing="-4.2" fill="{TAO_BLUE}">Boostao</text>'
        # High-impact thick Tao Blue signal ribbon with geometric white tick cutouts
        + f'<rect x="24" y="152" width="468" height="22" rx="11" fill="{TAO_BLUE}"/>'
        + f'<rect x="44" y="160.5" width="44" height="5" rx="2.5" fill="{WHITE}"/>'
        + f'<rect x="98" y="160.5" width="16" height="5" rx="2.5" fill="{WHITE}"/>'
        + f'<rect x="124" y="160.5" width="8" height="5" rx="2.5" fill="{WHITE}"/>'
        # Soaring paper plane completing the right end of the bar
        + paper_plane_solid(552, 158, 2.05, -12, TAO_BLUE, WHITE)
    )

    # Back Upper Yoke: 2.8" x 0.85" — twin parallel signal ticks + paper plane
    bw, bh = 2.8, 0.85
    back = svg_wrap(
        bw, bh,
        f'<rect x="24" y="34" width="108" height="7.5" rx="3.75" fill="{TAO_BLUE}"/>'
        f'<rect x="24" y="46.5" width="154" height="3.0" rx="1.5" fill="{TAO_BLUE}"/>'
        + paper_plane_solid(164, 24, 1.35, -14, TAO_BLUE, WHITE)
    )
    return {
        "front": (fw, fh, "center_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_05_workshop_crest(variant: str) -> dict:
    """05 — Crewneck (Bleu Marin + Noir): Flagship 3-thread Embroidery. 100% IDENTICAL setup!"""
    # Front Left Chest: 3.9" x 1.25" — Tao + Boostao (Cream) + thick Tao Blue bar + Sky Glow hairline
    fw, fh = 3.9, 1.25
    front = svg_wrap(
        fw, fh,
        tao_filled(8, 12, 48, TAO_BLUE, WHITE)
        + f'<text x="66" y="49" font-family="Outfit" font-weight="800" font-size="40" '
          f'letter-spacing="-1.4" fill="{CREAM}">Boostao</text>'
        + f'<rect x="10" y="66" width="174" height="7.0" rx="3.5" fill="{TAO_BLUE}"/>'
        + f'<rect x="10" y="78.5" width="256" height="2.4" rx="1.2" fill="{GLOW}"/>'
    )

    # Back Neck Yoke: 1.9" x 0.9" — crisp embroidered paper plane + 3-dash Sky Glow trail
    bw, bh = 1.9, 0.9
    back = svg_wrap(
        bw, bh,
        f'<path d="M 18 46 Q 48 44 74 34" fill="none" stroke="{GLOW}" stroke-width="3.0" stroke-dasharray="7,6" stroke-linecap="round"/>'
        + paper_plane_svg(102, 27, 1.45, -16, CREAM, TAO_BLUE)
    )
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_06_midnight_alpine_emblem(variant: str) -> dict:
    """06 — Crewneck (Bleu Marin + Noir): Minimal Tao chest + Frameless Alpine/Moose/Glider back emblem."""
    # Front Left Chest: 1.8" x 1.8" standalone Tao mark (Tao Blue + White glasses)
    fw, fh = 1.8, 1.8
    front = svg_wrap(fw, fh, tao_filled(10, 10, 110, TAO_BLUE, WHITE))

    # Back Upper-Mid Emblem: 10.2" x 8.6" (734.4 x 619.2 pt) — Brand-only text!
    bw, bh = 10.2, 8.6
    W = bw * 72
    cx = W / 2  # 367.2
    base_y = 398

    parts = [
        # Soft open circular zenith arc behind mountain peaks
        f'<path d="M 136 330 A 242 242 0 0 1 598 330" fill="none" stroke="{TAO_BLUE}" stroke-width="3.2" stroke-dasharray="12,10" opacity="0.85"/>',

        # Winter sun in Tao Blue
        f'<circle cx="204" cy="148" r="36" fill="{TAO_BLUE}"/>',

        # Nic's paper plane gliding cleanly across upper right sky
        f'<path d="M 262 178 Q 372 96 492 122" fill="none" stroke="{TAO_BLUE}" stroke-width="3.6" stroke-dasharray="10,9" stroke-linecap="round"/>',
        paper_plane_svg(538, 126, 2.5, -14, CREAM, TAO_BLUE),

        # Faceted alpine mountain range (back left peak cleanly occluded behind hero peak!)
        f'<polyline points="72,{base_y} 202,216 286,340" fill="none" stroke="{CREAM}" stroke-width="5.8" stroke-linejoin="round" stroke-linecap="round"/>',
        f'<polygon points="208,238 268,330 236,{base_y-10} 196,{base_y-10}" fill="{TAO_BLUE}"/>',

        f'<polyline points="236,{base_y} 418,146 594,{base_y}" fill="none" stroke="{CREAM}" stroke-width="6.5" stroke-linejoin="round" stroke-linecap="round"/>',
        f'<polygon points="424,168 574,{base_y-10} 478,{base_y-10}" fill="{TAO_BLUE}"/>',

        f'<polyline points="528,{base_y-72} 602,262 664,{base_y}" fill="none" stroke="{CREAM}" stroke-width="4.8" stroke-linejoin="round" stroke-linecap="round"/>',

        # Pine treeline + subtle Québec moose standing cleanly in open dark valley clearing
        pine_tree(112, base_y, 74, CREAM),
        pine_tree(150, base_y, 56, CREAM),
        pine_tree(596, base_y, 76, CREAM),
        pine_tree(634, base_y, 56, CREAM),
        moose_svg(348, base_y, 62, CREAM, looking_up=True),

        # Signature swapped ribbon: thick Tao Blue horizon bar + full-width Cream base line
        f'<rect x="72" y="{base_y+12}" width="390" height="16" rx="8" fill="{TAO_BLUE}"/>',
        f'<rect x="72" y="{base_y+40}" width="590" height="5.0" rx="2.5" fill="{CREAM}"/>',

        # Bold brand-only wordmark centered beneath
        f'<text x="{cx:.1f}" y="{base_y+148}" text-anchor="middle" font-family="Outfit" font-weight="800" '
        f'font-size="108" letter-spacing="-3.8" fill="{CREAM}">Boostao</text>',
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_07_connect_circuit_blueprint(variant: str) -> dict:
    """07 — Crewneck (Bleu Marin + Noir): Tao AI Signal Circuit Blueprint. 100% IDENTICAL 2-col Sérigraphie!"""
    # Front Left Chest: 3.7" x 1.05"
    fw, fh = 3.7, 1.05
    front = svg_wrap(
        fw, fh,
        f'<line x1="6" y1="36" x2="20" y2="36" stroke="{GLOW_ICE}" stroke-width="2.6"/>'
        f'<circle cx="6" cy="36" r="3.4" fill="{TAO_BLUE}"/>'
        + tao_filled(20, 12, 46, TAO_BLUE, WHITE)
        + f'<text x="76" y="48" font-family="Outfit" font-weight="800" font-size="38" letter-spacing="-1.3" fill="{GLOW_ICE}">Boostao</text>'
        + f'<rect x="20" y="65" width="234" height="3.0" rx="1.5" fill="{TAO_BLUE}"/>'
    )

    # Back Full Blueprint Circuit: 10.2" x 10.2" (734.4 x 734.4 pt) — Brand-only!
    bw, bh = 10.2, 10.2
    W = bw * 72
    cx, cy = W / 2, 292  # 367.2, 292

    parts = [
        # Outer blueprint corner brackets (architectural crop marks)
        f'<polyline points="56,96 56,56 96,56" fill="none" stroke="{GLOW_ICE}" stroke-width="3.6" opacity="0.75"/>',
        f'<polyline points="{W-96},56 {W-56},56 {W-56},96" fill="none" stroke="{GLOW_ICE}" stroke-width="3.6" opacity="0.75"/>',
        f'<polyline points="56,488 56,528 96,528" fill="none" stroke="{GLOW_ICE}" stroke-width="3.6" opacity="0.75"/>',
        f'<polyline points="{W-96},528 {W-56},528 {W-56},488" fill="none" stroke="{GLOW_ICE}" stroke-width="3.6" opacity="0.75"/>',

        # Outer chamfered octagonal processor frame around Tao
        f'<polygon points="{cx-92},{cy-116} {cx+92},{cy-116} {cx+116},{cy-92} {cx+116},{cy+92} '
        f'{cx+92},{cy+116} {cx-92},{cy+116} {cx-116},{cy+92} {cx-116},{cy-92}" '
        f'fill="none" stroke="{GLOW_ICE}" stroke-width="5.2"/>',
        f'<polygon points="{cx-78},{cy-100} {cx+78},{cy-100} {cx+100},{cy-78} {cx+100},{cy+78} '
        f'{cx+78},{cy+100} {cx-78},{cy+100} {cx-100},{cy+78} {cx-100},{cy-78}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="2.6"/>',

        # Central Hero Tao Core
        tao_filled(cx - 72, cy - 72, 144, TAO_BLUE, WHITE),

        # Symmetrical 45° chamfered AI bus traces — LEFT side
        f'<polyline points="{cx-116},{cy-48} {cx-190},{cy-48} {cx-226},{cy-84} {cx-280},{cy-84}" fill="none" stroke="{TAO_BLUE}" stroke-width="5.5" stroke-linejoin="round"/>',
        f'<circle cx="{cx-290}" cy="{cy-84}" r="9.5" fill="none" stroke="{TAO_BLUE}" stroke-width="4.5"/>',

        f'<line x1="{cx-116}" y1="{cy}" x2="{cx-264}" y2="{cy}" stroke="{GLOW_ICE}" stroke-width="4.8"/>',
        f'<circle cx="{cx-276}" cy="{cy}" r="10.5" fill="{TAO_BLUE}"/>',

        f'<polyline points="{cx-116},{cy+48} {cx-190},{cy+48} {cx-226},{cy+84} {cx-280},{cy+84}" fill="none" stroke="{GLOW_ICE}" stroke-width="4.8" stroke-linejoin="round"/>',
        f'<circle cx="{cx-290}" cy="{cy+84}" r="9.5" fill="none" stroke="{GLOW_ICE}" stroke-width="4.2"/>',

        # Symmetrical 45° chamfered AI bus traces — RIGHT side
        f'<polyline points="{cx+116},{cy-48} {cx+190},{cy-48} {cx+226},{cy-84} {cx+280},{cy-84}" fill="none" stroke="{TAO_BLUE}" stroke-width="5.5" stroke-linejoin="round"/>',
        f'<circle cx="{cx+290}" cy="{cy-84}" r="9.5" fill="none" stroke="{TAO_BLUE}" stroke-width="4.5"/>',

        f'<line x1="{cx+116}" y1="{cy}" x2="{cx+264}" y2="{cy}" stroke="{GLOW_ICE}" stroke-width="4.8"/>',
        f'<circle cx="{cx+276}" cy="{cy}" r="10.5" fill="{TAO_BLUE}"/>',

        f'<polyline points="{cx+116},{cy+48} {cx+190},{cy+48} {cx+226},{cy+84} {cx+280},{cy+84}" fill="none" stroke="{GLOW_ICE}" stroke-width="4.8" stroke-linejoin="round"/>',
        f'<circle cx="{cx+290}" cy="{cy+84}" r="9.5" fill="none" stroke="{GLOW_ICE}" stroke-width="4.2"/>',

        # Vertical top & bottom precision traces
        f'<line x1="{cx-38}" y1="{cy-116}" x2="{cx-38}" y2="{cy-192}" stroke="{GLOW_ICE}" stroke-width="4.4"/>',
        f'<circle cx="{cx-38}" cy="{cy-202}" r="8.5" fill="{TAO_BLUE}"/>',
        f'<line x1="{cx}" y1="{cy-116}" x2="{cx}" y2="{cy-212}" stroke="{TAO_BLUE}" stroke-width="5.5"/>',
        f'<circle cx="{cx}" cy="{cy-222}" r="9.5" fill="none" stroke="{GLOW_ICE}" stroke-width="4.2"/>',
        f'<line x1="{cx+38}" y1="{cy-116}" x2="{cx+38}" y2="{cy-192}" stroke="{GLOW_ICE}" stroke-width="4.4"/>',
        f'<circle cx="{cx+38}" cy="{cy-202}" r="8.5" fill="{TAO_BLUE}"/>',

        # Bottom bus trunk feeding the wordmark
        f'<line x1="{cx-38}" y1="{cy+116}" x2="{cx-38}" y2="{cy+176}" stroke="{GLOW_ICE}" stroke-width="4.4"/>',
        f'<line x1="{cx}" y1="{cy+116}" x2="{cx}" y2="{cy+200}" stroke="{TAO_BLUE}" stroke-width="6.5"/>',
        f'<line x1="{cx+38}" y1="{cy+116}" x2="{cx+38}" y2="{cy+176}" stroke="{GLOW_ICE}" stroke-width="4.4"/>',
        f'<circle cx="{cx-38}" cy="{cy+184}" r="7.5" fill="{TAO_BLUE}"/>',
        f'<circle cx="{cx+38}" cy="{cy+184}" r="7.5" fill="{TAO_BLUE}"/>',

        # Horizontal datum bar + Boostao wordmark
        f'<rect x="96" y="498" width="{W-192}" height="14" rx="7" fill="{TAO_BLUE}"/>',
        f'<text x="{cx:.1f}" y="622" text-anchor="middle" font-family="Outfit" font-weight="800" '
        f'font-size="108" letter-spacing="-3.8" fill="{GLOW_ICE}">Boostao</text>',
        f'<rect x="176" y="650" width="{W-352}" height="4.5" rx="2.25" fill="{GLOW_ICE}"/>',
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_08_daylight_studio_bold(variant: str) -> dict:
    """08 — Crewneck (Bleu Marin + Noir): Contemporary Montreal Studio Center-Chest Hero + Neck Spec."""
    # Front Center Chest: 9.2" x 3.1" (662.4 x 223.2 pt)
    fw, fh = 9.2, 3.1
    W = fw * 72
    front = svg_wrap(
        fw, fh,
        # Paper plane arcing gracefully above the right end of Boostao
        f'<path d="M 416 42 Q 492 14 558 34" fill="none" stroke="{TAO_BLUE}" stroke-width="3.6" stroke-dasharray="8,7" stroke-linecap="round"/>'
        + paper_plane_svg(592, 42, 1.85, -8, CREAM, TAO_BLUE)
        # Main inline Tao + Boostao hero lockup
        + tao_filled(36, 48, 96, TAO_BLUE, WHITE)
        + f'<text x="150" y="132" font-family="Outfit" font-weight="800" font-size="112" '
          f'letter-spacing="-4.2" fill="{CREAM}">Boostao</text>'
        # Signature thick Tao Blue ribbon + clean full-width Cream baseline rule
        + f'<rect x="38" y="160" width="388" height="16" rx="8" fill="{TAO_BLUE}"/>'
        + f'<rect x="38" y="188" width="{W-76:.1f}" height="4.5" rx="2.25" fill="{CREAM}"/>'
    )

    # Back Neck Yoke: 4.1" x 0.65" — clean micro studio stamp with generous breathing room
    bw, bh = 4.1, 0.65
    back = svg_wrap(
        bw, bh,
        f'<rect x="14" y="19" width="9.5" height="9.5" rx="2.2" fill="{TAO_BLUE}"/>'
        f'<text x="{bw*36:.1f}" y="28.5" text-anchor="middle" font-family="DM Mono" font-weight="500" '
        f'font-size="14" letter-spacing="2.2" fill="{CREAM}">TAO\'S WORKSHOP · QC</text>'
        f'<rect x="{bw*72 - 23.5:.1f}" y="19" width="9.5" height="9.5" rx="2.2" fill="{TAO_BLUE}"/>'
    )
    return {
        "front": (fw, fh, "center_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


# ---------------------------------------------------------------------------
# Option Registry
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "01",
        "slug": "01-tao-pocket-crest",
        "name": "Tao Pocket Crest",
        "sub": "Quiet luxury Tao embroidery + clean back-neck Boostao bar",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (25 Naturel + 25 Gris Charbon)",
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": [
            {"key": "naturel", "label": "Naturel", "swatch": SWATCH_NATUREL, "variant": "light",
             "front_blank": "tee_naturel_front", "back_blank": "tee_naturel_back"},
            {"key": "charbon", "label": "Gris Charbon", "swatch": SWATCH_CHARBON, "variant": "dark",
             "front_blank": "tee_charbon_front", "back_blank": "tee_charbon_back"},
        ],
        "swatches": [("Tao Blue Thread", TAO_BLUE), ("Crisp White Thread", WHITE)],
        "builder": art_01_tao_pocket_crest,
    },
    {
        "num": "02",
        "slug": "02-laurentian-workshop",
        "name": "Laurentian Workshop",
        "sub": "Alpine peaks, paper plane & moose editorial back + thick-bar chest",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (25 Naturel + 25 Gris Charbon)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Same Screens · 1-Ink Swap",
        "setup_same": False,
        "hero_side": "back",
        "colors": [
            {"key": "naturel", "label": "Naturel", "swatch": SWATCH_NATUREL, "variant": "light",
             "front_blank": "tee_naturel_front", "back_blank": "tee_naturel_back"},
            {"key": "charbon", "label": "Gris Charbon", "swatch": SWATCH_CHARBON, "variant": "dark",
             "front_blank": "tee_charbon_front", "back_blank": "tee_charbon_back"},
        ],
        "swatches": [("Tao Blue (Both)", TAO_BLUE), ("Blueprint Navy (Light)", BLUEPRINT), ("Sunlit Cream (Dark)", CREAM)],
        "builder": art_02_laurentian_workshop,
    },
    {
        "num": "03",
        "slug": "03-five-rooms-blueprint",
        "name": "Five Rooms Blueprint",
        "sub": "Swiss architectural 5-room poster back + minimal index chest",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (25 Naturel + 25 Gris Charbon)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Same Screens · 1-Ink Swap",
        "setup_same": False,
        "hero_side": "back",
        "colors": [
            {"key": "naturel", "label": "Naturel", "swatch": SWATCH_NATUREL, "variant": "light",
             "front_blank": "tee_naturel_front", "back_blank": "tee_naturel_back"},
            {"key": "charbon", "label": "Gris Charbon", "swatch": SWATCH_CHARBON, "variant": "dark",
             "front_blank": "tee_charbon_front", "back_blank": "tee_charbon_back"},
        ],
        "swatches": [("Tao Blue (Both)", TAO_BLUE), ("Charcoal (Light)", CHARCOAL), ("Sunlit Cream (Dark)", CREAM)],
        "builder": art_03_five_rooms_blueprint,
    },
    {
        "num": "04",
        "slug": "04-signal-monolith",
        "name": "Signal Monolith",
        "sub": "Brand-only chest monolith & paper plane — zero ink swap",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (25 Naturel + 25 Gris Charbon)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": [
            {"key": "naturel", "label": "Naturel", "swatch": SWATCH_NATUREL, "variant": "light",
             "front_blank": "tee_naturel_front", "back_blank": "tee_naturel_back"},
            {"key": "charbon", "label": "Gris Charbon", "swatch": SWATCH_CHARBON, "variant": "dark",
             "front_blank": "tee_charbon_front", "back_blank": "tee_charbon_back"},
        ],
        "swatches": [("Tao Blue Ink", TAO_BLUE), ("Crisp White Ink", WHITE)],
        "builder": art_04_signal_monolith,
    },
    {
        "num": "05",
        "slug": "05-workshop-crest",
        "name": "Workshop Crest",
        "sub": "Flagship left-chest embroidered lockup + subtle back-neck paper plane",
        "track": "crew",
        "blank_label": "Heavyweight Crewneck (25 Bleu Marin + 25 Noir)",
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": [
            {"key": "navy", "label": "Bleu Marin", "swatch": SWATCH_NAVY, "variant": "dark",
             "front_blank": "crew_navy_front", "back_blank": "crew_navy_back"},
            {"key": "noir", "label": "Noir", "swatch": SWATCH_NOIR, "variant": "dark",
             "front_blank": "crew_noir_front", "back_blank": "crew_noir_back"},
        ],
        "swatches": [("Tao Blue Thread", TAO_BLUE), ("Sunlit Cream Thread", CREAM), ("Sky Glow Thread", GLOW)],
        "builder": art_05_workshop_crest,
    },
    {
        "num": "06",
        "slug": "06-midnight-alpine-emblem",
        "name": "Midnight Alpine Emblem",
        "sub": "Minimal Tao chest + frameless Alpine, paper plane & moose back emblem",
        "track": "crew",
        "blank_label": "Heavyweight Crewneck (25 Bleu Marin + 25 Noir)",
        "method": "embroidery",
        "method_label": "Broderie / Sérigraphie",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": [
            {"key": "navy", "label": "Bleu Marin", "swatch": SWATCH_NAVY, "variant": "dark",
             "front_blank": "crew_navy_front", "back_blank": "crew_navy_back"},
            {"key": "noir", "label": "Noir", "swatch": SWATCH_NOIR, "variant": "dark",
             "front_blank": "crew_noir_front", "back_blank": "crew_noir_back"},
        ],
        "swatches": [("Tao Blue", TAO_BLUE), ("Sunlit Cream", CREAM)],
        "builder": art_06_midnight_alpine_emblem,
    },
    {
        "num": "07",
        "slug": "07-connect-circuit-blueprint",
        "name": "Connect Circuit Blueprint",
        "sub": "Schematic Tao chest + symmetrical AI signal circuit architectural back",
        "track": "crew",
        "blank_label": "Heavyweight Crewneck (25 Bleu Marin + 25 Noir)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": [
            {"key": "navy", "label": "Bleu Marin", "swatch": SWATCH_NAVY, "variant": "dark",
             "front_blank": "crew_navy_front", "back_blank": "crew_navy_back"},
            {"key": "noir", "label": "Noir", "swatch": SWATCH_NOIR, "variant": "dark",
             "front_blank": "crew_noir_front", "back_blank": "crew_noir_back"},
        ],
        "swatches": [("Tao Blue Ink", TAO_BLUE), ("Glow Ice Ink", GLOW_ICE)],
        "builder": art_07_connect_circuit_blueprint,
    },
    {
        "num": "08",
        "slug": "08-daylight-studio-bold",
        "name": "Daylight Studio Bold",
        "sub": "Contemporary center-chest Boostao + soaring glider & back-neck spec",
        "track": "crew",
        "blank_label": "Heavyweight Crewneck (25 Bleu Marin + 25 Noir)",
        "method": "embroidery",
        "method_label": "Broderie / Sérigraphie",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": [
            {"key": "navy", "label": "Bleu Marin", "swatch": SWATCH_NAVY, "variant": "dark",
             "front_blank": "crew_navy_front", "back_blank": "crew_navy_back"},
            {"key": "noir", "label": "Noir", "swatch": SWATCH_NOIR, "variant": "dark",
             "front_blank": "crew_noir_front", "back_blank": "crew_noir_back"},
        ],
        "swatches": [("Tao Blue", TAO_BLUE), ("Sunlit Cream", CREAM)],
        "builder": art_08_daylight_studio_bold,
    },
]


# ---------------------------------------------------------------------------
# SVG → Outlined PDF & Hi-Res Transparent PNG
# ---------------------------------------------------------------------------

def render_svg_assets(svg_path: Path, pdf_path: Path, png_path: Path, target_w_px: int) -> None:
    env = fc_env()
    # 1) Render hi-res transparent PNG for garment compositing & flat spec
    subprocess.run(
        ["rsvg-convert", "--width", str(target_w_px), "-o", str(png_path), str(svg_path)],
        env=env, check=True,
    )
    # 2) Convert SVG → raw PDF → outlined PDF (zero embedded fonts via Ghostscript)
    raw_pdf = CACHE_DIR / f"{svg_path.stem}-raw.pdf"
    subprocess.run(
        ["rsvg-convert", "-f", "pdf", "-o", str(raw_pdf), str(svg_path)],
        env=env, check=True,
    )
    subprocess.run(
        [
            "gs", "-o", str(pdf_path), "-sDEVICE=pdfwrite",
            "-dNoOutputFonts", "-dCompatibilityLevel=1.5",
            "-dQUIET", "-dBATCH", "-dNOPAUSE",
            str(raw_pdf),
        ],
        check=True,
    )


# ---------------------------------------------------------------------------
# Realistic Garment Compositor (Fabric Fold Shading + Embroidery Stitch Relief)
# ---------------------------------------------------------------------------

_BLANK_CACHE: dict[str, tuple[np.ndarray, np.ndarray]] = {}


def load_blank_and_folds(blank_key: str) -> tuple[np.ndarray, np.ndarray]:
    if blank_key in _BLANK_CACHE:
        return _BLANK_CACHE[blank_key]
    geom = BLANK_GEOM[blank_key]
    im = Image.open(BLANKS_DIR / geom["file"]).convert("RGB")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    # Extract local fabric fold shading (high-pass minus micro-noise)
    luma_img = Image.fromarray((luma * 255).astype(np.uint8), mode="L")
    smooth_small = np.asarray(luma_img.filter(ImageFilter.GaussianBlur(1.5)), dtype=np.float32) / 255.0
    smooth_large = np.asarray(luma_img.filter(ImageFilter.GaussianBlur(42.0)), dtype=np.float32) / 255.0
    fold_delta = smooth_small - smooth_large
    _BLANK_CACHE[blank_key] = (arr, fold_delta)
    return arr, fold_delta


def composite_on_garment(
    blank_key: str,
    art_png: Path,
    w_in: float,
    h_in: float,
    zone: str,
    method: str,
) -> Image.Image:
    geom = BLANK_GEOM[blank_key]
    base, fold_delta = load_blank_and_folds(blank_key)
    out = base.copy()

    # Calculate target pixel size from physical inches
    px_per_in = geom["px_per_in"]
    tw = max(16, int(round(w_in * px_per_in)))
    th = max(16, int(round(h_in * px_per_in)))

    art = Image.open(art_png).convert("RGBA").resize((tw, th), Image.LANCZOS)
    art_arr = np.asarray(art, dtype=np.float32) / 255.0
    rgb = art_arr[:, :, :3].copy()
    alpha = art_arr[:, :, 3].copy()

    # Anchor top-center on calibrated garment zone
    ax, ay = geom[zone]
    x0 = int(round(ax - tw / 2))
    y0 = int(round(ay))
    x1 = x0 + tw
    y1 = y0 + th

    # Clip safely inside 1024x1024
    sx0 = max(0, -x0)
    sy0 = max(0, -y0)
    dx0 = max(0, x0)
    dy0 = max(0, y0)
    dx1 = min(1024, x1)
    dy1 = min(1024, y1)
    sx1 = sx0 + (dx1 - dx0)
    sy1 = sy0 + (dy1 - dy0)

    rgb = rgb[sy0:sy1, sx0:sx1]
    alpha = alpha[sy0:sy1, sx0:sx1]
    patch_base = out[dy0:dy1, dx0:dx1]
    patch_fold = fold_delta[dy0:dy1, dx0:dx1]

    if method == "embroidery":
        # 1) Subtle embossed thread shadow on fabric (1.5px bottom-right offset)
        sh_alpha = np.roll(np.roll(alpha, 1, axis=0), 1, axis=1)
        sh_alpha[0, :] = 0
        sh_alpha[:, 0] = 0
        shadow_strength = 0.28 if not geom["is_dark"] else 0.42
        patch_base = patch_base * (1.0 - sh_alpha[:, :, None] * shadow_strength)

        # 2) Subtle directional satin-stitch sheen micro-texture (diagonal ribs)
        yy, xx = np.mgrid[0:rgb.shape[0], 0:rgb.shape[1]]
        stitch = 0.5 + 0.5 * np.sin((xx * 1.9 + yy * 0.7) * 1.45)
        sheen = 0.94 + 0.11 * stitch
        # 3) Top-left bevel highlight inside stitch edge
        eroded = np.minimum(alpha, np.roll(np.roll(alpha, 1, axis=0), 1, axis=1))
        bevel = np.clip(alpha - eroded, 0.0, 1.0)
        fold_mod = np.clip(1.0 + patch_fold * 1.35, 0.80, 1.18)

        styled = np.clip(rgb * sheen[:, :, None] * fold_mod[:, :, None] + bevel[:, :, None] * 0.10, 0.0, 1.0)
        eff_alpha = alpha * 0.985
    else:
        # Crisp matte screen-print ink modulated by real cotton fold shadows & weave
        fold_gain = 1.9 if not geom["is_dark"] else 2.2
        fold_mod = np.clip(1.0 + patch_fold * fold_gain, 0.76, 1.20)
        # Subtle matte cotton texture blending
        if not geom["is_dark"]:
            # Dark inks on light cream absorb softly into cotton (multiply tint)
            ink_luma = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
            mult_w = np.clip((0.55 - ink_luma) * 1.1, 0.0, 0.42)[:, :, None]
            styled = np.clip(rgb * fold_mod[:, :, None] * (1.0 - mult_w) + (rgb * patch_base * 1.12) * mult_w, 0.0, 1.0)
        else:
            # High-opacity plastisol / discharge ink on dark garment with soft fold lighting
            styled = np.clip(rgb * fold_mod[:, :, None], 0.0, 1.0)
        eff_alpha = alpha * 0.955

    blended = patch_base * (1.0 - eff_alpha[:, :, None]) + styled * eff_alpha[:, :, None]
    out[dy0:dy1, dx0:dx1] = blended
    return Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), mode="RGB")


# ---------------------------------------------------------------------------
# Presentation Plates: Duo Showcase, Flat Spec Sheet, Full Proof Card, Overview
# ---------------------------------------------------------------------------

def draw_pill(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, font, bg: str, fg: str, border: str = CHARCOAL, pad_x: int = 16, pad_y: int = 7) -> int:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    w = tw + pad_x * 2
    h = th + pad_y * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg, outline=border, width=2)
    draw.text((x + pad_x, y + pad_y - 2), text, font=font, fill=fg)
    return w


def make_duo_showcase(opt: dict, renders: dict[str, Image.Image]) -> Image.Image:
    """1600x1100 studio card image: BOTH colours in the 25+25 split side-by-side + secondary side inset."""
    W, H = 1600, 1100
    canvas = Image.new("RGB", (W, H), "#ECF1F7")
    draw = ImageDraw.Draw(canvas)

    c1, c2 = opt["colors"][0], opt["colors"][1]
    hero = opt["hero_side"]
    other = "back" if hero == "front" else "front"

    # Paste both hero garments side-by-side with seamlessly matched studio panel backgrounds
    im1 = renders[f"{c1['key']}_{hero}"].resize((760, 760), Image.LANCZOS)
    im2 = renders[f"{c2['key']}_{hero}"].resize((760, 760), Image.LANCZOS)
    bg1 = "#{:02x}{:02x}{:02x}".format(*im1.getpixel((12, 12)))
    bg2 = "#{:02x}{:02x}{:02x}".format(*im2.getpixel((12, 12)))
    draw.rectangle([0, 0, 800, H], fill=bg1)
    draw.rectangle([800, 0, W, H], fill=bg2)
    canvas.paste(im1, (20, 170))
    canvas.paste(im2, (820, 170))

    # Subtle center vertical divider
    draw.line([(800, 0), (800, H)], fill="#C5D2E0", width=2)

    # Top sleek metadata bar
    f_mono = pil_font("DMMono-Medium.ttf", 19)
    f_mono_sm = pil_font("DMMono-Regular.ttf", 16)
    f_bold = pil_font("Outfit-Bold.ttf", 22)

    side_lbl = "FRONT VIEW" if hero == "front" else "BACK VIEW"
    draw_pill(draw, 44, 42, f"25× {c1['label'].upper()} · {side_lbl}", f_mono, "#FFFFFF", CHARCOAL, CHARCOAL, 18, 9)
    draw_pill(draw, 828, 42, f"25× {c2['label'].upper()} · {side_lbl}", f_mono, "#FFFFFF", CHARCOAL, CHARCOAL, 18, 9)

    # Secondary side crisp zoomed-in detail badge in bottom-center so small chest/neck marks read clearly!
    ins_w, ins_h = 264, 264
    ins_x, ins_y = (W - ins_w) // 2, H - ins_h - 34
    inset_src = renders[f"{c1['key']}_{other}"]
    # Zoom tightly around the secondary zone (back_neck, left_chest, center_chest, or full_back)
    other_var = c1["variant"]
    _, _, other_zone, _ = opt["builder"](other_var)[other]
    other_geom = BLANK_GEOM[c1[f"{other}_blank"]]
    ax, ay = other_geom[other_zone]
    if other_zone in ("back_neck", "left_chest"):
        half = 175
        cy_crop = ay + 36
        cx_crop = max(half, min(1024 - half, ax))
    elif other_zone == "center_chest":
        half = 240
        cy_crop = ay + 64
        cx_crop = ax
    else:
        half = 330
        cy_crop = ay + 160
        cx_crop = ax
    cy_crop = max(half, min(1024 - half, cy_crop))
    crop_box = (int(cx_crop - half), int(cy_crop - half), int(cx_crop + half), int(cy_crop + half))
    inset_im = inset_src.crop(crop_box).resize((ins_w - 8, ins_h - 8), Image.LANCZOS)

    draw.rounded_rectangle([ins_x - 4, ins_y - 4, ins_x + ins_w + 4, ins_y + ins_h + 4], radius=20, fill="#FFFFFF", outline=CHARCOAL, width=3)
    # Mask inset rounded
    mask = Image.new("L", (ins_w - 8, ins_h - 8), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, ins_w - 9, ins_h - 9], radius=14, fill=255)
    canvas.paste(inset_im, (ins_x + 4, ins_y + 4), mask)

    other_lbl = "FRONT DETAIL" if other == "front" else "BACK DETAIL"
    bw = draw.textbbox((0, 0), other_lbl, font=f_mono_sm)
    tw = bw[2] - bw[0]
    lx = ins_x + (ins_w - tw - 24) // 2
    draw.rounded_rectangle([lx, ins_y - 16, lx + tw + 24, ins_y + 14], radius=15, fill=CHARCOAL)
    draw.text((lx + 12, ins_y - 12), other_lbl, font=f_mono_sm, fill=CREAM)

    # Bottom-left & bottom-right subtle setup callout
    badge_bg = TAO_BLUE if opt["setup_same"] else CREAM
    draw_pill(draw, 44, H - 72, f"{opt['method_label'].upper()} · {opt['setup_badge'].upper()}", f_mono_sm, badge_bg, CHARCOAL, CHARCOAL, 16, 8)

    # Swatch dots bottom-right
    sx = W - 44
    for sw_name, sw_hex in reversed(opt["swatches"]):
        tb = draw.textbbox((0, 0), sw_name, font=f_mono_sm)
        pw = (tb[2] - tb[0]) + 46
        sx -= pw
        draw.rounded_rectangle([sx, H - 72, sx + pw, H - 36], radius=18, fill="#FFFFFF", outline=CHARCOAL, width=2)
        draw.ellipse([sx + 12, H - 62, sx + 28, H - 46], fill=sw_hex, outline=CHARCOAL, width=1)
        draw.text((sx + 35, H - 64), sw_name, font=f_mono_sm, fill=CHARCOAL)
        sx -= 10

    return canvas


def make_flat_spec_sheet(opt: dict, art_meta: dict) -> Image.Image:
    """1600x1100 clean vector artwork spec sheet with physical inch callouts."""
    W, H = 1600, 1100
    # Use dark blueprint slate if artwork is designed for dark garments, else neutral warm light card
    is_dark_only = (opt["track"] == "crew")
    bg = "#0C1A2B" if is_dark_only else "#F4F2EC"
    fg = "#E8FAFF" if is_dark_only else CHARCOAL
    card_bg = "#13263E" if is_dark_only else "#FFFFFF"
    card_border = "#2E5475" if is_dark_only else "#CBD4DC"

    canvas = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(canvas)

    f_title = pil_font("Outfit-ExtraBold.ttf", 38)
    f_mono = pil_font("DMMono-Medium.ttf", 18)
    f_sub = pil_font("Outfit-Medium.ttf", 21)

    draw.text((54, 42), f"OPTION {opt['num']} · {opt['name'].upper()} — VECTOR ARTWORK SPEC", font=f_title, fill=fg)
    draw.text((54, 92), f"{opt['blank_label']}  |  {opt['method_label']}  |  {opt['setup_badge']}", font=f_sub, fill=TAO_PALE if is_dark_only else TAO_INK)

    # Two side-by-side panels: FRONT ART (left) and BACK ART (right)
    panels = [
        ("FRONT ARTWORK", art_meta["front"], 54, 152, 720, 870),
        ("BACK ARTWORK", art_meta["back"], 826, 152, 720, 870),
    ]
    for title, info, px, py, pw, ph in panels:
        panel_bg = "#26292D" if (opt["num"] in ("01", "04") and not is_dark_only) else card_bg
        # Actually for light-variant tees (02, 03), light panel shows Navy/Charcoal art clearly; for 01/04 white glasses show on soft cool grey!
        if not is_dark_only and opt["num"] in ("01", "04"):
            panel_bg = "#DCE4EE"
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=16, fill=panel_bg, outline=card_border, width=2)

        zone_label = info["zone"].replace("_", " ").upper()
        spec_txt = f"{title} · {zone_label} · {info['w_in']:.2f}\" W × {info['h_in']:.2f}\" H"
        draw.text((px + 24, py + 22), spec_txt, font=f_mono, fill=TAO_PALE if is_dark_only else TAO_INK)
        draw.line([(px + 24, py + 54), (px + pw - 24, py + 54)], fill=card_border, width=2)

        # Fit art PNG neatly inside panel
        im = Image.open(info["png"]).convert("RGBA")
        max_w, max_h = pw - 96, ph - 140
        scale = min(max_w / im.width, max_h / im.height)
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        im_r = im.resize((nw, nh), Image.LANCZOS)
        ax = px + (pw - nw) // 2
        ay = py + 72 + (max_h - nh) // 2
        canvas.paste(im_r, (ax, ay), im_r)

    return canvas


def make_proof_card(opt: dict, renders: dict[str, Image.Image], art_meta: dict) -> Image.Image:
    """1920x1320 studio production proof card showing ALL 4 garment views + specs."""
    W, H = 1920, 1320
    canvas = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(canvas)

    # Header band (Daylight Sky Blue)
    draw.rectangle([0, 0, W, 178], fill="#E2F2FD")
    draw.line([(0, 178), (W, 178)], fill=CHARCOAL, width=4)

    f_eyebrow = pil_font("DMMono-Medium.ttf", 19)
    f_h1 = pil_font("Outfit-ExtraBold.ttf", 52)
    f_sub = pil_font("Outfit-Medium.ttf", 21)
    f_mono = pil_font("DMMono-Medium.ttf", 18)
    f_mono_sm = pil_font("DMMono-Regular.ttf", 16)

    draw.text((54, 24), f"BOOSTAO MERCH · C'EST BEAU CORPO 2026 · OPTION {opt['num']}", font=f_eyebrow, fill=TAO_INK)
    draw.text((54, 52), opt["name"], font=f_h1, fill=CHARCOAL)
    draw.text((54, 120), f"{opt['blank_label']}  —  {opt['sub']}", font=f_sub, fill="#2B2F36")

    # Top-right spec badge
    badge_box = [1370, 32, 1866, 144]
    draw.rounded_rectangle(badge_box, radius=14, fill="#FFFFFF", outline=CHARCOAL, width=3)
    draw.text((1396, 48), opt["method_label"].upper(), font=f_eyebrow, fill=TAO_INK)
    draw.text((1396, 78), opt["setup_badge"], font=pil_font("Outfit-ExtraBold.ttf", 28), fill=CHARCOAL)
    draw.text((1396, 112), "50 UNITS (25 + 25 SPLIT) · GOTS ORGANIC", font=f_mono_sm, fill="#434C56")

    # 4 Garment Studio Panels (2×2 grid on left 1240px), matching each blank's exact studio corner RGB!
    c1, c2 = opt["colors"][0], opt["colors"][1]
    tiles = [
        (f"25× {c1['label'].upper()} · FRONT", renders[f"{c1['key']}_front"], 54, 206),
        (f"25× {c1['label'].upper()} · BACK", renders[f"{c1['key']}_back"], 658, 206),
        (f"25× {c2['label'].upper()} · FRONT", renders[f"{c2['key']}_front"], 54, 756),
        (f"25× {c2['label'].upper()} · BACK", renders[f"{c2['key']}_back"], 658, 756),
    ]
    tw, th = 582, 526
    for label, im, tx, ty in tiles:
        corner_rgb = im.getpixel((12, 12))
        tile_bg = "#{:02x}{:02x}{:02x}".format(*corner_rgb)
        draw.rounded_rectangle([tx, ty, tx + tw, ty + th], radius=16, fill=tile_bg, outline=CHARCOAL, width=3)
        im_r = im.resize((480, 480), Image.LANCZOS)
        canvas.paste(im_r, (tx + (tw - 480) // 2, ty + 40))
        draw.rounded_rectangle([tx + 16, ty + 14, tx + 324, ty + 48], radius=17, fill="#FFFFFF", outline=CHARCOAL, width=2)
        draw.text((tx + 32, ty + 20), label, font=f_mono_sm, fill=CHARCOAL)

    # Right Spec Column (x=1270..1866, w=596, h=1076)
    rx, ry, rw, rh = 1272, 206, 594, 1076
    draw.rounded_rectangle([rx, ry, rx + rw, ry + rh], radius=16, fill="#FFFFFF", outline=CHARCOAL, width=3)

    # Blueprint spec header
    draw.rounded_rectangle([rx, ry, rx + rw, ry + 64], radius=16, fill=BLUEPRINT, outline=CHARCOAL, width=3)
    draw.rectangle([rx + 3, ry + 42, rx + rw - 3, ry + 64], fill=BLUEPRINT)
    draw.text((rx + 24, ry + 20), "PRODUCTION ART & THREAD / INK SPEC", font=f_mono, fill=GLOW)

    # Front & Back flat vector previews inside right column
    preview_bg = "#0C1A2B" if opt["track"] == "crew" else ("#DCE4EE" if opt["num"] in ("01", "04") else "#F6F5F0")
    # Front preview box
    draw.rounded_rectangle([rx + 24, ry + 86, rx + rw - 24, ry + 326], radius=12, fill=preview_bg, outline="#CBD4DC", width=2)
    f_info = art_meta["front"]
    draw.text((rx + 38, ry + 96), f"FRONT ({f_info['zone'].replace('_',' ').upper()}) · {f_info['w_in']:.2f}\" × {f_info['h_in']:.2f}\"",
              font=f_mono_sm, fill=GLOW if opt["track"] == "crew" else TAO_INK)
    f_im = Image.open(f_info["png"]).convert("RGBA")
    s1 = min((rw - 96) / f_im.width, 182 / f_im.height)
    f_im_r = f_im.resize((max(1, int(f_im.width * s1)), max(1, int(f_im.height * s1))), Image.LANCZOS)
    canvas.paste(f_im_r, (rx + (rw - f_im_r.width) // 2, ry + 128 + (182 - f_im_r.height) // 2), f_im_r)

    # Back preview box
    draw.rounded_rectangle([rx + 24, ry + 346, rx + rw - 24, ry + 786], radius=12, fill=preview_bg, outline="#CBD4DC", width=2)
    b_info = art_meta["back"]
    draw.text((rx + 38, ry + 356), f"BACK ({b_info['zone'].replace('_',' ').upper()}) · {b_info['w_in']:.2f}\" × {b_info['h_in']:.2f}\"",
              font=f_mono_sm, fill=GLOW if opt["track"] == "crew" else TAO_INK)
    b_im = Image.open(b_info["png"]).convert("RGBA")
    s2 = min((rw - 96) / b_im.width, 384 / b_im.height)
    b_im_r = b_im.resize((max(1, int(b_im.width * s2)), max(1, int(b_im.height * s2))), Image.LANCZOS)
    canvas.paste(b_im_r, (rx + (rw - b_im_r.width) // 2, ry + 388 + (384 - b_im_r.height) // 2), b_im_r)

    # Swatches & C'est Beau notes
    sy = ry + 812
    draw.text((rx + 28, sy), "DECORATION SWATCHES", font=f_mono, fill=TAO_INK)
    sy += 32
    for sw_name, sw_hex in opt["swatches"]:
        draw.ellipse([rx + 28, sy, rx + 52, sy + 24], fill=sw_hex, outline=CHARCOAL, width=2)
        draw.text((rx + 64, sy + 2), f"{sw_name}  ({sw_hex})", font=f_mono_sm, fill=CHARCOAL)
        sy += 34

    sy += 12
    draw.line([(rx + 28, sy), (rx + rw - 28, sy)], fill="#CBD4DC", width=2)
    sy += 18
    note_lines = [
        f"SUPPLIER: C'est Beau (custom@cestbeau.co)",
        f"SPLIT:    25× {c1['label']} + 25× {c2['label']}",
        f"SETUP:    {opt['setup_badge']}",
        f"FILES:    {opt['slug']}-{{front,back}}.pdf",
    ]
    for ln in note_lines:
        draw.text((rx + 28, sy), ln, font=f_mono_sm, fill="#2B2F36")
        sy += 26

    return canvas


def make_overview_grid(title: str, subtitle: str, items: list[tuple[dict, Image.Image]], cols: int = 2) -> Image.Image:
    rows = math.ceil(len(items) / cols)
    card_w, card_h = 840, 620
    pad = 36
    header_h = 140
    W = pad + cols * (card_w + pad)
    H = header_h + pad + rows * (card_h + pad)

    canvas = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, W, header_h], fill="#E2F2FD")
    draw.line([(0, header_h), (W, header_h)], fill=CHARCOAL, width=4)

    draw.text((pad, 24), "BOOSTAO MERCH · C'EST BEAU CORPO 2026", font=pil_font("DMMono-Medium.ttf", 18), fill=TAO_INK)
    draw.text((pad, 50), title, font=pil_font("Outfit-ExtraBold.ttf", 44), fill=CHARCOAL)
    draw.text((pad, 102), subtitle, font=pil_font("Outfit-Medium.ttf", 20), fill="#2B2F36")

    f_num = pil_font("DMMono-Medium.ttf", 16)
    f_nm = pil_font("Outfit-ExtraBold.ttf", 24)
    for idx, (opt, duo_im) in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * (card_w + pad)
        y = header_h + pad + r * (card_h + pad)
        draw.rounded_rectangle([x, y, x + card_w, y + card_h], radius=16, fill="#FFFFFF", outline=CHARCOAL, width=3)
        im_r = duo_im.resize((card_w - 20, int((card_w - 20) * 1100 / 1600)), Image.LANCZOS)
        canvas.paste(im_r, (x + 10, y + 66))
        draw.text((x + 20, y + 12), f"OPTION {opt['num']} · {opt['method_label'].upper()}", font=f_num, fill=TAO_INK)
        draw.text((x + 20, y + 34), opt["name"], font=f_nm, fill=CHARCOAL)
        badge_bg = TAO_BLUE if opt["setup_same"] else CREAM
        draw_pill(draw, x + card_w - 255, y + 16, opt["setup_badge"], pil_font("DMMono-Medium.ttf", 14), badge_bg, CHARCOAL, CHARCOAL, 12, 6)

    return canvas


# ---------------------------------------------------------------------------
# Main Build Pipeline
# ---------------------------------------------------------------------------

def save_webp(im: Image.Image, dst: Path, max_w: int = 1280, quality: int = 86) -> None:
    if im.width > max_w:
        nh = int(round(im.height * (max_w / im.width)))
        im = im.resize((max_w, nh), Image.LANCZOS)
    im.save(dst, "WEBP", quality=quality, method=6)


def build_all(only: set[str] | None = None) -> None:
    ensure_fonts()
    for d in (ART_DIR, MOCKUPS_DIR, PROOFS_DIR, WEB_DIR, RASTER_DIR):
        d.mkdir(parents=True, exist_ok=True)

    duo_items: list[tuple[dict, Image.Image]] = []

    for opt in OPTIONS:
        if only and opt["num"] not in only and opt["slug"] not in only:
            continue
        slug = opt["slug"]
        print(f"▶ Building Option {opt['num']} — {opt['name']} ({opt['blank_label']})")

        # Determine unique variants needed (e.g. ["light", "dark"] for 1-ink swap, or ["dark"] / ["light"] for identical)
        variants = list(dict.fromkeys(c["variant"] for c in opt["colors"]))
        variant_art: dict[str, dict] = {}

        for var in variants:
            built = opt["builder"](var)
            suffix = "" if opt["setup_same"] else f"-{var}"
            variant_art[var] = {}
            for side in ("front", "back"):
                w_in, h_in, zone, svg_str = built[side]
                svg_path = ART_DIR / f"{slug}-{side}{suffix}.svg"
                pdf_path = ART_DIR / f"{slug}-{side}{suffix}.pdf"
                png_path = RASTER_DIR / f"{slug}-{side}{suffix}.png"
                svg_path.write_text(svg_str, encoding="utf-8")
                target_px = max(600, int(round(w_in * 180)))
                render_svg_assets(svg_path, pdf_path, png_path, target_px)
                variant_art[var][side] = {
                    "w_in": w_in, "h_in": h_in, "zone": zone,
                    "svg": svg_path, "pdf": pdf_path, "png": png_path,
                }

        # Composite on both garment colours (Front & Back = 4 studio renders per option)
        renders: dict[str, Image.Image] = {}
        for col in opt["colors"]:
            var = col["variant"]
            for side in ("front", "back"):
                info = variant_art[var][side]
                blank_key = col[f"{side}_blank"]
                im = composite_on_garment(
                    blank_key, info["png"], info["w_in"], info["h_in"], info["zone"], opt["method"]
                )
                key = f"{col['key']}_{side}"
                renders[key] = im
                im.save(MOCKUPS_DIR / f"{slug}-{col['key']}-{side}.png")
                save_webp(im, WEB_DIR / f"{slug}-{col['key']}-{side}.webp", max_w=960, quality=86)

        # Duo studio showcase (default lookbook card image)
        duo_im = make_duo_showcase(opt, renders)
        duo_im.save(PROOFS_DIR / f"{slug}-duo.png")
        save_webp(duo_im, WEB_DIR / f"{slug}-duo.webp", max_w=1280, quality=86)
        duo_items.append((opt, duo_im))

        # Flat vector artwork spec sheet (show primary variant)
        primary_var = variants[0]
        flat_im = make_flat_spec_sheet(opt, variant_art[primary_var])
        flat_im.save(PROOFS_DIR / f"{slug}-flat.png")
        save_webp(flat_im, WEB_DIR / f"{slug}-flat.webp", max_w=1280, quality=88)

        # Full production proof card
        proof_im = make_proof_card(opt, renders, variant_art[primary_var])
        proof_im.save(PROOFS_DIR / f"{slug}-proof-card.png")
        save_webp(proof_im, WEB_DIR / f"{slug}-proof-card.webp", max_w=1440, quality=86)

    if not only:
        print("▶ Building overview contact sheets...")
        tee_items = [x for x in duo_items if x[0]["track"] == "tee"]
        crew_items = [x for x in duo_items if x[0]["track"] == "crew"]

        ov_all = make_overview_grid(
            "Batch 1 · Complete Apparel Collection (8 Concepts)",
            "Oversized 190 GSM Tees (25 Naturel + 25 Gris Charbon) & Heavyweight Crewnecks (25 Bleu Marin + 25 Noir)",
            duo_items, cols=2,
        )
        ov_all.save(PROOFS_DIR / "all-apparel-overview.png")
        save_webp(ov_all, WEB_DIR / "all-apparel-overview.webp", max_w=1600, quality=86)

        ov_tees = make_overview_grid(
            "Oversized 190 GSM Tees · 25 Naturel + 25 Gris Charbon",
            "100% GOTS Organic Cotton · Made in Canada · Broderie & Sérigraphie",
            tee_items, cols=2,
        )
        ov_tees.save(PROOFS_DIR / "oversized-tees-overview.png")
        save_webp(ov_tees, WEB_DIR / "oversized-tees-overview.webp", max_w=1600, quality=86)

        ov_crew = make_overview_grid(
            "Heavyweight Crewnecks · 25 Bleu Marin + 25 Noir",
            "100% Identical Thread & Ink Setup across both dark garments · Made locally",
            crew_items, cols=2,
        )
        ov_crew.save(PROOFS_DIR / "crewnecks-overview.png")
        save_webp(ov_crew, WEB_DIR / "crewnecks-overview.webp", max_w=1600, quality=86)

    print("✓ Done! All vector PDFs, studio mockups, proof cards, and WebP previews built.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="Optional option numbers or slugs to rebuild")
    args = ap.parse_args()
    build_all(set(args.only) if args.only else None)

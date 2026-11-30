#!/usr/bin/env python3
"""
Boostao Merch Builder — Monaco Ceramic Mug 16 oz (4imprint #C141681)

Self-contained generator script. Run from anywhere:
    python3 merch/mugs/scripts/build.py

Outputs:
  - merch/mugs/art/*.svg, *.pdf        (gitignored: print-ready 9.5" x 2.0" vector art & outlined PDFs)
  - merch/mugs/mockups/*.png           (gitignored: full-res 1024x1024 3D studio renders)
  - merch/mugs/proofs/*.png            (gitignored: full-res 1920x1320 proof plates & overview)
  - merch/mugs/web/*.webp              (tracked in Git: lightweight web assets for boostao.ca/merch/mugs/)

Requirements: python3 (Pillow, numpy), rsvg-convert, gs (Ghostscript).
Fonts (Outfit & DM Mono) are fetched automatically into merch/mugs/.cache/fonts/ on first run.
"""
import argparse
import math
import os
import subprocess
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCRIPTS_DIR = Path(__file__).resolve().parent
MUGS_DIR = SCRIPTS_DIR.parent
CACHE_DIR = MUGS_DIR / ".cache"
FONTS_DIR = CACHE_DIR / "fonts"
FLAT_DIR = CACHE_DIR / "flat_png"
FONTS_CONF = CACHE_DIR / "fonts.conf"

ART_DIR = MUGS_DIR / "art"
MOCKUPS_DIR = MUGS_DIR / "mockups"
PROOFS_DIR = MUGS_DIR / "proofs"
WEB_DIR = MUGS_DIR / "web"
BLANK_MUG = SCRIPTS_DIR / "blank_mug.jpg"

FONT_URLS = {
    "Outfit-Regular.ttf": "https://github.com/Outfitio/Outfit-Fonts/raw/main/fonts/ttf/Outfit-Regular.ttf",
    "Outfit-Medium.ttf": "https://github.com/Outfitio/Outfit-Fonts/raw/main/fonts/ttf/Outfit-Medium.ttf",
    "Outfit-SemiBold.ttf": "https://github.com/Outfitio/Outfit-Fonts/raw/main/fonts/ttf/Outfit-SemiBold.ttf",
    "Outfit-Bold.ttf": "https://github.com/Outfitio/Outfit-Fonts/raw/main/fonts/ttf/Outfit-Bold.ttf",
    "Outfit-ExtraBold.ttf": "https://github.com/Outfitio/Outfit-Fonts/raw/main/fonts/ttf/Outfit-ExtraBold.ttf",
    "DMMono-Regular.ttf": "https://github.com/googlefonts/dm-mono/raw/main/exports/DMMono-Regular.ttf",
    "DMMono-Medium.ttf": "https://github.com/googlefonts/dm-mono/raw/main/exports/DMMono-Medium.ttf",
}

# 4imprint #C141681 matched spot colors
CHARCOAL = "#121110"   # 4imprint: Black (Standard)
TAO_BLUE = "#0093D9"   # 4imprint: Process Blue (closest stock to Tao Blue #11AEED / PMS 2995 C)
TRIM_SKY = "#58A6E8"   # 4imprint: Imprint Color to Match Trim (Gloss Sky Blue interior)
BLUEPRINT = "#092338"  # 4imprint: Blue (#041E42 deep navy — matches Blueprint #092338)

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

# Exact evenodd boolean knockout for Tao's two pill-shaped glasses (stroke-width=2 on official 24x24 grid)
TAO_GLASSES_KNOCKOUT = (
    " M7.4 8.4 A3.6 3.6 0 0 1 11.0 12.0 L11.0 14.2 A3.6 3.6 0 0 1 3.8 14.2 L3.8 12.0 A3.6 3.6 0 0 1 7.4 8.4 Z"
    " M7.4 10.4 A1.6 1.6 0 0 1 9.0 12.0 L9.0 14.2 A1.6 1.6 0 0 1 5.8 14.2 L5.8 12.0 A1.6 1.6 0 0 1 7.4 10.4 Z"
    " M16.6 8.4 A3.6 3.6 0 0 1 20.2 12.0 L20.2 14.2 A3.6 3.6 0 0 1 13.0 14.2 L13.0 12.0 A3.6 3.6 0 0 1 16.6 8.4 Z"
    " M16.6 10.4 A1.6 1.6 0 0 1 18.2 12.0 L18.2 14.2 A1.6 1.6 0 0 1 15.0 14.2 L15.0 12.0 A1.6 1.6 0 0 1 16.6 10.4 Z"
)

# Custom mid-century Parks-Québec geometric moose silhouettes (36x30 viewBox, facing right, hooves at y=29.0)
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

# Blank mug calibrated cylinder parameters (1024x1024 studio photo, handle on right)
MUG_CX = 431.0
MUG_R = 287.0
RIM_EDGE_Y = 266.0
RIM_BOW_Y = 47.0
WALL_TOP_PAD = 76.0
IMPRINT_H_PX = 308.0
MUG_CIRC_IN = 11.78
WRAP_W_IN = 9.5
FRONT_MERIDIAN_IN = 7.695
BACK_MERIDIAN_IN = 1.805


def ensure_fonts() -> None:
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    for fname, url in FONT_URLS.items():
        dest = FONTS_DIR / fname
        if not dest.exists():
            print(f"Downloading font {fname}...")
            urllib.request.urlretrieve(url, dest)
    FONTS_CONF.write_text(
        '<?xml version="1.0"?>\n'
        '<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">\n'
        '<fontconfig>\n'
        '  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>\n'
        f'  <dir>{FONTS_DIR}</dir>\n'
        '</fontconfig>\n',
        encoding="utf-8",
    )


def fc_env() -> dict:
    env = os.environ.copy()
    env["FONTCONFIG_FILE"] = str(FONTS_CONF)
    # Force FontConfig backend on macOS so librsvg/Pango never silently falls back to CoreText Helvetica
    env["PANGOCAIRO_BACKEND"] = "fc"
    return env


def tao_solid(cx: float, cy: float, size: float, color: str) -> str:
    s = size / 24.0
    tx = cx - size / 2.0
    ty = cy - size / 2.0
    return (
        f'<g transform="translate({tx:.2f},{ty:.2f}) scale({s:.4f})">'
        f'<path fill="{color}" fill-rule="evenodd" d="{TAO_BODY}{TAO_GLASSES_KNOCKOUT}"/>'
        f'</g>'
    )


def tao_outline(cx: float, cy: float, size: float, color: str, body_sw: float = 0.95, glass_sw: float = 1.75) -> str:
    s = size / 24.0
    tx = cx - size / 2.0
    ty = cy - size / 2.0
    return (
        f'<g transform="translate({tx:.2f},{ty:.2f}) scale({s:.4f})" fill="none" stroke="{color}" stroke-linejoin="round">'
        f'<path d="{TAO_BODY}" stroke-width="{body_sw}"/>'
        f'<rect x="4.8" y="9.4" width="5.2" height="7.4" rx="2.6" stroke-width="{glass_sw}"/>'
        f'<rect x="14" y="9.4" width="5.2" height="7.4" rx="2.6" stroke-width="{glass_sw}"/>'
        f'</g>'
    )


def moose_icon(cx: float, ground_y: float, height: float, color: str, looking_up: bool = False, flip_left: bool = False) -> str:
    """Place crisp geometric Québec moose grounded cleanly on ground_y, centered horizontally at cx."""
    path = MOOSE_LOOKING_UP if looking_up else MOOSE_STANDING
    s = height / 28.0
    # Path horizontal center is around x=17.0, hooves at y=29.0
    if flip_left:
        tx = cx + 17.0 * s
        ty = ground_y - 29.0 * s
        return f'<g transform="translate({tx:.2f},{ty:.2f}) scale({-s:.4f},{s:.4f})"><path d="{path}" fill="{color}"/></g>'
    tx = cx - 17.0 * s
    ty = ground_y - 29.0 * s
    return f'<g transform="translate({tx:.2f},{ty:.2f}) scale({s:.4f})"><path d="{path}" fill="{color}"/></g>'


def solid_pine(cx: float, ground_y: float, scale: float, color: str) -> str:
    """Crisp solid geometric spruce/pine tree grounded cleanly on ground_y."""
    # Base unit: height 37, width 22 centered at x=0, base at y=0
    return (
        f'<g transform="translate({cx:.2f},{ground_y:.2f}) scale({scale:.3f})" fill="{color}">'
        f'<polygon points="0,-37 9,-21 -9,-21"/>'
        f'<polygon points="0,-25 11,-7 -11,-7"/>'
        f'<rect x="-1.8" y="-7" width="3.6" height="7"/>'
        f'</g>'
    )


def svg_wrap(body: str, title: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="9.5in" height="2.0in" viewBox="0 0 684 144">\n'
        f'  <title>{title}</title>\n'
        f'{body}\n'
        '</svg>\n'
    )


def build_option_01() -> str:
    body = f'''
  <g id="left-panel">
    <line x1="26" y1="30" x2="48" y2="30" stroke="{TAO_BLUE}" stroke-width="2.2" stroke-linecap="round"/>
    <text x="56" y="33.5" font-family="DM Mono" font-weight="500" font-size="9.5" letter-spacing="0.9" fill="{TAO_BLUE}">03 · WHAT WE DO</text>
    <text x="26" y="67" font-family="Outfit" font-weight="800" font-size="25" letter-spacing="-0.6" fill="{CHARCOAL}">One workbench.</text>
    <text x="26" y="94" font-family="Outfit" font-weight="800" font-size="25" letter-spacing="-0.6" fill="{CHARCOAL}">Every tool.</text>
    <line x1="26" y1="108" x2="234" y2="108" stroke="{CHARCOAL}" stroke-width="1.5"/>
    <text x="26" y="123" font-family="DM Mono" font-weight="500" font-size="9.2" letter-spacing="0.55" fill="{CHARCOAL}">AI SYSTEMS &amp; SOFTWARE</text>
    <text x="234" y="123" text-anchor="end" font-family="DM Mono" font-weight="500" font-size="9.2" letter-spacing="0.3" fill="{TAO_BLUE}">boostao.ca</text>
  </g>
  <g id="right-panel">
    {tao_solid(474, 72, 66, TAO_BLUE)}
    <line x1="518" y1="35" x2="518" y2="109" stroke="{TAO_BLUE}" stroke-width="2.2" stroke-linecap="round"/>
    <text x="531" y="51" font-family="DM Mono" font-weight="500" font-size="9.2" letter-spacing="1.0" fill="{TAO_BLUE}">TAO'S WORKSHOP</text>
    <text x="530" y="84" font-family="Outfit" font-weight="800" font-size="34" letter-spacing="-1.0" fill="{CHARCOAL}">Boostao</text>
    <text x="531" y="105" font-family="DM Mono" font-weight="500" font-size="9.5" letter-spacing="0.85" fill="{CHARCOAL}">QUÉBEC · FR &amp; EN</text>
  </g>
'''
    return svg_wrap(body, "Option 01 — Daylight Classic (2-Color Wrap)")


def build_option_02() -> str:
    body = f'''
  <g id="left-panel">
    <rect x="28" y="27" width="38" height="3.2" rx="1.6" fill="{CHARCOAL}"/>
    <text x="27" y="67" font-family="Outfit" font-weight="800" font-size="35" letter-spacing="-1.0" fill="{CHARCOAL}">Boostao</text>
    <text x="28" y="86" font-family="DM Mono" font-weight="500" font-size="9.5" letter-spacing="1.0" fill="{CHARCOAL}">TAO'S WORKSHOP · QUÉBEC</text>
    <line x1="28" y1="100" x2="232" y2="100" stroke="{CHARCOAL}" stroke-width="1.5"/>
    <text x="28" y="116" font-family="DM Mono" font-weight="500" font-size="9.0" letter-spacing="0.45" fill="{CHARCOAL}">AI &amp; CUSTOM SOFTWARE</text>
    <text x="232" y="116" text-anchor="end" font-family="DM Mono" font-weight="500" font-size="9.2" fill="{CHARCOAL}">boostao.ca</text>
  </g>
  <g id="right-panel">
    {tao_solid(554, 63, 96, CHARCOAL)}
    <text x="554" y="126" text-anchor="middle" font-family="DM Mono" font-weight="500" font-size="10.5" letter-spacing="2.8" fill="{CHARCOAL}">BOOSTAO</text>
  </g>
'''
    return svg_wrap(body, "Option 02 — Tao Minimal (1-Color Charcoal Wrap)")


def build_option_03() -> str:
    ruler_ticks = []
    rooms = [
        (26, "01", "THRESHOLD", False),
        (49, "02", "CONNECT", False),
        (72, "03", "WORKBENCH", False),
        (95, "04", "VALIDATE", True),
        (118, "05", "SOVEREIGN", False),
    ]
    for y, num, label, active in rooms:
        ruler_ticks.append(f'<line x1="298" y1="{y}" x2="312" y2="{y}" stroke="{TRIM_SKY}" stroke-width="1.6"/>')
        if active:
            ruler_ticks.append(f'<circle cx="298" cy="{y}" r="3.4" fill="{BLUEPRINT}"/>')
            ruler_ticks.append(
                f'<text x="319" y="{y+3.5}" font-family="DM Mono" font-weight="500" font-size="9.4" letter-spacing="0.65" fill="{BLUEPRINT}">{num} · {label}</text>'
            )
            ruler_ticks.append(f'<polygon points="416,{y} 423,{y-3.6} 423,{y+3.6}" fill="{BLUEPRINT}"/>')
        else:
            ruler_ticks.append(
                f'<text x="319" y="{y+3.5}" font-family="DM Mono" font-weight="500" font-size="9.0" letter-spacing="0.6" fill="{TRIM_SKY}">{num} · {label}</text>'
            )
    for sub_y in [37.5, 60.5, 83.5, 106.5]:
        ruler_ticks.append(f'<line x1="298" y1="{sub_y}" x2="305" y2="{sub_y}" stroke="{TRIM_SKY}" stroke-width="1.25"/>')

    body = f'''
  <g id="left-panel">
    <rect x="16" y="15" width="232" height="114" rx="4" fill="none" stroke="{BLUEPRINT}" stroke-width="1.8"/>
    <line x1="16" y1="38" x2="248" y2="38" stroke="{BLUEPRINT}" stroke-width="1.5"/>
    <line x1="184" y1="15" x2="184" y2="38" stroke="{BLUEPRINT}" stroke-width="1.4"/>
    <line x1="26" y1="26.5" x2="40" y2="26.5" stroke="{TRIM_SKY}" stroke-width="1.8" stroke-linecap="round"/>
    <text x="46" y="30" font-family="DM Mono" font-weight="500" font-size="9.2" letter-spacing="0.8" fill="{TRIM_SKY}">04 · VALIDATE</text>
    <text x="216" y="30" text-anchor="middle" font-family="DM Mono" font-weight="500" font-size="9.0" letter-spacing="0.5" fill="{BLUEPRINT}">REV 1.0</text>
    <text x="26" y="64" font-family="Outfit" font-weight="800" font-size="16.2" letter-spacing="-0.35" fill="{BLUEPRINT}">Built at the bench.</text>
    <text x="26" y="85" font-family="Outfit" font-weight="800" font-size="16.2" letter-spacing="-0.35" fill="{BLUEPRINT}">Checked by a human.</text>
    <g transform="translate(221, 70)">
      <circle cx="0" cy="0" r="18" fill="none" stroke="{TRIM_SKY}" stroke-width="1.6"/>
      <circle cx="0" cy="0" r="13.8" fill="none" stroke="{TRIM_SKY}" stroke-width="1.25" stroke-dasharray="2.8 2.3"/>
      <path d="M-6 0.5 L-1.8 4.8 L7 -4.8" fill="none" stroke="{TRIM_SKY}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
    <line x1="16" y1="102" x2="248" y2="102" stroke="{BLUEPRINT}" stroke-width="1.5"/>
    <line x1="92" y1="102" x2="92" y2="129" stroke="{BLUEPRINT}" stroke-width="1.4"/>
    <line x1="172" y1="102" x2="172" y2="129" stroke="{BLUEPRINT}" stroke-width="1.4"/>
    <text x="54" y="119" text-anchor="middle" font-family="Outfit" font-weight="800" font-size="10.8" fill="{BLUEPRINT}">Boostao</text>
    <text x="132" y="119" text-anchor="middle" font-family="DM Mono" font-weight="500" font-size="9.0" fill="{BLUEPRINT}">QC · FR/EN</text>
    <text x="210" y="119" text-anchor="middle" font-family="DM Mono" font-weight="500" font-size="9.0" fill="{TRIM_SKY}">boostao.ca</text>
  </g>
  <g id="center-spine">
    <line x1="298" y1="18" x2="298" y2="126" stroke="{TRIM_SKY}" stroke-width="1.6"/>
    {''.join(ruler_ticks)}
  </g>
  <g id="right-panel">
    <path d="M460 26 L460 16 L470 16 M648 26 L648 16 L638 16 M460 118 L460 128 L470 128 M648 118 L648 128 L638 128" fill="none" stroke="{TRIM_SKY}" stroke-width="1.6" stroke-linecap="square"/>
    <line x1="598" y1="24" x2="598" y2="102" stroke="{TRIM_SKY}" stroke-width="1.4"/>
    <line x1="593" y1="24" x2="603" y2="24" stroke="{TRIM_SKY}" stroke-width="1.4"/>
    <line x1="593" y1="102" x2="603" y2="102" stroke="{TRIM_SKY}" stroke-width="1.4"/>
    <text x="608" y="66" font-family="DM Mono" font-weight="500" font-size="9.0" fill="{TRIM_SKY}">473ML</text>
    <line x1="504" y1="112" x2="582" y2="112" stroke="{TRIM_SKY}" stroke-width="1.4"/>
    <line x1="504" y1="107" x2="504" y2="117" stroke="{TRIM_SKY}" stroke-width="1.4"/>
    <line x1="582" y1="107" x2="582" y2="117" stroke="{TRIM_SKY}" stroke-width="1.4"/>
    <text x="543" y="128" text-anchor="middle" font-family="DM Mono" font-weight="500" font-size="9.2" letter-spacing="0.8" fill="{BLUEPRINT}">BOOSTAO · 16 OZ</text>
    {tao_outline(543, 62, 84, BLUEPRINT, body_sw=0.95, glass_sw=1.75)}
  </g>
'''
    return svg_wrap(body, "Option 03 — Validate Blueprint (2-Color Panoramic Wrap)")


def build_option_04() -> str:
    xs = [60, 140, 220, 300, 384]
    labels = ["01 THRESHOLD", "02 CONNECT", "03 BENCH", "04 VALIDATE", "05 SOVEREIGN"]
    nodes = []
    for x, lbl in zip(xs, labels):
        nodes.append(f'<circle cx="{x}" cy="105" r="4.2" fill="{TAO_BLUE}"/>')
        nodes.append(
            f'<text x="{x}" y="126" text-anchor="middle" font-family="DM Mono" font-weight="500" font-size="8.6" letter-spacing="0.2" fill="{CHARCOAL}">{lbl}</text>'
        )

    body = f'''
  <g id="panorama-bus">
    <line x1="30" y1="105" x2="652" y2="105" stroke="{TAO_BLUE}" stroke-width="2.2" stroke-linecap="round"/>
    <line x1="30" y1="24" x2="52" y2="24" stroke="{TAO_BLUE}" stroke-width="2.2" stroke-linecap="round"/>
    <text x="60" y="27.5" font-family="DM Mono" font-weight="500" font-size="9.5" letter-spacing="0.9" fill="{TAO_BLUE}">FIVE ROOMS · ONE WORKBENCH</text>
    <text x="412" y="27.5" text-anchor="end" font-family="DM Mono" font-weight="500" font-size="9.2" fill="{CHARCOAL}">boostao.ca</text>
  </g>
  <g id="room-01" stroke-linecap="round" stroke-linejoin="round">
    <path d="M42 92 L42 84 M33 84 L42 70 L51 84 Z M35 73 L42 60 L49 73 Z" fill="none" stroke="{CHARCOAL}" stroke-width="1.8"/>
    <rect x="59" y="54" width="24" height="38" rx="2" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <line x1="59" y1="73" x2="83" y2="73" stroke="{CHARCOAL}" stroke-width="1.5"/>
    <circle cx="78" cy="79" r="2.2" fill="{TAO_BLUE}"/>
    <line x1="54" y1="49" x2="88" y2="49" stroke="{TAO_BLUE}" stroke-width="2.4"/>
  </g>
  <g id="room-02" stroke-linecap="round" stroke-linejoin="round">
    <rect x="116" y="54" width="48" height="38" rx="4" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <rect x="123" y="61" width="9" height="16" rx="2" fill="none" stroke="{CHARCOAL}" stroke-width="1.7"/>
    <rect x="135.5" y="61" width="9" height="16" rx="2" fill="none" stroke="{CHARCOAL}" stroke-width="1.7"/>
    <rect x="148" y="61" width="9" height="16" rx="2" fill="none" stroke="{CHARCOAL}" stroke-width="1.7"/>
    <circle cx="127.5" cy="84.5" r="2.2" fill="{TAO_BLUE}"/>
    <circle cx="140" cy="84.5" r="2.2" fill="{TAO_BLUE}"/>
    <circle cx="152.5" cy="84.5" r="2.2" fill="{TAO_BLUE}"/>
    <path d="M130 47 Q140 41 150 47" fill="none" stroke="{TAO_BLUE}" stroke-width="1.8"/>
  </g>
  <g id="room-03" stroke-linecap="round" stroke-linejoin="round">
    <path d="M200 50 L209 50 L209 83 L238 83 L238 92 L200 92 Z" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <line x1="221" y1="68" x2="235" y2="57" stroke="{TAO_BLUE}" stroke-width="1.8"/>
    <line x1="221" y1="68" x2="237" y2="71" stroke="{TAO_BLUE}" stroke-width="1.8"/>
    <circle cx="221" cy="68" r="3.6" fill="{TAO_BLUE}"/>
    <circle cx="235" cy="57" r="3.0" fill="{CHARCOAL}"/>
    <circle cx="237" cy="71" r="3.0" fill="{CHARCOAL}"/>
  </g>
  <g id="room-04" stroke-linecap="round" stroke-linejoin="round">
    <rect x="274" y="52" width="30" height="40" rx="2" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <line x1="280" y1="62" x2="298" y2="62" stroke="{CHARCOAL}" stroke-width="1.6"/>
    <line x1="280" y1="70" x2="294" y2="70" stroke="{CHARCOAL}" stroke-width="1.6"/>
    <path d="M280 81 L284 85 L293 76" fill="none" stroke="{TAO_BLUE}" stroke-width="2.2"/>
    <circle cx="320" cy="67" r="9.5" fill="none" stroke="{TAO_BLUE}" stroke-width="2.2"/>
    <line x1="327.5" y1="74.5" x2="335" y2="83.5" stroke="{CHARCOAL}" stroke-width="2.6"/>
  </g>
  <g id="room-05" stroke-linecap="round" stroke-linejoin="round">
    <rect x="360" y="52" width="48" height="33" rx="4" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <path d="M366 69 L374 69 L379 59 L386 78 L392 65 L397 69 L402 69" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>
    <line x1="384" y1="85" x2="384" y2="92" stroke="{CHARCOAL}" stroke-width="2.2"/>
    <line x1="372" y1="92" x2="396" y2="92" stroke="{CHARCOAL}" stroke-width="2.2"/>
  </g>
  <g id="room-labels">{''.join(nodes)}</g>
  <g id="right-panel">
    {tao_solid(488, 62, 62, TAO_BLUE)}
    <circle cx="488" cy="105" r="4.5" fill="{TAO_BLUE}"/>
    <text x="530" y="48" font-family="DM Mono" font-weight="500" font-size="9.2" letter-spacing="0.95" fill="{TAO_BLUE}">TAO'S WORKSHOP</text>
    <text x="529" y="80" font-family="Outfit" font-weight="800" font-size="31" letter-spacing="-0.85" fill="{CHARCOAL}">Boostao</text>
    <text x="530" y="126" font-family="DM Mono" font-weight="500" font-size="9.0" letter-spacing="0.65" fill="{CHARCOAL}">QUÉBEC · AI &amp; SOFTWARE</text>
  </g>
'''
    return svg_wrap(body, "Option 04 — Five Rooms Panorama (2-Color Full Wrap)")


def build_option_05() -> str:
    body = f'''
  <g id="left-panel">
    <line x1="26" y1="28" x2="48" y2="28" stroke="{TRIM_SKY}" stroke-width="2.2" stroke-linecap="round"/>
    <text x="56" y="31.5" font-family="DM Mono" font-weight="500" font-size="9.5" letter-spacing="0.9" fill="{TRIM_SKY}">05 · SOVEREIGN</text>
    <text x="25" y="67" font-family="Outfit" font-weight="800" font-size="28" letter-spacing="-0.8" fill="{TRIM_SKY}">100% yours.</text>
    <text x="25" y="96" font-family="Outfit" font-weight="800" font-size="28" letter-spacing="-0.8" fill="{TRIM_SKY}">Zero lock-in.</text>
    <line x1="26" y1="110" x2="234" y2="110" stroke="{TRIM_SKY}" stroke-width="1.6"/>
    <text x="26" y="125" font-family="DM Mono" font-weight="500" font-size="9.2" letter-spacing="0.7" fill="{TRIM_SKY}">ENGINEERED IN QUÉBEC</text>
    <text x="234" y="125" text-anchor="end" font-family="DM Mono" font-weight="500" font-size="9.2" fill="{TRIM_SKY}">boostao.ca</text>
  </g>
  <g id="right-panel">
    <rect x="444" y="16" width="220" height="96" rx="10" fill="none" stroke="{TRIM_SKY}" stroke-width="2.2"/>
    <line x1="522" y1="16" x2="522" y2="112" stroke="{TRIM_SKY}" stroke-width="2.0"/>
    {tao_solid(483, 64, 58, TRIM_SKY)}
    <text x="536" y="55" font-family="Outfit" font-weight="800" font-size="29" letter-spacing="-0.8" fill="{TRIM_SKY}">Boostao</text>
    <line x1="536" y1="67" x2="650" y2="67" stroke="{TRIM_SKY}" stroke-width="1.6"/>
    <text x="536" y="84" font-family="DM Mono" font-weight="500" font-size="9.3" letter-spacing="0.65" fill="{TRIM_SKY}">AI SYSTEMS &amp;</text>
    <text x="536" y="98" font-family="DM Mono" font-weight="500" font-size="9.3" letter-spacing="0.65" fill="{TRIM_SKY}">CUSTOM SOFTWARE</text>
    <text x="554" y="129" text-anchor="middle" font-family="DM Mono" font-weight="500" font-size="9.0" letter-spacing="1.2" fill="{TRIM_SKY}">TAO'S WORKSHOP · QUÉBEC</text>
  </g>
'''
    return svg_wrap(body, "Option 05 — Sky Rim Monochrome (1-Color Match-Trim Wrap)")


def build_option_06() -> str:
    body = f'''
  <g id="left-panel">
    <rect x="19" y="11" width="224" height="109" rx="8" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <line x1="19" y1="33" x2="243" y2="33" stroke="{CHARCOAL}" stroke-width="1.8"/>
    <circle cx="32" cy="22" r="3.6" fill="{TAO_BLUE}"/>
    <text x="43" y="25.5" font-family="DM Mono" font-weight="500" font-size="9.2" letter-spacing="0.65" fill="{CHARCOAL}">FUEL SPEC // 16 OZ</text>
    <text x="233" y="25.5" text-anchor="end" font-family="DM Mono" font-weight="500" font-size="9.2" fill="{TAO_BLUE}">473 ML</text>
    <text x="29" y="50" font-family="DM Mono" font-weight="500" font-size="9.0" fill="{TAO_BLUE}">MODE</text>
    <text x="233" y="50" text-anchor="end" font-family="Outfit" font-weight="700" font-size="10.2" fill="{CHARCOAL}">Deterministic Fuel</text>
    <line x1="29" y1="57" x2="233" y2="57" stroke="{CHARCOAL}" stroke-width="1.2"/>
    <text x="29" y="72" font-family="DM Mono" font-weight="500" font-size="9.0" fill="{TAO_BLUE}">BLACK BOXES</text>
    <text x="233" y="72" text-anchor="end" font-family="Outfit" font-weight="700" font-size="10.2" fill="{CHARCOAL}">0% · Actuary Audited</text>
    <line x1="29" y1="79" x2="233" y2="79" stroke="{CHARCOAL}" stroke-width="1.2"/>
    <text x="29" y="94" font-family="DM Mono" font-weight="500" font-size="9.0" fill="{TAO_BLUE}">OWNERSHIP</text>
    <text x="233" y="94" text-anchor="end" font-family="Outfit" font-weight="700" font-size="10.2" fill="{CHARCOAL}">100% Yours · Zero Lock-In</text>
    <line x1="29" y1="101" x2="233" y2="101" stroke="{CHARCOAL}" stroke-width="1.2"/>
    <text x="29" y="114.5" font-family="DM Mono" font-weight="500" font-size="9.0" fill="{CHARCOAL}">STATUS</text>
    <circle cx="152" cy="111.2" r="3.2" fill="{TAO_BLUE}"/>
    <text x="233" y="114.5" text-anchor="end" font-family="DM Mono" font-weight="500" font-size="9.0" fill="{TAO_BLUE}">READY TO SHIP</text>
    <text x="131" y="134" text-anchor="middle" font-family="DM Mono" font-weight="500" font-size="8.8" letter-spacing="0.9" fill="{CHARCOAL}">boostao.ca · QUÉBEC · FR &amp; EN</text>
  </g>
  <g id="right-panel">
    <rect x="448" y="18" width="212" height="22" rx="11" fill="none" stroke="{CHARCOAL}" stroke-width="1.8"/>
    <circle cx="462" cy="29" r="3.5" fill="{TAO_BLUE}"/>
    <text x="473" y="32.5" font-family="DM Mono" font-weight="500" font-size="9.2" letter-spacing="0.85" fill="{CHARCOAL}">TAO'S WORKSHOP · QUÉBEC</text>
    {tao_solid(476, 84, 62, TAO_BLUE)}
    <text x="518" y="88" font-family="Outfit" font-weight="800" font-size="35" letter-spacing="-1.0" fill="{CHARCOAL}">Boostao</text>
    <text x="519" y="110" font-family="DM Mono" font-weight="500" font-size="9.3" letter-spacing="0.45" fill="{TAO_BLUE}">ACTUARIES</text>
    <path d="M578 106.8 L590 106.8 M586.5 103.5 L590.5 106.8 L586.5 110.1" fill="none" stroke="{TAO_BLUE}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="596" y="110" font-family="DM Mono" font-weight="500" font-size="9.3" letter-spacing="0.45" fill="{TAO_BLUE}">ARCHITECTS</text>
  </g>
'''
    return svg_wrap(body, "Option 06 — Workshop Spec Sheet (2-Color Wrap)")


def build_option_07() -> str:
    """Option 07 — Signal Circuit: Connect-room orthogonal circuit traces & Steckerbrett matrix. Only text: Boostao."""
    matrix_cols = [42, 92, 142, 192]
    matrix_rows = [36, 72, 108]
    blue_nodes = {(0, 0), (1, 1), (2, 1), (3, 0), (3, 2), (1, 2), (2, 0)}
    matrix_svg = []
    # Structural Charcoal connectors ending cleanly at the r=5.5 node ring boundaries (hollow rings stay crisp!)
    matrix_svg.append(
        f'<path d="M47.5 72 L76 72 M47.5 108 L76 108 M158 108 L178 108 '
        f'M42 77.5 L42 102.5 M97.5 36 L128 36" '
        f'fill="none" stroke="{CHARCOAL}" stroke-width="2.0" stroke-linecap="round"/>'
    )
    # Bold Tao Blue routed signal jumpers across the Steckerbrett
    matrix_svg.append(
        f'<path d="M42 36 L68 36 L92 60 L92 72 L142 72 L166 48 L192 36 '
        f'M92 72 L92 108 '
        f'M142 72 L166 96 L192 108" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    for ci, x in enumerate(matrix_cols):
        for ri, y in enumerate(matrix_rows):
            if (ci, ri) in blue_nodes:
                matrix_svg.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{TAO_BLUE}"/>')
            else:
                matrix_svg.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>')

    body = f'''
  <!-- BACK PANEL (Handle-on-Left / Steckerbrett Modular Patch Matrix) -->
  <g id="left-matrix">
    <rect x="20" y="16" width="194" height="112" rx="12" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>
    {''.join(matrix_svg)}
  </g>

  <!-- SPINE CONDUITS (Opposite Handle / 100% Non-Overlapping Parallel PCB Lanes Flowing into Front) -->
  <g id="spine-traces" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <!-- Upper Charcoal lane (cleanly above blue lane) -->
    <path d="M294 34 L388 34 L408 50 L432 50" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <!-- Top Blue live trace -->
    <path d="M214 36 L268 36 L292 60 L432 60" stroke="{TAO_BLUE}" stroke-width="2.4"/>
    <!-- Mid Charcoal structural trace (stays cleanly in middle corridor) -->
    <path d="M214 72 L272 72 L292 84 L384 84 L402 72 L432 72" stroke="{CHARCOAL}" stroke-width="2.2"/>
    <!-- Lower Blue signal trace (stays cleanly in lower corridor — zero overlap with Charcoal!) -->
    <path d="M214 108 L354 108 L378 96 L432 96" stroke="{TAO_BLUE}" stroke-width="2.4"/>
    <!-- Crisp terminal pads along spine -->
    <circle cx="294" cy="34" r="3.8" fill="{CHARCOAL}" stroke="none"/>
    <circle cx="268" cy="36" r="4.0" fill="{TAO_BLUE}" stroke="none"/>
    <circle cx="388" cy="34" r="3.8" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <circle cx="354" cy="108" r="4.0" fill="{TAO_BLUE}" stroke="none"/>
    <circle cx="384" cy="84" r="3.8" fill="{CHARCOAL}" stroke="none"/>
  </g>

  <!-- FRONT PANEL (Handle-on-Right / Clean Iconic Tao + Boostao Only) -->
  <g id="right-panel">
    {tao_solid(476, 72, 68, TAO_BLUE)}
    <text x="524" y="84" font-family="Outfit" font-weight="800" font-size="37" letter-spacing="-1.0" fill="{CHARCOAL}">Boostao</text>
    <line x1="526" y1="99" x2="646" y2="99" stroke="{TAO_BLUE}" stroke-width="2.6" stroke-linecap="round"/>
    <circle cx="654" cy="99" r="3.6" fill="{TAO_BLUE}"/>
  </g>
'''
    return svg_wrap(body, "Option 07 — Signal Circuit (2-Color Graphic Wrap, Brand Text Only)")


def build_option_08() -> str:
    """Option 08 — Laurentian Horizon: Québec winter mountains, pines, clouds & paper glider. Only text: Boostao."""
    body = f'''
  <!-- CONTINUOUS HORIZON DATUM LINE -->
  <line x1="20" y1="118" x2="664" y2="118" stroke="{BLUEPRINT}" stroke-width="2.2" stroke-linecap="round"/>

  <!-- BACK & SPINE PANORAMIC QUÉBEC LAURENTIAN LANDSCAPE (Clean 2-Color Registration Separation) -->
  <g id="laurentian-landscape" stroke-linecap="round" stroke-linejoin="round">
    <!-- Crisp winter sun ring in Sky Blue -->
    <circle cx="256" cy="32" r="12.5" fill="none" stroke="{TRIM_SKY}" stroke-width="2.2"/>
    <circle cx="256" cy="32" r="4.8" fill="{TRIM_SKY}"/>

    <!-- Flat geometric clear-sky clouds (Sky Blue, cleanly above peaks & trail) -->
    <path d="M34 32 L76 32 A6 6 0 0 0 76 20 L69 20 A9 9 0 0 0 52 20 L46 20 A6 6 0 0 0 34 32 Z" fill="none" stroke="{TRIM_SKY}" stroke-width="2.0"/>
    <path d="M312 32 L350 32 A5.5 5.5 0 0 0 350 21 L342 21 A8 8 0 0 0 327 21 L322 21 A5.5 5.5 0 0 0 312 32 Z" fill="none" stroke="{TRIM_SKY}" stroke-width="2.0"/>

    <!-- Soaring paper glider Easter egg (Room 03 window!) flying cleanly toward Tao -->
    <path d="M388 34 L424 25 L405 46 L400 38 Z M424 25 L400 38" fill="none" stroke="{TRIM_SKY}" stroke-width="2.0"/>
    <path d="M346 50 Q366 47 381 40" fill="none" stroke="{TRIM_SKY}" stroke-width="1.6" stroke-dasharray="4 4"/>

    <!-- Layered Laurentian mountain peaks (clean valleys for pines, zero blue-over-navy stroke collisions!) -->
    <!-- Left peak -->
    <path d="M48 118 L86 52 L118 118" fill="none" stroke="{BLUEPRINT}" stroke-width="2.2"/>
    <path d="M86 59 L97 112" fill="none" stroke="{TRIM_SKY}" stroke-width="1.9"/>

    <!-- Hero central peak -->
    <path d="M122 118 L172 30 L226 118" fill="none" stroke="{BLUEPRINT}" stroke-width="2.4"/>
    <path d="M172 38 L188 112 M182 62 L208 112" fill="none" stroke="{TRIM_SKY}" stroke-width="2.0"/>

    <!-- Spine rolling ridges -->
    <path d="M236 118 L272 62 L322 118" fill="none" stroke="{BLUEPRINT}" stroke-width="2.2"/>
    <path d="M272 70 L294 112" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8"/>
    <path d="M312 106 L348 78 L392 118" fill="none" stroke="{BLUEPRINT}" stroke-width="2.0"/>

    <!-- Minimalist Québec winter pines placed cleanly in open pockets -->
    <!-- Pine 1 (far left, Navy) -->
    <path d="M32 118 L32 107 M22 107 L32 90 L42 107 Z M25 94 L32 80 L39 94 Z" fill="none" stroke="{BLUEPRINT}" stroke-width="2.0"/>
    <!-- Pine 2 (valley between hero & spine peaks, Sky Blue) -->
    <path d="M231 118 L231 108 M222 108 L231 93 L240 108 Z M224 96 L231 84 L238 96 Z" fill="none" stroke="{TRIM_SKY}" stroke-width="2.0"/>
    <!-- Pine 3 (small Sky Blue pine under ridge) -->
    <path d="M348 118 L348 109 M339 109 L348 95 L357 109 Z" fill="none" stroke="{TRIM_SKY}" stroke-width="2.0"/>
    <!-- Pine 4 (approaching front studio, Navy) -->
    <path d="M412 118 L412 105 M401 105 L412 86 L423 105 Z M404 91 L412 76 L420 91 Z" fill="none" stroke="{BLUEPRINT}" stroke-width="2.0"/>
  </g>

  <!-- FRONT PANEL (Handle-on-Right / Clean Sky Tao + Navy Boostao over Horizon) -->
  <g id="right-panel">
    {tao_solid(476, 68, 66, TRIM_SKY)}
    <text x="524" y="80" font-family="Outfit" font-weight="800" font-size="37" letter-spacing="-1.0" fill="{BLUEPRINT}">Boostao</text>
    <line x1="444" y1="127" x2="664" y2="127" stroke="{TRIM_SKY}" stroke-width="2.4" stroke-linecap="round"/>
  </g>
'''
    return svg_wrap(body, "Option 08 — Laurentian Horizon (2-Color Graphic Wrap, Brand Text Only)")


def build_option_09() -> str:
    """Option 09 — Blueprint Geometry: Wordless CAD construction arcs, protractor & Vernier ticks. Only text: Boostao."""
    # Spine vertical Vernier scale with clean 3pt gaps around major Navy bars (zero blue-over-navy overlap!)
    vernier = []
    major_ys = [22 + i * 8.3 for i in range(13) if i % 4 == 0]
    # Vertical Sky Blue spine segments cleanly interrupted around major Navy bars
    seg_starts = [16.0] + [y + 3.2 for y in major_ys]
    seg_ends = [y - 3.2 for y in major_ys] + [128.0]
    for y0, y1 in zip(seg_starts, seg_ends):
        if y1 > y0:
            vernier.append(f'<line x1="342" y1="{y0:.1f}" x2="342" y2="{y1:.1f}" stroke="{TRIM_SKY}" stroke-width="1.5"/>')
    for i in range(13):
        y = 22 + i * 8.3
        if i % 4 == 0:
            vernier.append(f'<line x1="322" y1="{y:.1f}" x2="362" y2="{y:.1f}" stroke="{BLUEPRINT}" stroke-width="2.0"/>')
            vernier.append(f'<circle cx="313" cy="{y:.1f}" r="2.6" fill="{TRIM_SKY}"/>')
        elif i % 2 == 0:
            vernier.append(f'<line x1="330" y1="{y:.1f}" x2="354" y2="{y:.1f}" stroke="{TRIM_SKY}" stroke-width="1.6"/>')
        else:
            vernier.append(f'<line x1="336" y1="{y:.1f}" x2="348" y2="{y:.1f}" stroke="{TRIM_SKY}" stroke-width="1.4"/>')

    body = f'''
  <!-- BACK PANEL (Handle-on-Left / Monumental CAD-Constructed Outline Tao, Zero Text) -->
  <g id="left-cad-tao">
    <path d="M28 28 L28 16 L40 16 M232 28 L232 16 L220 16 M28 116 L28 128 L40 128 M232 116 L232 128 L220 128" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8" stroke-linecap="square"/>
    <circle cx="130" cy="72" r="54" fill="none" stroke="{TRIM_SKY}" stroke-width="1.4" stroke-dasharray="5 4"/>
    <path d="M130 10 A62 62 0 0 1 192 72" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8"/>
    <path d="M68 72 A62 62 0 0 0 130 134" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8"/>
    <line x1="42" y1="72" x2="62" y2="72" stroke="{TRIM_SKY}" stroke-width="1.5"/>
    <line x1="198" y1="72" x2="218" y2="72" stroke="{TRIM_SKY}" stroke-width="1.5"/>
    <line x1="130" y1="15" x2="130" y2="26" stroke="{TRIM_SKY}" stroke-width="1.5"/>
    <line x1="130" y1="118" x2="130" y2="129" stroke="{TRIM_SKY}" stroke-width="1.5"/>
    <circle cx="192" cy="72" r="3.4" fill="{BLUEPRINT}"/>
    <circle cx="68" cy="72" r="3.4" fill="{BLUEPRINT}"/>
    <circle cx="130" cy="10" r="3.2" fill="{TRIM_SKY}"/>
    <circle cx="130" cy="134" r="3.2" fill="{TRIM_SKY}"/>
    {tao_outline(130, 72, 90, BLUEPRINT, body_sw=0.95, glass_sw=1.75)}
  </g>

  <!-- SPINE (Opposite Handle / Pure Graphic Vernier Calibration Rhythm) -->
  <g id="spine-vernier">
    {''.join(vernier)}
  </g>

  <!-- FRONT PANEL (Handle-on-Right / Framed Architectural Wordmark Only) -->
  <g id="right-panel">
    <path d="M446 34 L446 22 L458 22 M662 34 L662 22 L650 22 M446 110 L446 122 L458 122 M662 110 L662 122 L650 122" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8" stroke-linecap="square"/>
    <line x1="466" y1="36" x2="642" y2="36" stroke="{TRIM_SKY}" stroke-width="1.6"/>
    <circle cx="466" cy="36" r="3.0" fill="{TRIM_SKY}"/>
    <circle cx="642" cy="36" r="3.0" fill="{TRIM_SKY}"/>
    <text x="554" y="86" text-anchor="middle" font-family="Outfit" font-weight="800" font-size="44" letter-spacing="-1.2" fill="{BLUEPRINT}">Boostao</text>
    <line x1="466" y1="108" x2="548" y2="108" stroke="{TRIM_SKY}" stroke-width="1.6"/>
    <line x1="560" y1="108" x2="642" y2="108" stroke="{TRIM_SKY}" stroke-width="1.6"/>
    <line x1="466" y1="103" x2="466" y2="113" stroke="{TRIM_SKY}" stroke-width="1.6"/>
    <line x1="554" y1="104" x2="554" y2="112" stroke="{BLUEPRINT}" stroke-width="2.0"/>
    <line x1="642" y1="103" x2="642" y2="113" stroke="{TRIM_SKY}" stroke-width="1.6"/>
  </g>
'''
    return svg_wrap(body, "Option 09 — Blueprint Geometry (2-Color Graphic Wrap, Brand Text Only)")


def build_option_10() -> str:
    """Option 10 — Tao Signal Bands: Full-wrap Swiss graphic bands + optical-bracketed Tao. Only text: Boostao."""
    # Charcoal (#121110) + Process Blue (#0093D9)
    # Inspired by Braun / Swiss graphic ceramics & Brand Guide's Four-Bars proportion ribbon!
    body = f'''
  <!-- CONTINUOUS FULL-WRAP SWISS SIGNAL BANDS (Lower register, crisp separation between blue & charcoal!) -->
  <g id="signal-bands">
    <!-- Bold segmented Tao Blue architectural ribbon -->
    <rect x="18" y="108" width="212" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <rect x="242" y="108" width="128" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <rect x="382" y="108" width="44" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <rect x="438" y="108" width="228" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <!-- Crisp Charcoal structural underline separated cleanly by 5pt white gap -->
    <rect x="18" y="125" width="648" height="4.2" rx="2.1" fill="{CHARCOAL}"/>
  </g>

  <!-- BACK PANEL (Handle-on-Left / Iconic Signal Charcoal Tao Flanked by Optical Pill-Arc Echoes) -->
  <g id="left-optical-tao">
    <!-- Left & Right concentric optical brackets echoing Tao's pill glasses (Tao Blue) -->
    <path d="M74 26 A34 34 0 0 0 74 88" fill="none" stroke="{TAO_BLUE}" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M56 18 A44 44 0 0 0 56 96" fill="none" stroke="{TAO_BLUE}" stroke-width="2.2" stroke-linecap="round"/>
    <path d="M186 26 A34 34 0 0 1 186 88" fill="none" stroke="{TAO_BLUE}" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M204 18 A44 44 0 0 1 204 96" fill="none" stroke="{TAO_BLUE}" stroke-width="2.2" stroke-linecap="round"/>
    <!-- Hero Signal Charcoal Tao -->
    {tao_solid(130, 57, 82, CHARCOAL)}
  </g>

  <!-- SPINE (Opposite Handle / Minimal Twin Optical Pill Motif Echoing Tao's Glasses) -->
  <g id="spine-pills">
    <rect x="319" y="34" width="18" height="46" rx="9" fill="none" stroke="{CHARCOAL}" stroke-width="2.4"/>
    <rect x="347" y="34" width="18" height="46" rx="9" fill="none" stroke="{TAO_BLUE}" stroke-width="2.4"/>
  </g>

  <!-- FRONT PANEL (Handle-on-Right / Pure Tao Blue Tao + Bold Charcoal Boostao) -->
  <g id="right-panel">
    {tao_solid(476, 58, 62, TAO_BLUE)}
    <text x="522" y="71" font-family="Outfit" font-weight="800" font-size="38" letter-spacing="-1.0" fill="{CHARCOAL}">Boostao</text>
  </g>
'''
    return svg_wrap(body, "Option 10 — Tao Signal Bands (2-Color Graphic Wrap, Brand Text Only)")


def build_option_11() -> str:
    """Option 11 — Tao Optical Pattern: Bespoke 2-color Swiss icon monogram wrap + framed Boostao window."""
    # Charcoal (#121110) + Process Blue (#0093D9)
    # 3 crisp rows x 8 airy columns spanning Back & Spine (x=34..404), alternating official mini Tao,
    # outline Tao, Tao's pill-lens rings, geometric '+' registration marks, and live signal dots!
    pattern_svg = []
    cols = [42, 92, 142, 192, 242, 292, 342, 392]
    rows = [32, 72, 112]
    # Deliberate rhythmic Swiss sequence (0=solid blue Tao, 1=charcoal pill pair, 2=outline charcoal Tao, 3=blue signal dot/ring, 4=charcoal plus)
    grid_codes = [
        [0, 4, 1, 3, 2, 4, 0, 3],
        [3, 2, 4, 0, 1, 3, 2, 4],
        [1, 3, 0, 4, 3, 2, 1, 0],
    ]
    for ri, y in enumerate(rows):
        for ci, x in enumerate(cols):
            code = grid_codes[ri][ci]
            if code == 0:
                pattern_svg.append(tao_solid(x, y, 26, TAO_BLUE))
            elif code == 1:
                # Minimal twin pill glasses icon (Charcoal)
                pattern_svg.append(
                    f'<rect x="{x-9.5}" y="{y-8.5}" width="7.2" height="17" rx="3.6" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>'
                    f'<rect x="{x+2.3}" y="{y-8.5}" width="7.2" height="17" rx="3.6" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>'
                )
            elif code == 2:
                pattern_svg.append(tao_outline(x, y, 26, CHARCOAL, body_sw=1.35, glass_sw=2.0))
            elif code == 3:
                # Blue live signal node (ring + dot)
                pattern_svg.append(
                    f'<circle cx="{x}" cy="{y}" r="8.5" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>'
                    f'<circle cx="{x}" cy="{y}" r="3.4" fill="{TAO_BLUE}"/>'
                )
            else:
                # Crisp architectural '+' registration mark (Charcoal)
                pattern_svg.append(
                    f'<line x1="{x-7}" y1="{y}" x2="{x+7}" y2="{y}" stroke="{CHARCOAL}" stroke-width="2.2" stroke-linecap="round"/>'
                    f'<line x1="{x}" y1="{y-7}" x2="{x}" y2="{y+7}" stroke="{CHARCOAL}" stroke-width="2.2" stroke-linecap="round"/>'
                )

    body = f'''
  <!-- BACK & SPINE (Handle-on-Left through Spine / Bespoke Boostao Swiss Geometric Pattern) -->
  <g id="optical-pattern">
    {''.join(pattern_svg)}
  </g>

  <!-- FRONT PANEL (Handle-on-Right / Clean Framed Stadium Window with Tao + Boostao Only) -->
  <g id="right-panel">
    <rect x="436" y="24" width="228" height="96" rx="18" fill="none" stroke="{CHARCOAL}" stroke-width="2.4"/>
    {tao_solid(478, 72, 56, TAO_BLUE)}
    <text x="517" y="83" font-family="Outfit" font-weight="800" font-size="34" letter-spacing="-0.9" fill="{CHARCOAL}">Boostao</text>
  </g>
'''
    return svg_wrap(body, "Option 11 — Tao Optical Pattern (2-Color Graphic Wrap, Brand Text Only)")


def build_option_12() -> str:
    """Option 12 — Laurentian Signal: Option 08 peaks/pines/paper plane + Option 10 thick band + high-contrast Black/Process Blue."""
    body = f'''
  <!-- FULL-WRAP ARCHITECTURAL FOUNDATION (Thick Tao Blue band under Front + Charcoal ground line across full wrap) -->
  <g id="signal-foundation">
    <!-- Thick bold Tao Blue pill bar under Front Tao + Boostao (Option 10 pop!) -->
    <rect x="440" y="106" width="226" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <!-- Crisp segmented rhythm echo extending across the spine beneath the mountain ground -->
    <rect x="386" y="106" width="42" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <!-- Continuous Charcoal structural ground datum running beneath peaks & front band -->
    <rect x="18" y="123" width="648" height="4.2" rx="2.1" fill="{CHARCOAL}"/>
  </g>

  <!-- BACK & SPINE QUÉBEC LAURENTIAN LANDSCAPE (Cleanly above y=116 baseline) -->
  <g id="laurentian-peaks" stroke-linecap="round" stroke-linejoin="round">
    <!-- Winter sun ring in Process Blue -->
    <circle cx="256" cy="30" r="12" fill="none" stroke="{TAO_BLUE}" stroke-width="2.2"/>
    <circle cx="256" cy="30" r="4.6" fill="{TAO_BLUE}"/>

    <!-- Flat geometric clear-sky clouds -->
    <path d="M32 30 L74 30 A6 6 0 0 0 74 18 L67 18 A9 9 0 0 0 50 18 L44 18 A6 6 0 0 0 32 30 Z" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>
    <path d="M310 30 L348 30 A5.5 5.5 0 0 0 348 19 L340 19 A8 8 0 0 0 325 19 L320 19 A5.5 5.5 0 0 0 310 30 Z" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>

    <!-- Paper plane soaring toward Tao & Boostao! -->
    <path d="M388 32 L426 22 L406 44 L401 36 Z M426 22 L401 36" fill="none" stroke="{TAO_BLUE}" stroke-width="2.2"/>
    <path d="M346 48 Q366 45 381 38" fill="none" stroke="{TAO_BLUE}" stroke-width="1.8" stroke-dasharray="4 4"/>

    <!-- Mountain peaks anchored neatly to y=116 (7pt clear above bottom Charcoal bar, crisp air!) -->
    <!-- Left peak -->
    <path d="M48 116 L86 52 L118 116" fill="none" stroke="{CHARCOAL}" stroke-width="2.3"/>
    <path d="M86 60 L97 112" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>

    <!-- Hero central peak -->
    <path d="M122 116 L172 28 L226 116" fill="none" stroke="{CHARCOAL}" stroke-width="2.5"/>
    <path d="M172 37 L189 112 M182 62 L208 112" fill="none" stroke="{TAO_BLUE}" stroke-width="2.1"/>

    <!-- Spine rolling ridges -->
    <path d="M238 116 L274 60 L322 116" fill="none" stroke="{CHARCOAL}" stroke-width="2.3"/>
    <path d="M274 68 L295 112" fill="none" stroke="{TAO_BLUE}" stroke-width="1.9"/>
    <path d="M314 106 L346 76 L378 116" fill="none" stroke="{CHARCOAL}" stroke-width="2.1"/>

    <!-- Minimalist Québec winter pines cleanly in open pockets -->
    <path d="M32 116 L32 105 M22 105 L32 88 L42 105 Z M25 92 L32 78 L39 92 Z" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <path d="M232 116 L232 106 M223 106 L232 91 L241 106 Z M225 94 L232 82 L239 94 Z" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>
    <path d="M346 116 L346 107 M337 107 L346 93 L355 107 Z" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>
  </g>

  <!-- FRONT PANEL (Handle-on-Right / Maximum Pop Tao + Boostao over Thick Signal Band) -->
  <g id="right-panel">
    {tao_solid(476, 58, 64, TAO_BLUE)}
    <text x="522" y="71" font-family="Outfit" font-weight="800" font-size="38" letter-spacing="-1.0" fill="{CHARCOAL}">Boostao</text>
  </g>
'''
    return svg_wrap(body, "Option 12 — Laurentian Signal (2-Color Graphic Wrap, Brand Text Only)")


def build_option_13() -> str:
    """Option 13 — Glider Flight Path: Hero origami paper plane with sweeping loop-de-loop signal contrail + thick front band."""
    body = f'''
  <!-- FULL-WRAP LOWER SIGNAL FOUNDATION (Thick Tao Blue band under Front + Charcoal base bar) -->
  <g id="flight-base">
    <rect x="440" y="106" width="226" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <rect x="18" y="123" width="648" height="4.2" rx="2.1" fill="{CHARCOAL}"/>
  </g>

  <!-- BACK & SPINE: HERO PAPER PLANE WITH LOOP-DE-LOOP CONTRAIL SOARING CLEANLY ABOVE PEAKS & PINES -->
  <g id="glider-scene" stroke-linecap="round" stroke-linejoin="round">
    <!-- Minimalist twin mountain ridge anchor on far left -->
    <path d="M24 116 L54 78 L80 116 M68 98 L94 72 L124 116" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>
    <path d="M54 86 L62 112" fill="none" stroke="{TAO_BLUE}" stroke-width="1.8"/>

    <!-- Minimal clear-sky clouds -->
    <path d="M34 34 L74 34 A5.5 5.5 0 0 0 74 23 L67 23 A8 8 0 0 0 51 23 L46 23 A5.5 5.5 0 0 0 34 34 Z" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>
    <path d="M286 28 L328 28 A5.5 5.5 0 0 0 328 17 L320 17 A8.5 8.5 0 0 0 304 17 L298 17 A5.5 5.5 0 0 0 286 28 Z" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>

    <!-- Sweeping Process Blue dashed flight trail soaring cleanly ABOVE pines & peaks (zero overlaps!) -->
    <path d="M430 109 C404 106, 386 68, 344 62 C304 56, 276 82, 240 76 C210 71, 214 38, 238 44 C256 49, 242 74, 198 64" fill="none" stroke="{TAO_BLUE}" stroke-width="2.4" stroke-dasharray="6 5"/>
    <!-- Signal waypoint nodes cleanly on/beside the flight corridor -->
    <circle cx="344" cy="62" r="4.2" fill="{TAO_BLUE}"/>
    <circle cx="294" cy="72" r="4.0" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <circle cx="152" cy="96" r="3.8" fill="{TAO_BLUE}"/>

    <!-- HERO ORIGAMI PAPER PLANE (Crisp Charcoal outer hull + clean non-overlapping Process Blue inner fold creases!) -->
    <g transform="translate(154, 52) rotate(-14)">
      <path d="M-36 0 L34 -18 L18 22 L-4 10 Z" fill="none" stroke="{CHARCOAL}" stroke-width="2.6"/>
      <path d="M-21 -1 L22 -12 M-1 6 L22 -12" fill="none" stroke="{TAO_BLUE}" stroke-width="2.2"/>
    </g>

    <!-- Crisp pine silhouettes sitting cleanly BELOW the soaring flight contrail -->
    <path d="M352 116 L352 106 M342 106 L352 90 L362 106 Z M345 94 L352 82 L359 94 Z" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <path d="M376 116 L376 108 M368 108 L376 96 L384 108 Z" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>
  </g>

  <!-- FRONT PANEL (Handle-on-Right / Punchy Tao + Boostao over Thick Band) -->
  <g id="right-panel">
    {tao_solid(476, 58, 64, TAO_BLUE)}
    <text x="522" y="71" font-family="Outfit" font-weight="800" font-size="38" letter-spacing="-1.0" fill="{CHARCOAL}">Boostao</text>
  </g>
'''
    return svg_wrap(body, "Option 13 — Glider Flight Path (2-Color Graphic Wrap, Brand Text Only)")


def build_option_14() -> str:
    """Option 14 — Five Rooms Graphic: Wordless Option 04 architectural icons + paper plane + Option 10 thick Signal Band."""
    # 5 room centers across Back & Spine: 56, 136, 216, 296, 376
    xs = [56, 136, 216, 296, 376]
    # Segmented thick Tao Blue band with crisp notch breaks aligned to the 5 stations + bold continuous front bar!
    band_segs = [
        (22, 68), (96, 74), (176, 74), (256, 74), (336, 82), (438, 228)
    ]
    bands_svg = "".join(
        f'<rect x="{bx}" y="106" width="{bw}" height="10.5" rx="5.25" fill="{TAO_BLUE}"/>'
        for bx, bw in band_segs
    )

    body = f'''
  <!-- FULL-WRAP SEGMENTED THICK SIGNAL BAND + CHARCOAL STRUCTURAL STRIPE -->
  <g id="rooms-ribbon">
    {bands_svg}
    <rect x="22" y="123" width="644" height="4.2" rx="2.1" fill="{CHARCOAL}"/>
  </g>

  <!-- ROOM 01: THRESHOLD (x=56) — Québec Pine + Studio Portal -->
  <g id="room-01" stroke-linecap="round" stroke-linejoin="round">
    <path d="M36 94 L36 84 M25 84 L36 66 L47 84 Z M28 70 L36 54 L44 70 Z" fill="none" stroke="{CHARCOAL}" stroke-width="2.1"/>
    <rect x="55" y="48" width="28" height="46" rx="2.5" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>
    <line x1="55" y1="71" x2="83" y2="71" stroke="{CHARCOAL}" stroke-width="1.8"/>
    <circle cx="77" cy="79" r="2.6" fill="{TAO_BLUE}"/>
    <line x1="50" y1="42" x2="88" y2="42" stroke="{TAO_BLUE}" stroke-width="2.8"/>
  </g>

  <!-- ROOM 02: CONNECT (x=136) — Enigma Protocol Rotors -->
  <g id="room-02" stroke-linecap="round" stroke-linejoin="round">
    <rect x="108" y="48" width="56" height="46" rx="5" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>
    <rect x="116" y="56" width="10.5" height="20" rx="2" fill="none" stroke="{CHARCOAL}" stroke-width="1.9"/>
    <rect x="130.7" y="56" width="10.5" height="20" rx="2" fill="none" stroke="{CHARCOAL}" stroke-width="1.9"/>
    <rect x="145.5" y="56" width="10.5" height="20" rx="2" fill="none" stroke="{CHARCOAL}" stroke-width="1.9"/>
    <circle cx="121.2" cy="84.5" r="2.6" fill="{TAO_BLUE}"/>
    <circle cx="136" cy="84.5" r="2.6" fill="{TAO_BLUE}"/>
    <circle cx="150.7" cy="84.5" r="2.6" fill="{TAO_BLUE}"/>
    <path d="M124 40 Q136 33 148 40" fill="none" stroke="{TAO_BLUE}" stroke-width="2.2"/>
  </g>

  <!-- ROOM 03: WORKBENCH (x=216) — 90-Degree Try-Square + Bounded Node Graph -->
  <g id="room-03" stroke-linecap="round" stroke-linejoin="round">
    <path d="M192 44 L203 44 L203 83 L238 83 L238 94 L192 94 Z" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>
    <line x1="217" y1="65" x2="234" y2="52" stroke="{TAO_BLUE}" stroke-width="2.2"/>
    <line x1="217" y1="65" x2="236" y2="69" stroke="{TAO_BLUE}" stroke-width="2.2"/>
    <circle cx="217" cy="65" r="4.2" fill="{TAO_BLUE}"/>
    <circle cx="234" cy="52" r="3.4" fill="{CHARCOAL}"/>
    <circle cx="236" cy="69" r="3.4" fill="{CHARCOAL}"/>
  </g>

  <!-- ROOM 04: VALIDATE (x=296) — Blueprint Proof Sheet & Optical Inspection Loupe (zero overlap!) -->
  <g id="room-04" stroke-linecap="round" stroke-linejoin="round">
    <rect x="266" y="46" width="34" height="48" rx="2.5" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>
    <line x1="273" y1="58" x2="293" y2="58" stroke="{CHARCOAL}" stroke-width="1.9"/>
    <line x1="273" y1="67" x2="288" y2="67" stroke="{CHARCOAL}" stroke-width="1.9"/>
    <path d="M273 80 L278 85 L289 74" fill="none" stroke="{TAO_BLUE}" stroke-width="2.5"/>
    <circle cx="318" cy="63" r="11" fill="none" stroke="{TAO_BLUE}" stroke-width="2.5"/>
    <line x1="326.5" y1="71.5" x2="335" y2="82" stroke="{CHARCOAL}" stroke-width="3.0"/>
  </g>

  <!-- ROOM 05: SOVEREIGN (x=376) — Retro CRT Monitor + Live Oscilloscope Wave -->
  <g id="room-05" stroke-linecap="round" stroke-linejoin="round">
    <rect x="350" y="48" width="54" height="37" rx="5" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>
    <path d="M357 67 L366 67 L371 56 L379 77 L386 62 L391 67 L397 67" fill="none" stroke="{TAO_BLUE}" stroke-width="2.3"/>
    <line x1="377" y1="85" x2="377" y2="94" stroke="{CHARCOAL}" stroke-width="2.4"/>
    <line x1="363" y1="94" x2="391" y2="94" stroke="{CHARCOAL}" stroke-width="2.4"/>
  </g>

  <!-- Subtle Website Easter Egg: Paper Plane gliding above the 5 rooms toward Tao! -->
  <g id="easter-glider" stroke-linecap="round" stroke-linejoin="round">
    <path d="M392 27 L424 18 L407 37 L403 30 Z M424 18 L403 30" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>
    <path d="M342 36 Q364 35 384 30" fill="none" stroke="{TAO_BLUE}" stroke-width="1.6" stroke-dasharray="4 4"/>
  </g>

  <!-- FRONT PANEL (Handle-on-Right / Punchy Tao + Boostao over Thick Signal Band) -->
  <g id="right-panel">
    {tao_solid(476, 58, 64, TAO_BLUE)}
    <text x="522" y="71" font-family="Outfit" font-weight="800" font-size="38" letter-spacing="-1.0" fill="{CHARCOAL}">Boostao</text>
  </g>
'''
    return svg_wrap(body, "Option 14 — Five Rooms Graphic (2-Color Graphic Wrap, Brand Text Only)")


def build_option_15() -> str:
    """Option 15 — Alpine Band: Blueprint Navy + Match-Trim Sky Blue bold faceted peaks, paper plane & thick Navy front band."""
    body = f'''
  <!-- FULL-WRAP BOLD ALPINE RIBBON (Thick Navy bar under Front for serious contrast + Sky Blue accent band!) -->
  <g id="alpine-ribbon">
    <!-- Thick solid Blueprint Navy band under Front Tao + Boostao -->
    <rect x="440" y="104" width="226" height="11" rx="5.5" fill="{BLUEPRINT}"/>
    <!-- Crisp Sky Blue secondary stripe running full wrap -->
    <rect x="18" y="121" width="648" height="4.8" rx="2.4" fill="{TRIM_SKY}"/>
  </g>

  <!-- BACK & SPINE: BOLD MID-CENTURY FACETED LAURENTIAN PEAKS (Solid Sky Blue sunlit facets + Navy slopes!) -->
  <g id="alpine-facets" stroke-linecap="round" stroke-linejoin="round">
    <!-- Solid Sky Blue winter sun disc -->
    <circle cx="256" cy="30" r="10.5" fill="{TRIM_SKY}"/>

    <!-- Paper plane gliding across spine toward Tao -->
    <path d="M388 32 L426 22 L406 44 L401 36 Z M426 22 L401 36" fill="none" stroke="{BLUEPRINT}" stroke-width="2.2"/>
    <path d="M342 46 Q364 44 381 38" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8" stroke-dasharray="4 4"/>

    <!-- Flat geometric cloud -->
    <path d="M34 32 L76 32 A6 6 0 0 0 76 20 L69 20 A9 9 0 0 0 52 20 L46 20 A6 6 0 0 0 34 32 Z" fill="none" stroke="{TRIM_SKY}" stroke-width="2.1"/>

    <!-- Peak 1 (Left): Crisp Navy slope + separated solid Sky Blue sunlit east facet (3pt matte-white hairline gap!) -->
    <path d="M48 115 L84 54 L94 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.4"/>
    <polygon points="90,64 120,115 100,115" fill="{TRIM_SKY}"/>

    <!-- Peak 2 (Hero Center): Dramatic Blueprint Navy slope + separated solid Sky Blue geometric east facet -->
    <path d="M124 115 L172 28 L194 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.6"/>
    <polygon points="180,41 226,115 201,115" fill="{TRIM_SKY}"/>

    <!-- Peak 3 (Spine): Navy slope + separated solid Sky Blue facet -->
    <path d="M238 115 L276 58 L292 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.3"/>
    <polygon points="284,68 322,115 299,115" fill="{TRIM_SKY}"/>

    <!-- Peak 4 (Low shoulder approaching front) -->
    <path d="M326 115 L356 78 L384 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.1"/>

    <!-- Crisp solid Navy pines anchoring left & right edges -->
    <polygon points="32,78 41,94 23,94" fill="{BLUEPRINT}"/>
    <polygon points="32,90 43,108 21,108" fill="{BLUEPRINT}"/>
    <rect x="30.2" y="108" width="3.6" height="7" fill="{BLUEPRINT}"/>

    <polygon points="408,78 417,94 399,94" fill="{BLUEPRINT}"/>
    <polygon points="408,90 419,108 397,108" fill="{BLUEPRINT}"/>
    <rect x="406.2" y="108" width="3.6" height="7" fill="{BLUEPRINT}"/>
  </g>

  <!-- FRONT PANEL (Handle-on-Right / High-Contrast Sky Tao + Navy Boostao over Thick Navy Band) -->
  <g id="right-panel">
    {tao_solid(476, 56, 64, TRIM_SKY)}
    <text x="522" y="69" font-family="Outfit" font-weight="800" font-size="38" letter-spacing="-1.0" fill="{BLUEPRINT}">Boostao</text>
  </g>
'''
    return svg_wrap(body, "Option 15 — Alpine Band (2-Color Graphic Wrap, Brand Text Only)")


def build_option_16() -> str:
    """Option 16 — Signal Pattern Band: Option 11 Swiss Tao pattern (with mini paper planes!) + Option 10 thick Signal Band."""
    # 2 clean airy rows x 8 columns above the thick full-wrap Signal Band!
    cols = [42, 92, 142, 192, 242, 292, 342, 392]
    rows = [36, 76]
    # Codes: 0=solid blue Tao, 1=charcoal pill lenses, 2=outline charcoal Tao, 3=blue mini paper plane, 4=charcoal '+', 5=blue signal ring
    grid_codes = [
        [0, 4, 1, 3, 2, 5, 0, 4],
        [5, 2, 3, 0, 4, 1, 3, 2],
    ]
    pat = []
    for ri, y in enumerate(rows):
        for ci, x in enumerate(cols):
            code = grid_codes[ri][ci]
            if code == 0:
                pat.append(tao_solid(x, y, 26, TAO_BLUE))
            elif code == 1:
                pat.append(
                    f'<rect x="{x-9.5}" y="{y-8.5}" width="7.2" height="17" rx="3.6" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>'
                    f'<rect x="{x+2.3}" y="{y-8.5}" width="7.2" height="17" rx="3.6" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>'
                )
            elif code == 2:
                pat.append(tao_outline(x, y, 26, CHARCOAL, body_sw=1.35, glass_sw=2.0))
            elif code == 3:
                # Crisp mini Process Blue paper plane icon!
                pat.append(
                    f'<g transform="translate({x},{y})" fill="none" stroke="{TAO_BLUE}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
                    f'<path d="M-11 2 L11 -7 L2 9 L-1 3 Z M11 -7 L-1 3"/>'
                    f'</g>'
                )
            elif code == 4:
                pat.append(
                    f'<line x1="{x-7}" y1="{y}" x2="{x+7}" y2="{y}" stroke="{CHARCOAL}" stroke-width="2.2" stroke-linecap="round"/>'
                    f'<line x1="{x}" y1="{y-7}" x2="{x}" y2="{y+7}" stroke="{CHARCOAL}" stroke-width="2.2" stroke-linecap="round"/>'
                )
            else:
                pat.append(
                    f'<circle cx="{x}" cy="{y}" r="8.5" fill="none" stroke="{TAO_BLUE}" stroke-width="2.0"/>'
                    f'<circle cx="{x}" cy="{y}" r="3.4" fill="{TAO_BLUE}"/>'
                )

    body = f'''
  <!-- FULL-WRAP THICK SIGNAL BAND + CHARCOAL STRUCTURAL STRIPE -->
  <g id="pattern-band">
    <rect x="18" y="106" width="212" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <rect x="242" y="106" width="128" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <rect x="382" y="106" width="44" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <rect x="438" y="106" width="228" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <rect x="18" y="123" width="648" height="4.2" rx="2.1" fill="{CHARCOAL}"/>
  </g>

  <!-- BACK & SPINE: 2-ROW SWISS TAO + PAPER PLANE OPTICAL PATTERN -->
  <g id="swiss-pattern">
    {''.join(pat)}
  </g>

  <!-- FRONT PANEL (Handle-on-Right / Open Punchy Tao + Boostao over Thick Signal Band) -->
  <g id="right-panel">
    {tao_solid(476, 58, 64, TAO_BLUE)}
    <text x="522" y="71" font-family="Outfit" font-weight="800" font-size="38" letter-spacing="-1.0" fill="{CHARCOAL}">Boostao</text>
  </g>
'''
    return svg_wrap(body, "Option 16 — Signal Pattern Band (2-Color Graphic Wrap, Brand Text Only)")


def build_option_17() -> str:
    """Option 17 — Circuit Horizon: Thick front signal trunk chamfering into routed PCB lanes feeding a Charcoal Tao core."""
    body = f'''
  <!-- FRONT THICK SIGNAL TRUNK BAR (Chamfering into multi-lane PCB traces across Spine!) -->
  <g id="circuit-trunk" stroke-linecap="round" stroke-linejoin="round">
    <!-- Bold thick Process Blue trunk bar directly beneath Front Tao + Boostao -->
    <rect x="440" y="104" width="226" height="11" rx="5.5" fill="{TAO_BLUE}"/>
    <!-- Crisp Charcoal parallel power rail underneath front -->
    <rect x="440" y="121" width="226" height="4.2" rx="2.1" fill="{CHARCOAL}"/>

    <!-- Routed Process Blue traces branching cleanly leftward from the thick front bar into Back Tao Core -->
    <!-- Upper Blue lane -->
    <path d="M430 109.5 L398 109.5 L356 68 L272 68 L244 40 L188 40" fill="none" stroke="{TAO_BLUE}" stroke-width="2.8"/>
    <!-- Lower Blue lane -->
    <path d="M402 109.5 L370 109.5 L344 96 L224 96 L204 104 L188 104" fill="none" stroke="{TAO_BLUE}" stroke-width="2.6"/>
    <!-- Left-side Blue traces radiating out from Back Tao Core -->
    <path d="M72 40 L44 40 L26 58" fill="none" stroke="{TAO_BLUE}" stroke-width="2.6"/>
    <path d="M72 104 L42 104 L26 88" fill="none" stroke="{TAO_BLUE}" stroke-width="2.6"/>

    <!-- Parallel non-overlapping Charcoal structural bus traces (ending cleanly at r=4.5 open ring boundaries!) -->
    <path d="M430 44 L318 44 L298 24 L212.5 24" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>
    <path d="M430 123 L268 123 L248 112 L212 112" fill="none" stroke="{CHARCOAL}" stroke-width="2.4"/>
    <path d="M67.5 72 L26 72" fill="none" stroke="{CHARCOAL}" stroke-width="2.4"/>
    <path d="M192.5 72 L248 72 L264 84 L322 84" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>

    <!-- Crisp PCB terminal via-pads (zero overlapping colours!) -->
    <circle cx="188" cy="40" r="4.5" fill="{TAO_BLUE}"/>
    <circle cx="188" cy="104" r="4.5" fill="{TAO_BLUE}"/>
    <circle cx="188" cy="72" r="4.5" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>
    <circle cx="72" cy="40" r="4.5" fill="{TAO_BLUE}"/>
    <circle cx="72" cy="104" r="4.5" fill="{TAO_BLUE}"/>
    <circle cx="72" cy="72" r="4.5" fill="none" stroke="{CHARCOAL}" stroke-width="2.2"/>
    <circle cx="26" cy="58" r="4.0" fill="{TAO_BLUE}"/>
    <circle cx="26" cy="88" r="4.0" fill="{TAO_BLUE}"/>
    <circle cx="26" cy="72" r="4.0" fill="{CHARCOAL}"/>
    <circle cx="272" cy="68" r="4.2" fill="{TAO_BLUE}"/>
    <circle cx="322" cy="84" r="4.0" fill="{CHARCOAL}"/>
    <circle cx="208" cy="24" r="4.0" fill="none" stroke="{CHARCOAL}" stroke-width="2.0"/>
    <circle cx="430" cy="44" r="4.0" fill="{CHARCOAL}"/>
    <circle cx="212" cy="112" r="4.0" fill="{CHARCOAL}"/>
  </g>

  <!-- BACK PANEL (Handle-on-Left / Signal Charcoal Tao as the Central Processor Core) -->
  <g id="back-core">
    <!-- Crisp open Charcoal corner chip-socket brackets around Tao -->
    <path d="M84 34 L84 22 L96 22 M176 34 L176 22 L164 22 M84 110 L84 122 L96 122 M176 110 L176 122 L164 122" fill="none" stroke="{TAO_BLUE}" stroke-width="2.2" stroke-linecap="square"/>
    {tao_solid(130, 72, 76, CHARCOAL)}
  </g>

  <!-- FRONT PANEL (Handle-on-Right / Punchy Tao + Boostao over Thick Signal Trunk) -->
  <g id="right-panel">
    {tao_solid(476, 56, 64, TAO_BLUE)}
    <text x="522" y="69" font-family="Outfit" font-weight="800" font-size="38" letter-spacing="-1.0" fill="{CHARCOAL}">Boostao</text>
  </g>
'''
    return svg_wrap(body, "Option 17 — Circuit Horizon (2-Color Graphic Wrap, Brand Text Only)")


def _alpine_swapped_front_and_ribbon() -> str:
    """Shared Option 15 swapped ribbon (Thick Match-Trim Sky Blue bar + Thin full-wrap Blueprint Navy bottom line) & Front panel."""
    return f'''
  <!-- SWAPPED ALPINE RIBBON (Thick Light Sky Blue bar under Front + Thin Full-Wrap Dark Blueprint Navy bottom line!) -->
  <g id="alpine-ribbon-swapped">
    <rect x="440" y="104" width="226" height="11" rx="5.5" fill="{TRIM_SKY}"/>
    <rect x="18" y="121" width="648" height="4.8" rx="2.4" fill="{BLUEPRINT}"/>
  </g>

  <!-- FRONT PANEL (Handle-on-Right / Sky Tao + Navy Boostao over Thick Sky Blue Bar & Navy Base) -->
  <g id="right-panel">
    {tao_solid(476, 56, 64, TRIM_SKY)}
    <text x="522" y="69" font-family="Outfit" font-weight="800" font-size="38" letter-spacing="-1.0" fill="{BLUEPRINT}">Boostao</text>
  </g>
'''


def build_option_18() -> str:
    """Option 18 — Alpine Band (Sky Ribbon): Option 15 with fatter bar in Sky Blue and thinner full-wrap base in Blueprint Navy."""
    body = f'''
  {_alpine_swapped_front_and_ribbon()}
  <g id="alpine-facets" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="256" cy="30" r="10.5" fill="{TRIM_SKY}"/>
    <path d="M388 32 L426 22 L406 44 L401 36 Z M426 22 L401 36" fill="none" stroke="{BLUEPRINT}" stroke-width="2.2"/>
    <path d="M342 46 Q364 44 381 38" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8" stroke-dasharray="4 4"/>
    <path d="M34 32 L76 32 A6 6 0 0 0 76 20 L69 20 A9 9 0 0 0 52 20 L46 20 A6 6 0 0 0 34 32 Z" fill="none" stroke="{TRIM_SKY}" stroke-width="2.1"/>

    <path d="M48 115 L84 54 L94 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.4"/>
    <polygon points="90,64 120,115 100,115" fill="{TRIM_SKY}"/>

    <path d="M124 115 L172 28 L194 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.6"/>
    <polygon points="180,41 226,115 201,115" fill="{TRIM_SKY}"/>

    <path d="M238 115 L276 58 L292 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.3"/>
    <polygon points="284,68 322,115 299,115" fill="{TRIM_SKY}"/>

    <path d="M326 115 L356 78 L384 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.1"/>

    {solid_pine(32, 115, 1.0, BLUEPRINT)}
    {solid_pine(408, 115, 1.0, BLUEPRINT)}
  </g>
'''
    return svg_wrap(body, "Option 18 — Alpine Band · Sky Ribbon (2-Color Graphic Wrap, Brand Text Only)")


def build_option_19() -> str:
    """Option 19 — Alpine · Sun Clearing Moose: Swapped ribbon + subtle Navy moose standing beneath the Sky Blue winter sun."""
    body = f'''
  {_alpine_swapped_front_and_ribbon()}
  <g id="alpine-moose-clearing" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="236" cy="30" r="10.5" fill="{TRIM_SKY}"/>
    <path d="M388 32 L426 22 L406 44 L401 36 Z M426 22 L401 36" fill="none" stroke="{BLUEPRINT}" stroke-width="2.2"/>
    <path d="M342 46 Q364 44 381 38" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8" stroke-dasharray="4 4"/>
    <path d="M34 32 L76 32 A6 6 0 0 0 76 20 L69 20 A9 9 0 0 0 52 20 L46 20 A6 6 0 0 0 34 32 Z" fill="none" stroke="{TRIM_SKY}" stroke-width="2.1"/>

    <!-- Peak 1 & Hero Peak 2 shifted slightly left to open a sunlit clearing at x=216..256 right under the winter sun! -->
    <path d="M46 115 L78 56 L88 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.4"/>
    <polygon points="84,66 112,115 93,115" fill="{TRIM_SKY}"/>

    <path d="M116 115 L162 28 L184 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.6"/>
    <polygon points="170,41 214,115 190,115" fill="{TRIM_SKY}"/>

    <!-- SUNLIT CLEARING EASTER EGG: Subtle Navy moose standing peacefully beneath the Sky Blue winter sun! -->
    {moose_icon(236, 115, 22.0, BLUEPRINT, looking_up=False)}

    <!-- Spine Peaks -->
    <path d="M258 115 L292 58 L308 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.3"/>
    <polygon points="300,68 336,115 314,115" fill="{TRIM_SKY}"/>
    <path d="M340 115 L366 80 L390 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.1"/>

    {solid_pine(30, 115, 1.0, BLUEPRINT)}
    {solid_pine(410, 115, 1.0, BLUEPRINT)}
  </g>
'''
    return svg_wrap(body, "Option 19 — Alpine · Sun Clearing Moose (2-Color Graphic Wrap, Brand Text Only)")


def build_option_20() -> str:
    """Option 20 — Alpine · Valley Moose: Swapped ribbon + subtle Navy moose nestled in the outward-facing Back alpine valley."""
    body = f'''
  {_alpine_swapped_front_and_ribbon()}
  <g id="alpine-moose-valley" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="264" cy="30" r="10.5" fill="{TRIM_SKY}"/>
    <path d="M388 32 L426 22 L406 44 L401 36 Z M426 22 L401 36" fill="none" stroke="{BLUEPRINT}" stroke-width="2.2"/>
    <path d="M342 46 Q364 44 381 38" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8" stroke-dasharray="4 4"/>
    <path d="M34 32 L76 32 A6 6 0 0 0 76 20 L69 20 A9 9 0 0 0 52 20 L46 20 A6 6 0 0 0 34 32 Z" fill="none" stroke="{TRIM_SKY}" stroke-width="2.1"/>

    <!-- Left Peak (x=44..106) -->
    <path d="M44 115 L74 56 L84 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.4"/>
    <polygon points="80,66 106,115 89,115" fill="{TRIM_SKY}"/>

    <!-- OPEN BACK-PANEL ALPINE MEADOW VALLEY (x=110..146) — Subtle Navy Moose! -->
    {moose_icon(126, 115, 22.0, BLUEPRINT, looking_up=False)}

    <!-- Hero Peak (x=148..244) soaring right behind the moose! -->
    <path d="M148 115 L192 28 L214 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.6"/>
    <polygon points="200,41 244,115 220,115" fill="{TRIM_SKY}"/>

    <!-- Spine Peaks (100% clean, zero overlapping trees!) -->
    <path d="M254 115 L288 60 L304 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.3"/>
    <polygon points="296,70 332,115 310,115" fill="{TRIM_SKY}"/>
    <path d="M336 115 L362 80 L388 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.1"/>

    {solid_pine(28, 115, 1.0, BLUEPRINT)}
    {solid_pine(410, 115, 1.0, BLUEPRINT)}
  </g>
'''
    return svg_wrap(body, "Option 20 — Alpine · Valley Moose (2-Color Graphic Wrap, Brand Text Only)")


def build_option_21() -> str:
    """Option 21 — Alpine · Moose Watching Glider: Swapped ribbon + Navy moose looking up at Nic's soaring paper plane!"""
    body = f'''
  {_alpine_swapped_front_and_ribbon()}
  <g id="alpine-moose-glider" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="246" cy="30" r="10.5" fill="{TRIM_SKY}"/>
    <!-- Paper plane gliding gracefully right overhead of the moose toward Tao! -->
    <path d="M388 30 L426 20 L406 42 L401 34 Z M426 20 L401 34" fill="none" stroke="{BLUEPRINT}" stroke-width="2.2"/>
    <path d="M336 46 Q360 44 380 37" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8" stroke-dasharray="4 4"/>
    <path d="M34 32 L76 32 A6 6 0 0 0 76 20 L69 20 A9 9 0 0 0 52 20 L46 20 A6 6 0 0 0 34 32 Z" fill="none" stroke="{TRIM_SKY}" stroke-width="2.1"/>

    <path d="M46 115 L82 54 L92 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.4"/>
    <polygon points="88,64 118,115 98,115" fill="{TRIM_SKY}"/>

    <path d="M122 115 L168 28 L190 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.6"/>
    <polygon points="176,41 222,115 197,115" fill="{TRIM_SKY}"/>

    <path d="M234 115 L270 58 L286 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.3"/>
    <polygon points="278,68 314,115 292,115" fill="{TRIM_SKY}"/>

    <path d="M318 115 L342 82 L364 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.1"/>

    <!-- Storytelling Easter Egg: Québec Moose in a crisp open clearing looking UP at Nic's paper plane! -->
    {solid_pine(30, 115, 1.0, BLUEPRINT)}
    {moose_icon(386, 115, 22.5, BLUEPRINT, looking_up=True)}
    {solid_pine(416, 115, 1.0, BLUEPRINT)}
  </g>
'''
    return svg_wrap(body, "Option 21 — Alpine · Moose Watching Glider (2-Color Graphic Wrap, Brand Text Only)")


def build_option_22() -> str:
    """Option 22 — Alpine · Pine Grove Sky Moose: Swapped ribbon + tone-on-tone Sky Blue moose stepping out of a 2-tree Navy spruce grove."""
    body = f'''
  {_alpine_swapped_front_and_ribbon()}
  <g id="alpine-moose-grove" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="272" cy="30" r="10.5" fill="{TRIM_SKY}"/>
    <path d="M388 32 L426 22 L406 44 L401 36 Z M426 22 L401 36" fill="none" stroke="{BLUEPRINT}" stroke-width="2.2"/>
    <path d="M342 46 Q364 44 381 38" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8" stroke-dasharray="4 4"/>
    <path d="M46 30 L88 30 A6 6 0 0 0 88 18 L81 18 A9 9 0 0 0 64 18 L58 18 A6 6 0 0 0 46 30 Z" fill="none" stroke="{TRIM_SKY}" stroke-width="2.1"/>

    <!-- LEFT SPRUCE GROVE + HIDDEN TONE-ON-TONE SKY BLUE MOOSE (stepping calmly out of the pines!) -->
    {solid_pine(25, 115, 1.02, BLUEPRINT)}
    {solid_pine(41, 115, 0.76, BLUEPRINT)}
    {moose_icon(64, 115, 21.5, TRIM_SKY, looking_up=False)}

    <!-- Layered Laurentian peaks rising right beside the moose's spruce grove -->
    <path d="M84 115 L116 56 L126 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.4"/>
    <polygon points="122,66 148,115 131,115" fill="{TRIM_SKY}"/>

    <path d="M152 115 L196 28 L218 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.6"/>
    <polygon points="204,41 248,115 224,115" fill="{TRIM_SKY}"/>

    <path d="M258 115 L292 58 L308 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.3"/>
    <polygon points="300,68 336,115 314,115" fill="{TRIM_SKY}"/>

    <path d="M340 115 L366 80 L390 115" fill="none" stroke="{BLUEPRINT}" stroke-width="2.1"/>

    {solid_pine(410, 115, 1.0, BLUEPRINT)}
  </g>
'''
    return svg_wrap(body, "Option 22 — Alpine · Pine Grove Sky Moose (2-Color Graphic Wrap, Brand Text Only)")


# ---------------------------------------------------------------------------
# Batch 5 — Option 19 ("Alpine · Sun Clearing Moose") Mountain & Tree Derivatives
# ---------------------------------------------------------------------------

def _opt19_locked_shell() -> str:
    """Exact locked Option 19 elements: Front Tao+Boostao+swapped ribbon, cloud, winter sun, clearing moose, paper plane."""
    return f'''
  {_alpine_swapped_front_and_ribbon()}
  <g id="opt19-locked-sky-and-moose" stroke-linecap="round" stroke-linejoin="round">
    <!-- Exact Option 19 Winter Sun above sunlit clearing -->
    <circle cx="236" cy="30" r="10.5" fill="{TRIM_SKY}"/>
    <!-- Exact Option 19 Paper Plane + Dashed Contrail (inner fold cleanly inset 2pt from tip for zero stroke bleed) -->
    <path d="M388 32 L426 22 L406 44 L401 36 Z" fill="none" stroke="{BLUEPRINT}" stroke-width="2.2"/>
    <line x1="422.5" y1="23.8" x2="401" y2="36" stroke="{BLUEPRINT}" stroke-width="1.9"/>
    <path d="M342 46 Q364 44 381 38" fill="none" stroke="{TRIM_SKY}" stroke-width="1.8" stroke-dasharray="4 4"/>
    <!-- Exact Option 19 Clear-Sky Cloud -->
    <path d="M34 32 L76 32 A6 6 0 0 0 76 20 L69 20 A9 9 0 0 0 52 20 L46 20 A6 6 0 0 0 34 32 Z" fill="none" stroke="{TRIM_SKY}" stroke-width="2.1"/>
    <!-- Exact Option 19 Clearing Moose beneath the Winter Sun -->
    {moose_icon(236, 115, 22.0, BLUEPRINT, looking_up=False)}
  </g>
'''


def _eval_polyline_y(pts: list[tuple[float, float]], x: float) -> float | None:
    """Evaluate piecewise-linear terrain y(x) (smaller y = higher peak). Returns None outside span."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1 and x1 > x0:
            t = (x - x0) / (x1 - x0)
            return y0 + t * (y1 - y0)
    return None


def _point_to_polyline_dist(px: float, py: float, pts: list[tuple[float, float]]) -> float:
    """Minimum Euclidean distance from point (px, py) to a polyline."""
    best = 1e9
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        l2 = dx * dx + dy * dy
        if l2 == 0:
            d = math.hypot(px - x0, py - y0)
        else:
            t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
            d = math.hypot(px - (x0 + t * dx), py - (y0 + t * dy))
        if d < best:
            best = d
    return best


def _clip_bg_polyline(
    bg_pts: list[tuple[float, float]],
    fg_polylines: list[list[tuple[float, float]]],
    gap: float = 4.2,
    min_len: float = 3.0,
) -> list[list[tuple[float, float]]]:
    """Analytically sample and clip a background mountain polyline so it stays strictly above foreground ridges
    with at least `gap` pt of matte-white ceramic separation (zero crossing strokes!)."""
    visible_paths: list[list[tuple[float, float]]] = []
    cur: list[tuple[float, float]] = []

    def is_visible(px: float, py: float) -> bool:
        for fg in fg_polylines:
            fg_y = _eval_polyline_y(fg, px)
            if fg_y is not None and py >= fg_y:
                return False
            if _point_to_polyline_dist(px, py, fg) < gap:
                return False
        return True

    for (x0, y0), (x1, y1) in zip(bg_pts, bg_pts[1:]):
        seg_len = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(seg_len * 3))
        for i in range(steps + 1):
            t = i / steps
            px = x0 + t * (x1 - x0)
            py = y0 + t * (y1 - y0)
            if is_visible(px, py):
                if not cur or math.hypot(px - cur[-1][0], py - cur[-1][1]) > 0.35:
                    cur.append((px, py))
            else:
                if len(cur) >= 2:
                    visible_paths.append(cur)
                cur = []
    if len(cur) >= 2:
        visible_paths.append(cur)

    # Simplify collinear points along each segment and filter tiny stubs
    cleaned: list[list[tuple[float, float]]] = []
    for path in visible_paths:
        total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:]))
        if total < min_len:
            continue
        simp = [path[0]]
        for p in path[1:-1]:
            a = simp[-1]
            # Keep vertices where direction bends meaningfully
            dx1, dy1 = p[0] - a[0], p[1] - a[1]
            nxt = path[path.index(p) + 1]
            dx2, dy2 = nxt[0] - p[0], nxt[1] - p[1]
            cross = abs(dx1 * dy2 - dy1 * dx2)
            if cross > 0.08:
                simp.append(p)
        simp.append(path[-1])
        cleaned.append(simp)
    return cleaned


def _svg_polyline_path(pts: list[tuple[float, float]], color: str, sw: float) -> str:
    d = " ".join(f"{'M' if i == 0 else 'L'}{x:.2f} {y:.2f}" for i, (x, y) in enumerate(pts))
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def _scandi_spruce_3tier(cx: float, ground_y: float, height: float, width: float, color: str) -> str:
    """Crisp 3-tier Scandinavian spruce with airy negative-space gaps between tiers."""
    trunk_h = height * 0.16
    trunk_w = max(2.4, width * 0.17)
    crown_h = height - trunk_h
    y_bot = ground_y - trunk_h
    # Three crisp non-overlapping stacked triangles with 1.8pt air gap between tiers
    t3_top = y_bot - crown_h * 0.42
    t2_bot = t3_top - 1.6
    t2_top = y_bot - crown_h * 0.72
    t1_bot = t2_top - 1.6
    t1_top = ground_y - height
    hw3 = width * 0.50
    hw2 = width * 0.39
    hw1 = width * 0.27
    return (
        f'<g fill="{color}">'
        f'<polygon points="{cx:.2f},{t1_top:.2f} {cx+hw1:.2f},{t1_bot:.2f} {cx-hw1:.2f},{t1_bot:.2f}"/>'
        f'<polygon points="{cx:.2f},{t2_top:.2f} {cx+hw2:.2f},{t2_bot:.2f} {cx-hw2:.2f},{t2_bot:.2f}"/>'
        f'<polygon points="{cx:.2f},{t3_top:.2f} {cx+hw3:.2f},{y_bot:.2f} {cx-hw3:.2f},{y_bot:.2f}"/>'
        f'<rect x="{cx - trunk_w/2:.2f}" y="{y_bot:.2f}" width="{trunk_w:.2f}" height="{trunk_h:.2f}"/>'
        f'</g>'
    )


def build_option_23() -> str:
    """Option 23 — Alpine 19 · Layered Ridge: Analytically occluded foreground Navy ridge in front of taller Sky Blue back ridge + 3-tier Scandinavian spruce clusters."""
    # Back panel ridges (x=48..214, cleanly clear of moose clearing x=216..256)
    fg_back = [(48.0, 115.0), (77.0, 64.0), (108.0, 100.0), (148.0, 46.0), (196.0, 115.0)]
    bg_back = [(62.0, 115.0), (98.0, 48.0), (126.0, 84.0), (168.0, 27.0), (214.0, 115.0)]

    # Spine panel ridges (x=258..392, cleanly clear of moose clearing and paper plane)
    fg_spine_1 = [(258.0, 115.0), (288.0, 64.0), (324.0, 115.0)]
    fg_spine_2 = [(334.0, 115.0), (358.0, 84.0), (382.0, 115.0)]
    bg_spine = [(274.0, 115.0), (306.0, 52.0), (336.0, 92.0), (366.0, 74.0), (392.0, 115.0)]

    vis_bg_back = _clip_bg_polyline(bg_back, [fg_back], gap=4.2)
    vis_bg_spine = _clip_bg_polyline(bg_spine, [fg_spine_1, fg_spine_2], gap=4.2)

    ridges_svg = []
    # Draw visible occluded taller Sky Blue back ridges
    for seg in vis_bg_back:
        ridges_svg.append(_svg_polyline_path(seg, TRIM_SKY, 2.3))
    for seg in vis_bg_spine:
        ridges_svg.append(_svg_polyline_path(seg, TRIM_SKY, 2.2))

    # Crisp Sky Blue secondary ridge lines anchored cleanly to the back-range summits (analytically clipped above Navy ridges!)
    bg_ridge_hero = _clip_bg_polyline([(168.0, 27.0), (202.0, 115.0)], [fg_back], gap=4.2)
    bg_ridge_spine = _clip_bg_polyline([(306.0, 52.0), (327.0, 102.0)], [fg_spine_1, fg_spine_2], gap=4.2)
    for seg in bg_ridge_hero:
        ridges_svg.append(_svg_polyline_path(seg, TRIM_SKY, 1.85))
    for seg in bg_ridge_spine:
        ridges_svg.append(_svg_polyline_path(seg, TRIM_SKY, 1.75))

    # Foreground Navy ridges + subtle internal Navy shadow crease
    ridges_svg.append(_svg_polyline_path(fg_back, BLUEPRINT, 2.5))
    ridges_svg.append(f'<path d="M77.0 64.0 L85.0 114.0 M148.0 46.0 L161.0 114.0" fill="none" stroke="{BLUEPRINT}" stroke-width="1.9"/>')
    ridges_svg.append(_svg_polyline_path(fg_spine_1, BLUEPRINT, 2.3))
    ridges_svg.append(f'<path d="M288.0 64.0 L297.0 114.0" fill="none" stroke="{BLUEPRINT}" stroke-width="1.8"/>')
    ridges_svg.append(_svg_polyline_path(fg_spine_2, BLUEPRINT, 2.1))

    # Varied 3-tier Scandinavian spruce clusters at left & spine edges (clean ceramic gaps!)
    trees_svg = [
        _scandi_spruce_3tier(25.0, 115.0, 38.0, 15.0, BLUEPRINT),
        _scandi_spruce_3tier(39.0, 115.0, 25.0, 10.5, TRIM_SKY),
        _scandi_spruce_3tier(402.0, 115.0, 25.0, 10.5, TRIM_SKY),
        _scandi_spruce_3tier(416.0, 115.0, 38.0, 15.0, BLUEPRINT),
    ]

    body = f'''
  {_opt19_locked_shell()}
  <g id="opt23-layered-ridge" stroke-linecap="round" stroke-linejoin="round">
    {''.join(ridges_svg)}
    {''.join(trees_svg)}
  </g>
'''
    return svg_wrap(body, "Option 23 — Alpine 19 · Layered Ridge (2-Color Graphic Wrap, Brand Text Only)")


def _snowcap_peak(
    xL: float, xA: float, yA: float, xM: float, xR: float,
    y_base: float = 115.0, snow_frac: float = 0.34, gutter: float = 2.8,
    include_sky_flank: bool = True,
) -> str:
    """Mid-century Sépaq peak: solid BLUEPRINT shadow body + solid TRIM_SKY sunlit flank separated by
    a crisp Matte White ridge gutter, topped with a true negative-space (Matte White) jagged snowcap."""
    h = y_base - yA
    # Snowline y along left slope, ridge, and right slope
    y_s = yA + h * snow_frac
    t_s = snow_frac
    x_sl = xA + (xL - xA) * t_s
    x_sm = xA + (xM - xA) * t_s
    x_sr = xA + (xR - xA) * t_s

    # Perpendicular offset along ridge vector (xA, yA) -> (xM, y_base) for crisp 2.8pt white gutter
    rdx, rdy = xM - xA, y_base - yA
    rlen = math.hypot(rdx, rdy)
    # Unit normal pointing right of ridge
    nx, ny = rdy / rlen, -rdx / rlen
    g_half = gutter * 0.55

    # Jagged snowline teeth across left shadow face (x_sl -> x_sm_left)
    x_sm_l = x_sm - nx * g_half
    y_sm_l = y_s - ny * g_half
    # 2 crisp alpine zig-zags on the Navy face
    lx1 = x_sl + (x_sm_l - x_sl) * 0.36
    ly1 = y_s + h * 0.075
    lx2 = x_sl + (x_sm_l - x_sl) * 0.68
    ly2 = y_s - h * 0.035

    xM_l = xM - nx * g_half
    navy_pts = [
        (xL, y_base),
        (x_sl, y_s),
        (lx1, ly1),
        (lx2, ly2),
        (x_sm_l, y_sm_l),
        (xM_l, y_base),
    ]
    navy_poly = " ".join(f"{x:.2f},{y:.2f}" for x, y in navy_pts)

    parts = [f'<polygon points="{navy_poly}" fill="{BLUEPRINT}"/>']

    # Outlined Matte White snowcap chevron (stops 2.4pt above Sky Blue flank right edge so zero 2-colour overlap!)
    cap_r_t = max(0.10, t_s - (2.6 / h)) if include_sky_flank else t_s
    x_cap_r = xA + (xR - xA) * cap_r_t
    y_cap_r = yA + h * cap_r_t
    parts.append(
        f'<path d="M{x_sl:.2f} {y_s:.2f} L{xA:.2f} {yA:.2f} L{x_cap_r:.2f} {y_cap_r:.2f}" '
        f'fill="none" stroke="{BLUEPRINT}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    if include_sky_flank:
        x_sm_r = x_sm + nx * g_half
        y_sm_r = y_s + ny * g_half
        xM_r = xM + nx * g_half
        # Single crisp snowline jag across sunlit Sky Blue flank
        rx1 = x_sm_r + (x_sr - x_sm_r) * 0.48
        ry1 = y_s + h * 0.065
        sky_pts = [
            (x_sm_r, y_sm_r),
            (rx1, ry1),
            (x_sr, y_s),
            (xR, y_base),
            (xM_r, y_base),
        ]
        sky_poly = " ".join(f"{x:.2f},{y:.2f}" for x, y in sky_pts)
        parts.append(f'<polygon points="{sky_poly}" fill="{TRIM_SKY}"/>')
    else:
        # Full-width solid Navy base with 3-tooth jagged snowcap for smaller shoulder peak
        x_mid1 = x_sl + (x_sr - x_sl) * 0.28
        x_mid2 = x_sl + (x_sr - x_sl) * 0.54
        x_mid3 = x_sl + (x_sr - x_sl) * 0.78
        full_pts = [
            (xL, y_base),
            (x_sl, y_s),
            (x_mid1, y_s + h * 0.09),
            (x_mid2, y_s - h * 0.04),
            (x_mid3, y_s + h * 0.08),
            (x_sr, y_s),
            (xR, y_base),
        ]
        full_poly = " ".join(f"{x:.2f},{y:.2f}" for x, y in full_pts)
        parts = [
            f'<polygon points="{full_poly}" fill="{BLUEPRINT}"/>',
            f'<path d="M{x_sl:.2f} {y_s:.2f} L{xA:.2f} {yA:.2f} L{x_sr:.2f} {y_s:.2f}" '
            f'fill="none" stroke="{BLUEPRINT}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>',
        ]
    return "".join(parts)


def _stacked_chevron_pine(cx: float, ground_y: float, height: float, width: float, color: str, tiers: int = 3) -> str:
    """Minimalist geometric stacked-chevron pine (crisp open ^ chevrons + vertical stem)."""
    sw = 2.3 if height >= 32 else 2.0
    stem_top = ground_y - height * 0.36
    lines = [f'<line x1="{cx:.2f}" y1="{ground_y:.2f}" x2="{cx:.2f}" y2="{stem_top:.2f}" stroke="{color}" stroke-width="{sw}"/>']
    # Chevrons spaced evenly up the tree
    top_y = ground_y - height
    bot_y = ground_y - height * 0.24
    span = bot_y - top_y
    for i in range(tiers):
        frac = i / max(1, tiers - 1) if tiers > 1 else 0.0
        apex_y = top_y + frac * span * 0.70
        chevh = span * 0.32
        hw = width * (0.28 + 0.22 * frac)
        lines.append(
            f'<path d="M{cx-hw:.2f} {apex_y+chevh:.2f} L{cx:.2f} {apex_y:.2f} L{cx+hw:.2f} {apex_y+chevh:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{sw}"/>'
        )
    return "".join(lines)


def build_option_24() -> str:
    """Option 24 — Alpine 19 · Snowcap Peaks: Mid-century Sépaq solid peaks with Matte White jagged snowcaps & Sky Blue sunlit flanks + stacked-chevron pines."""
    peaks = [
        _snowcap_peak(46, 78, 56, 86, 112, snow_frac=0.35, gutter=2.8, include_sky_flank=True),
        _snowcap_peak(116, 162, 28, 180, 214, snow_frac=0.33, gutter=3.0, include_sky_flank=True),
        _snowcap_peak(258, 292, 58, 304, 336, snow_frac=0.35, gutter=2.8, include_sky_flank=True),
        _snowcap_peak(340, 366, 80, 370, 390, snow_frac=0.38, gutter=2.6, include_sky_flank=False),
    ]
    trees = [
        _stacked_chevron_pine(29.5, 115.0, 37.0, 19.0, BLUEPRINT, tiers=3),
        _stacked_chevron_pine(410.5, 115.0, 37.0, 19.0, BLUEPRINT, tiers=3),
    ]
    body = f'''
  {_opt19_locked_shell()}
  <g id="opt24-snowcap-peaks" stroke-linecap="round" stroke-linejoin="round">
    {''.join(peaks)}
    {''.join(trees)}
  </g>
'''
    return svg_wrap(body, "Option 24 — Alpine 19 · Snowcap Peaks (2-Color Graphic Wrap, Brand Text Only)")


def _topo_peak_contours(
    xL: float, xA: float, yA: float, xR: float,
    rings: int, y_base: float = 115.0,
) -> str:
    """Architectural concentric elevation contour curves inside a peak, strictly alternating BLUEPRINT & TRIM_SKY."""
    parts = []
    # Smooth quadratic-crested contour curve so peaks read as topographic relief lines
    for i in range(rings):
        frac = i / float(rings)
        # Shrink inward monotonically toward base-center (xM_base) while lowering summit
        # Slight rightward contour shift gives realistic topographic slope asymmetry!
        x_center = xA + (xR - xL) * 0.04 * frac
        l_x = xL + (x_center - xL) * (frac * 0.84)
        r_x = xR - (xR - x_center) * (frac * 0.84)
        apex_y = yA + (y_base - yA) * (frac * 0.78)
        apex_x = xA + (x_center - xA) * (frac * 0.65)
        # Smooth architectural crest control points (gentle rounded summit, clean sweeping flanks)
        c1x = l_x + (apex_x - l_x) * 0.62
        c1y = y_base - (y_base - apex_y) * 0.56
        c2x = apex_x - (apex_x - l_x) * 0.16
        c2y = apex_y
        c3x = apex_x + (r_x - apex_x) * 0.18
        c3y = apex_y
        c4x = r_x - (r_x - apex_x) * 0.58
        c4y = y_base - (y_base - apex_y) * 0.52
        color = BLUEPRINT if i % 2 == 0 else TRIM_SKY
        sw = 2.3 if i == 0 else (1.9 if color == TRIM_SKY else 1.8)
        parts.append(
            f'<path d="M{l_x:.2f} {y_base:.2f} C{c1x:.2f} {c1y:.2f}, {c2x:.2f} {c2y:.2f}, {apex_x:.2f} {apex_y:.2f} '
            f'C{c3x:.2f} {c3y:.2f}, {c4x:.2f} {c4y:.2f}, {r_x:.2f} {y_base:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{sw}"/>'
        )
    return "".join(parts)


def _needle_tick_evergreen(cx: float, ground_y: float, height: float, width: float, color: str, pairs: int = 5) -> str:
    """Minimalist architectural CAD needle-tick evergreen: vertical spine + crisp angled symmetrical tick branches."""
    sw = 2.0 if height >= 32 else 1.8
    top_y = ground_y - height
    parts = [f'<line x1="{cx:.2f}" y1="{ground_y:.2f}" x2="{cx:.2f}" y2="{top_y:.2f}" stroke="{color}" stroke-width="{sw}"/>']
    # Symmetrical needle ticks fanning upward/outward cleanly along the trunk
    y_start = top_y + height * 0.14
    y_end = ground_y - height * 0.24
    for i in range(pairs):
        t = i / max(1, pairs - 1)
        ty = y_start + t * (y_end - y_start)
        arm = width * (0.18 + 0.32 * t)
        dy = arm * 0.62
        parts.append(
            f'<path d="M{cx-arm:.2f} {ty+dy:.2f} L{cx:.2f} {ty:.2f} L{cx+arm:.2f} {ty+dy:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{sw - 0.15:.2f}"/>'
        )
    return "".join(parts)


def build_option_25() -> str:
    """Option 25 — Alpine 19 · Topographic Contours: Architectural concentric elevation contour peaks + needle-tick evergreens."""
    peaks = [
        _topo_peak_contours(46, 78, 56, 112, rings=4),
        _topo_peak_contours(116, 162, 28, 214, rings=6),
        _topo_peak_contours(258, 292, 58, 336, rings=4),
        _topo_peak_contours(340, 366, 80, 390, rings=3),
    ]
    trees = [
        _needle_tick_evergreen(24.0, 115.0, 38.0, 10.6, BLUEPRINT, pairs=5),
        _needle_tick_evergreen(37.5, 115.0, 26.0, 8.4, TRIM_SKY, pairs=4),
        _needle_tick_evergreen(401.5, 115.0, 26.0, 8.4, TRIM_SKY, pairs=4),
        _needle_tick_evergreen(415.5, 115.0, 38.0, 10.6, BLUEPRINT, pairs=5),
    ]
    body = f'''
  {_opt19_locked_shell()}
  <g id="opt25-topo-contours" stroke-linecap="round" stroke-linejoin="round">
    {''.join(peaks)}
    {''.join(trees)}
  </g>
'''
    return svg_wrap(body, "Option 25 — Alpine 19 · Topographic Contours (2-Color Graphic Wrap, Brand Text Only)")


def _solid_facet_peak(
    xL: float, xA: float, yA: float, xM: float, xR: float,
    y_base: float = 115.0, gutter: float = 2.8, bend: tuple[float, float] | None = None,
) -> str:
    """Swiss/brutalist solid-mass faceted peak: solid BLUEPRINT shadow face + solid TRIM_SKY sunlit face
    separated by an exact parallel Matte White ceramic ridge gutter (zero outline strokes!)."""
    if bend is None:
        ridge = [(xA, yA), (xM, y_base)]
    else:
        ridge = [(xA, yA), bend, (xM, y_base)]

    # Compute left/right offset ridge polylines by half-gutter
    g = gutter * 0.5
    left_ridge = []
    right_ridge = []
    for idx, (rx, ry) in enumerate(ridge):
        if idx == 0:
            dx, dy = ridge[1][0] - rx, ridge[1][1] - ry
        elif idx == len(ridge) - 1:
            dx, dy = rx - ridge[-2][0], ry - ridge[-2][1]
        else:
            dx1, dy1 = rx - ridge[idx - 1][0], ry - ridge[idx - 1][1]
            dx2, dy2 = ridge[idx + 1][0] - rx, ridge[idx + 1][1] - ry
            l1, l2 = math.hypot(dx1, dy1), math.hypot(dx2, dy2)
            dx, dy = dx1 / l1 + dx2 / l2, dy1 / l1 + dy2 / l2
        ln = math.hypot(dx, dy)
        nx, ny = dy / ln, -dx / ln  # right-hand normal
        # Clamp apex & base cleanly onto exact outer slopes / baseline
        if idx == 0:
            # Left face keeps exact apex; right face shifts right along right slope so apex stays razor sharp!
            left_ridge.append((rx - g * 0.35, ry))
            # Project right face top onto right slope (xA,yA)->(xR,y_base)
            s_dx, s_dy = xR - xA, y_base - yA
            t_r = (gutter * 1.15) / max(1.0, abs(s_dx))
            right_ridge.append((xA + s_dx * t_r, yA + s_dy * t_r))
        elif idx == len(ridge) - 1:
            # Shift purely horizontally along y=y_base
            hx = g * ln / max(1e-6, dy)
            left_ridge.append((rx - hx, y_base))
            right_ridge.append((rx + hx, y_base))
        else:
            left_ridge.append((rx - nx * g, ry - ny * g))
            right_ridge.append((rx + nx * g, ry + ny * g))

    navy_pts = [(xL, y_base)] + left_ridge
    sky_pts = right_ridge + [(xR, y_base)]
    p_navy = " ".join(f"{x:.2f},{y:.2f}" for x, y in navy_pts)
    p_sky = " ".join(f"{x:.2f},{y:.2f}" for x, y in sky_pts)
    return f'<polygon points="{p_navy}" fill="{BLUEPRINT}"/><polygon points="{p_sky}" fill="{TRIM_SKY}"/>'


def _monolith_spruce(cx: float, ground_y: float, height: float, width: float, color: str) -> str:
    """Brutalist solid geometric Swiss spruce (crisp monolithic spire + bold rectangular trunk)."""
    trunk_h = height * 0.17
    trunk_w = max(2.6, width * 0.24)
    y_bot = ground_y - trunk_h
    hw = width * 0.5
    return (
        f'<g fill="{color}">'
        f'<polygon points="{cx:.2f},{ground_y-height:.2f} {cx+hw:.2f},{y_bot:.2f} {cx-hw:.2f},{y_bot:.2f}"/>'
        f'<rect x="{cx - trunk_w/2:.2f}" y="{y_bot:.2f}" width="{trunk_w:.2f}" height="{trunk_h:.2f}"/>'
        f'</g>'
    )


def build_option_26() -> str:
    """Option 26 — Alpine 19 · Solid Facet Blocks: Brutalist zero-outline solid Navy/Sky peaks with crisp 2.8pt Matte White ridge gutters + monolithic spruces."""
    peaks = [
        _solid_facet_peak(46, 78, 56, 86, 112, gutter=2.8),
        _solid_facet_peak(116, 162, 28, 182, 214, gutter=3.0, bend=(169.0, 72.0)),
        _solid_facet_peak(258, 292, 58, 304, 336, gutter=2.8),
        _solid_facet_peak(340, 366, 80, 370, 390, gutter=2.6),
    ]
    trees = [
        _monolith_spruce(24.5, 115.0, 38.0, 12.5, BLUEPRINT),
        _monolith_spruce(38.0, 115.0, 26.0, 9.5, TRIM_SKY),
        _monolith_spruce(402.0, 115.0, 26.0, 9.5, TRIM_SKY),
        _monolith_spruce(416.0, 115.0, 38.0, 12.5, BLUEPRINT),
    ]
    body = f'''
  {_opt19_locked_shell()}
  <g id="opt26-solid-facets">
    {''.join(peaks)}
    {''.join(trees)}
  </g>
'''
    return svg_wrap(body, "Option 26 — Alpine 19 · Solid Facet Blocks (2-Color Graphic Wrap, Brand Text Only)")


def _hatch_right_slope_45(
    xA: float, yA: float, xM: float, xR: float,
    y_base: float = 115.0, spacing: float = 5.4, inset: float = 3.4, sw: float = 1.75,
) -> str:
    """Generate mathematically clipped 45° parallel TRIM_SKY engraving hatch lines inside sunlit triangle
    (xA,yA)-(xM,y_base)-(xR,y_base), inset cleanly away from all BLUEPRINT outlines (zero 2-colour overlap!)."""
    # Triangle edges:
    # Left edge (ridge): P0=(xA,yA) -> P1=(xM,y_base)
    # Right edge (outer flank): P0=(xA,yA) -> P2=(xR,y_base)
    # Bottom edge: y = y_base - 1.8
    # Half-plane constraints (inward normal dot (x - p) >= inset):
    def edge_halfplane(p0: tuple[float, float], p1: tuple[float, float], p_in: tuple[float, float], margin: float):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        if nx * (p_in[0] - p0[0]) + ny * (p_in[1] - p0[1]) < 0:
            nx, ny = -nx, -ny
        # Constraint: nx*x + ny*y >= nx*p0[0] + ny*p0[1] + margin
        rhs = nx * p0[0] + ny * p0[1] + margin
        return (nx, ny, rhs)

    cx_in = (xA + xM + xR) / 3.0
    cy_in = (yA + y_base + y_base) / 3.0
    planes = [
        edge_halfplane((xA, yA), (xM, y_base), (cx_in, cy_in), inset),
        edge_halfplane((xA, yA), (xR, y_base), (cx_in, cy_in), inset),
        edge_halfplane((xM, y_base), (xR, y_base), (cx_in, cy_in), 2.0),
    ]

    # Parallel 45° lines: x + y = c  =>  x = c - t, y = t  (direction (-1, 1), normal (1/sqrt2, 1/sqrt2))
    # Spacing perpendicular to line is delta_c / sqrt(2) = spacing => delta_c = spacing * sqrt(2)
    dc = spacing * math.sqrt(2.0)
    c_min = xA + yA
    c_max = xR + y_base
    # Align c grid globally across all peaks so hatching aligns harmoniously across the entire mug!
    c_start = math.ceil(c_min / dc) * dc

    lines = []
    c = c_start
    while c <= c_max:
        # Parameterize line as (c - t, t) for t in [-1000, 1000]
        t_lo, t_hi = -1e6, 1e6
        for nx, ny, rhs in planes:
            # nx*(c - t) + ny*t >= rhs  =>  (ny - nx)*t >= rhs - nx*c
            a = ny - nx
            b = rhs - nx * c
            if abs(a) < 1e-9:
                if b > 0:
                    t_lo, t_hi = 1.0, -1.0
                    break
            elif a > 0:
                t_lo = max(t_lo, b / a)
            else:
                t_hi = min(t_hi, b / a)
        if t_hi > t_lo:
            x0, y0 = c - t_lo, t_lo
            x1, y1 = c - t_hi, t_hi
            if math.hypot(x1 - x0, y1 - y0) >= 3.2:
                lines.append(
                    f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" '
                    f'stroke="{TRIM_SKY}" stroke-width="{sw}"/>'
                )
        c += dc
    return "".join(lines)


def _feathered_spruce(cx: float, ground_y: float, height: float, width: float, color: str, tiers: int = 5) -> str:
    """Delicate linocut/engraving spruce with gracefully drooping curved feathered boughs."""
    sw = 1.85 if height >= 32 else 1.65
    top_y = ground_y - height
    parts = [f'<line x1="{cx:.2f}" y1="{ground_y:.2f}" x2="{cx:.2f}" y2="{top_y:.2f}" stroke="{color}" stroke-width="{sw}"/>']
    y_first = top_y + height * 0.14
    y_last = ground_y - height * 0.25
    scale_d = height / 38.0
    for i in range(tiers):
        t = i / max(1, tiers - 1)
        by = y_first + t * (y_last - y_first)
        hw = width * (0.22 + 0.28 * t)
        droop = (1.8 + 2.4 * t) * scale_d
        # Graceful sweeping downward-curved boughs on both sides of trunk
        parts.append(
            f'<path d="M{cx:.2f} {by:.2f} Q{cx - hw*0.55:.2f} {by + droop*0.85:.2f} {cx - hw:.2f} {by + droop:.2f} '
            f'M{cx:.2f} {by:.2f} Q{cx + hw*0.55:.2f} {by + droop*0.85:.2f} {cx + hw:.2f} {by + droop:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{sw}"/>'
        )
    return "".join(parts)


def build_option_27() -> str:
    """Option 27 — Alpine 19 · Architectural Hatching: Crisp Navy outlines with 45° parallel TRIM_SKY engraved slope hatching + feathered spruce boughs."""
    peak_specs = [
        (46, 78, 56, 82, 112, 2.3),
        (116, 162, 28, 170, 214, 2.5),
        (258, 292, 58, 298, 336, 2.3),
        (340, 366, 80, 368, 390, 2.1),
    ]
    peaks_svg = []
    for xL, xA, yA, xM, xR, sw in peak_specs:
        # Crisp Navy outer peak silhouette + inner ridge line
        peaks_svg.append(
            f'<path d="M{xL} 115 L{xA} {yA} L{xR} 115 M{xA} {yA} L{xM} 115" '
            f'fill="none" stroke="{BLUEPRINT}" stroke-width="{sw}"/>'
        )
        # Mathematically clipped 45° TRIM_SKY hatching inside sunlit right slope
        peaks_svg.append(_hatch_right_slope_45(xA, yA, xM, xR, spacing=5.2, inset=4.1, sw=1.75))

    trees = [
        _feathered_spruce(24.0, 115.0, 38.0, 11.0, BLUEPRINT, tiers=5),
        _feathered_spruce(37.5, 115.0, 25.0, 8.6, TRIM_SKY, tiers=4),
        _feathered_spruce(401.5, 115.0, 25.0, 8.6, TRIM_SKY, tiers=4),
        _feathered_spruce(415.5, 115.0, 38.0, 11.0, BLUEPRINT, tiers=5),
    ]
    body = f'''
  {_opt19_locked_shell()}
  <g id="opt27-hatched-peaks" stroke-linecap="round" stroke-linejoin="round">
    {''.join(peaks_svg)}
    {''.join(trees)}
  </g>
'''
    return svg_wrap(body, "Option 27 — Alpine 19 · Architectural Hatching (2-Color Graphic Wrap, Brand Text Only)")


def _charlevoix_dome(
    xL: float, xA: float, yA: float, xM: float, xR: float,
    y_base: float = 115.0, sw: float = 2.4, include_crescent: bool = True,
) -> str:
    """Gentle Québec / Charlevoix rounded mountain dome with a sweeping solid TRIM_SKY sunlit crescent band."""
    h = y_base - yA
    # Smooth Navy dome silhouette from left base over rounded crown down to inner shadow ridge xM
    dome_navy = (
        f'M{xL:.2f} {y_base:.2f} '
        f'C{xL + (xA - xL)*0.22:.2f} {y_base - h*0.56:.2f}, {xA - (xA - xL)*0.48:.2f} {yA:.2f}, {xA:.2f} {yA:.2f} '
        f'C{xA + (xM - xA)*0.55:.2f} {yA:.2f}, {xM - (xM - xA)*0.12:.2f} {y_base - h*0.52:.2f}, {xM:.2f} {y_base:.2f}'
    )
    parts = [f'<path d="{dome_navy}" fill="none" stroke="{BLUEPRINT}" stroke-width="{sw}"/>']

    if include_crescent:
        # Sweeping solid TRIM_SKY sunlit crescent hugging the right slope with crisp 3.5pt Matte White separation gap!
        cx0 = xA + (xR - xA) * 0.22
        cy0 = yA + h * 0.06
        inner_base = xM + 4.2
        crescent_d = (
            f'M{cx0:.2f} {cy0:.2f} '
            f'C{xA + (xR - xA)*0.68:.2f} {yA + h*0.14:.2f}, {xR - (xR - xA)*0.14:.2f} {y_base - h*0.44:.2f}, {xR:.2f} {y_base:.2f} '
            f'L{inner_base:.2f} {y_base:.2f} '
            f'C{inner_base - (inner_base - cx0)*0.08:.2f} {y_base - h*0.48:.2f}, {cx0 + (inner_base - cx0)*0.46:.2f} {cy0 + h*0.16:.2f}, {cx0:.2f} {cy0:.2f} Z'
        )
        parts.append(f'<path d="{crescent_d}" fill="{TRIM_SKY}"/>')
    else:
        # Gentle complete low Charlevoix rolling hill outline + slim sunlit crescent arc inside
        full_hill = (
            f'M{xL:.2f} {y_base:.2f} '
            f'C{xL + (xA - xL)*0.30:.2f} {yA + h*0.22:.2f}, {xA - (xA - xL)*0.42:.2f} {yA:.2f}, {xA:.2f} {yA:.2f} '
            f'C{xA + (xR - xA)*0.42:.2f} {yA:.2f}, {xR - (xR - xA)*0.30:.2f} {yA + h*0.22:.2f}, {xR:.2f} {y_base:.2f}'
        )
        cx0 = xA + 4.5
        cy0 = yA + 5.5
        crescent_in = (
            f'M{cx0:.2f} {cy0:.2f} '
            f'C{xA + (xR - xA)*0.52:.2f} {yA + 6.5:.2f}, {xR - 7.0:.2f} {y_base - h*0.35:.2f}, {xR - 4.8:.2f} {y_base:.2f} '
            f'L{xR - 11.5:.2f} {y_base:.2f} '
            f'C{xR - 12.5:.2f} {y_base - h*0.40:.2f}, {cx0 + 5.5:.2f} {cy0 + 5.5:.2f}, {cx0:.2f} {cy0:.2f} Z'
        )
        parts = [
            f'<path d="{full_hill}" fill="none" stroke="{BLUEPRINT}" stroke-width="{sw}"/>',
            f'<path d="{crescent_in}" fill="{TRIM_SKY}"/>',
        ]
    return "".join(parts)


def _rounded_evergreen(cx: float, ground_y: float, height: float, width: float, color: str) -> str:
    """Soft Charlevoix 2-tier rounded-crown solid evergreen (graceful scalloped boughs + crisp trunk)."""
    trunk_h = height * 0.17
    trunk_w = max(2.6, width * 0.20)
    y_bot = ground_y - trunk_h
    ch = height - trunk_h
    top_y = ground_y - height
    hw_top = width * 0.36
    hw_bot = width * 0.50
    y_mid = top_y + ch * 0.48
    # Upper rounded bell tier
    d_top = (
        f'M{cx:.2f} {top_y:.2f} '
        f'C{cx + hw_top*0.65:.2f} {top_y + ch*0.14:.2f}, {cx + hw_top:.2f} {y_mid - ch*0.12:.2f}, {cx + hw_top*0.92:.2f} {y_mid:.2f} '
        f'Q{cx + hw_top*0.75:.2f} {y_mid + 2.2:.2f} {cx:.2f} {y_mid + 2.0:.2f} '
        f'Q{cx - hw_top*0.75:.2f} {y_mid + 2.2:.2f} {cx - hw_top*0.92:.2f} {y_mid:.2f} '
        f'C{cx - hw_top:.2f} {y_mid - ch*0.12:.2f}, {cx - hw_top*0.65:.2f} {top_y + ch*0.14:.2f}, {cx:.2f} {top_y:.2f} Z'
    )
    # Lower fuller rounded bell tier
    y_ltop = top_y + ch * 0.34
    d_bot = (
        f'M{cx:.2f} {y_ltop:.2f} '
        f'C{cx + hw_bot*0.65:.2f} {y_ltop + ch*0.20:.2f}, {cx + hw_bot:.2f} {y_bot - ch*0.16:.2f}, {cx + hw_bot*0.92:.2f} {y_bot - 1.5:.2f} '
        f'Q{cx + hw_bot*0.80:.2f} {y_bot:.2f} {cx:.2f} {y_bot:.2f} '
        f'Q{cx - hw_bot*0.80:.2f} {y_bot:.2f} {cx - hw_bot*0.92:.2f} {y_bot - 1.5:.2f} '
        f'C{cx - hw_bot:.2f} {y_bot - ch*0.16:.2f}, {cx - hw_bot*0.65:.2f} {y_ltop + ch*0.20:.2f}, {cx:.2f} {y_ltop:.2f} Z'
    )
    return (
        f'<g fill="{color}">'
        f'<path d="{d_top}"/>'
        f'<path d="{d_bot}"/>'
        f'<rect x="{cx - trunk_w/2:.2f}" y="{y_bot - 1.0:.2f}" width="{trunk_w:.2f}" height="{trunk_h + 1.0:.2f}"/>'
        f'</g>'
    )


def _slender_birch(cx: float, ground_y: float, height: float, crown_w: float) -> str:
    """Slender Québec paper birch: graceful tapered TRIM_SKY leaf-crown cleanly separated above a delicate BLUEPRINT trunk with subtle bark notches."""
    crown_h = height * 0.54
    crown_top = ground_y - height
    crown_bot = crown_top + crown_h
    trunk_top = crown_bot + 3.6  # crisp >=1.8pt ink-to-ink ceramic separation between Sky crown & Navy trunk!
    hw = crown_w * 0.5
    # Tapered organic birch-leaf crown silhouette (softly pointed apex, fuller lower belly)
    crown_d = (
        f'M{cx:.2f} {crown_top:.2f} '
        f'C{cx + hw*0.72:.2f} {crown_top + crown_h*0.24:.2f}, {cx + hw:.2f} {crown_top + crown_h*0.62:.2f}, {cx + hw*0.78:.2f} {crown_bot - crown_h*0.12:.2f} '
        f'C{cx + hw*0.52:.2f} {crown_bot + 0.6:.2f}, {cx - hw*0.52:.2f} {crown_bot + 0.6:.2f}, {cx - hw*0.78:.2f} {crown_bot - crown_h*0.12:.2f} '
        f'C{cx - hw:.2f} {crown_top + crown_h*0.62:.2f}, {cx - hw*0.72:.2f} {crown_top + crown_h*0.24:.2f}, {cx:.2f} {crown_top:.2f} Z'
    )
    # Subtle single-sided asymmetric birch bark ticks (clean, botanical — never cross-arm!)
    ty1 = trunk_top + (ground_y - trunk_top) * 0.34
    ty2 = trunk_top + (ground_y - trunk_top) * 0.68
    return (
        f'<g stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{crown_d}" fill="none" stroke="{TRIM_SKY}" stroke-width="2.0"/>'
        f'<line x1="{cx:.2f}" y1="{trunk_top:.2f}" x2="{cx:.2f}" y2="{ground_y:.2f}" stroke="{BLUEPRINT}" stroke-width="2.1"/>'
        f'<line x1="{cx:.2f}" y1="{ty1:.2f}" x2="{cx+2.2:.2f}" y2="{ty1-1.6:.2f}" stroke="{BLUEPRINT}" stroke-width="1.6"/>'
        f'<line x1="{cx-2.1:.2f}" y1="{ty2:.2f}" x2="{cx:.2f}" y2="{ty2:.2f}" stroke="{BLUEPRINT}" stroke-width="1.6"/>'
        f'</g>'
    )


def build_option_28() -> str:
    """Option 28 — Alpine 19 · Charlevoix Hills: Rolling Québec rounded mountain domes + sunlit crescents + mixed boreal evergreen & birch grove."""
    domes = [
        _charlevoix_dome(48, 79, 58, 88, 112, sw=2.4, include_crescent=True),
        _charlevoix_dome(116, 162, 32, 182, 214, sw=2.6, include_crescent=True),
        _charlevoix_dome(258, 292, 60, 306, 336, sw=2.3, include_crescent=True),
        _charlevoix_dome(340, 364, 82, 371, 390, sw=2.1, include_crescent=True),
    ]
    trees = [
        _rounded_evergreen(24.0, 115.0, 36.0, 14.5, BLUEPRINT),
        _slender_birch(38.5, 115.0, 33.0, 10.6),
        _slender_birch(400.5, 115.0, 33.0, 10.6),
        _rounded_evergreen(415.5, 115.0, 36.0, 14.5, BLUEPRINT),
    ]
    body = f'''
  {_opt19_locked_shell()}
  <g id="opt28-charlevoix-domes" stroke-linecap="round" stroke-linejoin="round">
    {''.join(domes)}
    {''.join(trees)}
  </g>
'''
    return svg_wrap(body, "Option 28 — Alpine 19 · Charlevoix Hills (2-Color Graphic Wrap, Brand Text Only)")


def _terrace_peak(
    xL: float, xA: float, yA: float, xM: float, xR: float,
    y_base: float = 115.0, sw: float = 2.4, bar_h: float = 4.6, pitch: float = 8.4,
) -> str:
    """Modernist Bauhaus peak: crisp Navy outline + horizontal pill-ended TRIM_SKY terrace bars stepping down the sunlit flank."""
    parts = [
        f'<path d="M{xL:.2f} {y_base:.2f} L{xA:.2f} {yA:.2f} L{xM:.2f} {y_base:.2f}" '
        f'fill="none" stroke="{BLUEPRINT}" stroke-width="{sw}"/>'
    ]
    # Global horizontal bar grid anchored at y_base so terrace rows align across ALL 4 peaks!
    k = 0
    while True:
        y_bot = y_base - k * pitch
        y_top = y_bot - bar_h
        y_mid = (y_top + y_bot) * 0.5
        if y_top < yA + 5.0:
            break
        # Interpolate ridge x at y_top (strictest clearance) and outer right slope x at y_mid
        t_l = (y_top - yA) / (y_base - yA)
        t_r = (y_mid - yA) / (y_base - yA)
        x_start = xA + (xM - xA) * t_l + 4.4  # crisp 4.4pt Matte White ceramic gap from Navy ridge!
        x_end = xA + (xR - xA) * t_r
        if x_end - x_start >= bar_h + 2.8:
            parts.append(
                f'<rect x="{x_start:.2f}" y="{y_top:.2f}" width="{x_end - x_start:.2f}" '
                f'height="{bar_h:.2f}" rx="{bar_h/2:.2f}" fill="{TRIM_SKY}"/>'
            )
        k += 1
    return "".join(parts)


def _bauhaus_bar_spruce(cx: float, ground_y: float, bars: int, max_w: float, color: str, bar_h: float = 3.8, pitch: float = 6.6) -> str:
    """Minimalist Bauhaus horizontal-bar spruce echoing the ribbon & terrace rhythm."""
    trunk_h = 6.5
    trunk_w = 3.2
    parts = [f'<rect x="{cx - trunk_w/2:.2f}" y="{ground_y - trunk_h:.2f}" width="{trunk_w:.2f}" height="{trunk_h:.2f}" rx="1.2" fill="{color}"/>']
    y_first_bot = ground_y - trunk_h - 2.2
    for i in range(bars):
        # Bottom bar widest (i=0), top bar narrowest (i=bars-1)
        frac = i / max(1, bars - 1)
        w = max_w * (1.0 - 0.68 * frac)
        y_top = y_first_bot - bar_h - i * pitch
        parts.append(
            f'<rect x="{cx - w/2:.2f}" y="{y_top:.2f}" width="{w:.2f}" height="{bar_h:.2f}" rx="{bar_h/2:.2f}" fill="{color}"/>'
        )
    return "".join(parts)


def build_option_29() -> str:
    """Option 29 — Alpine 19 · Stepped Terraces: Bauhaus peaks with horizontal TRIM_SKY pill terraces echoing the front ribbon + horizontal-bar spruces."""
    peaks = [
        _terrace_peak(46, 78, 56, 86, 112, sw=2.4),
        _terrace_peak(116, 162, 28, 178, 214, sw=2.6),
        _terrace_peak(258, 292, 58, 304, 336, sw=2.3),
        _terrace_peak(340, 366, 80, 363, 392, sw=2.1),
    ]
    trees = [
        _bauhaus_bar_spruce(29.5, 115.0, bars=5, max_w=19.0, color=BLUEPRINT),
        _bauhaus_bar_spruce(410.5, 115.0, bars=5, max_w=19.0, color=BLUEPRINT),
    ]
    body = f'''
  {_opt19_locked_shell()}
  <g id="opt29-stepped-terraces" stroke-linecap="round" stroke-linejoin="round">
    {''.join(peaks)}
    {''.join(trees)}
  </g>
'''
    return svg_wrap(body, "Option 29 — Alpine 19 · Stepped Terraces (2-Color Graphic Wrap, Brand Text Only)")


def _boreal_spruce(cx: float, ground_y: float, height: float, width: float, color: str) -> str:
    """Sleek solid 3-tier boreal timberline spruce silhouette grounded cleanly on ground_y."""
    trunk_h = height * 0.14
    trunk_w = max(2.2, width * 0.20)
    y_bot = ground_y - trunk_h
    ch = height - trunk_h
    hw3 = width * 0.50
    hw2 = width * 0.40
    hw1 = width * 0.28
    y3_top = y_bot - ch * 0.48
    y2_bot = y_bot - ch * 0.34
    y2_top = y_bot - ch * 0.78
    y1_bot = y_bot - ch * 0.64
    y1_top = ground_y - height
    return (
        f'<g fill="{color}">'
        f'<polygon points="{cx:.2f},{y1_top:.2f} {cx+hw1:.2f},{y1_bot:.2f} {cx-hw1:.2f},{y1_bot:.2f}"/>'
        f'<polygon points="{cx:.2f},{y2_top:.2f} {cx+hw2:.2f},{y2_bot:.2f} {cx-hw2:.2f},{y2_bot:.2f}"/>'
        f'<polygon points="{cx:.2f},{y3_top:.2f} {cx+hw3:.2f},{y_bot:.2f} {cx-hw3:.2f},{y_bot:.2f}"/>'
        f'<rect x="{cx - trunk_w/2:.2f}" y="{y_bot:.2f}" width="{trunk_w:.2f}" height="{trunk_h:.2f}"/>'
        f'</g>'
    )


def build_option_30() -> str:
    """Option 30 — Alpine 19 · Boreal Timberline: Analytically occluded interlocking sharp alpine peaks framed by a lush two-tone boreal timberline forest."""
    # Foreground & occluded sharp alpine peaks (100% grounded at y=115, analytically clipped — ZERO crossing lines or ink overlap!)
    # Back range: Peak 1 grounded at (63,115)->(88,52)->(96,115) matching Peaks 2 & 3 (left slope + inner ridge, NO outer-right Navy line under Sky facet!)
    hero_fg = [(114.0, 115.0), (162.0, 28.0), (184.0, 115.0)]
    peak1_navy = [(63.0, 115.0), (88.0, 52.0), (96.0, 115.0)]

    # Spine range: Peak 3 in front; Peak 4 occluded cleanly behind Peak 3's right slope and grounded all the way down to (371, 115)!
    spine3_fg = [(258.0, 115.0), (292.0, 58.0), (308.0, 115.0)]
    spine3_r_occluder = [(258.0, 115.0), (292.0, 58.0), (336.0, 115.0)]
    spine4_bg = [(322.0, 115.0), (352.0, 76.0), (371.0, 115.0)]
    spine4_vis = _clip_bg_polyline(spine4_bg, [spine3_r_occluder], gap=4.2)

    peaks_svg = []
    # Peak 1 Navy silhouette (left slope + ridge) + analytically clipped Sky Blue sunlit facet (parallel 3.9pt ceramic gap from Hero Peak 2!)
    peaks_svg.append(_svg_polyline_path(peak1_navy, BLUEPRINT, 2.3))
    peaks_svg.append(f'<polygon points="94.5,64.0 116.8,99.0 108.0,115.0 100.5,115.0" fill="{TRIM_SKY}"/>')

    # Foreground Hero Peak 2 (bold Navy slope + separated Sky Blue sunlit facet)
    peaks_svg.append(_svg_polyline_path(hero_fg, BLUEPRINT, 2.6))
    peaks_svg.append(f'<polygon points="170.0,41.0 214.0,115.0 190.0,115.0" fill="{TRIM_SKY}"/>')

    # Foreground Spine Peak 3 + Sky Blue sunlit facet
    peaks_svg.append(_svg_polyline_path(spine3_fg, BLUEPRINT, 2.3))
    peaks_svg.append(f'<polygon points="300.0,68.0 336.0,115.0 314.0,115.0" fill="{TRIM_SKY}"/>')

    # Occluded Spine Peak 4 cleanly emerging behind Peak 3 and grounded cleanly at (371, 115)
    for seg in spine4_vis:
        peaks_svg.append(_svg_polyline_path(seg, BLUEPRINT, 2.1))

    # Rich two-tone boreal timberline framing left & spine edges (strictly >=2pt ceramic-safe separation everywhere!)
    trees = [
        _boreal_spruce(22.5, 115.0, 37.0, 9.6, BLUEPRINT),
        _boreal_spruce(33.2, 115.0, 27.0, 8.2, TRIM_SKY),
        _boreal_spruce(44.0, 115.0, 32.0, 9.0, BLUEPRINT),
        _boreal_spruce(54.5, 115.0, 20.0, 7.6, TRIM_SKY),
        _boreal_spruce(379.5, 115.0, 20.0, 7.6, TRIM_SKY),
        _boreal_spruce(390.0, 115.0, 31.0, 9.0, BLUEPRINT),
        _boreal_spruce(401.0, 115.0, 25.5, 8.2, TRIM_SKY),
        _boreal_spruce(412.5, 115.0, 37.0, 9.6, BLUEPRINT),
    ]

    body = f'''
  {_opt19_locked_shell()}
  <g id="opt30-boreal-timberline" stroke-linecap="round" stroke-linejoin="round">
    {''.join(peaks_svg)}
    {''.join(trees)}
  </g>
'''
    return svg_wrap(body, "Option 30 — Alpine 19 · Boreal Timberline (2-Color Graphic Wrap, Brand Text Only)")


OPTIONS_META = [
    {
        "num": "01", "slug": "01-daylight-classic", "builder": build_option_01,
        "name": "Daylight Classic",
        "subtitle": "Flagship Client Gift · Brand Guide Lockup + Workshop Credo",
        "pairing": "Pairing 02 · Daylight", "colors_count": 2,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
    },
    {
        "num": "02", "slug": "02-tao-minimal", "builder": build_option_02,
        "name": "Tao Minimal",
        "subtitle": "Ultra-Clean Studio Edition · Oversized Tao + Swiss Colophon",
        "pairing": "Pairing 04 · Signal / Minimal", "colors_count": 1,
        "cost_total": "$438.92 CAD", "cost_unit": "$9.14 / mug all-in (Saves $104)",
        "swatches": [("Black (Standard)", "#121110")],
    },
    {
        "num": "03", "slug": "03-validate-blueprint", "builder": build_option_03,
        "name": "Validate Blueprint",
        "subtitle": "CAD Engineering Wrap · Dimensioned Tao + 5-Room Scale + Human Seal",
        "pairing": "Pairing 03 · Blueprint", "colors_count": 2,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "04", "slug": "04-five-rooms-panorama", "builder": build_option_04,
        "name": "Five Rooms Panorama",
        "subtitle": "Full 9.5\" Illustrated Story · All 5 Website Rooms on a Live Signal Bus",
        "pairing": "Full Workshop · Rooms 01–05", "colors_count": 2,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
    },
    {
        "num": "05", "slug": "05-sky-monochrome", "builder": build_option_05,
        "name": "Sky Rim Monochrome",
        "subtitle": "Tone-on-Tone Ceramic · Matches Gloss Sky Blue Interior Seamlessly",
        "pairing": "Pairing 04 · Signal Monochrome", "colors_count": 1,
        "cost_total": "$438.92 CAD", "cost_unit": "$9.14 / mug all-in (Saves $104)",
        "swatches": [("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "06", "slug": "06-workshop-spec", "builder": build_option_06,
        "name": "Workshop Spec Sheet",
        "subtitle": "The Actuary's Mug · Live Boostao UI Fuel Card + 0% Black Boxes",
        "pairing": "Pairing 01/02 · Telemetry UI", "colors_count": 2, "graphic_only": False,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
    },
    {
        "num": "07", "slug": "07-signal-circuit", "builder": build_option_07,
        "name": "Signal Circuit",
        "subtitle": "Graphic Edition · Connect Patch-Bay Matrix & Routed Traces · Brand Only",
        "pairing": "Pairing 01/02 · Connect Circuit", "colors_count": 2, "graphic_only": True,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
    },
    {
        "num": "08", "slug": "08-laurentian-horizon", "builder": build_option_08,
        "name": "Laurentian Horizon",
        "subtitle": "Graphic Edition · Québec Winter Peaks, Pines & Paper Glider · Brand Only",
        "pairing": "Pairing 03 · Québec Studio", "colors_count": 2, "graphic_only": True,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "09", "slug": "09-blueprint-geometry", "builder": build_option_09,
        "name": "Blueprint Geometry",
        "subtitle": "Graphic Edition · Wordless CAD Arcs, Protractor & Vernier Scale · Brand Only",
        "pairing": "Pairing 03 · Pure Blueprint", "colors_count": 2, "graphic_only": True,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "10", "slug": "10-tao-signal-bands", "builder": build_option_10,
        "name": "Tao Signal Bands",
        "subtitle": "Graphic Edition · Full-Wrap Swiss Signal Ribbon & Optical Tao · Brand Only",
        "pairing": "Pairing 04 · Signal Ribbon", "colors_count": 2, "graphic_only": True,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
    },
    {
        "num": "11", "slug": "11-tao-optical-pattern", "builder": build_option_11,
        "name": "Tao Optical Pattern",
        "subtitle": "Graphic Edition · Bespoke Swiss Tao & Pill-Lens Monogram Wrap · Brand Only",
        "pairing": "Pairing 02/04 · Studio Pattern", "colors_count": 2, "graphic_only": True, "batch": 2,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
    },
    {
        "num": "12", "slug": "12-laurentian-signal", "builder": build_option_12,
        "name": "Laurentian Signal",
        "subtitle": "Team Mashup · Peaks, Pines & Paper Plane + Thick Signal Band · Brand Only",
        "pairing": "Batch 3 · 08 × 10 Mashup", "colors_count": 2, "graphic_only": True, "batch": 3,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
    },
    {
        "num": "13", "slug": "13-glider-flight-path", "builder": build_option_13,
        "name": "Glider Flight Path",
        "subtitle": "Team Mashup · Hero Paper Plane Loop Contrail + Thick Band · Brand Only",
        "pairing": "Batch 3 · Glider × Circuit", "colors_count": 2, "graphic_only": True, "batch": 3,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
    },
    {
        "num": "14", "slug": "14-five-rooms-graphic", "builder": build_option_14,
        "name": "Five Rooms Graphic",
        "subtitle": "Team Mashup · Wordless 5-Room Frieze, Glider & Thick Band · Brand Only",
        "pairing": "Batch 3 · 04 × 10 Mashup", "colors_count": 2, "graphic_only": True, "batch": 3,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
    },
    {
        "num": "15", "slug": "15-alpine-band", "builder": build_option_15,
        "name": "Alpine Band",
        "subtitle": "Team Mashup · Bold Faceted Peaks, Glider & Thick Navy Band · Brand Only",
        "pairing": "Batch 3 · Navy × Match Trim", "colors_count": 2, "graphic_only": True, "batch": 3,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "16", "slug": "16-signal-pattern-band", "builder": build_option_16,
        "name": "Signal Pattern Band",
        "subtitle": "Team Mashup · Tao & Mini Paper Plane Pattern + Thick Band · Brand Only",
        "pairing": "Batch 3 · 11 × 10 Mashup", "colors_count": 2, "graphic_only": True, "batch": 3,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
    },
    {
        "num": "17", "slug": "17-circuit-horizon", "builder": build_option_17,
        "name": "Circuit Horizon",
        "subtitle": "Team Mashup · Thick Trunk Bar Chamfering into Tao PCB Core · Brand Only",
        "pairing": "Batch 3 · 07 × 10 Mashup", "colors_count": 2, "graphic_only": True, "batch": 3,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
    },
    {
        "num": "18", "slug": "18-alpine-swapped", "builder": build_option_18,
        "name": "Alpine Band · Sky Ribbon",
        "subtitle": "Option 15 Swapped · Thick Sky Blue Bar + Thin Navy Base · Brand Only",
        "pairing": "Batch 4 · Alpine Swapped", "colors_count": 2, "graphic_only": True, "batch": 4,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "19", "slug": "19-alpine-moose-clearing", "builder": build_option_19,
        "name": "Alpine · Sun Clearing Moose",
        "subtitle": "Swapped Ribbon + Subtle Navy Moose Standing Beneath the Winter Sun · Brand Only",
        "pairing": "Batch 4 · Moose Easter Egg", "colors_count": 2, "graphic_only": True, "batch": 4,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "20", "slug": "20-alpine-moose-valley", "builder": build_option_20,
        "name": "Alpine · Valley Moose",
        "subtitle": "Swapped Ribbon + Subtle Navy Moose Nestled in the Back Alpine Valley · Brand Only",
        "pairing": "Batch 4 · Moose Easter Egg", "colors_count": 2, "graphic_only": True, "batch": 4,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "21", "slug": "21-alpine-moose-glider", "builder": build_option_21,
        "name": "Alpine · Moose & Glider",
        "subtitle": "Swapped Ribbon + Navy Moose Looking Up at Nic's Paper Plane · Brand Only",
        "pairing": "Batch 4 · Moose Easter Egg", "colors_count": 2, "graphic_only": True, "batch": 4,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "22", "slug": "22-alpine-moose-grove", "builder": build_option_22,
        "name": "Alpine · Sky Moose Grove",
        "subtitle": "Swapped Ribbon + Tone-on-Tone Sky Blue Moose in a 2-Tree Spruce Grove · Brand Only",
        "pairing": "Batch 4 · Moose Easter Egg", "colors_count": 2, "graphic_only": True, "batch": 4,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "23", "slug": "23-opt19-layered-ridge", "builder": build_option_23,
        "name": "Alpine 19 · Layered Ridge",
        "subtitle": "Option 19 Derivative · Occluded Navy Ridge + Taller Sky Back Range & 3-Tier Spruces",
        "pairing": "Batch 5 · Opt 19 Derivative", "colors_count": 2, "graphic_only": True, "batch": 5,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "24", "slug": "24-opt19-snowcap-peaks", "builder": build_option_24,
        "name": "Alpine 19 · Snowcap Peaks",
        "subtitle": "Option 19 Derivative · Sépaq Solid Peaks, White Ceramic Snowcaps & Chevron Pines",
        "pairing": "Batch 5 · Opt 19 Derivative", "colors_count": 2, "graphic_only": True, "batch": 5,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "25", "slug": "25-opt19-topo-contours", "builder": build_option_25,
        "name": "Alpine 19 · Topographic Contours",
        "subtitle": "Option 19 Derivative · Concentric Elevation Ridge Curves & Architectural Needle Pines",
        "pairing": "Batch 5 · Opt 19 Derivative", "colors_count": 2, "graphic_only": True, "batch": 5,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "26", "slug": "26-opt19-solid-facets", "builder": build_option_26,
        "name": "Alpine 19 · Solid Facet Blocks",
        "subtitle": "Option 19 Derivative · Zero-Outline Swiss Solid Facets, Crisp White Gutters & Spires",
        "pairing": "Batch 5 · Opt 19 Derivative", "colors_count": 2, "graphic_only": True, "batch": 5,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "27", "slug": "27-opt19-hatched-peaks", "builder": build_option_27,
        "name": "Alpine 19 · Architectural Hatching",
        "subtitle": "Option 19 Derivative · Engraved 45° Sky Blue Slope Hatching & Feathered Spruce Boughs",
        "pairing": "Batch 5 · Opt 19 Derivative", "colors_count": 2, "graphic_only": True, "batch": 5,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "28", "slug": "28-opt19-charlevoix-domes", "builder": build_option_28,
        "name": "Alpine 19 · Charlevoix Hills",
        "subtitle": "Option 19 Derivative · Rolling Rounded Domes, Sunlit Crescents & Mixed Birch Grove",
        "pairing": "Batch 5 · Opt 19 Derivative", "colors_count": 2, "graphic_only": True, "batch": 5,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "29", "slug": "29-opt19-stepped-terraces", "builder": build_option_29,
        "name": "Alpine 19 · Stepped Terraces",
        "subtitle": "Option 19 Derivative · Bauhaus Horizontal Sky Terrace Bars & Horizontal-Bar Spruces",
        "pairing": "Batch 5 · Opt 19 Derivative", "colors_count": 2, "graphic_only": True, "batch": 5,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
    {
        "num": "30", "slug": "30-opt19-boreal-timberline", "builder": build_option_30,
        "name": "Alpine 19 · Boreal Timberline",
        "subtitle": "Option 19 Derivative · Occluded Interlocking Peaks & Rich Two-Tone Boreal Forest",
        "pairing": "Batch 5 · Opt 19 Derivative", "colors_count": 2, "graphic_only": True, "batch": 5,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Blue (Blueprint Navy)", "#092338"), ("Match Trim (Sky Blue)", "#58A6E8")],
    },
]


def bilinear_sample(img: np.ndarray, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    h, w, _ = img.shape
    valid = (u >= 0) & (u <= w - 1) & (v >= 0) & (v <= h - 1)
    u_c = np.clip(u, 0, w - 1.0001)
    v_c = np.clip(v, 0, h - 1.0001)
    u0 = np.floor(u_c).astype(np.int32)
    v0 = np.floor(v_c).astype(np.int32)
    u1 = np.minimum(u0 + 1, w - 1)
    v1 = np.minimum(v0 + 1, h - 1)
    du = (u_c - u0)[..., None]
    dv = (v_c - v0)[..., None]
    out = (
        img[v0, u0] * (1 - du) * (1 - dv)
        + img[v0, u1] * du * (1 - dv)
        + img[v1, u0] * (1 - du) * dv
        + img[v1, u1] * du * dv
    )
    out[~valid] = 0.0
    return out


def render_mug_angle(blank_rgb: np.ndarray, art_rgba: np.ndarray, flip_handle_left: bool) -> Image.Image:
    if flip_handle_left:
        base = blank_rgb[:, ::-1, :].copy()
        cx = blank_rgb.shape[1] - MUG_CX
        meridian_in = BACK_MERIDIAN_IN
    else:
        base = blank_rgb.copy()
        cx = MUG_CX
        meridian_in = FRONT_MERIDIAN_IN

    H, W, _ = base.shape
    art_h, art_w, _ = art_rgba.shape
    offsets = [(-0.25, -0.25), (0.25, -0.25), (-0.25, 0.25), (0.25, 0.25)]
    ys_base = np.arange(H, dtype=np.float32)[:, None]
    xs_base = np.arange(W, dtype=np.float32)[None, :]
    acc_rgb = np.zeros((H, W, 3), dtype=np.float32)
    acc_a = np.zeros((H, W, 1), dtype=np.float32)

    for dx, dy in offsets:
        xs = xs_base + dx
        ys = ys_base + dy
        sin_t = (xs - cx) / MUG_R
        in_cyl = np.abs(sin_t) < 0.985
        sin_c = np.clip(sin_t, -0.985, 0.985)
        theta = np.arcsin(sin_c)
        cos_t = np.sqrt(np.maximum(0.0, 1.0 - sin_c * sin_c))
        s_in = (theta / (2.0 * math.pi)) * MUG_CIRC_IN
        wrap_x_in = meridian_in + s_in
        u = (wrap_x_in / WRAP_W_IN) * (art_w - 1)
        y_top = RIM_EDGE_Y + RIM_BOW_Y * cos_t + WALL_TOP_PAD
        v = ((ys - y_top) / IMPRINT_H_PX) * (art_h - 1)
        sampled = bilinear_sample(art_rgba, u, v)
        edge_fade = np.clip((0.985 - np.abs(sin_t)) / 0.045, 0.0, 1.0)
        edge_fade = np.where(in_cyl, edge_fade, 0.0)[..., None]
        a = (sampled[..., 3:4] / 255.0) * edge_fade
        acc_rgb += sampled[..., :3] * a
        acc_a += a

    alpha = acc_a / len(offsets)
    ink_rgb = np.divide(acc_rgb, np.maximum(acc_a, 1e-6))
    base_f = base.astype(np.float32)
    shading = np.clip(base_f / 243.0, 0.55, 1.05)
    sin_c0 = np.clip((xs_base - cx) / MUG_R, -1.0, 1.0)
    cos_t0 = np.sqrt(np.maximum(0.0, 1.0 - sin_c0 * sin_c0))
    sheen = (0.025 * (cos_t0 ** 3))[..., None] * 255.0
    lit_ink = np.clip(ink_rgb * shading + sheen * (1.0 - ink_rgb / 255.0) * 0.45, 0, 255)
    eff_a = alpha * 0.96
    comp = lit_ink * eff_a + base_f * (1.0 - eff_a)
    return Image.fromarray(np.clip(comp, 0, 255).astype(np.uint8), mode="RGB")


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS_DIR / name), size)


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def build_presentation_card(meta: dict, front_img: Image.Image, back_img: Image.Image, flat_rgba: Image.Image) -> Image.Image:
    W, H = 1920, 1320
    BG_SKY = (226, 242, 253)
    CREAM = (242, 239, 233)
    CHARCOAL = (18, 17, 16)
    TAO_INK = (9, 116, 163)
    MUTED = (67, 76, 86)
    STUDIO_BG = (236, 241, 247)

    card = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(card)
    f_eyebrow = load_font("DMMono-Medium.ttf", 20)
    f_title = load_font("Outfit-ExtraBold.ttf", 48)
    f_sub = load_font("Outfit-Medium.ttf", 23)
    f_mono_sm = load_font("DMMono-Medium.ttf", 17)
    f_mono_xs = load_font("DMMono-Regular.ttf", 15)
    f_badge = load_font("Outfit-Bold.ttf", 22)

    HDR_H = 166
    draw.rectangle([0, 0, W, HDR_H], fill=BG_SKY)
    draw.line([(0, HDR_H), (W, HDR_H)], fill=CHARCOAL, width=3)
    draw.rectangle([56, 36, 90, 40], fill=TAO_INK)
    draw.text((104, 26), f"OPTION {meta['num']}  ·  {meta['pairing'].upper()}  ·  4IMPRINT #C141681", font=f_eyebrow, fill=TAO_INK)
    draw.text((56, 62), meta["name"], font=f_title, fill=CHARCOAL)
    draw.text((56, 120), meta["subtitle"], font=f_sub, fill=MUTED)

    draw.rounded_rectangle([1328, 34, 1864, 134], radius=14, fill=(255, 255, 255), outline=CHARCOAL, width=3)
    color_tag = "1-COLOUR WRAP" if meta["colors_count"] == 1 else "2-COLOUR WRAP"
    tag_color = (17, 174, 237) if meta["colors_count"] == 1 else CREAM
    draw.rounded_rectangle([1350, 50, 1536, 84], radius=17, fill=tag_color, outline=CHARCOAL, width=2)
    draw.text((1368, 56), color_tag, font=f_mono_sm, fill=CHARCOAL)
    draw.text((1556, 51), f"48 QTY · {meta['cost_total']}", font=f_badge, fill=CHARCOAL)
    draw.text((1352, 96), f"{meta['cost_unit']} · Setup incl.", font=f_mono_xs, fill=MUTED)

    STAGE_Y = HDR_H + 34
    PANEL_W, PANEL_H, GAP = 886, 684, 36
    for px, mug_im, angle_label, angle_sub in [
        (56, front_img, "FRONT VIEW · HANDLE RIGHT", "Product photo side · Faces right-handed drinker"),
        (56 + PANEL_W + GAP, back_img, "BACK VIEW · HANDLE LEFT", "Outward side · Faces colleagues & camera"),
    ]:
        draw.rounded_rectangle([px, STAGE_Y, px + PANEL_W, STAGE_Y + PANEL_H], radius=16, fill=STUDIO_BG, outline=CHARCOAL, width=3)
        cropped = mug_im.crop((52, 120, 972, 870)).resize((810, 660), Image.Resampling.LANCZOS)
        card.paste(cropped, (px + (PANEL_W - 810) // 2, STAGE_Y + 12))
        draw.rounded_rectangle([px + 20, STAGE_Y + 18, px + 348, STAGE_Y + 52], radius=17, fill=(255, 255, 255), outline=CHARCOAL, width=2)
        draw.text((px + 36, STAGE_Y + 25), angle_label, font=f_mono_sm, fill=CHARCOAL)
        draw.text((px + 24, STAGE_Y + PANEL_H - 34), angle_sub, font=f_mono_xs, fill=MUTED)

    STRIP_Y = STAGE_Y + PANEL_H + 30
    STRIP_H = H - STRIP_Y - 36
    draw.rounded_rectangle([56, STRIP_Y, W - 56, STRIP_Y + STRIP_H], radius=16, fill=(255, 255, 255), outline=CHARCOAL, width=3)
    draw.text((84, STRIP_Y + 20), "FLAT WRAP ARTWORK PROOF  ·  EXACT 9.5\" × 2.0\" IMPRINT AREA (CENTERED OPPOSITE HANDLE)", font=f_mono_sm, fill=TAO_INK)

    sx = W - 84
    for sw_name, sw_hex in reversed(meta["swatches"]):
        pw = int(draw.textlength(sw_name, font=f_mono_sm) + 52)
        sx -= pw
        draw.rounded_rectangle([sx, STRIP_Y + 14, sx + pw, STRIP_Y + 46], radius=16, fill=CREAM, outline=CHARCOAL, width=2)
        draw.ellipse([sx + 10, STRIP_Y + 20, sx + 30, STRIP_Y + 40], fill=hex_to_rgb(sw_hex), outline=CHARCOAL, width=1)
        draw.text((sx + 38, STRIP_Y + 20), sw_name, font=f_mono_sm, fill=CHARCOAL)
        sx -= 12

    FW, FH = 1330, 280
    FX, FY = (W - FW) // 2, STRIP_Y + 62
    draw.rectangle([FX - 2, FY - 2, FX + FW + 2, FY + FH + 2], fill=(255, 255, 255), outline=(185, 198, 210), width=2)
    for pt_x, z_lbl in [(130, "BACK CENTER (HANDLE LEFT)"), (342, "SPINE (OPPOSITE HANDLE)"), (554, "FRONT CENTER (HANDLE RIGHT)")]:
        gx = FX + int(pt_x / 684.0 * FW)
        draw.line([(gx, FY), (gx, FY + 10)], fill=(170, 185, 198), width=2)
        draw.line([(gx, FY + FH - 10), (gx, FY + FH)], fill=(170, 185, 198), width=2)
        lw = draw.textlength(z_lbl, font=f_mono_xs)
        draw.text((gx - lw / 2, FY + FH + 8), z_lbl, font=f_mono_xs, fill=MUTED)

    flat_resized = flat_rgba.resize((FW, FH), Image.Resampling.LANCZOS)
    card.paste(flat_resized, (FX, FY), flat_resized)
    return card


def build_overview_grid(
    cards_front: list[tuple[dict, Image.Image]],
    title: str = "Eleven Print-Ready Mug Concepts",
    subtitle: str = "Matte White Exterior / Gloss Sky Blue Interior  ·  48 Qty  ·  1-Colour ($438.92) & 2-Colour ($543.28) Wrap Options",
    cols: int = 4,
) -> Image.Image:
    n = len(cards_front)
    rows = math.ceil(n / cols)
    PAD_X, PAD_Y, GAP_X, GAP_Y = 56, 34, 28, 28
    HDR = 154
    CW = 560 if cols == 4 else 640
    CH = 580 if cols == 4 else 640
    W = 2 * PAD_X + cols * CW + (cols - 1) * GAP_X
    H = HDR + 2 * PAD_Y + rows * CH + (rows - 1) * GAP_Y

    BG_SKY = (226, 242, 253)
    CREAM = (242, 239, 233)
    CHARCOAL = (18, 17, 16)
    TAO_INK = (9, 116, 163)
    MUTED = (67, 76, 86)
    STUDIO_BG = (236, 241, 247)

    grid = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(grid)
    f_eye = load_font("DMMono-Medium.ttf", 20)
    f_h1 = load_font("Outfit-ExtraBold.ttf", 48)
    f_sub = load_font("Outfit-Medium.ttf", 22)
    f_card_t = load_font("Outfit-ExtraBold.ttf", 26 if cols == 4 else 28)
    f_mono = load_font("DMMono-Medium.ttf", 15 if cols == 4 else 16)
    f_sm = load_font("DMMono-Regular.ttf", 14 if cols == 4 else 15)

    draw.rectangle([0, 0, W, HDR], fill=BG_SKY)
    draw.line([(0, HDR), (W, HDR)], fill=CHARCOAL, width=3)
    draw.rectangle([56, 34, 88, 38], fill=TAO_INK)
    draw.text((100, 24), "BOOSTAO MERCH  ·  4IMPRINT #C141681 MONACO CERAMIC MUG (16 OZ)", font=f_eye, fill=TAO_INK)
    draw.text((56, 56), title, font=f_h1, fill=CHARCOAL)
    draw.text((56, 112), subtitle, font=f_sub, fill=MUTED)

    for idx, (meta, front_im) in enumerate(cards_front):
        r, c = idx // cols, idx % cols
        # Center the last row nicely if it has fewer items than cols
        row_items = min(cols, n - r * cols)
        row_offset = ((cols - row_items) * (CW + GAP_X)) // 2
        x = PAD_X + row_offset + c * (CW + GAP_X)
        y = HDR + PAD_Y + r * (CH + GAP_Y)
        draw.rounded_rectangle([x, y, x + CW, y + CH], radius=16, fill=(255, 255, 255), outline=CHARCOAL, width=3)
        stage_h = CH - 130
        draw.rounded_rectangle([x + 12, y + 12, x + CW - 12, y + stage_h], radius=12, fill=STUDIO_BG)
        cropped = front_im.crop((60, 130, 964, 865))
        scale = min((CW - 36) / cropped.width, (stage_h - 18) / cropped.height)
        nw, nh = int(cropped.width * scale), int(cropped.height * scale)
        grid.paste(cropped.resize((nw, nh), Image.Resampling.LANCZOS), (x + (CW - nw) // 2, y + 12 + (stage_h - 12 - nh) // 2))
        draw.rounded_rectangle([x + 22, y + 22, x + 124, y + 50], radius=14, fill=(255, 255, 255), outline=CHARCOAL, width=2)
        draw.text((x + 35, y + 27), f"OPT {meta['num']}", font=f_mono, fill=CHARCOAL)
        if meta.get("graphic_only"):
            c_tag = "GRAPHIC · 2-COL"
            c_bg = (17, 174, 237)
            pill_w = 176
        else:
            c_tag = "1-COL · $439" if meta["colors_count"] == 1 else "2-COL · $543"
            c_bg = (17, 174, 237) if meta["colors_count"] == 1 else CREAM
            pill_w = 142
        draw.rounded_rectangle([x + CW - pill_w - 22, y + 22, x + CW - 22, y + 50], radius=14, fill=c_bg, outline=CHARCOAL, width=2)
        draw.text((x + CW - pill_w - 8, y + 27), c_tag, font=f_mono, fill=CHARCOAL)
        by = y + stage_h + 12
        draw.text((x + 20, by), meta["name"], font=f_card_t, fill=CHARCOAL)
        draw.text((x + 20, by + 35), meta["pairing"], font=f_mono, fill=TAO_INK)
        sx, sy = x + 20, by + 64
        for sw_name, sw_hex in meta["swatches"]:
            short_name = sw_name.split(" (")[0]
            draw.ellipse([sx, sy + 2, sx + 15, sy + 17], fill=hex_to_rgb(sw_hex), outline=CHARCOAL, width=1)
            draw.text((sx + 21, sy), short_name, font=f_sm, fill=MUTED)
            sx += int(draw.textlength(short_name, font=f_sm)) + 36
    return grid


def build_opt19_derivatives_grid(
    cards_batch5: list[tuple[dict, Image.Image, Image.Image]],
    title: str = "Batch 5 · Eight Option 19 Mountain & Tree Derivatives (23–30)",
    subtitle: str = "Locked Option 19 Placement (Sun, Cloud, Moose, Glider, Front Lockup & Swapped Ribbon)  ·  Back View + Full 9.5\" Flat Wrap",
    cols: int = 4,
) -> Image.Image:
    """Dedicated 8-up contact sheet showing 3D Back View (Handle Left) + full flat-wrap strip on every card."""
    n = len(cards_batch5)
    rows = math.ceil(n / cols)
    PAD_X, PAD_Y, GAP_X, GAP_Y = 56, 34, 28, 28
    HDR = 154
    CW = 560
    STAGE_H = 420
    FLAT_W = CW - 28
    FLAT_H = int(round(FLAT_W * (144.0 / 684.0)))  # Exact 9.5:2.0 aspect ratio (~112 px)
    CH = STAGE_H + FLAT_H + 132
    W = 2 * PAD_X + cols * CW + (cols - 1) * GAP_X
    H = HDR + 2 * PAD_Y + rows * CH + (rows - 1) * GAP_Y

    BG_SKY = (226, 242, 253)
    CREAM = (242, 239, 233)
    CHARCOAL = (18, 17, 16)
    TAO_INK = (9, 116, 163)
    MUTED = (67, 76, 86)
    STUDIO_BG = (236, 241, 247)

    grid = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(grid)
    f_eye = load_font("DMMono-Medium.ttf", 20)
    f_h1 = load_font("Outfit-ExtraBold.ttf", 48)
    f_sub = load_font("Outfit-Medium.ttf", 22)
    f_card_t = load_font("Outfit-ExtraBold.ttf", 24)
    f_mono = load_font("DMMono-Medium.ttf", 14)
    f_sm = load_font("DMMono-Regular.ttf", 13)

    draw.rectangle([0, 0, W, HDR], fill=BG_SKY)
    draw.line([(0, HDR), (W, HDR)], fill=CHARCOAL, width=3)
    draw.rectangle([56, 34, 88, 38], fill=TAO_INK)
    draw.text((100, 24), "BOOSTAO MERCH  ·  4IMPRINT #C141681 MONACO CERAMIC MUG (16 OZ)", font=f_eye, fill=TAO_INK)
    draw.text((56, 56), title, font=f_h1, fill=CHARCOAL)
    draw.text((56, 112), subtitle, font=f_sub, fill=MUTED)

    for idx, (meta, back_im, flat_im) in enumerate(cards_batch5):
        r, c = idx // cols, idx % cols
        row_items = min(cols, n - r * cols)
        row_offset = ((cols - row_items) * (CW + GAP_X)) // 2
        x = PAD_X + row_offset + c * (CW + GAP_X)
        y = HDR + PAD_Y + r * (CH + GAP_Y)

        draw.rounded_rectangle([x, y, x + CW, y + CH], radius=16, fill=(255, 255, 255), outline=CHARCOAL, width=3)
        draw.rounded_rectangle([x + 12, y + 12, x + CW - 12, y + STAGE_H], radius=12, fill=STUDIO_BG)

        # Back view 3D mug (showcases mountains, trees, cloud, winter sun & moose!)
        cropped = back_im.crop((60, 130, 964, 865))
        scale = min((CW - 36) / cropped.width, (STAGE_H - 22) / cropped.height)
        nw, nh = int(cropped.width * scale), int(cropped.height * scale)
        grid.paste(cropped.resize((nw, nh), Image.Resampling.LANCZOS), (x + (CW - nw) // 2, y + 12 + (STAGE_H - 12 - nh) // 2))

        draw.rounded_rectangle([x + 22, y + 22, x + 122, y + 48], radius=13, fill=(255, 255, 255), outline=CHARCOAL, width=2)
        draw.text((x + 34, y + 27), f"OPT {meta['num']}", font=f_mono, fill=CHARCOAL)
        pill_w = 174
        draw.rounded_rectangle([x + CW - pill_w - 22, y + 22, x + CW - 22, y + 48], radius=13, fill=(17, 174, 237), outline=CHARCOAL, width=2)
        draw.text((x + CW - pill_w - 10, y + 27), "OPT 19 · BACK VIEW", font=f_mono, fill=CHARCOAL)

        # Full flat-wrap strip directly underneath the 3D mug
        fy = y + STAGE_H + 10
        fx = x + 14
        draw.rectangle([fx - 1, fy - 1, fx + FLAT_W + 1, fy + FLAT_H + 1], fill=(255, 255, 255), outline=(190, 202, 214), width=2)
        flat_res = flat_im.resize((FLAT_W, FLAT_H), Image.Resampling.LANCZOS)
        grid.paste(flat_res, (fx, fy), flat_res)

        by = fy + FLAT_H + 12
        draw.text((x + 20, by), meta["name"], font=f_card_t, fill=CHARCOAL)
        draw.text((x + 20, by + 32), meta["pairing"], font=f_mono, fill=TAO_INK)
        sx, sy = x + 20, by + 58
        for sw_name, sw_hex in meta["swatches"]:
            short_name = sw_name.split(" (")[0]
            draw.ellipse([sx, sy + 2, sx + 14, sy + 16], fill=hex_to_rgb(sw_hex), outline=CHARCOAL, width=1)
            draw.text((sx + 20, sy), short_name, font=f_sm, fill=MUTED)
            sx += int(draw.textlength(short_name, font=f_sm)) + 34
    return grid


def save_web_webp(im: Image.Image, dest: Path, max_w: int, quality: int = 84) -> None:
    if im.width > max_w:
        nh = int(im.height * (max_w / im.width))
        im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
    im.save(dest, format="WEBP", quality=quality, method=6)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Boostao mug print files, mockups, and web previews.")
    parser.add_argument("--web-only", action="store_true", help="Only refresh lightweight merch/mugs/web/*.webp from existing renders if available.")
    parser.add_argument("--only", type=str, default="", help="Comma-separated option numbers to rebuild (e.g. 23,24,25); others load existing renders for overviews.")
    args = parser.parse_args()
    only_nums = {s.strip().zfill(2) for s in args.only.split(",") if s.strip()} if args.only else set()

    ensure_fonts()
    for d in (ART_DIR, MOCKUPS_DIR, PROOFS_DIR, WEB_DIR, FLAT_DIR):
        d.mkdir(parents=True, exist_ok=True)

    env = fc_env()
    blank_rgb = np.array(Image.open(BLANK_MUG).convert("RGB"))
    fronts_for_grid = []
    batch5_cards = []

    for meta in OPTIONS_META:
        slug = meta["slug"]
        svg_path = ART_DIR / f"{slug}.svg"
        raw_pdf = CACHE_DIR / f"{slug}_raw.pdf"
        out_pdf = ART_DIR / f"{slug}.pdf"
        flat_png = FLAT_DIR / f"{slug}.png"
        front_path = MOCKUPS_DIR / f"{slug}-front.png"
        back_path = MOCKUPS_DIR / f"{slug}-back.png"
        card_path = PROOFS_DIR / f"{slug}-proof-card.png"

        rebuild_this = (not only_nums) or (meta["num"] in only_nums) or (not (flat_png.exists() and front_path.exists() and back_path.exists() and card_path.exists()))

        # 1) Generate print-ready vector SVG + outlined PDF + 300DPI PNG
        if rebuild_this and not (args.web_only and flat_png.exists()):
            svg_path.write_text(meta["builder"](), encoding="utf-8")
            subprocess.run(["rsvg-convert", "-d", "300", "-p", "300", "-f", "png", "-o", str(flat_png), str(svg_path)], env=env, check=True)
            subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(raw_pdf), str(svg_path)], env=env, check=True)
            subprocess.run(["gs", "-q", "-o", str(out_pdf), "-sDEVICE=pdfwrite", "-dNoOutputFonts", str(raw_pdf)], env=env, check=True)

        flat_im = Image.open(flat_png).convert("RGBA")

        # 2) Render 3D cylindrical studio mockups & full proof plate
        if (not rebuild_this or args.web_only) and front_path.exists() and back_path.exists() and card_path.exists():
            front_im = Image.open(front_path).convert("RGB")
            back_im = Image.open(back_path).convert("RGB")
            card_im = Image.open(card_path).convert("RGB")
        else:
            flat_arr = np.array(flat_im, dtype=np.float32)
            front_im = render_mug_angle(blank_rgb, flat_arr, flip_handle_left=False)
            back_im = render_mug_angle(blank_rgb, flat_arr, flip_handle_left=True)
            front_im.save(front_path, optimize=True)
            back_im.save(back_path, optimize=True)
            card_im = build_presentation_card(meta, front_im, back_im, flat_im)
            card_im.save(card_path, optimize=True)

        # 3) Export lightweight WebP previews for boostao.ca/merch/mugs/
        if rebuild_this or args.web_only or not (WEB_DIR / f"{slug}-proof.webp").exists():
            save_web_webp(front_im.crop((52, 120, 972, 870)), WEB_DIR / f"{slug}-front.webp", max_w=860, quality=84)
            save_web_webp(back_im.crop((52, 120, 972, 870)), WEB_DIR / f"{slug}-back.webp", max_w=860, quality=84)
            save_web_webp(card_im, WEB_DIR / f"{slug}-proof.webp", max_w=1440, quality=84)

            # Flat wrap preview on crisp white strip
            flat_bg = Image.new("RGB", flat_im.size, (255, 255, 255))
            flat_bg.paste(flat_im, (0, 0), flat_im)
            save_web_webp(flat_bg, WEB_DIR / f"{slug}-flat.webp", max_w=1425, quality=88)

        # Use Back View in master grid for Batch 5 derivatives so each mountain/tree style is immediately visible
        fronts_for_grid.append((meta, back_im if meta.get("batch") == 5 else front_im))
        if meta.get("batch") == 5:
            batch5_cards.append((meta, back_im, flat_im))
        if rebuild_this:
            print(f"Built: {slug}")

    # Master overview of all options
    grid_all_path = PROOFS_DIR / "all-options-overview.png"
    grid_all = build_overview_grid(
        fronts_for_grid,
        title=f"{len(fronts_for_grid)} Print-Ready Boostao Mug Concepts",
        subtitle="Matte White / Gloss Sky Blue  ·  48 Qty  ·  Batches 1–5 (Original, Graphic, Mashups, Moose & Opt 19 Derivatives)",
        cols=4,
    )
    grid_all.save(grid_all_path, optimize=True)
    save_web_webp(grid_all, WEB_DIR / "all-options-overview.webp", max_w=1800, quality=84)

    # Dedicated Batch 2 Graphic Editions overview (Options 07–11)
    graphic_b2 = [(m, im) for m, im in fronts_for_grid if m.get("graphic_only") and m.get("batch", 2) == 2]
    grid_gfx_path = PROOFS_DIR / "graphic-editions-overview.png"
    grid_gfx = build_overview_grid(
        graphic_b2,
        title="Batch 2 · Five Graphic-First 2-Colour Editions",
        subtitle="Options 07–11  ·  Brand Text ('Boostao') Only  ·  48 Qty · $543.28 CAD ($11.32/mug)",
        cols=3,
    )
    grid_gfx.save(grid_gfx_path, optimize=True)
    save_web_webp(grid_gfx, WEB_DIR / "graphic-editions-overview.webp", max_w=1680, quality=84)

    # Dedicated Batch 3 Team Mashup Editions overview (Options 12–17 — Nic & Bruno feedback!)
    batch3_fronts = [(m, im) for m, im in fronts_for_grid if m.get("batch") == 3]
    grid_b3_path = PROOFS_DIR / "team-mashups-overview.png"
    grid_b3 = build_overview_grid(
        batch3_fronts,
        title="Batch 3 · Six Team Mashup Editions (Options 12–17)",
        subtitle="Built from Nic & Bruno's Picks  ·  Paper Plane, Thick Signal Band, 5 Rooms, Pattern & Circuit  ·  Brand Text Only · 2-Colour",
        cols=3,
    )
    grid_b3.save(grid_b3_path, optimize=True)
    save_web_webp(grid_b3, WEB_DIR / "team-mashups-overview.webp", max_w=1680, quality=84)

    # Dedicated Batch 4 Alpine Ribbon Swap & Moose Easter Eggs overview (Options 18–22)
    batch4_fronts = [(m, im) for m, im in fronts_for_grid if m.get("batch") == 4]
    grid_b4_path = PROOFS_DIR / "alpine-moose-overview.png"
    grid_b4 = build_overview_grid(
        batch4_fronts,
        title="Batch 4 · Alpine Swapped Ribbon & Québec Moose Editions (18–22)",
        subtitle="Option 15 Swapped (Thick Sky Blue Bar + Thin Navy Base)  ·  + 4 Subtle Québec Moose Forest Easter Eggs · 2-Colour",
        cols=3,
    )
    grid_b4.save(grid_b4_path, optimize=True)
    save_web_webp(grid_b4, WEB_DIR / "alpine-moose-overview.webp", max_w=1680, quality=84)

    # Dedicated Batch 5 Option 19 Mountain & Tree Derivatives 8-up overview (Options 23–30)
    grid_b5_path = PROOFS_DIR / "opt19-derivatives-overview.png"
    grid_b5 = build_opt19_derivatives_grid(
        batch5_cards,
        title="Batch 5 · Eight Option 19 Mountain & Tree Derivatives (23–30)",
        subtitle="Locked Option 19 Placement (Sun, Cloud, Moose, Glider, Front Lockup & Swapped Ribbon)  ·  Back View + Full 9.5\" Flat Wrap",
        cols=4,
    )
    grid_b5.save(grid_b5_path, optimize=True)
    save_web_webp(grid_b5, WEB_DIR / "opt19-derivatives-overview.webp", max_w=1800, quality=85)
    print("Done! Print files in merch/mugs/art/ (gitignored); lightweight web assets in merch/mugs/web/.")


if __name__ == "__main__":
    main()

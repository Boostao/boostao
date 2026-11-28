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
        "pairing": "Pairing 01/02 · Telemetry UI", "colors_count": 2,
        "cost_total": "$543.28 CAD", "cost_unit": "$11.32 / mug all-in",
        "swatches": [("Black (Standard)", "#121110"), ("Process Blue (Tao Blue)", "#0093D9")],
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


def build_overview_grid(cards_front: list[tuple[dict, Image.Image]]) -> Image.Image:
    W, H = 2100, 1520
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
    f_card_t = load_font("Outfit-ExtraBold.ttf", 28)
    f_mono = load_font("DMMono-Medium.ttf", 16)
    f_sm = load_font("DMMono-Regular.ttf", 15)

    HDR = 154
    draw.rectangle([0, 0, W, HDR], fill=BG_SKY)
    draw.line([(0, HDR), (W, HDR)], fill=CHARCOAL, width=3)
    draw.rectangle([56, 34, 88, 38], fill=TAO_INK)
    draw.text((100, 24), "BOOSTAO MERCH  ·  4IMPRINT #C141681 MONACO CERAMIC MUG (16 OZ)", font=f_eye, fill=TAO_INK)
    draw.text((56, 56), "Six Print-Ready Mug Concepts", font=f_h1, fill=CHARCOAL)
    draw.text((56, 112), "Matte White Exterior / Gloss Sky Blue Interior  ·  48 Qty  ·  1-Colour ($438.92) & 2-Colour ($543.28) Wrap Options", font=f_sub, fill=MUTED)

    COLS, ROWS = 3, 2
    PAD_X, PAD_Y, GAP_X, GAP_Y = 56, 34, 30, 30
    CW = (W - 2 * PAD_X - (COLS - 1) * GAP_X) // COLS
    CH = (H - HDR - 2 * PAD_Y - (ROWS - 1) * GAP_Y) // ROWS

    for idx, (meta, front_im) in enumerate(cards_front):
        r, c = idx // COLS, idx % COLS
        x = PAD_X + c * (CW + GAP_X)
        y = HDR + PAD_Y + r * (CH + GAP_Y)
        draw.rounded_rectangle([x, y, x + CW, y + CH], radius=16, fill=(255, 255, 255), outline=CHARCOAL, width=3)
        stage_h = CH - 134
        draw.rounded_rectangle([x + 12, y + 12, x + CW - 12, y + stage_h], radius=12, fill=STUDIO_BG)
        cropped = front_im.crop((60, 130, 964, 865))
        scale = min((CW - 40) / cropped.width, (stage_h - 20) / cropped.height)
        nw, nh = int(cropped.width * scale), int(cropped.height * scale)
        grid.paste(cropped.resize((nw, nh), Image.Resampling.LANCZOS), (x + (CW - nw) // 2, y + 12 + (stage_h - 12 - nh) // 2))
        draw.rounded_rectangle([x + 24, y + 24, x + 132, y + 54], radius=15, fill=(255, 255, 255), outline=CHARCOAL, width=2)
        draw.text((x + 38, y + 29), f"OPT {meta['num']}", font=f_mono, fill=CHARCOAL)
        c_tag = "1-COL · $439" if meta["colors_count"] == 1 else "2-COL · $543"
        c_bg = (17, 174, 237) if meta["colors_count"] == 1 else CREAM
        draw.rounded_rectangle([x + CW - 166, y + 24, x + CW - 24, y + 54], radius=15, fill=c_bg, outline=CHARCOAL, width=2)
        draw.text((x + CW - 152, y + 29), c_tag, font=f_mono, fill=CHARCOAL)
        by = y + stage_h + 14
        draw.text((x + 22, by), meta["name"], font=f_card_t, fill=CHARCOAL)
        draw.text((x + 22, by + 38), meta["pairing"], font=f_mono, fill=TAO_INK)
        sx, sy = x + 22, by + 68
        for sw_name, sw_hex in meta["swatches"]:
            short_name = sw_name.split(" (")[0]
            draw.ellipse([sx, sy + 2, sx + 16, sy + 18], fill=hex_to_rgb(sw_hex), outline=CHARCOAL, width=1)
            draw.text((sx + 22, sy), short_name, font=f_sm, fill=MUTED)
            sx += int(draw.textlength(short_name, font=f_sm)) + 42
    return grid


def save_web_webp(im: Image.Image, dest: Path, max_w: int, quality: int = 84) -> None:
    if im.width > max_w:
        nh = int(im.height * (max_w / im.width))
        im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
    im.save(dest, format="WEBP", quality=quality, method=6)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Boostao mug print files, mockups, and web previews.")
    parser.add_argument("--web-only", action="store_true", help="Only refresh lightweight merch/mugs/web/*.webp from existing renders if available.")
    args = parser.parse_args()

    ensure_fonts()
    for d in (ART_DIR, MOCKUPS_DIR, PROOFS_DIR, WEB_DIR, FLAT_DIR):
        d.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["FONTCONFIG_FILE"] = str(FONTS_CONF)
    blank_rgb = np.array(Image.open(BLANK_MUG).convert("RGB"))
    fronts_for_grid = []

    for meta in OPTIONS_META:
        slug = meta["slug"]
        svg_path = ART_DIR / f"{slug}.svg"
        raw_pdf = CACHE_DIR / f"{slug}_raw.pdf"
        out_pdf = ART_DIR / f"{slug}.pdf"
        flat_png = FLAT_DIR / f"{slug}.png"

        # 1) Generate print-ready vector SVG + outlined PDF + 300DPI PNG
        if not (args.web_only and flat_png.exists()):
            svg_path.write_text(meta["builder"](), encoding="utf-8")
            subprocess.run(["rsvg-convert", "-d", "300", "-p", "300", "-f", "png", "-o", str(flat_png), str(svg_path)], env=env, check=True)
            subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(raw_pdf), str(svg_path)], env=env, check=True)
            subprocess.run(["gs", "-q", "-o", str(out_pdf), "-sDEVICE=pdfwrite", "-dNoOutputFonts", str(raw_pdf)], env=env, check=True)

        flat_im = Image.open(flat_png).convert("RGBA")
        front_path = MOCKUPS_DIR / f"{slug}-front.png"
        back_path = MOCKUPS_DIR / f"{slug}-back.png"
        card_path = PROOFS_DIR / f"{slug}-proof-card.png"

        # 2) Render 3D cylindrical studio mockups & full proof plate
        if args.web_only and front_path.exists() and back_path.exists() and card_path.exists():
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
        save_web_webp(front_im.crop((52, 120, 972, 870)), WEB_DIR / f"{slug}-front.webp", max_w=860, quality=84)
        save_web_webp(back_im.crop((52, 120, 972, 870)), WEB_DIR / f"{slug}-back.webp", max_w=860, quality=84)
        save_web_webp(card_im, WEB_DIR / f"{slug}-proof.webp", max_w=1440, quality=84)

        # Flat wrap preview on crisp white strip
        flat_bg = Image.new("RGB", flat_im.size, (255, 255, 255))
        flat_bg.paste(flat_im, (0, 0), flat_im)
        save_web_webp(flat_bg, WEB_DIR / f"{slug}-flat.webp", max_w=1425, quality=88)

        fronts_for_grid.append((meta, front_im))
        print(f"Built: {slug}")

    grid_path = PROOFS_DIR / "all-6-options-overview.png"
    if args.web_only and grid_path.exists():
        grid_im = Image.open(grid_path).convert("RGB")
    else:
        grid_im = build_overview_grid(fronts_for_grid)
        grid_im.save(grid_path, optimize=True)
    save_web_webp(grid_im, WEB_DIR / "all-6-options-overview.webp", max_w=1600, quality=84)
    print("Done! Print files in merch/mugs/art/ (gitignored); lightweight web assets in merch/mugs/web/.")


if __name__ == "__main__":
    main()

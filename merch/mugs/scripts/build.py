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
        "pairing": "Pairing 02/04 · Studio Pattern", "colors_count": 2, "graphic_only": True,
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

    # Master overview of all 11 options
    grid_all_path = PROOFS_DIR / "all-options-overview.png"
    grid_all = build_overview_grid(
        fronts_for_grid,
        title="Eleven Print-Ready Mug Concepts",
        subtitle="Matte White / Gloss Sky Blue  ·  48 Qty  ·  Original 6 + 5 Graphic-First 2-Colour Editions (Options 07–11)",
        cols=4,
    )
    grid_all.save(grid_all_path, optimize=True)
    save_web_webp(grid_all, WEB_DIR / "all-options-overview.webp", max_w=1800, quality=84)

    # Dedicated 5-option Graphic Editions overview (Options 07–11, Brand Text Only, 2-Colour)
    graphic_fronts = [(m, im) for m, im in fronts_for_grid if m.get("graphic_only")]
    grid_gfx_path = PROOFS_DIR / "graphic-editions-overview.png"
    grid_gfx = build_overview_grid(
        graphic_fronts,
        title="Five Graphic-First 2-Colour Mug Editions",
        subtitle="Options 07–11  ·  Brand Text ('Boostao') Only  ·  Pure Graphic Design  ·  48 Qty · $543.28 CAD ($11.32/mug)",
        cols=3,
    )
    grid_gfx.save(grid_gfx_path, optimize=True)
    save_web_webp(grid_gfx, WEB_DIR / "graphic-editions-overview.webp", max_w=1680, quality=84)
    print("Done! Print files in merch/mugs/art/ (gitignored); lightweight web assets in merch/mugs/web/.")


if __name__ == "__main__":
    main()

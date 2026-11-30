#!/usr/bin/env python3
"""
Boostao Digital Studio — Visual Companion Asset Packs Builder.

Generates all 4 visual companion packs with 100% Boostao Brand Invariant enforcement:
  1. Slack / Teams / Discord Reaction & Sticker Pack (12 crisp 512x512 PNG + clean SVG in studio/stickers/)
  2. Social & Dev Profile Kit (5 themes x 4 formats = 20 PNGs + 20 WebP previews)
  3. Video Call Backdrops (6 curated scenes x 1080p/4K x standard/mirrored = 24 PNGs + 6 WebP previews)
  4. Printable Studio Art Posters (4 gallery editions x 18x24 & A3 300-DPI PNG + 0-font PDFs + 4 WebP previews)

Usage:
  python3 studio/scripts/build_visual_packs.py --stickers --social
  python3 studio/scripts/build_visual_packs.py --backdrops --posters
  python3 studio/scripts/build_visual_packs.py --all
"""
from __future__ import annotations

import argparse
import concurrent.futures
import html
import json
import math
import os
import subprocess
import tempfile
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from atmosphere import (
    add_aurora_curtains,
    add_mist_band,
    add_radial_glow,
    add_vignette_and_grain,
    composite_rgba,
    make_fluted_vault,
    make_sky_gradient,
    render_svg_rgba,
    soft_blur_depth,
)
from palette import (
    BLUEPRINT,
    BLUEPRINT_HEAD,
    BLUEPRINT_MID,
    CACHE_DIR,
    CHARCOAL,
    CREAM,
    CREAM_DEEP,
    FONTS_DIR,
    GLOW,
    GLOW_ICE,
    MOOSE_LOOKING_UP,
    MUTED_LIGHT,
    OUT_DIR,
    PROOFS_DIR,
    SKY,
    SLATE_300,
    SLATE_700,
    SLATE_800,
    STUDIO_DIR,
    TAO_BLUE,
    TAO_BODY,
    TAO_DEEP,
    TAO_HOVER,
    TAO_INK,
    TAO_PALE,
    THEME_ORDER,
    THEMES,
    VAULT,
    WEB_DIR,
    WHITE,
    WOOD_LIT,
    WOOD_SHADOW,
    _line_intersect,
    _move_toward,
    _offset_line,
    boostao_lockup,
    boostao_wordmark,
    corner_brackets,
    ensure_fonts,
    fc_env,
    measure_wordmark,
    mix_hex,
    moose_svg,
    paper_plane_outline,
    paper_plane_solid,
    pine_tree,
    room_icon,
    tao_filled,
    tao_outline,
    tao_visual_bounds,
    validate_tao_invariant,
)
from worlds import WORLDS_BY_ID

STICKERS_DIR = STUDIO_DIR / "stickers"
COMPANIONS_WEB_DIR = WEB_DIR / "companions"


def _assert_tao_body(body_hex: str) -> None:
    if body_hex.upper() not in (TAO_BLUE, CHARCOAL):
        raise ValueError(f"Brand invariant violation: solid Tao body must be {TAO_BLUE} or {CHARCOAL}, got {body_hex}")


def _svg_wrap(w: float, h: float, inner: str, defs: str = "", unit: str = "") -> str:
    d = f"<defs>\n{defs}\n</defs>\n" if defs else ""
    w_attr = f"{w:g}{unit}" if unit else f"{int(round(w))}"
    h_attr = f"{h:g}{unit}" if unit else f"{int(round(h))}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_attr}" height="{h_attr}" '
        f'viewBox="0 0 {w:g} {h:g}">\n{d}{inner}\n</svg>\n'
    )


def _pil_font(fname: str, size: int) -> ImageFont.FreeTypeFont:
    ensure_fonts()
    return ImageFont.truetype(str(FONTS_DIR / fname), size)


def _save_webp(im: Image.Image, dst: Path, width: int, height: int | None = None, quality: int = 86) -> int:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if height is None:
        height = max(1, int(round(width * (im.height / float(im.width)))))
    prev = im.resize((width, height), Image.Resampling.LANCZOS)
    prev.save(dst, format="WEBP", quality=quality, method=5)
    return dst.stat().st_size


# ===========================================================================
# PACK 1: SLACK / TEAMS / DISCORD REACTION & STICKER PACK (12 STICKERS)
# ===========================================================================

STICKER_META: list[dict] = [
    {
        "id": "tao-blue",
        "name_en": "Tao Blue",
        "name_fr": "Tao Bleu",
        "code": ":tao:",
        "desc_en": "Canonical Tao mark in signature Tao Blue (#11AEED).",
        "desc_fr": "Marque Tao officielle en Bleu Tao (#11AEED).",
    },
    {
        "id": "tao-charcoal",
        "name_en": "Tao Charcoal",
        "name_fr": "Tao Charbon",
        "code": ":tao-dark:",
        "desc_en": "Canonical Charcoal Tao (#121110) with die-cut Cream vinyl border for dark & light chat.",
        "desc_fr": "Tao Charbon (#121110) avec bordure vinyle Crème lisible en mode clair ou sombre.",
    },
    {
        "id": "tao-blueprint",
        "name_en": "Tao Blueprint",
        "name_fr": "Tao Bleu Plan",
        "code": ":tao-blueprint:",
        "desc_en": "Architectural Blueprint CAD badge with glowing outline Tao.",
        "desc_fr": "Écusson CAD Bleu Plan avec Tao filaire lumineux.",
    },
    {
        "id": "tao-spark",
        "name_en": "Tao Spark",
        "name_fr": "Tao Étincelle",
        "code": ":tao-spark:",
        "desc_en": "Tao Blue with electric cyan AI insight sparks — ideal for eureka moments.",
        "desc_fr": "Tao Bleu couronné d'étincelles cyan IA — parfait pour les idées brillantes.",
    },
    {
        "id": "paper-glider",
        "name_en": "Paper Glider",
        "name_fr": "Planeur Papier",
        "code": ":boostao-ship:",
        "desc_en": "Zero-bleed Boostao origami glider ascending on a crisp launch arc.",
        "desc_fr": "Planeur en origami Boostao en pleine ascension — idéal pour célébrer un lancement.",
    },
    {
        "id": "laurentian-moose",
        "name_en": "Laurentian Moose",
        "name_fr": "Orignal Laurentien",
        "code": ":moose:",
        "desc_en": "Parks-Québec geometric moose badge gazing up at the winter sun.",
        "desc_fr": "Orignal géométrique québécois contemplant le soleil d'hiver.",
    },
    {
        "id": "alpine-peak",
        "name_en": "Alpine Peak",
        "name_fr": "Sommet Alpin",
        "code": ":alpine:",
        "desc_en": "Faceted twin Laurentian mountain crest with Tao Blue snow shadow.",
        "desc_fr": "Crête alpine laurentienne facettée avec ombrage de neige Bleu Tao.",
    },
    {
        "id": "laurentian-spruce",
        "name_en": "Laurentian Spruce",
        "name_fr": "Épinette Boréale",
        "code": ":spruce:",
        "desc_en": "Boreal conifer trio rooted on a frost-lined woodland crest.",
        "desc_fr": "Trio d'épinettes boréales sur une crête nordique givrée.",
    },
    {
        "id": "workshop-mug",
        "name_en": "Workshop Mug",
        "name_fr": "Tasse d'Atelier",
        "code": ":coffee-break:",
        "desc_en": "Boostao Lounge ceramic mug stamped with a tiny Tao crest & curling steam.",
        "desc_fr": "Tasse en céramique de l'Atelier avec mini écusson Tao et vapeur.",
    },
    {
        "id": "validate-check",
        "name_en": "Validate Check",
        "name_fr": "Validation OK",
        "code": ":validated:",
        "desc_en": "Precision inspection lens with verified checkmark for QA approvals.",
        "desc_fr": "Loupe d'inspection avec crochet de validation pour les revues qualité.",
    },
    {
        "id": "connect-hub",
        "name_en": "Connect Hub",
        "name_fr": "Nœud Connect",
        "code": ":connect:",
        "desc_en": "Symmetrical 4-node AI signal hub badge from the Boostao Connect room.",
        "desc_fr": "Nœud de signal IA à 4 branches issu de la salle Connect.",
    },
    {
        "id": "boostao-pill",
        "name_en": "Boostao Pill",
        "name_fr": "Pastille Boostao",
        "code": ":boostao:",
        "desc_en": "Midnight capsule pill with canonical Tao Blue & Outfit ExtraBold wordmark.",
        "desc_fr": "Pastille Minuit avec Tao Bleu officiel et typographie Outfit ExtraBold.",
    },
]


def _diecut_tao_underlay(x: float, y: float, size: float, rim_col: str, rim_w_local: float = 2.6) -> str:
    """Clean die-cut vinyl outer border strictly underneath untouched canonical Tao."""
    s = size / 24.0
    return (
        f'<g transform="translate({x:.2f},{y:.2f}) scale({s:.5f})">'
        f'<path d="{TAO_BODY}" fill="{rim_col}" stroke="{rim_col}" '
        f'stroke-width="{rim_w_local:.2f}" stroke-linejoin="round"/>'
        f"</g>"
    )


def _spark_4pt(cx: float, cy: float, r_outer: float, r_inner: float, fill: str) -> str:
    pts = []
    for k in range(8):
        ang = k * math.pi / 4.0 - math.pi / 2.0
        r = r_outer if k % 2 == 0 else r_inner
        pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def build_sticker_svg(sid: str) -> str:
    """Return crisp standalone 512x512 SVG for a Boostao companion sticker."""
    W = 512.0

    if sid == "tao-blue":
        _assert_tao_body(TAO_BLUE)
        sz = 446.0
        x = (W - sz) * 0.5
        y = (W - sz) * 0.5
        inner = tao_filled(x, y, sz, TAO_BLUE, WHITE)
        return _svg_wrap(W, W, inner)

    if sid == "tao-charcoal":
        _assert_tao_body(CHARCOAL)
        sz = 416.0
        x = (W - sz) * 0.5
        y = (W - sz) * 0.5
        # Crisp Cream die-cut vinyl halo underneath canonical Charcoal Tao so it pops on dark & light chat!
        inner = "\n".join([
            _diecut_tao_underlay(x, y, sz, "#CBD4DC", rim_w_local=2.85),
            _diecut_tao_underlay(x, y, sz, CREAM, rim_w_local=2.35),
            tao_filled(x, y, sz, CHARCOAL, WHITE),
        ])
        return _svg_wrap(W, W, inner)

    if sid == "tao-blueprint":
        # Rounded architectural Blueprint CAD tile + subtle drafting grid + glowing outline Tao
        pad = 28.0
        bx, by, bw = pad, pad, W - 2 * pad
        grid = []
        step = 38.0
        for k in range(1, 12):
            pos = pad + k * step
            if pos < W - pad:
                grid.append(f'<line x1="{pos:.1f}" y1="{pad:.1f}" x2="{pos:.1f}" y2="{W - pad:.1f}" stroke="{GLOW}" stroke-width="1.2" opacity="0.12"/>')
                grid.append(f'<line x1="{pad:.1f}" y1="{pos:.1f}" x2="{W - pad:.1f}" y2="{pos:.1f}" stroke="{GLOW}" stroke-width="1.2" opacity="0.12"/>')
        defs = (
            f'<clipPath id="bp-clip"><rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bw:.1f}" rx="108"/></clipPath>\n'
            f'<radialGradient id="bp-glow" cx="50%" cy="46%" r="55%">'
            f'<stop offset="0%" stop-color="#11AEED" stop-opacity="0.34"/>'
            f'<stop offset="100%" stop-color="{BLUEPRINT}" stop-opacity="0"/>'
            f'</radialGradient>'
        )
        tao_sz = 324.0
        tx = (W - tao_sz) * 0.5
        ty = (W - tao_sz) * 0.5 + 4.0
        inner = "\n".join([
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bw:.1f}" rx="108" fill="{BLUEPRINT}"/>',
            f'<g clip-path="url(#bp-clip)">',
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bw:.1f}" fill="url(#bp-glow)"/>',
            *grid,
            f'<circle cx="256" cy="256" r="172" fill="none" stroke="{GLOW}" stroke-width="1.8" stroke-dasharray="7,7" opacity="0.32"/>',
            f'<circle cx="256" cy="256" r="126" fill="none" stroke="{TAO_BLUE}" stroke-width="1.6" opacity="0.28"/>',
            "</g>",
            corner_brackets(72, 72, W - 144, W - 144, length=30, stroke_col=GLOW, stroke_w=3.2, opacity=0.68),
            # Outer soft glow stroke + razor-sharp canonical outline Tao
            f'<g opacity="0.36">{tao_outline(tx, ty, tao_sz, TAO_BLUE, stroke_w=2.45)}</g>',
            tao_outline(tx, ty, tao_sz, GLOW_ICE, stroke_w=1.45),
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bw:.1f}" rx="108" fill="none" stroke="{GLOW}" stroke-width="5.0" opacity="0.82"/>',
        ])
        return _svg_wrap(W, W, inner, defs=defs)

    if sid == "tao-spark":
        _assert_tao_body(TAO_BLUE)
        sz = 368.0
        tx = (W - sz) * 0.5 - 12.0
        ty = (W - sz) * 0.5 + 24.0
        inner = "\n".join([
            # Subtle die-cut frost ring around Tao + bright electric AI sparks around top-right!
            _diecut_tao_underlay(tx, ty, sz, GLOW_ICE, rim_w_local=1.45),
            tao_filled(tx, ty, sz, TAO_BLUE, WHITE),
            # Primary 4-point electric spark (top-right)
            _spark_4pt(402, 108, 62, 17, TAO_BLUE),
            _spark_4pt(402, 108, 40, 10, GLOW_ICE),
            # Secondary crisp spark (upper-left — dual-layer so it pops on BOTH dark & light chat!)
            _spark_4pt(106, 94, 42, 12, TAO_BLUE),
            _spark_4pt(106, 94, 24, 6.5, GLOW_ICE),
            # Accent micro-spark & signal dots
            _spark_4pt(442, 206, 30, 8.5, TAO_BLUE),
            _spark_4pt(442, 206, 16, 4.5, GLOW_ICE),
            f'<circle cx="332" cy="64" r="10" fill="{TAO_BLUE}"/>',
            f'<circle cx="458" cy="144" r="7.5" fill="{TAO_BLUE}"/>',
        ])
        return _svg_wrap(W, W, inner)

    if sid == "paper-glider":
        # Midnight-safe circular crest OR bold die-cut soaring glider with launch arc
        # Let's make a clean architectural round midnight/blueprint sky medallion? Or crisp transparent die-cut glider!
        # Transparent soaring glider with crisp white-outlined solid Tao Blue wings + luminous dashed ascent arc!
        inner = "\n".join([
            # Crisp dashed launch trajectory swooping from bottom-left up to tail
            f'<path d="M 52 440 Q 168 386 240 294" fill="none" stroke="{TAO_BLUE}" stroke-width="15" stroke-dasharray="22,20" stroke-linecap="round"/>',
            f'<path d="M 52 440 Q 168 386 240 294" fill="none" stroke="{GLOW}" stroke-width="7" stroke-dasharray="22,20" stroke-linecap="round"/>',
            f'<circle cx="52" cy="440" r="16" fill="{TAO_BLUE}" stroke="{WHITE}" stroke-width="5"/>',
            # Subtle dark-mode & light-mode crisp under-shadow + solid zero-bleed origami glider
            f'<g transform="translate(298,214) rotate(-26) scale(9.2)">'
            f'<polygon points="-16,-9.5 20,0 -11.5,10.5 -7.5,1.5" fill="{BLUEPRINT}" stroke="{WHITE}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'</g>',
            paper_plane_solid(298, 214, 9.2, -26.0, TAO_BLUE, fold_col=WHITE),
            # Small twin speed shimmer ticks
            f'<line x1="196" y1="158" x2="226" y2="144" stroke="{GLOW}" stroke-width="8" stroke-linecap="round"/>',
            f'<line x1="334" y1="322" x2="366" y2="306" stroke="{TAO_BLUE}" stroke-width="8" stroke-linecap="round"/>',
        ])
        return _svg_wrap(W, W, inner)

    if sid == "laurentian-moose":
        # Heritage Cream circular medallion with Tao Blue winter sun, distant spruce, & Parks-Québec Moose looking up!
        cx, cy, r = 256.0, 256.0, 224.0
        defs = f'<clipPath id="moose-clip"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r - 8:.1f}"/></clipPath>'
        base_y = 392.0
        inner = "\n".join([
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{CREAM}" stroke="{TAO_BLUE}" stroke-width="14"/>',
            f'<g clip-path="url(#moose-clip)">',
            # Subtle sky gradient band & Tao Blue winter sun
            f'<circle cx="348" cy="144" r="64" fill="{TAO_BLUE}"/>',
            f'<circle cx="348" cy="144" r="82" fill="none" stroke="{TAO_BLUE}" stroke-width="4" stroke-dasharray="8,10" opacity="0.45"/>',
            # Distant soft Laurentian hill
            f'<path d="M 10 {base_y:.1f} L 122 252 L 220 344 L 336 276 L 502 {base_y:.1f} Z" fill="{SKY}"/>',
            # Crisp spruce accents framing left/right
            pine_tree(104, base_y, 118, TAO_INK),
            pine_tree(410, base_y, 98, TAO_INK),
            # Hero Parks-Québec moose silhouette looking up at the winter sun!
            moose_svg(136, base_y, 206, CHARCOAL, looking_up=True),
            # Grounded snow-line base
            f'<rect x="0" y="{base_y:.1f}" width="{W:.0f}" height="{W - base_y:.0f}" fill="{CHARCOAL}"/>',
            f'<line x1="20" y1="{base_y:.1f}" x2="492" y2="{base_y:.1f}" stroke="{TAO_BLUE}" stroke-width="8"/>',
            "</g>",
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{CHARCOAL}" stroke-width="6"/>',
        ])
        return _svg_wrap(W, W, inner, defs=defs)

    if sid == "alpine-peak":
        # Rounded architectural badge housing Boostao's exact analytical faceted twin Laurentian peaks!
        pad = 32.0
        bw = W - 2 * pad
        base_y = 382.0
        # Hero peak M + Left peak L (exact analytical intersection from primitives.py)
        M_L, M_P, M_R = (158.0, base_y), (296.0, 124.0), (428.0, base_y)
        L_L, L_P, L_R_full = (74.0, base_y), (176.0, 204.0), (274.0, base_y)
        I_LM = _line_intersect(L_P, L_R_full, M_L, M_P)
        sw = 14.0
        L_stop = _move_toward(I_LM, L_P, sw * 0.30)

        inset = sw * 1.65
        bf_y = base_y - inset
        m_r_in = _offset_line(M_P, M_R, inset, side=1)
        m_l_in = _offset_line(M_L, M_P, inset, side=1)
        m_top = _line_intersect(m_l_in[0], m_l_in[1], m_r_in[0], m_r_in[1])
        m_br = _line_intersect(m_r_in[0], m_r_in[1], (0.0, bf_y), (W, bf_y))
        m_bl = (324.0, bf_y)
        m_apex = _move_toward(m_top, m_br, inset * 0.45)

        inner = "\n".join([
            f'<rect x="{pad:.1f}" y="{pad:.1f}" width="{bw:.1f}" height="{bw:.1f}" rx="108" fill="{CREAM}" stroke="{TAO_BLUE}" stroke-width="12"/>',
            # Winter sun dot
            f'<circle cx="144" cy="128" r="36" fill="{TAO_BLUE}"/>',
            # Shaded Tao Blue snow facet (uniform guaranteed breathing gap!)
            f'<polygon points="{m_apex[0]:.1f},{m_apex[1]:.1f} {m_br[0]:.1f},{m_br[1]:.1f} {m_bl[0]:.1f},{m_bl[1]:.1f}" fill="{TAO_BLUE}"/>',
            # Left secondary ridge stopping cleanly behind hero peak
            f'<path d="M {L_L[0]:.1f} {L_L[1]:.1f} L {L_P[0]:.1f} {L_P[1]:.1f} L {L_stop[0]:.1f} {L_stop[1]:.1f}" '
            f'fill="none" stroke="{CHARCOAL}" stroke-width="{sw * 0.88:.1f}" stroke-linejoin="round" stroke-linecap="butt"/>',
            # Foreground hero peak
            f'<polyline points="{M_L[0]:.1f},{M_L[1]:.1f} {M_P[0]:.1f},{M_P[1]:.1f} {M_R[0]:.1f},{M_R[1]:.1f}" '
            f'fill="none" stroke="{CHARCOAL}" stroke-width="{sw:.1f}" stroke-linejoin="round" stroke-linecap="round"/>',
            # Clean grounded horizon bar
            f'<line x1="74" y1="{base_y + 4:.1f}" x2="438" y2="{base_y + 4:.1f}" stroke="{CHARCOAL}" stroke-width="12" stroke-linecap="round"/>',
            # Crisp paper plane darting past the summit
            paper_plane_solid(398, 128, 3.0, -18.0, CHARCOAL, fold_col=TAO_BLUE),
        ])
        return _svg_wrap(W, W, inner)

    if sid == "laurentian-spruce":
        # Trio of geometric 2-tier Laurentian spruces inside a crisp Daylight Sky / Cream circular woodland crest
        cx, cy, r = 256.0, 256.0, 224.0
        defs = f'<clipPath id="spruce-clip"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r - 8:.1f}"/></clipPath>'
        base_y = 398.0
        inner = "\n".join([
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{SKY}" stroke="{BLUEPRINT}" stroke-width="12"/>',
            f'<g clip-path="url(#spruce-clip)">',
            # Soft glowing frost aura
            f'<circle cx="256" cy="214" r="144" fill="{WHITE}" opacity="0.65"/>',
            # Three crisp staggered Laurentian spruces
            pine_tree(156, base_y, 206, TAO_DEEP),
            pine_tree(358, base_y, 192, TAO_BLUE),
            pine_tree(256, base_y, 294, BLUEPRINT),
            # Curved snow drift foreground
            f'<path d="M 0 {base_y - 14:.1f} Q 256 {base_y - 46:.1f} 512 {base_y - 14:.1f} L 512 512 L 0 512 Z" fill="{BLUEPRINT}"/>',
            f'<path d="M 0 {base_y - 14:.1f} Q 256 {base_y - 46:.1f} 512 {base_y - 14:.1f}" fill="none" stroke="{TAO_BLUE}" stroke-width="9"/>',
            "</g>",
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{TAO_BLUE}" stroke-width="8"/>',
        ])
        return _svg_wrap(W, W, inner, defs=defs)

    if sid == "workshop-mug":
        _assert_tao_body(TAO_BLUE)
        # Studio Lounge ceramic mug with canonical Tao Blue crest + curling steam wisps!
        cx, cy, r = 256.0, 256.0, 224.0
        inner = "\n".join([
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{VAULT}" stroke="{TAO_BLUE}" stroke-width="12"/>',
            # Subtle warm studio lamp glow behind steam
            f'<circle cx="236" cy="186" r="110" fill="{TAO_BLUE}" opacity="0.14"/>',
            # Mug handle (right side)
            f'<path d="M 326 226 C 406 226 406 346 326 346" fill="none" stroke="{CREAM}" stroke-width="26" stroke-linecap="round"/>',
            f'<path d="M 326 226 C 406 226 406 346 326 346" fill="none" stroke="{CHARCOAL}" stroke-width="7" stroke-linecap="round"/>',
            # Ceramic Cream mug body
            f'<rect x="130" y="196" width="202" height="196" rx="28" fill="{CREAM}" stroke="{CHARCOAL}" stroke-width="10"/>',
            # Wood-tone coaster / studio shelf under mug
            f'<rect x="108" y="392" width="248" height="18" rx="9" fill="{WOOD_LIT}"/>',
            # Canonical Tao Blue crest stamped on the mug front!
            tao_filled(181, 244, 100, TAO_BLUE, WHITE),
            # Twin curling cyan steam wisps
            f'<path d="M 194 168 Q 174 134 202 104 Q 218 86 206 68" fill="none" stroke="{GLOW}" stroke-width="13" stroke-linecap="round"/>',
            f'<path d="M 268 168 Q 248 134 276 104 Q 292 86 280 68" fill="none" stroke="{TAO_BLUE}" stroke-width="13" stroke-linecap="round"/>',
        ])
        return _svg_wrap(W, W, inner)

    if sid == "validate-check":
        # Boostao Validate Room inspection lens + crisp verification checkmark badge
        cx, cy, r = 256.0, 256.0, 224.0
        inner = "\n".join([
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{BLUEPRINT}" stroke="{GLOW}" stroke-width="12"/>',
            # Subtle dashed precision dial ring
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="186" fill="none" stroke="{TAO_BLUE}" stroke-width="3.5" stroke-dasharray="10,12" opacity="0.45"/>',
            # Magnifying lens handle
            f'<line x1="304" y1="304" x2="394" y2="394" stroke="{CREAM}" stroke-width="32" stroke-linecap="round"/>',
            f'<line x1="304" y1="304" x2="394" y2="394" stroke="{TAO_BLUE}" stroke-width="12" stroke-linecap="round"/>',
            # Inspection lens glass & rim
            f'<circle cx="222" cy="222" r="118" fill="{VAULT}" stroke="{CREAM}" stroke-width="20"/>',
            f'<circle cx="222" cy="222" r="102" fill="none" stroke="{TAO_BLUE}" stroke-width="4.5" opacity="0.72"/>',
            # Bold electric Tao Blue / Glow verification checkmark
            f'<polyline points="164,224 206,266 284,178" fill="none" stroke="{TAO_BLUE}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>',
            f'<polyline points="164,224 206,266 284,178" fill="none" stroke="{GLOW_ICE}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>',
        ])
        return _svg_wrap(W, W, inner)

    if sid == "connect-hub":
        # Boostao Connect Room symmetrical 4-node AI signal hub badge
        cx, cy, r = 256.0, 256.0, 224.0
        arm = 132.0
        core_r = 46.0
        dot_r = 24.0
        inner = "\n".join([
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{VAULT}" stroke="{TAO_BLUE}" stroke-width="12"/>',
            # Orbital signal rings
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{arm:.1f}" fill="none" stroke="{GLOW}" stroke-width="3.5" stroke-dasharray="10,10" opacity="0.42"/>',
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="88" fill="none" stroke="{TAO_BLUE}" stroke-width="2.5" opacity="0.35"/>',
            # Four cardinal signal spokes
            f'<line x1="{cx - arm:.1f}" y1="{cy:.1f}" x2="{cx + arm:.1f}" y2="{cy:.1f}" stroke="{CREAM}" stroke-width="14" stroke-linecap="round"/>',
            f'<line x1="{cx:.1f}" y1="{cy - arm:.1f}" x2="{cx:.1f}" y2="{cy + arm:.1f}" stroke="{CREAM}" stroke-width="14" stroke-linecap="round"/>',
            # Outer terminal nodes
            f'<circle cx="{cx - arm:.1f}" cy="{cy:.1f}" r="{dot_r:.1f}" fill="{VAULT}" stroke="{CREAM}" stroke-width="12"/>',
            f'<circle cx="{cx + arm:.1f}" cy="{cy:.1f}" r="{dot_r:.1f}" fill="{VAULT}" stroke="{CREAM}" stroke-width="12"/>',
            f'<circle cx="{cx:.1f}" cy="{cy - arm:.1f}" r="{dot_r:.1f}" fill="{TAO_BLUE}" stroke="{GLOW_ICE}" stroke-width="8"/>',
            f'<circle cx="{cx:.1f}" cy="{cy + arm:.1f}" r="{dot_r:.1f}" fill="{TAO_BLUE}" stroke="{GLOW_ICE}" stroke-width="8"/>',
            # Glowing central AI hub core
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{core_r + 14:.1f}" fill="{TAO_BLUE}" opacity="0.28"/>',
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{core_r:.1f}" fill="{TAO_BLUE}" stroke="{WHITE}" stroke-width="8"/>',
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="14" fill="{GLOW_ICE}"/>',
        ])
        return _svg_wrap(W, W, inner)

    if sid == "boostao-pill":
        _assert_tao_body(TAO_BLUE)
        # Sleek Midnight capsule pill housing optically calibrated Tao Blue + Outfit ExtraBold "Boostao"
        pill_x, pill_y, pill_w, pill_h = 18.0, 146.0, 476.0, 220.0
        # Solve exact lockup width to center cleanly inside the capsule
        font_sz = 78.0
        tao_sz = round(font_sz * 1.16, 2)
        gap = round(font_sz * 0.24, 2)
        m = measure_wordmark("Boostao", font_sz)
        tao_ink_w = (18.76 / 24.0) * tao_sz
        lock_w = tao_ink_w + gap + m["ink_w"]
        lx = (W - lock_w) * 0.5
        # Compute vertical center including single sleek underline bar
        bh = 10.0
        top_gap = 16.0
        tao_h = (19.15 / 24.0) * tao_sz
        total_h = tao_h + top_gap + bh
        ly = pill_y + (pill_h - total_h) * 0.5 + 2.0

        lock_svg, _ = boostao_lockup(
            x=lx,
            y=ly,
            tao_size=tao_sz,
            ink_col=CREAM,
            accent_col=TAO_BLUE,
            glasses_col=WHITE,
            bar_style="single",
            font_size=font_sz,
            gap=gap,
            tao_col=TAO_BLUE,
            bar_h=bh,
        )
        inner = "\n".join([
            f'<rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="{pill_h:.1f}" rx="{pill_h * 0.5:.1f}" fill="{VAULT}" stroke="{TAO_BLUE}" stroke-width="11"/>',
            f'<rect x="{pill_x + 14:.1f}" y="{pill_y + 14:.1f}" width="{pill_w - 28:.1f}" height="{pill_h - 28:.1f}" rx="{(pill_h - 28) * 0.5:.1f}" fill="none" stroke="{GLOW}" stroke-width="2.2" opacity="0.30"/>',
            lock_svg,
        ])
        return _svg_wrap(W, W, inner)

    raise ValueError(f"Unknown sticker id: {sid}")


def build_stickers() -> list[dict]:
    """Generate all 12 transparent 512x512 PNG + SVG stickers in studio/stickers/ + QA contact sheet."""
    ensure_fonts()
    STICKERS_DIR.mkdir(parents=True, exist_ok=True)
    PROOFS_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    imgs: dict[str, Image.Image] = {}

    for meta in STICKER_META:
        sid = meta["id"]
        svg_str = build_sticker_svg(sid)
        svg_path = STICKERS_DIR / f"{sid}.svg"
        png_path = STICKERS_DIR / f"{sid}.png"
        svg_path.write_text(svg_str, encoding="utf-8")

        im = render_svg_rgba(svg_str, 512, 512)
        im.save(png_path, format="PNG", optimize=True)
        imgs[sid] = im

        results.append({
            **meta,
            "svg": f"stickers/{sid}.svg",
            "png": f"stickers/{sid}.png",
            "preview": f"stickers/{sid}.png",
            "svg_bytes": svg_path.stat().st_size,
            "png_bytes": png_path.stat().st_size,
            "res": "512 × 512",
        })

    # Build dual-ground (Dark + Light) QA contact sheet for visual inspection!
    cell = 220
    pad = 20
    lbl_h = 34
    header_h = 84
    cols = 6
    rows = 2
    # Two stacked blocks: Dark Chat Surface (#181A1D) and Light Chat Surface (#F2EFE9)
    block_h = 44 + rows * (cell + lbl_h + pad) + pad
    sheet_w = pad + cols * (cell + pad)
    sheet_h = header_h + 2 * block_h + pad

    sheet = Image.new("RGB", (sheet_w, sheet_h), (12, 15, 20))
    draw = ImageDraw.Draw(sheet)
    f_title = _pil_font("Outfit-ExtraBold.ttf", 30)
    f_sec = _pil_font("DMMono-Medium.ttf", 16)
    f_lbl = _pil_font("DMMono-Regular.ttf", 14)

    draw.text((pad, 24), "BOOSTAO DIGITAL STUDIO — STICKER PACK QA (12 × 512px · DARK & LIGHT CHAT CHECK)", font=f_title, fill=(242, 239, 233))

    for bi, (bg_label, bg_rgb, txt_rgb, border_rgb) in enumerate([
        ("DARK CHAT MODE (SLACK / DISCORD / TEAMS · #181A1D)", (24, 26, 29), (225, 232, 240), (48, 56, 66)),
        ("LIGHT CHAT MODE (DAYLIGHT · #F2EFE9)", (242, 239, 233), (18, 17, 16), (208, 202, 192)),
    ]):
        by0 = header_h + bi * block_h
        draw.rectangle([0, by0, sheet_w, by0 + block_h - 6], fill=bg_rgb)
        draw.text((pad, by0 + 12), bg_label, font=f_sec, fill=(17, 174, 237) if bi == 0 else (9, 116, 163))
        for idx, meta in enumerate(STICKER_META):
            r, c = divmod(idx, cols)
            tx = pad + c * (cell + pad)
            ty = by0 + 44 + r * (cell + lbl_h + pad)
            draw.rounded_rectangle([tx, ty, tx + cell - 1, ty + cell - 1], radius=16, outline=border_rgb, width=1)
            thumb = imgs[meta["id"]].resize((cell - 24, cell - 24), Image.Resampling.LANCZOS)
            sheet.paste(thumb, (tx + 12, ty + 12), thumb)
            draw.text((tx + cell // 2, ty + cell + 14), f"{meta['id']}", font=f_lbl, fill=txt_rgb, anchor="mm")

    qa_path = PROOFS_DIR / "qa-stickers.png"
    sheet.save(qa_path, format="PNG")
    print(f"✓ Stickers built: 12 PNG + 12 SVG in {STICKERS_DIR} (QA: {qa_path})")
    return results


# ===========================================================================
# PACK 2: SOCIAL & DEV PROFILE KIT (5 THEMES × 4 FORMATS)
# ===========================================================================

SOCIAL_FORMATS: list[dict] = [
    {
        "id": "linkedin",
        "w": 1584,
        "h": 396,
        "webp_w": 1188,
        "label_en": "LinkedIn Cover Banner",
        "label_fr": "Bannière LinkedIn",
        "res": "1584 × 396",
        "note_en": "Left avatar safe zone kept clear",
        "note_fr": "Zone avatar gauche dégagée",
        "subdir": "linkedin",
        "prefix": "boostao-linkedin",
    },
    {
        "id": "github",
        "w": 1280,
        "h": 640,
        "webp_w": 960,
        "label_en": "GitHub Org / Profile Banner",
        "label_fr": "Bannière GitHub / Org",
        "res": "1280 × 640",
        "note_en": "2:1 README & social preview ratio",
        "note_fr": "Ratio 2:1 README et aperçu social",
        "subdir": "github",
        "prefix": "boostao-github",
    },
    {
        "id": "x-bluesky",
        "w": 1500,
        "h": 500,
        "webp_w": 1125,
        "label_en": "X / Bluesky Header",
        "label_fr": "En-tête X / Bluesky",
        "res": "1500 × 500",
        "note_en": "Bottom-left avatar safe zone clear",
        "note_fr": "Zone avatar bas-gauche dégagée",
        "subdir": "x-bluesky",
        "prefix": "boostao-header",
    },
    {
        "id": "avatar",
        "w": 1024,
        "h": 1024,
        "webp_w": 256,
        "label_en": "Crisp Tao Avatar",
        "label_fr": "Avatar Tao Officiel",
        "res": "1024 × 1024",
        "note_en": "Circular-crop safe centered canonical Tao",
        "note_fr": "Tao centré avec marge de recadrage circulaire",
        "subdir": "avatar",
        "prefix": "boostao-avatar",
    },
]


def _smooth_banner_ridge(w: int, h: int, y_base: float, amp: float, seed: int, peaks: list[tuple[float, float, float]]) -> list[tuple[float, float]]:
    rng = np.random.default_rng(seed)
    xs = np.linspace(0.0, 1.0, 64)
    ys = np.full(64, y_base, dtype=np.float64)
    for freq, wt in [(3.4, 0.45), (7.8, 0.30), (15.5, 0.16)]:
        ys -= amp * wt * np.abs(np.sin(xs * freq + rng.uniform(0, 6.28)))
    for cx, ph, pw in peaks:
        d = np.abs(xs - cx) / max(1e-4, pw)
        ys -= ph * np.exp(-np.power(d, 1.35) * 1.8)
    return [(float(x), float(np.clip(y, 0.08, 0.98))) for x, y in zip(xs, ys)]


def _banner_ridge_svg(w: int, h: int, pts: list[tuple[float, float]], fill: str, stroke: str | None = None, stroke_w: float = 0.0, opacity: float = 1.0) -> str:
    coords = " ".join(f"{x * w:.1f},{y * h:.1f}" for x, y in pts)
    poly = f"-10,{h + 10} -10,{pts[0][1] * h:.1f} {coords} {w + 10},{pts[-1][1] * h:.1f} {w + 10},{h + 10}"
    out = [f'<polygon points="{poly}" fill="{fill}" opacity="{opacity:.3f}"/>']
    if stroke and stroke_w > 0:
        out.append(f'<polyline points="{coords}" fill="none" stroke="{stroke}" stroke-width="{stroke_w:.2f}" opacity="{opacity:.3f}"/>')
    return "\n".join(out)


def _subtle_grid_svg(w: int, h: int, step: float, col: str, opacity: float = 0.11) -> str:
    lines = []
    x = step
    while x < w:
        lines.append(f'<line x1="{x:.1f}" y1="0" x2="{x:.1f}" y2="{h:.1f}" stroke="{col}" stroke-width="1" opacity="{opacity:.3f}"/>')
        x += step
    y = step
    while y < h:
        lines.append(f'<line x1="0" y1="{y:.1f}" x2="{w:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="1" opacity="{opacity:.3f}"/>')
        y += step
    return "\n".join(lines)


def render_social_asset(fmt_id: str, theme: dict) -> Image.Image:
    validate_tao_invariant(theme)
    _assert_tao_body(theme["tao_body"])
    is_light = theme["mode"] == "light"
    is_vivid = theme["mode"] == "vivid"

    if fmt_id == "avatar":
        w, h = 1024, 1024
        # Rich subtle atmospheric radial ground + precision drafting halo + centered canonical Tao
        canvas = make_sky_gradient(
            w, h,
            [(0.0, theme["sky_top"]), (0.52, theme["bg"]), (1.0, theme["sky_horizon"])],
            tilt_x=0.14,
        )
        canvas = add_radial_glow(
            canvas, 0.50, 0.46, rx=0.52, ry=0.52,
            hex_col=theme["sun_glow"] if not is_vivid else GLOW_ICE,
            strength=0.38 if not is_light else 0.28,
            mode="screen" if not is_light else "normal",
        )
        tao_sz = 580.0
        tx = (w - tao_sz) * 0.5
        ty = (h - tao_sz) * 0.5
        parts = []
        if theme["id"] == "blueprint":
            parts.append(_subtle_grid_svg(w, h, 64.0, GLOW, opacity=0.12))
            parts.append(f'<circle cx="512" cy="512" r="418" fill="none" stroke="{GLOW}" stroke-width="2.5" stroke-dasharray="10,12" opacity="0.34"/>')
            parts.append(f'<circle cx="512" cy="512" r="344" fill="none" stroke="{GLOW}" stroke-width="2.0" opacity="0.24"/>')
            parts.append(f'<g opacity="0.28">{tao_outline(512 - tao_sz * 0.58, 512 - tao_sz * 0.58, tao_sz * 1.16, GLOW, stroke_w=0.6)}</g>')
        else:
            parts.append(f'<circle cx="512" cy="512" r="414" fill="none" stroke="{theme["grid_line"]}" stroke-width="2.0" stroke-dasharray="8,12" opacity="0.18"/>')
        parts.append(tao_filled(tx, ty, tao_sz, theme["tao_body"], theme["tao_glasses"]))
        canvas = composite_rgba(canvas, render_svg_rgba(_svg_wrap(w, h, "\n".join(parts)), w, h))
        return add_vignette_and_grain(canvas, vignette_strength=0.14, grain_sigma=theme["grain_sigma"] * 0.85, seed=910, is_light=is_light)

    if fmt_id == "linkedin":
        # 1584 x 396 — LEFT 34% AVATAR SAFE ZONE COMPLETELY CLEAR!
        w, h = 1584, 396
        canvas = make_sky_gradient(
            w, h,
            [(0.0, theme["sky_top"]), (0.55, theme["sky_mid"]), (0.90, theme["sky_horizon"]), (1.0, theme["bg"])],
            tilt_x=-0.12,
        )
        canvas = add_aurora_curtains(
            canvas, theme["aurora_a"], theme["aurora_b"],
            y_top=0.04, y_bot=0.62, strength=0.34 if not is_light else 0.18, seed=31, is_light=is_light,
        )
        canvas = add_radial_glow(
            canvas, 0.68, 0.44, rx=0.34, ry=0.58,
            hex_col=theme["sun_glow"], strength=0.36 if not is_light else 0.26,
            mode="screen" if not is_light else "normal",
        )
        r_far = _smooth_banner_ridge(w, h, 0.85, 0.08, 17, [(0.16, 0.10, 0.18), (0.42, 0.09, 0.16), (0.88, 0.15, 0.15)])
        r_near = _smooth_banner_ridge(w, h, 0.92, 0.055, 23, [(0.34, 0.06, 0.16), (0.78, 0.09, 0.18)])
        bg_svg = "\n".join([
            _subtle_grid_svg(w, h, 44.0, theme["grid_line"], opacity=0.11 if theme["id"] == "blueprint" else 0.055),
            _banner_ridge_svg(w, h, r_far, theme["ridge_far"], stroke=theme["accent_bright"], stroke_w=1.0, opacity=0.48),
            _banner_ridge_svg(w, h, r_near, theme["ridge_mid"], opacity=0.88),
        ])
        canvas = composite_rgba(canvas, render_svg_rgba(_svg_wrap(w, h, bg_svg), w, h))
        canvas = add_mist_band(canvas, 0.82, 0.14, theme["mist_soft"], opacity=0.28 if not is_light else 0.56, seed=41)

        # Focal Boostao signature placed cleanly in center-right (x ≈ 52%..88%), clear of LinkedIn avatar!
        font_sz = 92.0
        tao_sz = round(font_sz * 1.16, 2)
        gap = round(font_sz * 0.26, 2)
        m = measure_wordmark("Boostao", font_sz)
        lock_w = (18.76 / 24.0) * tao_sz + gap + m["ink_w"]
        lx = w * 0.66 - lock_w * 0.5
        ly = h * 0.45 - tao_sz * 0.46
        accent = theme["accent"] if not is_vivid else CHARCOAL
        bar_col = WOOD_LIT if theme.get("wood") else accent
        lock_svg, lmet = boostao_lockup(
            x=lx, y=ly, tao_size=tao_sz,
            ink_col=theme["ink"], accent_col=bar_col, glasses_col=theme["tao_glasses"],
            bar_style="flush_pair", rule_col=theme["ink"],
            font_size=font_sz, gap=gap, tao_col=theme["tao_body"],
        )
        # Subtle soaring paper glider in upper-right sky
        glider_arc = (
            f'<path d="M {lmet["right"] + 34:.1f},{lmet["top"] + 58:.1f} '
            f'Q {lmet["right"] + 94:.1f},{lmet["top"] - 14:.1f} {lmet["right"] + 158:.1f},{lmet["top"] - 22:.1f}" '
            f'fill="none" stroke="{theme["accent_bright"] if not is_light else theme["accent"]}" '
            f'stroke-width="2.4" stroke-dasharray="7,7" stroke-linecap="round" opacity="0.72"/>'
        )
        glider = paper_plane_solid(
            lmet["right"] + 186.0, lmet["top"] - 26.0, 2.35, -14.0,
            fill_col=theme["ink"], fold_col=theme["accent"] if not is_vivid else CREAM,
        )
        fg_svg = "\n".join([
            corner_brackets(w * 0.37, 28, w * 0.60, h - 56, length=20, stroke_col=theme["grid_line"], stroke_w=1.8, opacity=0.38),
            glider_arc,
            glider,
            lock_svg,
        ])
        canvas = composite_rgba(canvas, render_svg_rgba(_svg_wrap(w, h, fg_svg), w, h))
        return add_vignette_and_grain(canvas, vignette_strength=0.15, grain_sigma=theme["grain_sigma"] * 0.8, seed=920, is_light=is_light)

    if fmt_id == "github":
        # 1280 x 640 — Architectural Developer Craft Centerpiece
        w, h = 1280, 640
        canvas = make_sky_gradient(
            w, h,
            [(0.0, theme["sky_top"]), (0.50, theme["sky_mid"]), (0.86, theme["sky_horizon"]), (1.0, theme["bg"])],
        )
        canvas = add_radial_glow(
            canvas, 0.50, 0.44, rx=0.44, ry=0.52,
            hex_col=theme["sun_glow"], strength=0.38 if not is_light else 0.28,
            mode="screen" if not is_light else "normal",
        )
        r_far = _smooth_banner_ridge(w, h, 0.77, 0.11, 51, [(0.18, 0.13, 0.18), (0.52, 0.16, 0.20), (0.84, 0.14, 0.17)])
        r_near = _smooth_banner_ridge(w, h, 0.88, 0.06, 59, [(0.26, 0.08, 0.18), (0.78, 0.09, 0.18)])
        bg_parts = [
            _subtle_grid_svg(w, h, 48.0, theme["grid_line"], opacity=0.13 if theme["id"] == "blueprint" else 0.065),
            _banner_ridge_svg(w, h, r_far, theme["ridge_far"], stroke=theme["accent_bright"], stroke_w=1.4, opacity=0.78),
            _banner_ridge_svg(w, h, r_near, theme["ridge_mid"], opacity=0.90),
        ]
        canvas = composite_rgba(canvas, render_svg_rgba(_svg_wrap(w, h, "\n".join(bg_parts)), w, h))
        canvas = add_mist_band(canvas, 0.78, 0.11, theme["mist_soft"], opacity=0.30 if not is_light else 0.60, seed=63)

        # Centered optically calibrated Tao + Boostao lockup with architectural framing
        font_sz = 112.0
        tao_sz = round(font_sz * 1.16, 2)
        gap = round(font_sz * 0.26, 2)
        m = measure_wordmark("Boostao", font_sz)
        lock_w = (18.76 / 24.0) * tao_sz + gap + m["ink_w"]
        lx = (w - lock_w) * 0.5
        ly = h * 0.43 - tao_sz * 0.45
        accent = theme["accent"] if not is_vivid else CHARCOAL
        bar_col = WOOD_LIT if theme.get("wood") else accent
        lock_svg, lmet = boostao_lockup(
            x=lx, y=ly, tao_size=tao_sz,
            ink_col=theme["ink"], accent_col=bar_col, glasses_col=theme["tao_glasses"],
            bar_style="flush_pair", rule_col=theme["ink"],
            font_size=font_sz, gap=gap, tao_col=theme["tao_body"],
        )
        # Subtle concentric drafting ring behind lockup + crisp glider in upper-right
        fg_parts = [
            f'<circle cx="{w * 0.5:.1f}" cy="{h * 0.45:.1f}" r="228" fill="none" stroke="{theme["grid_line"]}" stroke-width="1.4" stroke-dasharray="7,9" opacity="0.24"/>',
            corner_brackets(48, 44, w - 96, h - 88, length=28, stroke_col=theme["grid_line"], stroke_w=2.0, opacity=0.45),
            f'<path d="M {w * 0.66:.1f},{h * 0.27:.1f} Q {w * 0.77:.1f},{h * 0.15:.1f} {w * 0.85:.1f},{h * 0.18:.1f}" '
            f'fill="none" stroke="{theme["accent_bright"] if not is_light else theme["accent"]}" '
            f'stroke-width="2.6" stroke-dasharray="8,8" stroke-linecap="round" opacity="0.76"/>',
            paper_plane_solid(w * 0.885, h * 0.175, 2.8, -12.0, theme["ink"], fold_col=theme["accent"] if not is_vivid else CREAM),
            lock_svg,
        ]
        canvas = composite_rgba(canvas, render_svg_rgba(_svg_wrap(w, h, "\n".join(fg_parts)), w, h))
        return add_vignette_and_grain(canvas, vignette_strength=0.16, grain_sigma=theme["grain_sigma"] * 0.85, seed=930, is_light=is_light)

    if fmt_id == "x-bluesky":
        # 1500 x 500 — Wide Atmospheric Vista + Bottom-Left Avatar Safe Zone Clear
        w, h = 1500, 500
        canvas = make_sky_gradient(
            w, h,
            [(0.0, theme["sky_top"]), (0.50, theme["sky_mid"]), (0.85, theme["sky_horizon"]), (1.0, theme["bg"])],
            tilt_x=0.10,
        )
        canvas = add_aurora_curtains(
            canvas, theme["aurora_a"], theme["aurora_b"],
            y_top=0.05, y_bot=0.58, strength=0.42 if not is_light else 0.22, seed=71, is_light=is_light,
        )
        canvas = add_radial_glow(
            canvas, 0.56, 0.42, rx=0.38, ry=0.50,
            hex_col=theme["sun_glow"], strength=0.38 if not is_light else 0.28,
            mode="screen" if not is_light else "normal",
        )
        r_far = _smooth_banner_ridge(w, h, 0.72, 0.11, 81, [(0.14, 0.14, 0.16), (0.44, 0.18, 0.15), (0.72, 0.16, 0.16), (0.90, 0.13, 0.14)])
        r_near = _smooth_banner_ridge(w, h, 0.86, 0.06, 89, [(0.22, 0.08, 0.18), (0.80, 0.10, 0.18)])
        bg_parts = [
            _subtle_grid_svg(w, h, 46.0, theme["grid_line"], opacity=0.11 if theme["id"] == "blueprint" else 0.05),
            _banner_ridge_svg(w, h, r_far, theme["ridge_far"], stroke=theme["accent_bright"], stroke_w=1.4, opacity=0.86),
            _banner_ridge_svg(w, h, r_near, theme["ridge_mid"], opacity=0.92),
        ]
        canvas = composite_rgba(canvas, render_svg_rgba(_svg_wrap(w, h, "\n".join(bg_parts)), w, h))
        canvas = add_mist_band(canvas, 0.78, 0.12, theme["mist_soft"], opacity=0.30 if not is_light else 0.58, seed=94)

        # Slightly right-of-center Boostao signature so bottom-left circular avatar stays 100% clear
        font_sz = 104.0
        tao_sz = round(font_sz * 1.16, 2)
        gap = round(font_sz * 0.26, 2)
        m = measure_wordmark("Boostao", font_sz)
        lock_w = (18.76 / 24.0) * tao_sz + gap + m["ink_w"]
        lx = w * 0.57 - lock_w * 0.5
        ly = h * 0.43 - tao_sz * 0.46
        accent = theme["accent"] if not is_vivid else CHARCOAL
        bar_col = WOOD_LIT if theme.get("wood") else accent
        lock_svg, lmet = boostao_lockup(
            x=lx, y=ly, tao_size=tao_sz,
            ink_col=theme["ink"], accent_col=bar_col, glasses_col=theme["tao_glasses"],
            bar_style="flush_pair", rule_col=theme["ink"],
            font_size=font_sz, gap=gap, tao_col=theme["tao_body"],
        )
        fg_parts = [
            corner_brackets(w * 0.22, 34, w * 0.74, h - 68, length=24, stroke_col=theme["grid_line"], stroke_w=1.8, opacity=0.38),
            f'<path d="M {w * 0.10:.1f},{h * 0.38:.1f} Q {w * 0.22:.1f},{h * 0.14:.1f} {w * 0.34:.1f},{h * 0.21:.1f}" '
            f'fill="none" stroke="{theme["accent_bright"] if not is_light else theme["accent"]}" '
            f'stroke-width="2.4" stroke-dasharray="8,8" stroke-linecap="round" opacity="0.68"/>',
            paper_plane_solid(w * 0.37, h * 0.215, 2.5, -10.0, theme["ink"], fold_col=theme["accent"] if not is_vivid else CREAM),
            lock_svg,
        ]
        canvas = composite_rgba(canvas, render_svg_rgba(_svg_wrap(w, h, "\n".join(fg_parts)), w, h))
        return add_vignette_and_grain(canvas, vignette_strength=0.16, grain_sigma=theme["grain_sigma"] * 0.85, seed=940, is_light=is_light)

    raise ValueError(f"Unknown social format: {fmt_id}")


def _social_job(args: tuple[str, str]) -> dict:
    fmt_id, tid = args
    fmeta = next(f for f in SOCIAL_FORMATS if f["id"] == fmt_id)
    theme = THEMES[tid]
    im = render_social_asset(fmt_id, theme)

    rel_out = f"social/{fmeta['subdir']}/{fmeta['prefix']}_{tid}.png"
    out_path = OUT_DIR / rel_out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, format="PNG", compress_level=6)

    rel_webp = f"web/companions/social/{fmt_id}_{tid}.webp"
    webp_path = STUDIO_DIR / rel_webp
    webp_bytes = _save_webp(im, webp_path, fmeta["webp_w"])

    return {
        "format": fmt_id,
        "theme": tid,
        "file": rel_out,
        "bytes": out_path.stat().st_size,
        "preview": f"companions/social/{fmt_id}_{tid}.webp",
        "preview_bytes": webp_bytes,
        "w": fmeta["w"],
        "h": fmeta["h"],
    }


def build_social_kit() -> list[dict]:
    """Generate all 5 themes × 4 social formats + WebP previews + QA proof sheet."""
    ensure_fonts()
    PROOFS_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    jobs = [(f["id"], tid) for tid in THEME_ORDER for f in SOCIAL_FORMATS]
    records: list[dict] = []

    with concurrent.futures.ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        for rec in ex.map(_social_job, jobs):
            records.append(rec)

    # Build QA contact sheet (5 rows = themes, columns = LinkedIn | X/Bluesky | GitHub | Avatar with safe-zone checks)
    pad = 18
    header_h = 84
    row_h = 220
    lbl_h = 26
    w_li, w_xb, w_gh, w_av = 640, 480, 360, 180
    sheet_w = pad + w_li + pad + w_xb + pad + w_gh + pad + w_av + pad
    sheet_h = header_h + pad + len(THEME_ORDER) * (row_h + lbl_h + pad)

    sheet = Image.new("RGB", (sheet_w, sheet_h), (14, 17, 22))
    draw = ImageDraw.Draw(sheet)
    f_title = _pil_font("Outfit-ExtraBold.ttf", 30)
    f_sub = _pil_font("DMMono-Medium.ttf", 14)
    f_lbl = _pil_font("DMMono-Regular.ttf", 13)
    draw.text((pad, 24), "BOOSTAO DIGITAL STUDIO — SOCIAL & DEV PROFILE KIT QA (5 THEMES × 4 FORMATS)", font=f_title, fill=(242, 239, 233))

    col_xs = [pad, pad + w_li + pad, pad + w_li + pad + w_xb + pad, pad + w_li + pad + w_xb + pad + w_gh + pad]
    col_titles = ["LINKEDIN (1584×396 · SAFE ZONE)", "X / BLUESKY (1500×500)", "GITHUB BANNER (1280×640)", "AVATAR (1024²)"]
    for cx, ct in zip(col_xs, col_titles):
        draw.text((cx, 62), ct, font=f_sub, fill=(124, 227, 255))

    rec_map = {(r["theme"], r["format"]): r for r in records}
    for ri, tid in enumerate(THEME_ORDER):
        ty = header_h + pad + ri * (row_h + lbl_h + pad)
        for ci, (fid, cw) in enumerate([("linkedin", w_li), ("x-bluesky", w_xb), ("github", w_gh), ("avatar", w_av)]):
            rec = rec_map[(tid, fid)]
            with Image.open(OUT_DIR / rec["file"]) as im:
                ch = min(row_h, int(round(cw * im.height / float(im.width))))
                th = im.resize((cw, ch), Image.Resampling.LANCZOS)
            oy = ty + (row_h - ch) // 2
            cx = col_xs[ci]
            sheet.paste(th, (cx, oy))
            draw.rectangle([cx, oy, cx + cw - 1, oy + ch - 1], outline=(68, 82, 98), width=1)
            # Draw subtle red/cyan dashed avatar overlay check on LinkedIn & Avatar!
            if fid == "linkedin":
                av_r = int(ch * 0.44)
                av_cx = cx + int(cw * 0.13)
                av_cy = oy + ch - int(av_r * 0.48)
                draw.ellipse([av_cx - av_r, av_cy - av_r, av_cx + av_r, av_cy + av_r], outline=(255, 110, 110), width=2)
            elif fid == "avatar":
                draw.ellipse([cx + 2, oy + 2, cx + cw - 3, oy + ch - 3], outline=(124, 227, 255), width=2)
        draw.text((pad, ty + row_h + 6), f"THEME: {THEMES[tid]['name_en'].upper()} ({THEMES[tid]['swatch']}) · TAO BODY: {THEMES[tid]['tao_body']}", font=f_lbl, fill=(210, 220, 230))

    qa_path = PROOFS_DIR / "qa-social.png"
    sheet.save(qa_path, format="PNG")
    print(f"✓ Social kit built ({len(records)} PNGs + {len(records)} WebPs) in {time.time() - t0:.1f}s (QA: {qa_path})")
    return records


# ===========================================================================
# PACK 3: VIDEO CALL BACKDROPS (6 SCENES × 1080P/4K × STANDARD/MIRRORED)
# ===========================================================================

BACKDROP_SCENES: list[dict] = [
    {
        "id": "skeena-transect-blueprint",
        "world_id": "01-skeena-transect",
        "theme_id": "blueprint",
        "name_en": "Skeena Transect · Blueprint",
        "name_fr": "Transect Skeena · Bleu Plan",
        "desc_en": "Soft bokeh Coast Mountains BEC transect with razor-sharp corner Tao + Boostao badge.",
        "desc_fr": "Transect BEC de la Skeena avec flou optique doux et signature Tao + Boostao nette.",
    },
    {
        "id": "seven-sisters-midnight",
        "world_id": "02-seven-sisters-mist",
        "theme_id": "midnight",
        "name_en": "Seven Sisters · Midnight",
        "name_fr": "Sept Sœurs · Minuit",
        "desc_en": "Calm Midnight aurora & valley mist backdrop designed for clear speaker separation.",
        "desc_fr": "Fond calme aurores et brume de vallée Minuit pour bien détacher l'orateur.",
    },
    {
        "id": "laurentian-clearing-cream",
        "world_id": "03-laurentian-clearing",
        "theme_id": "cream",
        "name_en": "Laurentian Clearing · Cream",
        "name_fr": "Clairière Laurentienne · Crème",
        "desc_en": "Warm Daylight Cream studio scene with soft depth-of-field alpine horizon.",
        "desc_fr": "Scène lumineuse Crème Jour avec horizon alpin légèrement flouté.",
    },
    {
        "id": "drafting-plate-cream",
        "world_id": "05-tao-drafting-plate",
        "theme_id": "cream",
        "name_en": "Tao's Drafting Plate · Cream",
        "name_fr": "Planche à Dessin · Crème",
        "desc_en": "Architectural Cream workshop grid softly defocused behind a crisp studio corner mark.",
        "desc_fr": "Grille d'atelier Crème adoucie derrière une signature d'angle nette.",
    },
    {
        "id": "drafting-plate-blueprint",
        "world_id": "05-tao-drafting-plate",
        "theme_id": "blueprint",
        "name_en": "Tao's Drafting Plate · Blueprint",
        "name_fr": "Planche à Dessin · Bleu Plan",
        "desc_en": "Deep engineering Blueprint CAD studio backdrop with sharp upper-left lockup.",
        "desc_fr": "Arrière-plan d'atelier CAD Bleu Plan profond avec signature nette en haut à gauche.",
    },
    {
        "id": "neon-vault-midnight",
        "world_id": "06-neon-vault",
        "theme_id": "midnight",
        "name_en": "The Neon Vault · Midnight",
        "name_fr": "La Voûte Néon · Minuit",
        "desc_en": "Sculptural fluted-glass Midnight light bars with cinematic camera bokeh.",
        "desc_fr": "Barres lumineuses sur verre cannelé Minuit avec bokeh cinématographique.",
    },
]


def _backdrop_badge_svg(w: int, h: int, theme: dict) -> str:
    """Razor-sharp small canonical Tao + subtle 'Boostao' lockup tucked cleanly in upper-left corner."""
    _assert_tao_body(theme["tao_body"])
    is_light = theme["mode"] == "light"
    # Tucked cleanly in upper-left safe zone (clear of speaker's head & video UI chrome)
    pad_x = w * 0.036
    pad_y = h * 0.048
    tao_sz = h * 0.044
    font_sz = round(tao_sz / 1.16, 2)
    gap = round(font_sz * 0.25, 2)

    m = measure_wordmark("Boostao", font_sz)
    tao_ink_w = (18.76 / 24.0) * tao_sz
    lock_w = tao_ink_w + gap + m["ink_w"]

    pill_pad_x = tao_sz * 0.44
    pill_pad_y = tao_sz * 0.30
    lock_svg, lmet = boostao_lockup(
        x=pad_x + pill_pad_x,
        y=pad_y + pill_pad_y,
        tao_size=tao_sz,
        ink_col=theme["ink"],
        accent_col=theme["accent"],
        glasses_col=theme["tao_glasses"],
        bar_style="none",
        font_size=font_sz,
        gap=gap,
        tao_col=theme["tao_body"],
    )

    px = lmet["left"] - pill_pad_x
    py = lmet["top"] - pill_pad_y
    pw = lmet["width"] + 2 * pill_pad_x
    ph = (lmet["content_bottom"] - lmet["top"]) + 2 * pill_pad_y
    pill_fill = theme["bg"] if not is_light else CREAM
    pill_stroke = theme["grid_line"] if not is_light else CHARCOAL

    parts = [
        f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="{ph * 0.5:.1f}" '
        f'fill="{pill_fill}" opacity="{0.64 if not is_light else 0.78:.2f}"/>',
        f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="{ph * 0.5:.1f}" '
        f'fill="none" stroke="{pill_stroke}" stroke-width="{max(1.2, h * 0.0014):.2f}" opacity="0.30"/>',
        lock_svg,
    ]
    return _svg_wrap(w, h, "\n".join(parts))


def _backdrop_job(scene: dict) -> dict:
    bid = scene["id"]
    theme = THEMES[scene["theme_id"]]
    world = WORLDS_BY_ID[scene["world_id"]]
    validate_tao_invariant(theme)

    # Render base world once at crisp 4K (3840x2160)
    base_4k = world["render"](3840, 2160, theme)
    # Apply gentle optical bokeh depth-of-field blur (radius=10px @ 1080p equivalent -> 20px @ 4K)
    # Using radius=10 on 1080p and radius=20 on 4K keeps optical bokeh identical across resolutions!
    blur_4k = soft_blur_depth(base_4k, radius=20.0)
    base_1080 = base_4k.resize((1920, 1080), Image.Resampling.LANCZOS)
    blur_1080 = soft_blur_depth(base_1080, radius=10.0)

    # Composite razor-sharp vector Tao + Boostao corner badge natively at 4K and 1080p
    badge_4k = render_svg_rgba(_backdrop_badge_svg(3840, 2160, theme), 3840, 2160)
    badge_1080 = render_svg_rgba(_backdrop_badge_svg(1920, 1080, theme), 1920, 1080)

    std_4k = Image.fromarray(
        np.clip(np.round(composite_rgba(np.asarray(blur_4k, dtype=np.float32), badge_4k)), 0, 255).astype(np.uint8),
        mode="RGB",
    )
    mir_4k = std_4k.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    std_1080 = Image.fromarray(
        np.clip(np.round(composite_rgba(np.asarray(blur_1080, dtype=np.float32), badge_1080)), 0, 255).astype(np.uint8),
        mode="RGB",
    )
    mir_1080 = std_1080.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    out_root = OUT_DIR / "backdrops"
    out_root.mkdir(parents=True, exist_ok=True)
    variants = {}
    for key, im, res in [
        ("1080p_standard", std_1080, "1920 × 1080"),
        ("1080p_mirrored", mir_1080, "1920 × 1080"),
        ("4k_standard", std_4k, "3840 × 2160"),
        ("4k_mirrored", mir_4k, "3840 × 2160"),
    ]:
        rel = f"backdrops/{bid}_{key}.png"
        p = OUT_DIR / rel
        im.save(p, format="PNG", compress_level=6)
        variants[key] = {"file": rel, "bytes": p.stat().st_size, "res": res}

    webp_path = COMPANIONS_WEB_DIR / "backdrops" / f"{bid}.webp"
    webp_bytes = _save_webp(std_1080, webp_path, 1120)

    return {
        "id": bid,
        "world_id": scene["world_id"],
        "theme_id": scene["theme_id"],
        "name_en": scene["name_en"],
        "name_fr": scene["name_fr"],
        "desc_en": scene["desc_en"],
        "desc_fr": scene["desc_fr"],
        "preview": f"companions/backdrops/{bid}.webp",
        "preview_bytes": webp_bytes,
        "variants": variants,
    }


def build_backdrops() -> list[dict]:
    """Generate all 6 video call backdrops (1080p + 4K, standard + mirrored) + WebP previews + QA sheet."""
    ensure_fonts()
    PROOFS_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    records: list[dict] = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 4)) as ex:
        for rec in ex.map(_backdrop_job, BACKDROP_SCENES):
            records.append(rec)

    # QA Contact Sheet: 3x2 grid of standard backdrops + zoomed corner-badge check + mirrored check strip
    tw, th = 640, 360
    pad = 18
    header_h = 84
    lbl_h = 34
    cols, rows = 3, 2
    sheet_w = pad + cols * (tw + pad)
    sheet_h = header_h + pad + rows * (th + lbl_h + pad) + 210

    sheet = Image.new("RGB", (sheet_w, sheet_h), (14, 17, 22))
    draw = ImageDraw.Draw(sheet)
    f_title = _pil_font("Outfit-ExtraBold.ttf", 30)
    f_lbl = _pil_font("DMMono-Regular.ttf", 14)
    f_sub = _pil_font("DMMono-Medium.ttf", 15)
    draw.text((pad, 24), "BOOSTAO DIGITAL STUDIO — VIDEO CALL BACKDROPS QA (6 SCENES · BOKEH + RAZOR-SHARP BADGE)", font=f_title, fill=(242, 239, 233))

    for idx, rec in enumerate(records):
        r, c = divmod(idx, cols)
        tx = pad + c * (tw + pad)
        ty = header_h + pad + r * (th + lbl_h + pad)
        with Image.open(OUT_DIR / rec["variants"]["1080p_standard"]["file"]) as im:
            sheet.paste(im.resize((tw, th), Image.Resampling.LANCZOS), (tx, ty))
        # Draw subtle dashed speaker silhouette guide in center-bottom to verify zero badge clash!
        scx, scy = tx + tw // 2, ty + int(th * 0.56)
        draw.ellipse([scx - 44, scy - 54, scx + 44, scy + 34], outline=(124, 227, 255), width=1)
        draw.arc([scx - 118, scy + 30, scx + 118, ty + th + 90], start=180, end=360, fill=(124, 227, 255), width=1)
        draw.rectangle([tx, ty, tx + tw - 1, ty + th - 1], outline=(70, 84, 98), width=1)
        draw.text((tx + 4, ty + th + 8), f"{rec['name_en']} (1080p & 4K · std + mirrored)", font=f_lbl, fill=(215, 224, 232))

    # Bottom verification strip: 1:1 native pixel crop of badge sharpness + mirrored example
    sy0 = header_h + pad + rows * (th + lbl_h + pad) + 12
    draw.text((pad, sy0), "1:1 PIXEL SHARPNESS CROP (1080p STANDARD CORNER BADGE) & MIRRORED VARIANT CHECK:", font=f_sub, fill=(124, 227, 255))
    with Image.open(OUT_DIR / records[0]["variants"]["1080p_standard"]["file"]) as im0:
        crop = im0.crop((32, 24, 520, 154))
        sheet.paste(crop, (pad, sy0 + 28))
        draw.rectangle([pad, sy0 + 28, pad + crop.width - 1, sy0 + 28 + crop.height - 1], outline=(124, 227, 255), width=1)
    with Image.open(OUT_DIR / records[2]["variants"]["1080p_standard"]["file"]) as im2:
        crop2 = im2.crop((32, 24, 520, 154))
        sheet.paste(crop2, (pad + 510, sy0 + 28))
        draw.rectangle([pad + 510, sy0 + 28, pad + 510 + crop2.width - 1, sy0 + 28 + crop2.height - 1], outline=(124, 227, 255), width=1)
    with Image.open(OUT_DIR / records[0]["variants"]["1080p_mirrored"]["file"]) as imm:
        crop_m = imm.crop((1920 - 520, 24, 1920 - 32, 154))
        sheet.paste(crop_m, (pad + 1020, sy0 + 28))
        draw.rectangle([pad + 1020, sy0 + 28, pad + 1020 + crop_m.width - 1, sy0 + 28 + crop_m.height - 1], outline=(255, 180, 90), width=1)
        draw.text((pad + 1020, sy0 + 164), "MIRRORED UPPER-RIGHT BADGE CHECK", font=f_lbl, fill=(255, 180, 90))

    qa_path = PROOFS_DIR / "qa-backdrops.png"
    sheet.save(qa_path, format="PNG")
    print(f"✓ Backdrops built ({len(records) * 4} PNGs + {len(records)} WebPs) in {time.time() - t0:.1f}s (QA: {qa_path})")
    return records


# ===========================================================================
# PACK 4: PRINTABLE STUDIO ART POSTERS (4 EDITIONS × 18×24" & A3 · PNG + 0-FONT PDF)
# ===========================================================================

POSTER_EDITIONS: list[dict] = [
    {
        "id": "01-skeena-transect",
        "plate": "PLATE 01",
        "world_id": "01-skeena-transect",
        "theme_id": "blueprint",
        "name_en": "Skeena Transect · BEC",
        "name_fr": "Transect Skeena · BEC",
        "subtitle": "COAST MOUNTAINS · 54°15'N 128°36'W · CWH / ICH / SBS / ESSF / BAFA",
        "desc_en": "Museum-grade Swiss exhibition print of Northern BC's Biogeoclimatic elevation bands in Blueprint.",
        "desc_fr": "Affiche d'exposition suisse du transect biogéoclimatique du nord de la C.-B. en Bleu Plan.",
    },
    {
        "id": "02-seven-sisters-mist",
        "plate": "PLATE 02",
        "world_id": "02-seven-sisters-mist",
        "theme_id": "midnight",
        "name_en": "Seven Sisters Mist",
        "name_fr": "Brume des Sept Sœurs",
        "subtitle": "SEVEN SISTERS RANGE · 54°58'N 128°14'W · AURORA & VALLEY FOG",
        "desc_en": "Zero-text alpine spires rising from layered river fog under Midnight aurora curtains.",
        "desc_fr": "Aiguilles alpines émergeant du brouillard de vallée sous des aurores Minuit.",
    },
    {
        "id": "03-laurentian-clearing",
        "plate": "PLATE 03",
        "world_id": "03-laurentian-clearing",
        "theme_id": "cream",
        "name_en": "Laurentian Sun Clearing",
        "name_fr": "Clairière Laurentienne",
        "subtitle": "LAURENTIDES · 46°12'N 74°35'W · FACETED PEAKS & MOOSE HERITAGE",
        "desc_en": "Archival Daylight Cream studio poster celebrating Québec's faceted winter peaks & moose heritage.",
        "desc_fr": "Affiche d'atelier Crème Jour célébrant les sommets laurentiens facettés et l'orignal.",
    },
    {
        "id": "05-tao-drafting-plate",
        "plate": "PLATE 04",
        "world_id": "05-tao-drafting-plate",
        "theme_id": "blueprint",
        "name_en": "Tao's Drafting Plate",
        "name_fr": "Planche à Dessin de Tao",
        "subtitle": "BOOSTAO WORKSHOP · 24×24 CANONICAL GRID · 1:1.618 PROPORTION",
        "desc_en": "Precision Blueprint CAD study of the canonical 24×24 Tao mark and golden-ratio geometry.",
        "desc_fr": "Étude CAD Bleu Plan de la grille 24×24 officielle de Tao et des arcs au nombre d'or.",
    },
]

POSTER_SIZES: dict[str, dict] = {
    "18x24": {
        "id": "18x24",
        "w_px": 5400,
        "h_px": 7200,
        "w_pt": 1296.0,   # 18 in * 72 pt/in
        "h_pt": 1728.0,   # 24 in * 72 pt/in
        "w_str": "18.000in",
        "h_str": "24.000in",
        "label_en": '18 × 24 in (300 DPI)',
        "label_fr": '18 × 24 po (300 DPI)',
        "res": "5400 × 7200",
    },
    "a3": {
        "id": "a3",
        "w_px": 3508,
        "h_px": 4961,
        "w_pt": 841.89,   # 297 mm
        "h_pt": 1190.55,  # 420 mm
        "w_str": "297mm",
        "h_str": "420mm",
        "label_en": "A3 · 297 × 420 mm (300 DPI)",
        "label_fr": "A3 · 297 × 420 mm (300 DPI)",
        "res": "3508 × 4961",
    },
}


def _verify_pdf_zero_fonts(pdf_path: Path) -> int:
    """Assert via `pdffonts` that a print PDF has strictly 0 embedded fonts."""
    res = subprocess.run(["pdffonts", str(pdf_path)], capture_output=True, text=True, check=True)
    lines = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
    # Standard pdffonts header is 2 lines ("name type encoding..." and "------")
    font_rows = max(0, len(lines) - 2)
    if font_rows != 0:
        raise RuntimeError(f"PDF font invariant violated in {pdf_path}: found {font_rows} embedded fonts!\n{res.stdout}")
    return font_rows


def _build_poster_svg(edition: dict, size_cfg: dict, art_png_path: Path | None) -> str:
    """Build museum-grade Swiss gallery poster SVG in exact print points."""
    _assert_tao_body(TAO_BLUE)
    theme = THEMES[edition["theme_id"]]
    W = size_cfg["w_pt"]
    H = size_cfg["h_pt"]
    is_cream_art = (theme["id"] == "cream")

    # Warm archival museum mat (pure archival alabaster for Cream art so Cream plate stands out crisply;
    # warm Boostao Cream mat for deep Blueprint & Midnight plates!)
    mat_bg = "#FAF8F4" if is_cream_art else CREAM
    bevel_col = "#CFC7B8" if is_cream_art else "#D4CCC0"
    ink_primary = CHARCOAL
    ink_muted = MUTED_LIGHT

    # Exact square 1:1 artwork aperture so worlds.py renders with is_p=False (zero mobile clock gap, full geometry!)
    margin = round(W * 0.068, 2)
    art_s = round(W - 2 * margin, 2)
    art_x = margin
    art_y = margin

    # Swiss colophon typography zone below the recessed plate
    col_y0 = art_y + art_s + round(W * 0.042, 2)
    rule_w = art_s

    # Scale typography cleanly to page width (1296pt for 18x24, 841.89pt for A3)
    k = W / 1296.0
    f_plate = round(16.0 * k, 2)
    f_title = round(50.0 * k, 2)
    f_sub = round(14.0 * k, 2)
    f_foot = round(12.5 * k, 2)

    # Bottom-right canonical Tao + Boostao studio colophon lockup
    lock_font = round(26.0 * k, 2)
    lock_tao = round(lock_font * 1.16, 2)
    lock_gap = round(lock_font * 0.26, 2)
    m_lock = measure_wordmark("Boostao", lock_font)
    lock_w = (18.76 / 24.0) * lock_tao + lock_gap + m_lock["ink_w"]
    lock_x = art_x + art_s - lock_w
    lock_y = col_y0 + round(22.0 * k, 2)
    lock_svg, lmet = boostao_lockup(
        x=lock_x,
        y=lock_y,
        tao_size=lock_tao,
        ink_col=ink_primary,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="single",
        font_size=lock_font,
        gap=lock_gap,
        tao_col=TAO_BLUE,
        bar_h=round(3.6 * k, 2),
    )

    # Theme pigment swatch bar (5 authentic theme tokens)
    swatches = [theme["sky_top"], theme["bg"], theme["ridge_mid"], theme["accent"], theme["ink"]]
    sw_size = round(16.0 * k, 2)
    sw_gap = round(7.0 * k, 2)
    sw_y = H - margin - sw_size
    swatch_svg = []
    for si, col in enumerate(swatches):
        sx = art_x + si * (sw_size + sw_gap)
        swatch_svg.append(
            f'<rect x="{sx:.2f}" y="{sw_y:.2f}" width="{sw_size:.2f}" height="{sw_size:.2f}" '
            f'rx="{2.5 * k:.2f}" fill="{col}" stroke="{bevel_col}" stroke-width="{0.8 * k:.2f}"/>'
        )

    art_el = ""
    if art_png_path is not None:
        art_el = (
            f'<image href="{art_png_path.name}" '
            f'x="{art_x:.2f}" y="{art_y:.2f}" width="{art_s:.2f}" height="{art_s:.2f}" '
            f'preserveAspectRatio="none"/>'
        )

    # Registration hairline tick marks outside artwork corners
    t_off = round(8.0 * k, 2)
    t_len = round(14.0 * k, 2)
    ax2, ay2 = art_x + art_s, art_y + art_s
    ticks = (
        f'<g stroke="{bevel_col}" stroke-width="{1.0 * k:.2f}" opacity="0.9">'
        f'<line x1="{art_x - t_off - t_len:.2f}" y1="{art_y:.2f}" x2="{art_x - t_off:.2f}" y2="{art_y:.2f}"/>'
        f'<line x1="{art_x:.2f}" y1="{art_y - t_off - t_len:.2f}" x2="{art_x:.2f}" y2="{art_y - t_off:.2f}"/>'
        f'<line x1="{ax2 + t_off:.2f}" y1="{art_y:.2f}" x2="{ax2 + t_off + t_len:.2f}" y2="{art_y:.2f}"/>'
        f'<line x1="{ax2:.2f}" y1="{art_y - t_off - t_len:.2f}" x2="{ax2:.2f}" y2="{art_y - t_off:.2f}"/>'
        f'<line x1="{art_x - t_off - t_len:.2f}" y1="{ay2:.2f}" x2="{art_x - t_off:.2f}" y2="{ay2:.2f}"/>'
        f'<line x1="{ax2 + t_off:.2f}" y1="{ay2:.2f}" x2="{ax2 + t_off + t_len:.2f}" y2="{ay2:.2f}"/>'
        f"</g>"
    )

    inner = "\n".join([
        # Archival gallery mat background
        f'<rect x="0" y="0" width="{W:.2f}" height="{H:.2f}" fill="{mat_bg}"/>',
        ticks,
        # Embedded 300-DPI artwork plate
        art_el,
        # Crisp recessed aperture border around artwork
        f'<rect x="{art_x:.2f}" y="{art_y:.2f}" width="{art_s:.2f}" height="{art_s:.2f}" '
        f'fill="none" stroke="{bevel_col}" stroke-width="{1.4 * k:.2f}"/>',
        # Swiss exhibition hairline rule above colophon
        f'<line x1="{art_x:.2f}" y1="{col_y0:.2f}" x2="{art_x + rule_w:.2f}" y2="{col_y0:.2f}" '
        f'stroke="{ink_primary}" stroke-width="{1.4 * k:.2f}" opacity="0.22"/>',
        # Accent Tao Blue tab on left of rule
        f'<rect x="{art_x:.2f}" y="{col_y0 - 1.5 * k:.2f}" width="{72.0 * k:.2f}" height="{3.5 * k:.2f}" fill="{TAO_BLUE}"/>',
        # Series / Plate index
        f'<text x="{art_x:.2f}" y="{col_y0 + 34.0 * k:.2f}" font-family="DM Mono" font-weight="500" '
        f'font-size="{f_plate:.2f}" letter-spacing="{f_plate * 0.14:.2f}" fill="{TAO_INK}">'
        f'SERIES 01 · {edition["plate"]} · {theme["name_en"].upper()}</text>',
        # Exhibition Title in Outfit ExtraBold
        f'<text x="{art_x:.2f}" y="{col_y0 + 96.0 * k:.2f}" font-family="Outfit" font-weight="800" '
        f'font-size="{f_title:.2f}" letter-spacing="{-0.025 * f_title:.2f}" fill="{ink_primary}">'
        f'{html.escape(edition["name_en"])}</text>',
        # Geographic / technical caption in DM Mono
        f'<text x="{art_x:.2f}" y="{col_y0 + 132.0 * k:.2f}" font-family="DM Mono" font-weight="400" '
        f'font-size="{f_sub:.2f}" letter-spacing="{f_sub * 0.08:.2f}" fill="{ink_muted}">'
        f'{html.escape(edition["subtitle"])}</text>',
        # Right-aligned Studio Boostao canonical lockup
        lock_svg,
        f'<text x="{art_x + art_s:.2f}" y="{lmet["bottom"] + 26.0 * k:.2f}" text-anchor="end" '
        f'font-family="DM Mono" font-weight="500" font-size="{f_foot:.2f}" letter-spacing="{f_foot * 0.10:.2f}" fill="{ink_muted}">'
        f'DIGITAL STUDIO · ARCHIVAL EDITION</text>',
        # Bottom footer bar: theme pigment swatches left, studio imprint right
        *swatch_svg,
        f'<text x="{art_x + 5 * (sw_size + sw_gap) + 12.0 * k:.2f}" y="{sw_y + sw_size * 0.78:.2f}" '
        f'font-family="DM Mono" font-weight="400" font-size="{f_foot:.2f}" letter-spacing="{f_foot * 0.08:.2f}" fill="{ink_muted}">'
        f'PALETTE · {theme["swatch"]} / {TAO_BLUE}</text>',
        f'<text x="{art_x + art_s:.2f}" y="{sw_y + sw_size * 0.78:.2f}" text-anchor="end" '
        f'font-family="DM Mono" font-weight="400" font-size="{f_foot:.2f}" letter-spacing="{f_foot * 0.08:.2f}" fill="{ink_muted}">'
        f'BOOSTAO.CA/STUDIO · QUÉBEC &amp; NORTHERN BC · 300 DPI</text>',
    ])

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size_cfg["w_str"]}" height="{size_cfg["h_str"]}" '
        f'viewBox="0 0 {W:.2f} {H:.2f}">\n{inner}\n</svg>\n'
    )


def _poster_job(edition: dict) -> dict:
    pid = edition["id"]
    theme = THEMES[edition["theme_id"]]
    world = WORLDS_BY_ID[edition["world_id"]]
    validate_tao_invariant(theme)

    out_dir = OUT_DIR / "posters"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix=f"boostao-poster-{pid}-"))

    try:
        # Render square 1:1 high-res artwork ONCE at full 18x24 aperture pixel size (4666x4666 @ 300 DPI)
        art_px_18 = int(round(5400 * (1.0 - 2 * 0.068)))  # 4666 px
        art_18 = world["render"](art_px_18, art_px_18, theme)
        art_18_path = tmp_dir / f"{pid}_art_18x24.png"
        art_18.save(art_18_path, format="PNG", compress_level=3)

        # Downscale cleanly via LANCZOS for A3 aperture (supersampled sharpness!)
        art_px_a3 = int(round(3508 * (1.0 - 2 * 0.068)))  # 3031 px
        art_a3 = art_18.resize((art_px_a3, art_px_a3), Image.Resampling.LANCZOS)
        art_a3_path = tmp_dir / f"{pid}_art_a3.png"
        art_a3.save(art_a3_path, format="PNG", compress_level=3)

        env = fc_env()
        files_meta = {}
        webp_bytes = 0

        for sz_key, art_path in [("18x24", art_18_path), ("a3", art_a3_path)]:
            scfg = POSTER_SIZES[sz_key]
            svg_str = _build_poster_svg(edition, scfg, art_path)
            svg_path = tmp_dir / f"{pid}_{sz_key}.svg"
            svg_path.write_text(svg_str, encoding="utf-8")

            # 1) 300-DPI Print PNG via rsvg-convert (then stamp exact 300 DPI metadata via PIL)
            png_rel = f"posters/{pid}_{sz_key}.png"
            png_path = OUT_DIR / png_rel
            raw_png = tmp_dir / f"{pid}_{sz_key}_raw.png"
            subprocess.run(
                [
                    "rsvg-convert",
                    "-u",
                    "-w", str(scfg["w_px"]),
                    "-h", str(scfg["h_px"]),
                    "-f", "png",
                    "-o", str(raw_png),
                    str(svg_path),
                ],
                env=env,
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            with Image.open(raw_png) as im_full:
                im_rgb = im_full.convert("RGB")
                im_rgb.save(png_path, format="PNG", dpi=(300, 300), compress_level=6)
                if sz_key == "18x24":
                    webp_path = COMPANIONS_WEB_DIR / "posters" / f"{pid}.webp"
                    webp_bytes = _save_webp(im_rgb, webp_path, 900, 1200, quality=86)

            # 2) Print-ready 0-font PDF via rsvg-convert -f pdf + gs -dNoOutputFonts (preserving full 300-DPI raster!)
            raw_pdf = tmp_dir / f"{pid}_{sz_key}_raw.pdf"
            pdf_rel = f"posters/{pid}_{sz_key}.pdf"
            pdf_path = OUT_DIR / pdf_rel
            subprocess.run(
                ["rsvg-convert", "-u", "-f", "pdf", "-o", str(raw_pdf), str(svg_path)],
                env=env,
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            subprocess.run(
                [
                    "gs",
                    "-o", str(pdf_path),
                    "-sDEVICE=pdfwrite",
                    "-dNoOutputFonts",
                    "-dCompatibilityLevel=1.5",
                    "-dDownsampleColorImages=false",
                    "-dDownsampleGrayImages=false",
                    "-dDownsampleMonoImages=false",
                    "-dAutoFilterColorImages=false",
                    "-dColorImageFilter=/DCTEncode",
                    "-dJPEGQ=94",
                    "-dQUIET", "-dBATCH", "-dNOPAUSE",
                    str(raw_pdf),
                ],
                check=True,
            )
            font_count = _verify_pdf_zero_fonts(pdf_path)

            files_meta[sz_key] = {
                "label_en": scfg["label_en"],
                "label_fr": scfg["label_fr"],
                "res": scfg["res"],
                "png": png_rel,
                "png_bytes": png_path.stat().st_size,
                "pdf": pdf_rel,
                "pdf_bytes": pdf_path.stat().st_size,
                "pdf_fonts": font_count,
            }

        return {
            "id": pid,
            "plate": edition["plate"],
            "world_id": edition["world_id"],
            "theme_id": edition["theme_id"],
            "name_en": edition["name_en"],
            "name_fr": edition["name_fr"],
            "subtitle": edition["subtitle"],
            "desc_en": edition["desc_en"],
            "desc_fr": edition["desc_fr"],
            "preview": f"companions/posters/{pid}.webp",
            "preview_bytes": webp_bytes,
            "sizes": files_meta,
        }
    finally:
        for f in tmp_dir.glob("*"):
            f.unlink(missing_ok=True)
        tmp_dir.rmdir()


def build_posters() -> list[dict]:
    """Generate all 4 gallery-grade posters (18x24 + A3, 300-DPI PNG + 0-font PDF) + WebP previews + QA sheet."""
    ensure_fonts()
    PROOFS_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    records: list[dict] = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 4)) as ex:
        for rec in ex.map(_poster_job, POSTER_EDITIONS):
            records.append(rec)

    # QA Contact Sheet: 4 gallery posters side-by-side + zoomed colophon inspection strip
    pw, ph = 480, 640
    pad = 22
    header_h = 84
    lbl_h = 38
    crop_w, crop_h = 920, 360
    sheet_w = pad + 4 * (pw + pad)
    sheet_h = header_h + pad + ph + lbl_h + pad + crop_h + 64

    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 27, 33))
    draw = ImageDraw.Draw(sheet)
    f_title = _pil_font("Outfit-ExtraBold.ttf", 30)
    f_lbl = _pil_font("DMMono-Regular.ttf", 14)
    f_sub = _pil_font("DMMono-Medium.ttf", 15)
    draw.text((pad, 24), "BOOSTAO DIGITAL STUDIO — PRINTABLE GALLERY POSTERS QA (18×24\" & A3 · 300 DPI · 0-FONT PDF)", font=f_title, fill=(242, 239, 233))

    for idx, rec in enumerate(records):
        tx = pad + idx * (pw + pad)
        ty = header_h + pad
        with Image.open(OUT_DIR / rec["sizes"]["18x24"]["png"]) as im:
            sheet.paste(im.resize((pw, ph), Image.Resampling.LANCZOS), (tx, ty))
        draw.rectangle([tx, ty, tx + pw - 1, ty + ph - 1], outline=(86, 98, 112), width=1)
        pdf_mb = rec["sizes"]["18x24"]["pdf_bytes"] / (1024 * 1024)
        draw.text((tx + 4, ty + ph + 10), f"{rec['plate']} · {rec['name_en']} (PDF {pdf_mb:.1f} MB · 0 fonts)", font=f_lbl, fill=(215, 224, 232))

    # Zoomed bottom colophon crop (Plate 01 & Plate 03) at exact native aspect ratio!
    cy0 = header_h + pad + ph + lbl_h + pad
    draw.text((pad, cy0), "ZOOMED SWISS COLOPHON INSPECTION (OUTFIT EXTRABOLD + DM MONO + CANONICAL TAO):", font=f_sub, fill=(124, 227, 255))
    for ci, idx in enumerate([0, 2]):
        rec = records[idx]
        with Image.open(OUT_DIR / rec["sizes"]["18x24"]["png"]) as im:
            crop = im.crop((240, 5050, 5160, 6980)).resize((crop_w, crop_h), Image.Resampling.LANCZOS)
        cx = pad + ci * (crop_w + pad * 2)
        sheet.paste(crop, (cx, cy0 + 28))
        draw.rectangle([cx, cy0 + 28, cx + crop_w - 1, cy0 + 28 + crop_h - 1], outline=(124, 227, 255), width=1)

    qa_path = PROOFS_DIR / "qa-posters.png"
    sheet.save(qa_path, format="PNG")
    print(f"✓ Posters built ({len(records) * 2} PNGs + {len(records) * 2} 0-font PDFs + {len(records)} WebPs) in {time.time() - t0:.1f}s (QA: {qa_path})")
    return records


# ===========================================================================
# MANIFEST WRITER (studio/web/companions-manifest.json)
# ===========================================================================

def write_companions_manifest(
    stickers: list[dict] | None = None,
    social: list[dict] | None = None,
    backdrops: list[dict] | None = None,
    posters: list[dict] | None = None,
) -> Path:
    manifest_path = WEB_DIR / "companions-manifest.json"
    WEB_DIR.mkdir(parents=True, exist_ok=True)
    existing: dict = {}
    if manifest_path.exists():
        try:
            existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            existing = {}

    data = {
        "schema_version": 1,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "stickers": stickers if stickers is not None else existing.get("stickers", []),
        "social": {
            "formats": [
                {
                    "id": f["id"],
                    "label_en": f["label_en"],
                    "label_fr": f["label_fr"],
                    "res": f["res"],
                    "note_en": f["note_en"],
                    "note_fr": f["note_fr"],
                }
                for f in SOCIAL_FORMATS
            ],
            "items": social if social is not None else existing.get("social", {}).get("items", []),
        },
        "backdrops": {
            "orientations": [
                {
                    "id": "standard",
                    "label_en": "Standard (Teams / Meet / Zoom)",
                    "label_fr": "Standard (Teams / Meet / Zoom)",
                    "desc_en": "Reads correctly to all meeting participants.",
                    "desc_fr": "Lisible correctement pour tous les participants.",
                },
                {
                    "id": "mirrored",
                    "label_en": "Mirrored (Pre-Flipped)",
                    "label_fr": "Miroir (Pré-inversé)",
                    "desc_en": "Horizontally flipped backdrop + pre-mirrored corner badge for mirrored feeds.",
                    "desc_fr": "Fond et signature inversés horizontalement pour les flux miroir.",
                },
            ],
            "items": backdrops if backdrops is not None else existing.get("backdrops", {}).get("items", []),
        },
        "posters": {
            "sizes": [
                {
                    "id": k,
                    "label_en": v["label_en"],
                    "label_fr": v["label_fr"],
                    "res": v["res"],
                }
                for k, v in POSTER_SIZES.items()
            ],
            "items": posters if posters is not None else existing.get("posters", {}).get("items", []),
        },
    }
    manifest_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"✓ Manifest written: {manifest_path}")
    return manifest_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Boostao Digital Studio — Visual Companion Packs Builder")
    parser.add_argument("--stickers", action="store_true", help="Build 12 Slack/Teams/Discord stickers")
    parser.add_argument("--social", action="store_true", help="Build 5-theme Social & Dev Profile Kit")
    parser.add_argument("--backdrops", action="store_true", help="Build 6 Video Call Backdrops (1080p & 4K, std & mirrored)")
    parser.add_argument("--posters", action="store_true", help="Build 4 Printable Studio Art Posters (18x24 & A3 PNG + 0-font PDF)")
    parser.add_argument("--all", action="store_true", help="Build all 4 visual companion packs")
    args = parser.parse_args()

    run_all = args.all or not (args.stickers or args.social or args.backdrops or args.posters)
    t0 = time.time()

    stickers = build_stickers() if (run_all or args.stickers) else None
    social = build_social_kit() if (run_all or args.social) else None
    backdrops = build_backdrops() if (run_all or args.backdrops) else None
    posters = build_posters() if (run_all or args.posters) else None

    write_companions_manifest(stickers=stickers, social=social, backdrops=backdrops, posters=posters)
    print(f"All requested visual companion packs finished in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()

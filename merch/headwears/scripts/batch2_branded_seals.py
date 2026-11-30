#!/usr/bin/env python3
"""
Boostao Headwears — Batch 2 Track C: Branded Outdoor Seals & Patches (Options 40–45).

Six C'est Beau Corpo 2026 ribbed cuffed tuque sewn woven patch designs
(25 Noir #161719 + 25 Charbon #42464B, 100% identical merrow-edge patch setup)
evolving Option #17 (Circular Alpine Moose Seal) and Option #11 (Arch-65 Portal)
so every piece unmistakably carries the Boostao brand:
  • 40 — Circular Alpine Moose + Boostao Seal (Noir)   (2.05" × 2.05" round #121110 disc)
  • 41 — Circular Alpine Moose + Boostao Seal (Navy)   (2.05" × 2.05" round #092338 disc)
  • 42 — Circular Alpine Moose + Tao Crest Seal        (2.05" × 2.05" round #121110 disc + Tao lockup)
  • 43 — Alpine Moose Seal (#17) + Back Boostao Label  (1.90" front seal + 2.55" × 0.88" back patch)
  • 44 — Arch-65 Branded Boostao Portal Patch          (1.85" × 2.18" vertical arch + #121110 nameplate)
  • 45 — Circular Dark Tao & Peaks Split Seal          (2.00" × 2.00" split #121110 / #11AEED disc)

Strict brand & geometry invariants:
  - Capital-B `Boostao` in `Outfit` (`font-weight="800"`, Outfit-ExtraBold) ONLY.
  - ZERO slogans, ZERO taglines, ZERO gradients.
  - Official unmodified `tao_filled`, `moose_svg`, and `pine_tree` from `primitives.py`.
  - Dark Tao uses Dark Charcoal `#121110` body + Tao Blue `#11AEED` eyes (NEVER white eyes).
  - Exact analytical mountain slope occlusion — zero crossing ridge strokes.
"""
from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

APPARELS_SCRIPTS = Path(__file__).resolve().parents[2] / "apparels" / "scripts"
if str(APPARELS_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(APPARELS_SCRIPTS))

from primitives import (  # noqa: E402
    BLUEPRINT,
    CHARCOAL,
    CREAM,
    TAO_BLUE,
    WHITE,
    boostao_lockup,
    boostao_wordmark,
    boostao_wordmark_bar,
    measure_wordmark,
    moose_svg,
    pine_tree,
    solve_lockup_scale_for_width,
    svg_wrap,
)

# ---------------------------------------------------------------------------
# Palette & Shared Tuque Blank Contract
# ---------------------------------------------------------------------------

NIGHT_FIELD = "#0B1320"
STITCH_NOIR = "#2C2B2A"
STITCH_NAVY = "#163D5C"

SWATCH_TUQUE_NOIR = "#161719"
SWATCH_TUQUE_CHARBON = "#42464B"

TUQUE_BLANK_LABEL = "Ribbed Cuffed Tuque (25 Noir + 25 Charbon · Stocked)"

TUQUE_COLORS = [
    {
        "key": "noir",
        "label": "Noir",
        "hex": SWATCH_TUQUE_NOIR,
        "swatch": SWATCH_TUQUE_NOIR,
        "variant": "dark",
        "front_blank": "tuque_noir_front",
        "back_blank": "tuque_noir_back",
    },
    {
        "key": "charbon",
        "label": "Charbon",
        "hex": SWATCH_TUQUE_CHARBON,
        "swatch": SWATCH_TUQUE_CHARBON,
        "variant": "dark",
        "front_blank": "tuque_charbon_front",
        "back_blank": "tuque_charbon_back",
    },
]

_CLIP_SEQ = itertools.count(4000)


# ---------------------------------------------------------------------------
# Analytical Vector & Patch Geometry Helpers
# ---------------------------------------------------------------------------

def _intersect(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> tuple[float, float]:
    """Exact intersection of lines (p1, p2) and (p3, p4)."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-9:
        raise ValueError("Parallel lines in _intersect")
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / denom
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / denom
    return (px, py)


def _offset_line(
    p1: tuple[float, float],
    p2: tuple[float, float],
    dist: float,
    side: int = 1,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Offset line (p1 -> p2) perpendicularly by dist."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    length = math.hypot(dx, dy)
    nx = (-dy / length) * dist * side
    ny = (dx / length) * dist * side
    return ((p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny))


def _toward(
    p_from: tuple[float, float],
    p_to: tuple[float, float],
    dist: float,
) -> tuple[float, float]:
    """Step from p_from toward p_to by exact Euclidean distance dist."""
    dx = p_to[0] - p_from[0]
    dy = p_to[1] - p_from[1]
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return p_from
    return (p_from[0] + dx * (dist / length), p_from[1] + dy * (dist / length))


def _poly_str(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def _arch_path(x: float, y: float, w: float, h: float, bottom_r: float = 4.5) -> str:
    """Vertical rounded-top arch path with subtle merrow-friendly bottom corner radius."""
    r_arch = w / 2.0
    pr = x + w
    pb = y + h
    br = min(bottom_r, w * 0.15, (h - r_arch) * 0.4)
    return (
        f"M {x + br:.2f},{pb:.2f} "
        f"Q {x:.2f},{pb:.2f} {x:.2f},{pb - br:.2f} "
        f"L {x:.2f},{y + r_arch:.2f} "
        f"A {r_arch:.2f},{r_arch:.2f} 0 0 1 {pr:.2f},{y + r_arch:.2f} "
        f"L {pr:.2f},{pb - br:.2f} "
        f"Q {pr:.2f},{pb:.2f} {pr - br:.2f},{pb:.2f} Z"
    )


def _sky_halo_polygon(
    left_peak: tuple[tuple[float, float], tuple[float, float], tuple[float, float]],
    right_peak: tuple[tuple[float, float], tuple[float, float], tuple[float, float]],
    base_y: float,
    bounds_x: tuple[float, float],
    top_y: float,
    halo: float,
) -> str:
    """Build exact exterior sky polygon offset perpendicularly above two peaks by `halo` pt."""
    L_L, L_P, L_R = left_peak
    R_L, R_P, R_R = right_peak

    l_l_out = _offset_line(L_L, L_P, halo, side=-1)
    l_r_out = _offset_line(L_P, L_R, halo, side=-1)
    r_l_out = _offset_line(R_L, R_P, halo, side=-1)
    r_r_out = _offset_line(R_P, R_R, halo, side=-1)
    horiz_b = ((bounds_x[0] - 40.0, base_y), (bounds_x[1] + 40.0, base_y))

    p_ll_base = _intersect(l_l_out[0], l_l_out[1], horiz_b[0], horiz_b[1])
    p_l_apex = _intersect(l_l_out[0], l_l_out[1], l_r_out[0], l_r_out[1])
    p_valley = _intersect(l_r_out[0], l_r_out[1], r_l_out[0], r_l_out[1])
    p_r_apex = _intersect(r_l_out[0], r_l_out[1], r_r_out[0], r_r_out[1])
    p_rr_base = _intersect(r_r_out[0], r_r_out[1], horiz_b[0], horiz_b[1])

    return _poly_str([
        (bounds_x[0] - 40.0, top_y - 20.0),
        (bounds_x[1] + 40.0, top_y - 20.0),
        (bounds_x[1] + 40.0, base_y),
        p_rr_base,
        p_r_apex,
        p_valley,
        p_l_apex,
        p_ll_base,
        (bounds_x[0] - 40.0, base_y),
    ])


def _merrow_rect_shell(
    W: float,
    H: float,
    bg_fill: str,
    merrow_col: str,
    rx: float = 7.0,
    merrow_w: float = 4.4,
    inner_stitch_col: str | None = None,
) -> tuple[str, str]:
    """Return (bg_layer, border_layer) for a rounded-rect woven patch with merrow edge."""
    pad = merrow_w * 0.5 + 1.8
    x, y = pad, pad
    w, h = W - 2.0 * pad, H - 2.0 * pad

    bg = f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" fill="{bg_fill}"/>'

    borders: list[str] = []
    if inner_stitch_col is not None:
        ins = merrow_w * 0.5 + 2.3
        borders.append(
            f'<rect x="{x + ins:.2f}" y="{y + ins:.2f}" '
            f'width="{w - 2.0 * ins:.2f}" height="{h - 2.0 * ins:.2f}" '
            f'rx="{max(2.0, rx - ins * 0.65):.2f}" fill="none" stroke="{inner_stitch_col}" '
            f'stroke-width="0.90" stroke-dasharray="2.6,2.1"/>'
        )

    borders.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'rx="{rx:.2f}" fill="none" stroke="{merrow_col}" '
        f'stroke-width="{merrow_w:.2f}" stroke-linejoin="round"/>'
    )
    return bg, "\n".join(borders)


def _centered_wordmark(
    cx: float,
    cy_mid: float,
    target_w: float,
    fill: str,
) -> tuple[str, dict[str, float]]:
    """Optically center capital-B 'Boostao' (Outfit-ExtraBold) on (cx, cy_mid)."""
    m100 = measure_wordmark("Boostao", 100.0)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    m = measure_wordmark("Boostao", fs)
    ink_center_offset = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_center_offset
    baseline_y = cy_mid + 0.50 * m["cap_h"]
    svg = boostao_wordmark(text_x, baseline_y, fs, fill, m["letter_spacing"], anchor="start")
    metrics = {
        "left": text_x + m["ink_left_offset"],
        "right": text_x + m["ink_right_offset"],
        "width": m["ink_w"],
        "top": baseline_y - m["cap_h"],
        "bottom": baseline_y + m["desc_h"],
        "baseline_y": baseline_y,
        "font_size": fs,
    }
    return svg, metrics


# ---------------------------------------------------------------------------
# 40: CIRCULAR ALPINE MOOSE + BOOSTAO SEAL (NOIR) (2.05" × 2.05")
# ---------------------------------------------------------------------------

def art_40_alpine_moose_boostao_seal_noir(variant: str) -> dict:
    w_in, h_in = 2.05, 2.05
    W, H = w_in * 72.0, h_in * 72.0  # 147.6 × 147.6 pt
    cx, cy = W * 0.5, H * 0.5
    merrow_w = 4.8
    r_outer = cx - (merrow_w * 0.5 + 2.0)  # 69.4 pt
    r_inner_ring = r_outer - 5.6           # 63.8 pt
    r_clip = r_inner_ring - 2.0            # 61.8 pt

    # Upper 62% of inner disc: (15.0 + 61.8) / 123.6 = 62.1%
    base_y = cy + 15.0

    # Hero Peak (left-center, wide hollow for moose) + Secondary Peak (right, occluded cleanly)
    M_L = (cx - 60.0, base_y)
    M_P = (cx - 15.5, cy - 29.0)
    M_R = (cx + 29.0, base_y)

    R_L_full = (cx + 1.0, base_y)
    R_P = (cx + 31.0, cy - 12.5)
    R_R = (cx + 62.0, base_y)

    sw_main = 3.1
    sw_sec = 2.6

    I_MR = _intersect(M_P, M_R, R_L_full, R_P)
    R_start = _toward(I_MR, R_P, sw_sec * 0.38)

    sky_poly = _sky_halo_polygon(
        (M_L, M_P, M_R),
        (R_L_full, R_P, R_R),
        base_y=base_y,
        bounds_x=(0.0, W),
        top_y=0.0,
        halo=3.4,
    )

    cid_disc = f"b2p40-disc-{next(_CLIP_SEQ)}"
    cid_sky = f"b2p40-sky-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_disc}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_clip:.2f}"/></clipPath>\n'
        f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'
    )

    bg = f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" fill="{CHARCOAL}"/>'

    # Glowing Tao Blue winter sun upper-right in moose's upward gaze
    sun_cx, sun_cy, sun_r = cx + 16.5, cy - 33.0, 14.5
    sun = f'<g clip-path="url(#{cid_sky})"><circle cx="{sun_cx:.2f}" cy="{sun_cy:.2f}" r="{sun_r:.2f}" fill="{TAO_BLUE}"/></g>'

    # Crisp Cream Laurentian mountain strokes (zero crossing)
    p_main = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p_right = (
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    divider = (
        f'<line x1="{cx - r_clip:.2f}" y1="{base_y:.2f}" x2="{cx + r_clip:.2f}" y2="{base_y:.2f}" '
        f'stroke="{CREAM}" stroke-width="2.4"/>'
    )

    # Québec moose grounded on base_y inside Hero Peak hollow
    moose = moose_svg(
        x=cx - 28.0,
        baseline_y=base_y,
        height=25.5,
        fill=CREAM,
        looking_up=True,
    )

    # Bold Sunlit Cream Boostao cleanly centered in the lower circular band
    wordmark, _ = _centered_wordmark(cx=cx, cy_mid=base_y + 18.0, target_w=78.0, fill=CREAM)

    interior = (
        f'<g clip-path="url(#{cid_disc})">\n'
        f"{sun}\n{p_main}\n{p_right}\n{divider}\n{moose}\n{wordmark}\n"
        f"</g>"
    )

    inner_ring = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_inner_ring:.2f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="1.6"/>'
    )
    merrow = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{merrow_w:.2f}"/>'
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, interior, inner_ring, merrow]), defs=defs)
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 41: CIRCULAR ALPINE MOOSE + BOOSTAO SEAL (NAVY) (2.05" × 2.05")
# ---------------------------------------------------------------------------

def art_41_alpine_moose_boostao_seal_navy(variant: str) -> dict:
    w_in, h_in = 2.05, 2.05
    W, H = w_in * 72.0, h_in * 72.0  # 147.6 × 147.6 pt
    cx, cy = W * 0.5, H * 0.5
    merrow_w = 4.8
    r_outer = cx - (merrow_w * 0.5 + 2.0)  # 69.4 pt
    r_inner_ring = r_outer - 5.6           # 63.8 pt
    r_clip = r_inner_ring - 2.0            # 61.8 pt

    base_y = cy + 15.0

    M_L = (cx - 60.0, base_y)
    M_P = (cx - 15.5, cy - 29.0)
    M_R = (cx + 29.0, base_y)

    R_L_full = (cx + 1.0, base_y)
    R_P = (cx + 31.0, cy - 12.5)
    R_R = (cx + 62.0, base_y)

    sw_main = 3.1
    sw_sec = 2.6

    I_MR = _intersect(M_P, M_R, R_L_full, R_P)
    R_start = _toward(I_MR, R_P, sw_sec * 0.38)

    sky_poly = _sky_halo_polygon(
        (M_L, M_P, M_R),
        (R_L_full, R_P, R_R),
        base_y=base_y,
        bounds_x=(0.0, W),
        top_y=0.0,
        halo=3.4,
    )

    cid_disc = f"b2p41-disc-{next(_CLIP_SEQ)}"
    cid_sky = f"b2p41-sky-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_disc}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_clip:.2f}"/></clipPath>\n'
        f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'
    )

    bg = f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" fill="{BLUEPRINT}"/>'

    sun_cx, sun_cy, sun_r = cx + 16.5, cy - 33.0, 14.5
    sun = f'<g clip-path="url(#{cid_sky})"><circle cx="{sun_cx:.2f}" cy="{sun_cy:.2f}" r="{sun_r:.2f}" fill="{TAO_BLUE}"/></g>'

    p_main = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p_right = (
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    # Crisp Tao Blue horizon bar divider across the disc
    bar_h = 3.4
    horizon_bar = (
        f'<rect x="{cx - r_clip - 2.0:.2f}" y="{base_y - bar_h * 0.5:.2f}" '
        f'width="{(r_clip + 2.0) * 2.0:.2f}" height="{bar_h:.2f}" fill="{TAO_BLUE}"/>'
    )

    moose = moose_svg(
        x=cx - 28.0,
        baseline_y=base_y - bar_h * 0.5 + 0.6,
        height=25.5,
        fill=CREAM,
        looking_up=True,
    )

    wordmark, _ = _centered_wordmark(cx=cx, cy_mid=base_y + 18.5, target_w=78.0, fill=CREAM)

    interior = (
        f'<g clip-path="url(#{cid_disc})">\n'
        f"{sun}\n{p_main}\n{p_right}\n{moose}\n{horizon_bar}\n{wordmark}\n"
        f"</g>"
    )

    # Subtle architectural inner stitch ring on Blueprint Navy so Tao Blue sun + horizon bar pop
    inner_ring = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_inner_ring:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="1.2"/>'
    )
    merrow = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{merrow_w:.2f}"/>'
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, interior, inner_ring, merrow]), defs=defs)
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 42: CIRCULAR ALPINE MOOSE + TAO CREST SEAL (2.05" × 2.05")
# ---------------------------------------------------------------------------

def art_42_alpine_moose_tao_crest_seal(variant: str) -> dict:
    w_in, h_in = 2.05, 2.05
    W, H = w_in * 72.0, h_in * 72.0  # 147.6 × 147.6 pt
    cx, cy = W * 0.5, H * 0.5
    merrow_w = 4.8
    r_outer = cx - (merrow_w * 0.5 + 2.0)  # 69.4 pt
    r_inner_ring = r_outer - 5.6           # 63.8 pt
    r_clip = r_inner_ring - 2.0            # 61.8 pt

    # Upper hemisphere divider slightly below center so lower band has wide chord for Tao + Boostao
    base_y = cy + 9.5

    M_L = (cx - 60.0, base_y)
    M_P = (cx - 15.5, cy - 31.5)
    M_R = (cx + 27.5, base_y)

    R_L_full = (cx + 1.0, base_y)
    R_P = (cx + 30.5, cy - 15.5)
    R_R = (cx + 62.0, base_y)

    sw_main = 3.0
    sw_sec = 2.5

    I_MR = _intersect(M_P, M_R, R_L_full, R_P)
    R_start = _toward(I_MR, R_P, sw_sec * 0.38)

    sky_poly = _sky_halo_polygon(
        (M_L, M_P, M_R),
        (R_L_full, R_P, R_R),
        base_y=base_y,
        bounds_x=(0.0, W),
        top_y=0.0,
        halo=3.2,
    )

    cid_disc = f"b2p42-disc-{next(_CLIP_SEQ)}"
    cid_sky = f"b2p42-sky-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_disc}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_clip:.2f}"/></clipPath>\n'
        f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'
    )

    bg = f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" fill="{CHARCOAL}"/>'

    sun_cx, sun_cy, sun_r = cx + 16.0, cy - 35.5, 13.5
    sun = f'<g clip-path="url(#{cid_sky})"><circle cx="{sun_cx:.2f}" cy="{sun_cy:.2f}" r="{sun_r:.2f}" fill="{TAO_BLUE}"/></g>'

    p_main = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p_right = (
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    divider = (
        f'<line x1="{cx - r_clip:.2f}" y1="{base_y:.2f}" x2="{cx + r_clip:.2f}" y2="{base_y:.2f}" '
        f'stroke="{CREAM}" stroke-width="2.3"/>'
    )

    moose = moose_svg(
        x=cx - 27.0,
        baseline_y=base_y,
        height=23.5,
        fill=CREAM,
        looking_up=True,
    )

    # Mini official Tao Blue Tao (White glasses) + Sunlit Cream Boostao lockup in lower badge band
    target_w = 84.0
    tao_s, fs, gap = solve_lockup_scale_for_width(target_w, tao_ratio=1.22, gap_ratio=0.22)
    _, probe = boostao_lockup(
        x=0.0,
        y=0.0,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="none",
        font_size=fs,
        gap=gap,
        tao_col=TAO_BLUE,
    )
    lockup_x = cx - probe["width"] * 0.5
    lockup_cy = base_y + 17.0
    lockup_y = lockup_cy - probe["height"] * 0.5
    lockup, _ = boostao_lockup(
        x=lockup_x,
        y=lockup_y,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="none",
        font_size=fs,
        gap=gap,
        tao_col=TAO_BLUE,
    )

    interior = (
        f'<g clip-path="url(#{cid_disc})">\n'
        f"{sun}\n{p_main}\n{p_right}\n{divider}\n{moose}\n{lockup}\n"
        f"</g>"
    )

    inner_ring = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_inner_ring:.2f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="1.6"/>'
    )
    merrow = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{merrow_w:.2f}"/>'
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, interior, inner_ring, merrow]), defs=defs)
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 43: ALPINE MOOSE SEAL (#17) + BACK BOOSTAO LABEL (1.90" Front + 2.55"×0.88" Back)
# ---------------------------------------------------------------------------

def art_43_alpine_seal_front_boostao_back(variant: str) -> dict:
    # --- FRONT: Pure uncluttered Option #17 1.90" circular alpine moose seal ---
    fw_in, fh_in = 1.90, 1.90
    W, H = fw_in * 72.0, fh_in * 72.0  # 136.8 × 136.8 pt
    cx, cy = W * 0.5, H * 0.5
    merrow_w = 4.8
    r_outer = cx - (merrow_w * 0.5 + 2.0)  # 64.0 pt
    r_inner_ring = r_outer - 5.6           # 58.4 pt
    r_clip = r_inner_ring - 2.0            # 56.4 pt

    base_y = cy + 23.0

    M_L = (cx - 56.0, base_y)
    M_P = (cx - 14.0, cy - 22.0)
    M_R = (cx + 28.0, base_y)

    R_L_full = (cx + 2.0, base_y)
    R_P = (cx + 30.0, cy - 6.0)
    R_R = (cx + 58.0, base_y)

    sw_main = 3.1
    sw_sec = 2.6

    I_MR = _intersect(M_P, M_R, R_L_full, R_P)
    R_start = _toward(I_MR, R_P, sw_sec * 0.38)

    sky_poly = _sky_halo_polygon(
        (M_L, M_P, M_R),
        (R_L_full, R_P, R_R),
        base_y=base_y,
        bounds_x=(0.0, W),
        top_y=0.0,
        halo=3.4,
    )

    cid_disc = f"b2p43-disc-{next(_CLIP_SEQ)}"
    cid_sky = f"b2p43-sky-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_disc}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_clip:.2f}"/></clipPath>\n'
        f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'
    )

    bg_f = f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" fill="{CHARCOAL}"/>'
    sun_cx, sun_cy, sun_r = cx + 15.5, cy - 26.5, 14.5
    sun = f'<g clip-path="url(#{cid_sky})"><circle cx="{sun_cx:.2f}" cy="{sun_cy:.2f}" r="{sun_r:.2f}" fill="{TAO_BLUE}"/></g>'
    p_main = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p_right = (
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    baseline = (
        f'<line x1="{cx - r_clip:.2f}" y1="{base_y:.2f}" x2="{cx + r_clip:.2f}" y2="{base_y:.2f}" '
        f'stroke="{CREAM}" stroke-width="2.4"/>'
    )
    moose = moose_svg(
        x=cx - 26.0,
        baseline_y=base_y,
        height=25.0,
        fill=CREAM,
        looking_up=True,
    )
    datum_w, datum_h = 30.0, 3.2
    datum = (
        f'<rect x="{cx - datum_w * 0.5:.2f}" y="{base_y + 9.0:.2f}" '
        f'width="{datum_w:.2f}" height="{datum_h:.2f}" rx="{datum_h * 0.5:.2f}" fill="{TAO_BLUE}"/>'
    )

    interior_f = (
        f'<g clip-path="url(#{cid_disc})">\n'
        f"{sun}\n{p_main}\n{p_right}\n{baseline}\n{moose}\n{datum}\n"
        f"</g>"
    )
    inner_ring = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_inner_ring:.2f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="1.6"/>'
    )
    merrow_f = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{merrow_w:.2f}"/>'
    )
    front_svg = svg_wrap(fw_in, fh_in, "\n".join([bg_f, interior_f, inner_ring, merrow_f]), defs=defs)

    # --- BACK: 2.55" × 0.88" matte #121110 woven Boostao + flush Tao Blue bar label ---
    bw_in, bh_in = 2.55, 0.88
    BW, BH = bw_in * 72.0, bh_in * 72.0  # 183.6 × 63.36 pt
    bg_b, border_b = _merrow_rect_shell(
        BW, BH,
        bg_fill=CHARCOAL,
        merrow_col=CREAM,
        rx=6.5,
        merrow_w=4.2,
        inner_stitch_col=STITCH_NOIR,
    )

    target_w = 132.0
    m100 = measure_wordmark("Boostao", 100.0)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    bar_h = 4.5
    bar_gap = 5.6

    _, probe = boostao_wordmark_bar(
        cx=BW * 0.5,
        baseline_y=0.0,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    block_mid = 0.5 * (probe["top"] + probe["bottom"])
    baseline_y = (BH * 0.5) - block_mid

    word_bar, _ = boostao_wordmark_bar(
        cx=BW * 0.5,
        baseline_y=baseline_y,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    back_svg = svg_wrap(bw_in, bh_in, "\n".join([bg_b, word_bar, border_b]))

    return {
        "front": (fw_in, fh_in, "cuff_center", front_svg),
        "back": (bw_in, bh_in, "cuff_back_center", back_svg),
    }


# ---------------------------------------------------------------------------
# 44: ARCH-65 BRANDED BOOSTAO PORTAL PATCH (1.85" × 2.18")
# ---------------------------------------------------------------------------

def art_44_arch65_branded_boostao_patch(variant: str) -> dict:
    w_in, h_in = 1.85, 2.18
    W, H = w_in * 72.0, h_in * 72.0  # 133.2 × 156.96 pt
    merrow_w = 4.6
    pad = merrow_w * 0.5 + 1.8  # 4.1 pt
    px, py = pad, pad
    pw, ph = W - 2.0 * pad, H - 2.0 * pad  # 125.0 × 148.76 pt
    pr, pb = px + pw, py + ph

    outer_arch = _arch_path(px, py, pw, ph, bottom_r=4.5)
    clip_ins = merrow_w * 0.5 - 0.2
    clip_arch = _arch_path(
        px + clip_ins,
        py + clip_ins,
        pw - 2.0 * clip_ins,
        ph - 2.0 * clip_ins,
        bottom_r=3.0,
    )

    # Crisp matte #121110 base nameplate across the arch base
    plate_h = 33.5
    base_y = pb - plate_h  # Portal ground line & top edge of nameplate

    # Twin Laurentian peaks grounded cleanly on base_y (zero crossing slopes)
    L_L = (px + 2.0, base_y)
    L_P = (px + 35.5, py + 65.5)
    L_R_full = (px + 69.0, base_y)

    M_L = (px + 44.5, base_y)
    M_P = (px + 85.0, py + 45.0)
    M_R = (pr - 2.0, base_y)

    sw_main = 3.0
    sw_sec = 2.5

    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.38)

    halo = 3.6
    sky_poly = _sky_halo_polygon(
        (L_L, L_P, L_R_full),
        (M_L, M_P, M_R),
        base_y=base_y,
        bounds_x=(px, pr),
        top_y=py,
        halo=halo,
    )

    cid_arch = f"b2p44-arch-{next(_CLIP_SEQ)}"
    cid_sky = f"b2p44-sky-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_arch}"><path d="{clip_arch}"/></clipPath>\n'
        f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'
    )

    bg = f'<path d="{outer_arch}" fill="{NIGHT_FIELD}"/>'

    # Glowing Tao Blue winter sun in upper portal sky behind mountain halo
    sun_cx = px + pw * 0.42
    sun_cy = py + 39.0
    sun = f'<g clip-path="url(#{cid_sky})"><circle cx="{sun_cx:.2f}" cy="{sun_cy:.2f}" r="18.5" fill="{TAO_BLUE}"/></g>'

    # Crisp geometric snow-cap facet strictly inside Hero Peak apex (exact inward offset)
    facet_gap = sw_main * 1.55
    m_l_in = _offset_line(M_L, M_P, facet_gap, side=1)
    m_r_in = _offset_line(M_P, M_R, facet_gap, side=1)
    f_apex = _intersect(m_l_in[0], m_l_in[1], m_r_in[0], m_r_in[1])
    f_cut_y = f_apex[1] + 19.5
    horiz_cut = ((px, f_cut_y), (pr, f_cut_y))
    f_right = _intersect(m_r_in[0], m_r_in[1], horiz_cut[0], horiz_cut[1])
    f_left = _intersect(m_l_in[0], m_l_in[1], horiz_cut[0], horiz_cut[1])
    f_spine = (0.5 * (f_left[0] + f_right[0]) + 1.0, f_cut_y - 4.0)
    facet_svg = f'<polygon points="{_poly_str([f_apex, f_right, f_spine])}" fill="{TAO_BLUE}"/>'

    # Clean Cream mountain strokes (zero crossing)
    p1_line = (
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p2_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    # 2 clean Laurentian pines in open left hollow (zero slope crossings)
    pines = "\n".join([
        pine_tree(px + 19.5, base_y, 21.0, CREAM),
        pine_tree(px + 32.0, base_y, 14.0, CREAM),
    ])

    # Mini Québec moose looking up inside open Hero Peak hollow
    moose = moose_svg(
        x=px + 68.5,
        baseline_y=base_y,
        height=20.5,
        fill=CREAM,
        looking_up=True,
    )

    # Matte #121110 base plate + crisp Cream top border + bold Cream Boostao
    plate_bg = (
        f'<rect x="{px:.2f}" y="{base_y:.2f}" width="{pw:.2f}" height="{plate_h + 2.0:.2f}" '
        f'fill="{CHARCOAL}"/>'
    )
    plate_rule = (
        f'<line x1="{px:.2f}" y1="{base_y:.2f}" x2="{pr:.2f}" y2="{base_y:.2f}" '
        f'stroke="{CREAM}" stroke-width="2.4"/>'
    )
    plate_cy = 0.5 * ((base_y + 1.2) + (pb - merrow_w * 0.5)) + 0.8
    wordmark, _ = _centered_wordmark(cx=W * 0.5, cy_mid=plate_cy, target_w=88.0, fill=CREAM)

    interior = (
        f'<g clip-path="url(#{cid_arch})">\n'
        f"{sun}\n{facet_svg}\n{p1_line}\n{p2_line}\n{pines}\n{moose}\n"
        f"{plate_bg}\n{plate_rule}\n{wordmark}\n"
        f"</g>"
    )

    merrow = (
        f'<path d="{outer_arch}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{merrow_w:.2f}" stroke-linejoin="round"/>'
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, interior, merrow]), defs=defs)
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 45: CIRCULAR DARK TAO & PEAKS SPLIT SEAL (2.00" × 2.00")
# ---------------------------------------------------------------------------

def art_45_dark_tao_peaks_split_seal(variant: str) -> dict:
    w_in, h_in = 2.00, 2.00
    W, H = w_in * 72.0, h_in * 72.0  # 144.0 × 144.0 pt
    cx, cy = W * 0.5, H * 0.5
    merrow_w = 4.8
    r_outer = cx - (merrow_w * 0.5 + 2.0)  # 67.6 pt
    r_clip = r_outer - merrow_w * 0.5 + 0.3  # 65.5 pt (fills cleanly under merrow ring)

    # Upper 56% matte #121110 / Lower 44% Signal Blue #11AEED:
    # (7.5 + 65.5) / (2 * 65.5) = 55.7% upper, 44.3% lower
    split_y = cy + 7.5

    # Twin crisp Cream Laurentian peaks in upper 56% matte #121110 field (zero crossings)
    M_L = (cx - 64.0, split_y)
    M_P = (cx - 17.5, cy - 31.0)
    M_R = (cx + 28.0, split_y)

    R_L_full = (cx + 1.0, split_y)
    R_P = (cx + 31.5, cy - 16.0)
    R_R = (cx + 66.0, split_y)

    sw_main = 3.1
    sw_sec = 2.6

    I_MR = _intersect(M_P, M_R, R_L_full, R_P)
    R_start = _toward(I_MR, R_P, sw_sec * 0.38)

    sky_poly = _sky_halo_polygon(
        (M_L, M_P, M_R),
        (R_L_full, R_P, R_R),
        base_y=split_y,
        bounds_x=(0.0, W),
        top_y=0.0,
        halo=3.4,
    )

    cid_disc = f"b2p45-disc-{next(_CLIP_SEQ)}"
    cid_sky = f"b2p45-sky-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_disc}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_clip:.2f}"/></clipPath>\n'
        f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'
    )

    # Matte #121110 base disc
    bg = f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" fill="{CHARCOAL}"/>'

    # Upper 56%: Tao Blue winter sun + twin Cream Laurentian peaks
    sun_cx, sun_cy, sun_r = cx + 16.5, cy - 36.5, 14.0
    sun = f'<g clip-path="url(#{cid_sky})"><circle cx="{sun_cx:.2f}" cy="{sun_cy:.2f}" r="{sun_r:.2f}" fill="{TAO_BLUE}"/></g>'

    p_main = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p_right = (
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    # Lower 44%: Electric Signal Blue #11AEED segment
    lower_seg = (
        f'<rect x="0" y="{split_y:.2f}" width="{W:.2f}" height="{H - split_y:.2f}" fill="{TAO_BLUE}"/>'
    )
    split_line = (
        f'<line x1="{cx - r_clip:.2f}" y1="{split_y:.2f}" x2="{cx + r_clip:.2f}" y2="{split_y:.2f}" '
        f'stroke="{CREAM}" stroke-width="2.4"/>'
    )

    # Dark Charcoal #121110 Tao with TAO_BLUE #11AEED eyes beside crisp #121110 Boostao!
    target_w = 86.0
    tao_s, fs, gap = solve_lockup_scale_for_width(target_w, tao_ratio=1.24, gap_ratio=0.22)
    _, probe = boostao_lockup(
        x=0.0,
        y=0.0,
        tao_size=tao_s,
        ink_col=CHARCOAL,
        accent_col=CHARCOAL,
        glasses_col=TAO_BLUE,
        bar_style="none",
        font_size=fs,
        gap=gap,
        tao_col=CHARCOAL,
    )
    lockup_x = cx - probe["width"] * 0.5
    lockup_cy = split_y + 22.0
    lockup_y = lockup_cy - probe["height"] * 0.5
    lockup, _ = boostao_lockup(
        x=lockup_x,
        y=lockup_y,
        tao_size=tao_s,
        ink_col=CHARCOAL,
        accent_col=CHARCOAL,
        glasses_col=TAO_BLUE,
        bar_style="none",
        font_size=fs,
        gap=gap,
        tao_col=CHARCOAL,
    )

    interior = (
        f'<g clip-path="url(#{cid_disc})">\n'
        f"{sun}\n{p_main}\n{p_right}\n{lower_seg}\n{split_line}\n{lockup}\n"
        f"</g>"
    )

    merrow = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{merrow_w:.2f}"/>'
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, interior, merrow]), defs=defs)
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# OPTIONS REGISTRY — BATCH 2 TRACK C: BRANDED OUTDOOR SEALS (40–45)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "40",
        "slug": "40-alpine-moose-boostao-seal-noir",
        "name": "Circular Alpine Moose + Boostao Seal (Noir)",
        "sub": "2.05\" × 2.05\" matte #121110 round seal · #17 alpine moose upgraded with bold Boostao",
        "batch": 2,
        "subtrack": "branded_seals",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [("Matte Noir Twill", CHARCOAL), ("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Direct team-feedback evolution of Option #17: a 2.05\" matte charcoal circular woven patch "
            "framed by a Sunlit Cream merrow ring and fine Tao Blue inner ring, uniting crisp Laurentian "
            "peaks, the Québec moose, and Tao Blue winter sun above a bold Outfit-ExtraBold Boostao base."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 40 (Circular Alpine Moose + Boostao Seal · Noir).\n"
            "Décoration: Écusson tissé rond cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (2.05\" × 2.05\"): Disque mat #121110, filet intérieur Bleu Tao #11AEED, sommets laurentiens, orignal du Québec, soleil Bleu Tao et signature Boostao (Outfit ExtraBold Crème) dans la bande inférieure.\n"
            "Fichier PDF vectoriel: 40-alpine-moose-boostao-seal-noir-front.pdf."
        ),
        "builder": art_40_alpine_moose_boostao_seal_noir,
    },
    {
        "num": "41",
        "slug": "41-alpine-moose-boostao-seal-navy",
        "name": "Circular Alpine Moose + Boostao Seal (Navy)",
        "sub": "2.05\" × 2.05\" #092338 Blueprint Navy round seal · Tao Blue horizon bar + Boostao",
        "batch": 2,
        "subtrack": "branded_seals",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [("Blueprint Navy", BLUEPRINT), ("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Architectural Blueprint Navy edition of the branded circular alpine seal: deep #092338 twill "
            "framed by a Sunlit Cream merrow ring, crisp Laurentian peaks, Québec moose, and Tao Blue winter "
            "sun anchored by a bold Tao Blue horizon bar above Outfit-ExtraBold Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 41 (Circular Alpine Moose + Boostao Seal · Navy).\n"
            "Décoration: Écusson tissé rond cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (2.05\" × 2.05\"): Disque Blueprint Navy #092338, sommets laurentiens, orignal, soleil d'hiver et barre d'horizon Bleu Tao #11AEED au-dessus de Boostao Crème.\n"
            "Fichier PDF vectoriel: 41-alpine-moose-boostao-seal-navy-front.pdf."
        ),
        "builder": art_41_alpine_moose_boostao_seal_navy,
    },
    {
        "num": "42",
        "slug": "42-alpine-moose-tao-crest-seal",
        "name": "Circular Alpine Moose + Tao Crest Seal",
        "sub": "2.05\" × 2.05\" matte #121110 crest · peaks & moose above official Tao + Boostao lockup",
        "batch": 2,
        "subtrack": "branded_seals",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Matte Noir Twill", CHARCOAL),
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Complete heritage-meets-brand circular woven crest: upper hemisphere carries the Laurentian "
            "ridge, Québec moose, and glowing Tao Blue sun, separated by a clean horizon rule from a compact "
            "official Tao Blue Tao (White glasses) + Sunlit Cream Boostao lockup in the lower badge band."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 42 (Circular Alpine Moose + Tao Crest Seal).\n"
            "Décoration: Écusson tissé rond cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (2.05\" × 2.05\"): Disque mat #121110, chaîne alpine, orignal et soleil Bleu Tao en haut ; signature officielle Tao Bleu Tao (lunettes blanches) + Boostao Crème en bas.\n"
            "Fichier PDF vectoriel: 42-alpine-moose-tao-crest-seal-front.pdf."
        ),
        "builder": art_42_alpine_moose_tao_crest_seal,
    },
    {
        "num": "43",
        "slug": "43-alpine-seal-front-boostao-back",
        "name": "Alpine Moose Seal (#17) + Back Boostao Label",
        "sub": "1.90\" pure #17 alpine moose seal front + 2.55\" × 0.88\" woven Boostao/bar patch back",
        "batch": 2,
        "subtrack": "branded_seals",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "back_method": "patch",
        "method_label": "Woven Patch · Front + Back",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [("Matte Noir Twill", CHARCOAL), ("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Best of both worlds: keeps Option #17's pure, uncluttered 1.90\" circular alpine moose woven "
            "seal on the front cuff and pairs it with a matching matte charcoal 2.55\" × 0.88\" rectangular "
            "merrow-edge woven Boostao + flush Tao Blue bar label sewn cleanly onto the back cuff."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 43 (Alpine Moose Seal #17 + Back Boostao Label).\n"
            "Décoration: Double écusson tissé cousu avant + arrière avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (1.90\" × 1.90\"): Écusson rond mat #121110, filet Bleu Tao #11AEED, chaîne alpine, orignal du Québec & soleil Bleu Tao (sans texte).\n"
            "• Revers arrière centré (2.55\" × 0.88\"): Étiquette rectangulaire mate #121110, Boostao (Outfit ExtraBold Crème) + barre alignée Bleu Tao #11AEED.\n"
            "Fichiers PDF vectoriels: 43-alpine-seal-front-boostao-back-front.pdf et 43-alpine-seal-front-boostao-back-back.pdf."
        ),
        "builder": art_43_alpine_seal_front_boostao_back,
    },
    {
        "num": "44",
        "slug": "44-arch65-branded-boostao-patch",
        "name": "Arch-65 Branded Boostao Portal Patch",
        "sub": "1.85\" × 2.18\" vertical arch portal (#0B1320) + matte #121110 Boostao base plate",
        "batch": 2,
        "subtrack": "branded_seals",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Night Field", NIGHT_FIELD),
            ("Matte Noir Plate", CHARCOAL),
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Branded evolution of the Arch-65 woven portal patch: deep #0B1320 night sky, Tao Blue winter "
            "sun, analytically occluded Laurentian peaks with blue snow facet, two spruces, and Québec moose, "
            "grounded on a crisp matte #121110 base nameplate carrying bold Sunlit Cream Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 44 (Arch-65 Branded Boostao Portal Patch).\n"
            "Décoration: Écusson tissé arche verticale cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (1.85\" × 2.18\"): Arche fond nuit #0B1320 (soleil Bleu Tao #11AEED, sommets laurentiens, 2 sapins, orignal) sur bandeau mat #121110 portant Boostao Crème.\n"
            "Fichier PDF vectoriel: 44-arch65-branded-boostao-patch-front.pdf."
        ),
        "builder": art_44_arch65_branded_boostao_patch,
    },
    {
        "num": "45",
        "slug": "45-dark-tao-peaks-split-seal",
        "name": "Circular Dark Tao & Peaks Split Seal",
        "sub": "2.00\" × 2.00\" split #121110 / #11AEED seal · peaks top + Dark Tao (blue eyes) & Boostao",
        "batch": 2,
        "subtrack": "branded_seals",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [("Matte Noir Twill", CHARCOAL), ("Tao Blue", TAO_BLUE), ("Sunlit Cream", CREAM)],
        "desc": (
            "High-impact two-tone circular woven seal: upper 56% matte charcoal field frames crisp Cream "
            "Laurentian peaks and a Tao Blue winter sun, while the lower 44% electric Signal Blue #11AEED "
            "segment carries Dark Charcoal #121110 Tao with Tao Blue #11AEED eyes beside bold #121110 Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 45 (Circular Dark Tao & Peaks Split Seal).\n"
            "Décoration: Écusson tissé rond bicolore cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (2.00\" × 2.00\"): Partie supérieure mate #121110 (sommets laurentiens + soleil Bleu Tao) ; partie inférieure Bleu Tao #11AEED portant Tao Charcoal #121110 (yeux Bleu Tao #11AEED) et Boostao #121110.\n"
            "Fichier PDF vectoriel: 45-dark-tao-peaks-split-seal-front.pdf."
        ),
        "builder": art_45_dark_tao_peaks_split_seal,
    },
]

#!/usr/bin/env python3
"""
Boostao Headwears — Track 2: Sewn Woven / Embroidered Cuff Patches (Options 11–19).

Nine C'est Beau Corpo 2026 ribbed cuffed tuque patch designs (25 Noir #161719 + 25 Charbon #42464B,
100% identical sewn merrow-edge patch setup):
  • 11 — Arch-65 Portal Woven Patch      (1.75" × 2.10" vertical arch tribute to Tee #65)
  • 12 — Tao Square Patch (Noir)         (1.65" × 1.65" matte #121110 rounded square, Cream merrow)
  • 13 — Tao Square Patch (Blueprint Navy) (1.65" × 1.65" #092338 square, Tao Blue merrow + Cream keyline)
  • 14 — Boostao Rectangular Bar Patch   (2.75" × 1.15" horizontal #121110 bar patch, Cream merrow)
  • 15 — Tao + Boostao Horizontal Badge  (2.95" × 1.20" horizontal #092338 lockup badge, Tao Blue merrow)
  • 16 — Laurentian Diamond Patch        (1.95" × 1.95" rotated #092338 diamond, twin peaks + pine + sun)
  • 17 — Circular Alpine Moose Seal      (1.90" × 1.90" round #121110 disc, mountain ridge + moose + sun)
  • 18 — Circular Tao Monogram Seal      (1.80" × 1.80" round #092338 disc, Cream/Blue rings + official Tao)
  • 19 — Glider Flight Crest Patch       (2.25" × 1.35" horizontal #121110 patch, 1-fold glider + twin peaks)

Pure Boostao brand & Québec outdoor marks ONLY — zero slogans, zero taglines, zero gradients.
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
    boostao_wordmark_bar,
    measure_wordmark,
    moose_svg,
    paper_plane_outline,
    pine_tree,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)

# ---------------------------------------------------------------------------
# Palette & Shared Tuque Blank Contract
# ---------------------------------------------------------------------------

NIGHT_FIELD = "#0B1320"
STITCH_NOIR = "#2C2B2A"
STITCH_NAVY = "#163D5C"
STITCH_NIGHT = "#1C2B42"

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

_CLIP_SEQ = itertools.count(2000)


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


def _tao_centered(
    cx: float,
    cy: float,
    size: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str = WHITE,
) -> str:
    """Optically center official Tao mark on (cx, cy)."""
    s = size / 24.0
    # Official TAO_BODY visual bounds: x=[2.62..21.38] (mid 12.00), y=[2.40..21.55] (mid 11.975)
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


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


def _rounded_diamond_path(cx: float, cy: float, half_diag: float, corner_cut: float = 7.5) -> str:
    """Crisp 45-degree rotated diamond with smooth merrow-friendly rounded corners."""
    top = (cx, cy - half_diag)
    right = (cx + half_diag, cy)
    bottom = (cx, cy + half_diag)
    left = (cx - half_diag, cy)
    verts = [top, right, bottom, left]

    cmds: list[str] = []
    for i in range(4):
        v_prev = verts[(i - 1) % 4]
        v_curr = verts[i]
        v_next = verts[(i + 1) % 4]
        p_in = _toward(v_curr, v_prev, corner_cut)
        p_out = _toward(v_curr, v_next, corner_cut)
        if i == 0:
            cmds.append(f"M {p_in[0]:.2f},{p_in[1]:.2f}")
        else:
            cmds.append(f"L {p_in[0]:.2f},{p_in[1]:.2f}")
        cmds.append(f"Q {v_curr[0]:.2f},{v_curr[1]:.2f} {p_out[0]:.2f},{p_out[1]:.2f}")
    cmds.append("Z")
    return " ".join(cmds)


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


def _cubic_bezier_dots(
    p0: tuple[float, float],
    c1: tuple[float, float],
    c2: tuple[float, float],
    p1: tuple[float, float],
    n_dots: int,
    radius: float,
    fill: str,
) -> str:
    """Arc-length-uniform circular dots along a cubic Bezier."""
    samples = 200
    pts: list[tuple[float, float]] = []
    cum: list[float] = [0.0]
    for i in range(samples + 1):
        t = i / samples
        u = 1.0 - t
        x = (
            u * u * u * p0[0]
            + 3.0 * u * u * t * c1[0]
            + 3.0 * u * t * t * c2[0]
            + t * t * t * p1[0]
        )
        y = (
            u * u * u * p0[1]
            + 3.0 * u * u * t * c1[1]
            + 3.0 * u * t * t * c2[1]
            + t * t * t * p1[1]
        )
        pts.append((x, y))
        if i > 0:
            cum.append(cum[-1] + math.hypot(x - pts[-2][0], y - pts[-2][1]))
    total_len = cum[-1]
    circles: list[str] = []
    for k in range(n_dots):
        target = (k / max(1, n_dots - 1)) * total_len
        idx = 0
        while idx < samples and cum[idx + 1] < target:
            idx += 1
        seg = max(1e-6, cum[idx + 1] - cum[idx])
        frac = (target - cum[idx]) / seg
        dx = pts[idx][0] + frac * (pts[idx + 1][0] - pts[idx][0])
        dy = pts[idx][1] + frac * (pts[idx + 1][1] - pts[idx][1])
        circles.append(f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="{radius:.2f}" fill="{fill}"/>')
    return "\n".join(circles)


def _merrow_rect_shell(
    W: float,
    H: float,
    bg_fill: str,
    merrow_col: str,
    rx: float = 8.0,
    merrow_w: float = 4.6,
    inner_stitch_col: str | None = None,
    inner_keyline_col: str | None = None,
) -> tuple[str, str]:
    """Return (bg_layer, border_layer) for a rounded-rect woven patch with merrow edge."""
    pad = merrow_w * 0.5 + 1.8
    x, y = pad, pad
    w, h = W - 2.0 * pad, H - 2.0 * pad

    bg = f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" fill="{bg_fill}"/>'

    borders: list[str] = []
    if inner_stitch_col is not None:
        ins = merrow_w * 0.5 + 2.4
        borders.append(
            f'<rect x="{x + ins:.2f}" y="{y + ins:.2f}" '
            f'width="{w - 2.0 * ins:.2f}" height="{h - 2.0 * ins:.2f}" '
            f'rx="{max(2.0, rx - ins * 0.65):.2f}" fill="none" stroke="{inner_stitch_col}" '
            f'stroke-width="0.90" stroke-dasharray="2.6,2.1"/>'
        )
    if inner_keyline_col is not None:
        ins = merrow_w * 0.5 + 3.4
        borders.append(
            f'<rect x="{x + ins:.2f}" y="{y + ins:.2f}" '
            f'width="{w - 2.0 * ins:.2f}" height="{h - 2.0 * ins:.2f}" '
            f'rx="{max(2.0, rx - ins * 0.65):.2f}" fill="none" stroke="{inner_keyline_col}" '
            f'stroke-width="1.20"/>'
        )

    borders.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'rx="{rx:.2f}" fill="none" stroke="{merrow_col}" '
        f'stroke-width="{merrow_w:.2f}" stroke-linejoin="round"/>'
    )
    return bg, "\n".join(borders)


# ---------------------------------------------------------------------------
# 11: ARCH-65 PORTAL WOVEN PATCH (1.75" × 2.10")
# ---------------------------------------------------------------------------

def art_11_arch65_portal_patch(variant: str) -> dict:
    w_in, h_in = 1.75, 2.10
    W, H = w_in * 72.0, h_in * 72.0  # 126.0 × 151.2 pt
    merrow_w = 4.6
    pad = merrow_w * 0.5 + 1.8  # 4.1 pt
    px, py = pad, pad
    pw, ph = W - 2.0 * pad, H - 2.0 * pad  # 117.8 × 143.0 pt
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

    base_y = pb - 3.0

    # Twin Laurentian peaks (exact analytical occlusion, zero crossing lines)
    L_L = (px + 2.0, base_y)
    L_P = (px + 33.5, py + 84.5)
    L_R_full = (px + 65.0, base_y)

    M_L = (px + 42.5, base_y)
    M_P = (px + 80.5, py + 62.5)
    M_R = (pr - 2.0, base_y)

    sw_main = 3.0
    sw_sec = 2.5

    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.38)

    # Clean interior sky clip with crisp night-field halo above both peaks
    halo = 3.6
    sky_poly = _sky_halo_polygon(
        (L_L, L_P, L_R_full),
        (M_L, M_P, M_R),
        base_y=base_y,
        bounds_x=(px, pr),
        top_y=py,
        halo=halo,
    )

    cid_arch = f"p11-arch-{next(_CLIP_SEQ)}"
    cid_sky = f"p11-sky-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_arch}"><path d="{clip_arch}"/></clipPath>\n'
        f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'
    )

    bg = f'<path d="{outer_arch}" fill="{NIGHT_FIELD}"/>'

    # Winter sun/moon in Tao Blue behind mountain halo
    sun_cx = px + pw * 0.42
    sun_cy = py + 48.0
    sun = f'<g clip-path="url(#{cid_sky})"><circle cx="{sun_cx:.2f}" cy="{sun_cy:.2f}" r="21.5" fill="{TAO_BLUE}"/></g>'

    # Tiny 1-fold origami glider (show_keel=False)
    glider = paper_plane_outline(
        cx=px + 87.5,
        cy=py + 35.5,
        scale=0.66,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.4,
        show_keel=False,
    )

    # Crisp geometric snow-cap facet strictly inside Hero Peak apex (exact uniform inward offset!)
    facet_gap = sw_main * 1.55
    m_l_in = _offset_line(M_L, M_P, facet_gap, side=1)
    m_r_in = _offset_line(M_P, M_R, facet_gap, side=1)
    f_apex = _intersect(m_l_in[0], m_l_in[1], m_r_in[0], m_r_in[1])
    f_cut_y = f_apex[1] + 21.0
    horiz_cut = ((px, f_cut_y), (pr, f_cut_y))
    f_right = _intersect(m_r_in[0], m_r_in[1], horiz_cut[0], horiz_cut[1])
    f_left = _intersect(m_l_in[0], m_l_in[1], horiz_cut[0], horiz_cut[1])
    f_spine = (0.5 * (f_left[0] + f_right[0]) + 1.0, f_cut_y - 4.5)
    # Right-slope shadow facet strictly inside Hero Peak, well above moose
    facet_svg = (
        f'<polygon points="{_poly_str([f_apex, f_right, f_spine])}" '
        f'fill="{TAO_BLUE}"/>'
    )

    # Crisp Cream mountain strokes (zero crossing)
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
        pine_tree(px + 18.5, base_y, 22.5, CREAM),
        pine_tree(px + 30.5, base_y, 15.0, CREAM),
    ])

    # Mini Québec moose looking up, centered inside open Hero Peak hollow
    moose = moose_svg(
        x=px + 65.0,
        baseline_y=base_y,
        height=21.5,
        fill=CREAM,
        looking_up=True,
    )

    interior = (
        f'<g clip-path="url(#{cid_arch})">\n'
        f"{sun}\n{glider}\n{facet_svg}\n{p1_line}\n{p2_line}\n{pines}\n{moose}\n"
        f"</g>"
    )

    merrow = (
        f'<path d="{outer_arch}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{merrow_w:.2f}" stroke-linejoin="round"/>'
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, interior, merrow]), defs=defs)
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 12: TAO SQUARE PATCH (NOIR) (1.65" × 1.65")
# ---------------------------------------------------------------------------

def art_12_tao_square_patch_noir(variant: str) -> dict:
    w_in, h_in = 1.65, 1.65
    W, H = w_in * 72.0, h_in * 72.0  # 118.8 × 118.8 pt
    bg, border = _merrow_rect_shell(
        W, H,
        bg_fill=CHARCOAL,
        merrow_col=CREAM,
        rx=9.0,
        merrow_w=4.8,
        inner_stitch_col=STITCH_NOIR,
    )
    tao = _tao_centered(W * 0.5, H * 0.5, size=74.0, body_fill=TAO_BLUE, glasses_stroke=WHITE)
    svg = svg_wrap(w_in, h_in, "\n".join([bg, tao, border]))
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 13: TAO SQUARE PATCH (BLUEPRINT NAVY) (1.65" × 1.65")
# ---------------------------------------------------------------------------

def art_13_tao_square_patch_navy(variant: str) -> dict:
    w_in, h_in = 1.65, 1.65
    W, H = w_in * 72.0, h_in * 72.0  # 118.8 × 118.8 pt
    bg, border = _merrow_rect_shell(
        W, H,
        bg_fill=BLUEPRINT,
        merrow_col=TAO_BLUE,
        rx=9.0,
        merrow_w=4.8,
        inner_keyline_col=CREAM,
    )
    tao = _tao_centered(W * 0.5, H * 0.5, size=68.0, body_fill=TAO_BLUE, glasses_stroke=WHITE)
    svg = svg_wrap(w_in, h_in, "\n".join([bg, tao, border]))
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 14: BOOSTAO RECTANGULAR BAR PATCH (2.75" × 1.15")
# ---------------------------------------------------------------------------

def art_14_boostao_rect_bar_patch(variant: str) -> dict:
    w_in, h_in = 2.75, 1.15
    W, H = w_in * 72.0, h_in * 72.0  # 198.0 × 82.8 pt
    bg, border = _merrow_rect_shell(
        W, H,
        bg_fill=CHARCOAL,
        merrow_col=CREAM,
        rx=7.0,
        merrow_w=4.6,
        inner_stitch_col=STITCH_NOIR,
    )

    target_w = 142.0
    m100 = measure_wordmark("Boostao", 100.0)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    bar_h = 5.4
    bar_gap = 7.2

    _, probe = boostao_wordmark_bar(
        cx=W * 0.5,
        baseline_y=0.0,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    block_mid = 0.5 * (probe["top"] + probe["bottom"])
    baseline_y = (H * 0.5) - block_mid

    word_bar, _ = boostao_wordmark_bar(
        cx=W * 0.5,
        baseline_y=baseline_y,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, word_bar, border]))
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 15: TAO + BOOSTAO HORIZONTAL BADGE (2.95" × 1.20")
# ---------------------------------------------------------------------------

def art_15_tao_boostao_badge_patch(variant: str) -> dict:
    w_in, h_in = 2.95, 1.20
    W, H = w_in * 72.0, h_in * 72.0  # 212.4 × 86.4 pt
    bg, border = _merrow_rect_shell(
        W, H,
        bg_fill=BLUEPRINT,
        merrow_col=TAO_BLUE,
        rx=8.0,
        merrow_w=4.6,
        inner_stitch_col=STITCH_NAVY,
    )

    target_w = 166.0
    tao_s, fs, gap = solve_lockup_scale_for_width(target_w, tao_ratio=1.18, gap_ratio=0.28)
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
    x0 = (W - probe["width"]) * 0.5
    y0 = (H - probe["height"]) * 0.5
    lockup, _ = boostao_lockup(
        x=x0,
        y=y0,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="none",
        font_size=fs,
        gap=gap,
        tao_col=TAO_BLUE,
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, lockup, border]))
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 16: LAURENTIAN DIAMOND PATCH (1.95" × 1.95")
# ---------------------------------------------------------------------------

def art_16_laurentian_diamond_patch(variant: str) -> dict:
    w_in, h_in = 1.95, 1.95
    W, H = w_in * 72.0, h_in * 72.0  # 140.4 × 140.4 pt
    cx, cy = W * 0.5, H * 0.5
    merrow_w = 4.6
    half_diag = cx - (merrow_w * 0.5 + 2.2)  # 65.7 pt

    outer_d = _rounded_diamond_path(cx, cy, half_diag, corner_cut=8.0)
    clip_d = _rounded_diamond_path(cx, cy, half_diag - (merrow_w * 0.5 + 3.0), corner_cut=5.5)

    base_y = cy + 20.0

    # Twin architectural Laurentian peaks (exact occlusion, zero crossing)
    L_L = (cx - 46.0, base_y)
    L_P = (cx - 20.5, cy - 2.5)
    L_R_full = (cx + 5.0, base_y)

    M_L = (cx - 17.0, base_y)
    M_P = (cx + 12.5, cy - 20.0)
    M_R = (cx + 46.0, base_y)

    sw_main = 3.1
    sw_sec = 2.6
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.38)

    sky_poly = _sky_halo_polygon(
        (L_L, L_P, L_R_full),
        (M_L, M_P, M_R),
        base_y=base_y,
        bounds_x=(0.0, W),
        top_y=0.0,
        halo=3.4,
    )

    cid_dia = f"p16-dia-{next(_CLIP_SEQ)}"
    cid_sky = f"p16-sky-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_dia}"><path d="{clip_d}"/></clipPath>\n'
        f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'
    )

    bg = f'<path d="{outer_d}" fill="{BLUEPRINT}"/>'

    # Glowing Tao Blue winter sun above the mountain saddle
    sun_cx, sun_cy, sun_r = cx - 8.5, cy - 24.5, 13.5
    sun = f'<g clip-path="url(#{cid_sky})"><circle cx="{sun_cx:.2f}" cy="{sun_cy:.2f}" r="{sun_r:.2f}" fill="{TAO_BLUE}"/></g>'

    # Clean twin mountain strokes + horizon baseline
    p1_line = (
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p2_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    baseline = (
        f'<line x1="{cx - 46.0:.2f}" y1="{base_y:.2f}" x2="{cx + 46.0:.2f}" y2="{base_y:.2f}" '
        f'stroke="{CREAM}" stroke-width="2.4" stroke-linecap="round"/>'
    )

    # Subtle Boostao Tao Blue datum bar grounding the lower apex of the diamond
    datum_w = 24.0
    datum_h = 3.2
    datum = (
        f'<rect x="{cx - datum_w * 0.5:.2f}" y="{base_y + 7.5:.2f}" '
        f'width="{datum_w:.2f}" height="{datum_h:.2f}" rx="{datum_h * 0.5:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Single clean Laurentian pine centered in the wide right-peak hollow (zero slope crossing)
    pine = pine_tree(cx + 12.5, base_y, 24.0, CREAM)

    interior = (
        f'<g clip-path="url(#{cid_dia})">\n'
        f"{sun}\n{p1_line}\n{p2_line}\n{baseline}\n{pine}\n{datum}\n"
        f"</g>"
    )
    merrow = (
        f'<path d="{outer_d}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{merrow_w:.2f}" stroke-linejoin="round"/>'
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, interior, merrow]), defs=defs)
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 17: CIRCULAR ALPINE MOOSE SEAL (1.90" × 1.90")
# ---------------------------------------------------------------------------

def art_17_circular_alpine_moose_seal(variant: str) -> dict:
    w_in, h_in = 1.90, 1.90
    W, H = w_in * 72.0, h_in * 72.0  # 136.8 × 136.8 pt
    cx, cy = W * 0.5, H * 0.5
    merrow_w = 4.8
    r_outer = cx - (merrow_w * 0.5 + 2.0)  # 64.0 pt
    r_inner_ring = r_outer - 5.6           # 58.4 pt
    r_clip = r_inner_ring - 2.0            # 56.4 pt

    base_y = cy + 23.0

    # Hero Peak (left-center, wide open hollow for moose) + Secondary Peak (right, occluded behind Hero)
    M_L = (cx - 56.0, base_y)
    M_P = (cx - 14.0, cy - 22.0)
    M_R = (cx + 28.0, base_y)

    R_L_full = (cx + 2.0, base_y)
    R_P = (cx + 30.0, cy - 6.0)
    R_R = (cx + 58.0, base_y)

    sw_main = 3.1
    sw_sec = 2.6

    # Right peak's left slope stops cleanly behind Hero Peak's right ridge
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

    cid_disc = f"p17-disc-{next(_CLIP_SEQ)}"
    cid_sky = f"p17-sky-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_disc}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_clip:.2f}"/></clipPath>\n'
        f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'
    )

    bg = f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" fill="{CHARCOAL}"/>'

    # Glowing Tao Blue winter sun upper-right, right in the moose's upward gaze!
    sun_cx, sun_cy, sun_r = cx + 15.5, cy - 26.5, 14.5
    sun = f'<g clip-path="url(#{cid_sky})"><circle cx="{sun_cx:.2f}" cy="{sun_cy:.2f}" r="{sun_r:.2f}" fill="{TAO_BLUE}"/></g>'

    # Clean mountain ridge strokes (zero crossing)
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

    # Québec moose grounded on base_y inside the Hero Peak hollow, gazing up toward the sun
    moose = moose_svg(
        x=cx - 26.0,
        baseline_y=base_y,
        height=25.0,
        fill=CREAM,
        looking_up=True,
    )

    # Crisp Tao Blue datum accent bar centering the lower circular segment
    datum_w = 30.0
    datum_h = 3.2
    datum = (
        f'<rect x="{cx - datum_w * 0.5:.2f}" y="{base_y + 9.0:.2f}" '
        f'width="{datum_w:.2f}" height="{datum_h:.2f}" rx="{datum_h * 0.5:.2f}" fill="{TAO_BLUE}"/>'
    )

    interior = (
        f'<g clip-path="url(#{cid_disc})">\n'
        f"{sun}\n{p_main}\n{p_right}\n{baseline}\n{moose}\n{datum}\n"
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
# 18: CIRCULAR TAO MONOGRAM SEAL (1.80" × 1.80")
# ---------------------------------------------------------------------------

def art_18_circular_tao_monogram_seal(variant: str) -> dict:
    w_in, h_in = 1.80, 1.80
    W, H = w_in * 72.0, h_in * 72.0  # 129.6 × 129.6 pt
    cx, cy = W * 0.5, H * 0.5
    merrow_w = 4.8
    r_outer = cx - (merrow_w * 0.5 + 2.0)  # 60.4 pt
    r_inner_ring = r_outer - 5.8           # 54.6 pt

    bg = f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" fill="{BLUEPRINT}"/>'
    tao = _tao_centered(cx, cy, size=74.0, body_fill=TAO_BLUE, glasses_stroke=WHITE)
    inner_ring = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_inner_ring:.2f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="1.8"/>'
    )
    merrow = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{merrow_w:.2f}"/>'
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, tao, inner_ring, merrow]))
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 19: GLIDER FLIGHT CREST PATCH (2.25" × 1.35")
# ---------------------------------------------------------------------------

def art_19_glider_flight_crest_patch(variant: str) -> dict:
    w_in, h_in = 2.25, 1.35
    W, H = w_in * 72.0, h_in * 72.0  # 162.0 × 97.2 pt
    merrow_w = 4.6
    bg, border = _merrow_rect_shell(
        W, H,
        bg_fill=CHARCOAL,
        merrow_col=CREAM,
        rx=7.5,
        merrow_w=merrow_w,
        inner_stitch_col=STITCH_NOIR,
    )

    pad_in = merrow_w + 3.0
    cid = f"p19-box-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid}">'
        f'<rect x="{pad_in:.2f}" y="{pad_in:.2f}" '
        f'width="{W - 2.0 * pad_in:.2f}" height="{H - 2.0 * pad_in:.2f}" rx="4.0"/>'
        f'</clipPath>'
    )

    base_y = H - 18.0  # 79.2 pt

    # Minimalist two-peak Laurentian ridgeline (exact analytical occlusion, zero crossings)
    L_L = (18.0, base_y)
    L_P = (54.0, 52.0)
    L_R_full = (90.0, base_y)

    M_L = (64.0, base_y)
    M_P = (108.0, 41.0)
    M_R = (144.0, base_y)

    sw_main = 3.0
    sw_sec = 2.5
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.38)

    p1_line = (
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p2_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    baseline = (
        f'<line x1="18.00" y1="{base_y:.2f}" x2="144.00" y2="{base_y:.2f}" '
        f'stroke="{CREAM}" stroke-width="2.2" stroke-linecap="round"/>'
    )

    # Clean 1-fold origami glider soaring above the twin peaks (show_keel=False)
    plane_cx, plane_cy = 99.0, 27.0
    plane_scale = 1.08
    plane_angle = -14.0
    glider = paper_plane_outline(
        cx=plane_cx,
        cy=plane_cy,
        scale=plane_scale,
        angle_deg=plane_angle,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.25,
        show_keel=False,
    )

    # Crisp 4-dot Tao Blue flight arc trailing cleanly behind glider tail above the left peak
    p0 = (43.0, 39.5)
    c1 = (55.0, 34.0)
    c2 = (68.0, 31.8)
    p1 = (78.5, 31.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=4, radius=1.9, fill=TAO_BLUE)

    interior = (
        f'<g clip-path="url(#{cid})">\n'
        f"{trail}\n{glider}\n{p1_line}\n{p2_line}\n{baseline}\n"
        f"</g>"
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, interior, border]), defs=defs)
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# OPTIONS REGISTRY — TRACK 2: SEWN WOVEN PATCHES (11–19)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "11",
        "slug": "11-arch65-portal-patch",
        "name": "Arch-65 Portal Woven Patch",
        "sub": "1.75\" × 2.10\" vertical arch patch · miniature woven tribute to approved Tee #65",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [("Night Field", NIGHT_FIELD), ("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Vertical rounded-top arch woven patch translating approved Tee #65 onto the ribbed tuque cuff: "
            "matte night field, Sunlit Cream merrow frame, Tao Blue winter sun, analytically occluded Laurentian "
            "twin peaks with snow facet, 2 pines, mini Québec moose, and 1-fold glider."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 11 (Arch-65 Portal Woven Patch).\n"
            "Décoration: Écusson tissé cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (1.75\" × 2.10\"): Arche verticale fond nuit #0B1320, soleil Bleu Tao #11AEED, sommets laurentiens, 2 sapins, orignal & avion simple pli.\n"
            "Fichier PDF vectoriel: 11-arch65-portal-patch-front.pdf."
        ),
        "builder": art_11_arch65_portal_patch,
    },
    {
        "num": "12",
        "slug": "12-tao-square-patch-noir",
        "name": "Tao Square Patch (Noir)",
        "sub": "1.65\" × 1.65\" matte #121110 rounded square · Cream merrow border + official Tao",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [("Matte Noir Twill", CHARCOAL), ("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE), ("White", WHITE)],
        "desc": (
            "Classic minimalist square woven patch in matte charcoal twill framed by a crisp Sunlit Cream "
            "merrow edge and centered official Tao Blue Tao mark with crisp white glasses."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 12 (Tao Square Patch · Noir).\n"
            "Décoration: Écusson tissé carré cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (1.65\" × 1.65\"): Fond mat #121110, bordure merrow Crème, mascotte Tao officielle Bleu Tao #11AEED (lunettes blanches).\n"
            "Fichier PDF vectoriel: 12-tao-square-patch-noir-front.pdf."
        ),
        "builder": art_12_tao_square_patch_noir,
    },
    {
        "num": "13",
        "slug": "13-tao-square-patch-navy",
        "name": "Tao Square Patch (Blueprint Navy)",
        "sub": "1.65\" × 1.65\" #092338 Blueprint Navy square · Tao Blue merrow + Cream keyline + Tao",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [("Blueprint Navy", BLUEPRINT), ("Tao Blue", TAO_BLUE), ("Sunlit Cream", CREAM), ("White", WHITE)],
        "desc": (
            "Architectural Blueprint Navy woven square patch featuring a bold Tao Blue merrow-edge frame, "
            "fine inner Sunlit Cream keyline, and optically centered official Tao mark."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 13 (Tao Square Patch · Blueprint Navy).\n"
            "Décoration: Écusson tissé carré cousu avec bordure merrow Bleu Tao #11AEED (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (1.65\" × 1.65\"): Fond Blueprint Navy #092338, filet intérieur Crème #F2EFE9, mascotte Tao officielle Bleu Tao.\n"
            "Fichier PDF vectoriel: 13-tao-square-patch-navy-front.pdf."
        ),
        "builder": art_13_tao_square_patch_navy,
    },
    {
        "num": "14",
        "slug": "14-boostao-rect-bar-patch",
        "name": "Boostao Rectangular Bar Patch",
        "sub": "2.75\" × 1.15\" horizontal #121110 patch · Cream merrow + Boostao over flush Tao Blue bar",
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
            "Horizontal rectangular cuff patch inspired by C'est Beau p. 22 proportions: matte charcoal woven "
            "ground, Sunlit Cream stitched merrow edge, and Outfit-ExtraBold Boostao locked over an optically flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 14 (Boostao Rectangular Bar Patch).\n"
            "Décoration: Écusson tissé rectangulaire cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (2.75\" × 1.15\"): Fond mat #121110, mot-symbole Boostao (Outfit ExtraBold) Crème + barre alignée Bleu Tao #11AEED.\n"
            "Fichier PDF vectoriel: 14-boostao-rect-bar-patch-front.pdf."
        ),
        "builder": art_14_boostao_rect_bar_patch,
    },
    {
        "num": "15",
        "slug": "15-tao-boostao-badge-patch",
        "name": "Tao + Boostao Horizontal Badge",
        "sub": "2.95\" × 1.20\" #092338 Blueprint Navy badge · Tao Blue merrow + official horizontal lockup",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [("Blueprint Navy", BLUEPRINT), ("Tao Blue", TAO_BLUE), ("Sunlit Cream", CREAM), ("White", WHITE)],
        "desc": (
            "Full corporate horizontal woven badge in Blueprint Navy with a crisp Tao Blue merrow border "
            "and the official Boostao horizontal lockup (Tao Blue Tao + Sunlit Cream Outfit-ExtraBold Boostao)."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 15 (Tao + Boostao Horizontal Badge).\n"
            "Décoration: Écusson tissé horizontal cousu avec bordure merrow Bleu Tao #11AEED (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (2.95\" × 1.20\"): Fond Blueprint Navy #092338, signature horizontale officielle Tao Bleu Tao + Boostao Crème #F2EFE9.\n"
            "Fichier PDF vectoriel: 15-tao-boostao-badge-patch-front.pdf."
        ),
        "builder": art_15_tao_boostao_badge_patch,
    },
    {
        "num": "16",
        "slug": "16-laurentian-diamond-patch",
        "name": "Laurentian Diamond Patch",
        "sub": "1.95\" × 1.95\" rotated #092338 diamond · Cream merrow, twin peaks, pine & Tao Blue sun",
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
            "Pure Québec outdoor diamond woven patch echoing C'est Beau p. 22: Blueprint Navy twill, "
            "Sunlit Cream merrow border, architectural twin Laurentian peaks, single spruce, and Tao Blue winter sun — zero text."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 16 (Laurentian Diamond Patch).\n"
            "Décoration: Écusson tissé losange cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (1.95\" × 1.95\"): Losange Blueprint Navy #092338, sommets laurentiens, sapin unique & soleil d'hiver Bleu Tao #11AEED (sans texte).\n"
            "Fichier PDF vectoriel: 16-laurentian-diamond-patch-front.pdf."
        ),
        "builder": art_16_laurentian_diamond_patch,
    },
    {
        "num": "17",
        "slug": "17-circular-alpine-moose-seal",
        "name": "Circular Alpine Moose Seal",
        "sub": "1.90\" × 1.90\" round #121110 disc · Cream merrow + Tao Blue ring, ridge, moose & sun",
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
            "Round heritage woven seal in matte charcoal framed by a Sunlit Cream merrow ring and fine "
            "Tao Blue inner ring, showcasing crisp Laurentian peaks, a Parks-Québec moose silhouette, and a glowing Tao Blue sun — zero text."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 17 (Circular Alpine Moose Seal).\n"
            "Décoration: Écusson tissé rond cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (1.90\" × 1.90\"): Disque mat #121110, anneau intérieur Bleu Tao #11AEED, chaîne alpine, orignal du Québec & soleil Bleu Tao (sans texte).\n"
            "Fichier PDF vectoriel: 17-circular-alpine-moose-seal-front.pdf."
        ),
        "builder": art_17_circular_alpine_moose_seal,
    },
    {
        "num": "18",
        "slug": "18-circular-tao-monogram-seal",
        "name": "Circular Tao Monogram Seal",
        "sub": "1.80\" × 1.80\" round #092338 disc · Cream merrow + Tao Blue inner ring + official Tao",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [("Blueprint Navy", BLUEPRINT), ("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE), ("White", WHITE)],
        "desc": (
            "Clean circular monogram woven patch in deep Blueprint Navy with a crisp Sunlit Cream merrow "
            "border, Tao Blue inner concentric ring, and centered official Tao mark — zero text."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 18 (Circular Tao Monogram Seal).\n"
            "Décoration: Écusson tissé rond cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (1.80\" × 1.80\"): Disque Blueprint Navy #092338, filet Bleu Tao #11AEED, mascotte Tao officielle centrée (sans texte).\n"
            "Fichier PDF vectoriel: 18-circular-tao-monogram-seal-front.pdf."
        ),
        "builder": art_18_circular_tao_monogram_seal,
    },
    {
        "num": "19",
        "slug": "19-glider-flight-crest-patch",
        "name": "Glider Flight Crest Patch",
        "sub": "2.25\" × 1.35\" horizontal #121110 patch · Cream merrow, 1-fold glider & twin ridgeline",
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
            "Sleek horizontal crest patch in matte charcoal with a Sunlit Cream merrow frame, featuring a "
            "clean 1-fold origami glider and dotted Tao Blue flight arc soaring above a minimalist two-peak Laurentian ridgeline — zero text."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 19 (Glider Flight Crest Patch).\n"
            "Décoration: Écusson tissé rectangulaire cousu avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (2.25\" × 1.35\"): Fond mat #121110, avion en papier simple pli Crème/Bleu Tao #11AEED survolant deux sommets laurentiens (sans texte).\n"
            "Fichier PDF vectoriel: 19-glider-flight-crest-patch-front.pdf."
        ),
        "builder": art_19_glider_flight_crest_patch,
    },
]

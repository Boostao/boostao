#!/usr/bin/env python3
"""
Boostao Apparel Batch 7 — Track 4: Outdoor & Editorial Refinement (Options 133–140).

8 refined outdoor, architectural & Tao-window Oversized 190 GSM Tees on stocked
50× Noir (pure 2-ink Sunlit Cream #F2EFE9 + Tao Blue #11AEED, zero gradients):
  • 133 — Open Laurentian Layered     (Frameless 52 editorial scale × 73 3-layer Laurentian ridges + Boostao above)
  • 134 — Patagonia Badge Boostao     (10.2" × 6.8" rounded-rect outdoor patch + occluded peaks, sun, pines, moose + Boostao)
  • 135 — Crowned Arch Boostao        (Bold Boostao + flush Tao Blue bar crowning a tall alpine arch window)
  • 136 — Semicircle Dome Boostao     (9.4" × 6.4" semicircular upper dome window + twin peaks, sun, glider + flush Boostao)
  • 137 — Two-Pane Alpine Tao Vert    (65-proportion tall two-pane window: alpine upper + raw Tao lower + +90° Boostao)
  • 138 — Minimal Skyline Boostao     (Frameless Patagonia/Japanese 3-peak outline skyline + glider + centered Boostao)
  • 139 — Tao 66 Vertical Boostao     (66 cropped Tao window × 65 +90° top-to-bottom vertical Boostao + Tao Blue bar)
  • 140 — Moose Valley Poster         (Horizontal Cream poster frame: open sky, crescent, glider, flanking peaks, hero moose + Boostao)

Non-negotiable Team Consensus rules enforced across all 8 sets:
  1. ALWAYS capital-B `Boostao` in Outfit-ExtraBold (`font-family="Outfit" font-weight="800"`). Zero lowercase `boostao`.
  2. ALL vertical `Boostao` (137, 139) reads TOP-TO-BOTTOM (`rotate(90)`) with even parallel spacing beside the vertical Tao Blue bar.
  3. Zero geometric artefacts: every paper plane uses `show_keel=False`; zero mountain slopes crossing pine trunks or
     foreground peaks; sparse uncluttered pines; refined moon/sun sizing; zero "MONTREAL" or fake coordinates;
     subtle raw Tao (1.65") left chest on all 8 stocked 50× Noir Oversized Tees.
"""
from __future__ import annotations

import itertools
import math

from primitives import (
    CREAM,
    SWATCH_NOIR,
    TAO_BLUE,
    measure_wordmark,
    moose_svg,
    paper_plane_outline,
    pine_tree,
    svg_wrap,
    tao_filled,
)

_CLIP_SEQ = itertools.count(7400)

NOIR_ONLY_TEE_COLORS = [
    {
        "key": "noir",
        "label": "Noir",
        "hex": "#161719",
        "swatch": SWATCH_NOIR,
        "variant": "dark",
        "front_blank": "tee_noir_front",
        "back_blank": "tee_noir_back",
    },
]

NOIR_TEE_BLANK_LABEL = "Oversized 190 GSM Tee (50 Noir · Stocked)"


# ---------------------------------------------------------------------------
# Pure Analytical Geometry & Shared Primitives
# ---------------------------------------------------------------------------

def _intersect(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> tuple[float, float]:
    """Analytical intersection of infinite lines (p1, p2) and (p3, p4)."""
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


def _offset(
    p1: tuple[float, float],
    p2: tuple[float, float],
    dist: float,
    side: int = 1,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Perpendicularly offset line (p1 -> p2) by dist. side=+1 right-hand normal, -1 left-hand."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    ln = math.hypot(dx, dy)
    nx = (-dy / ln) * dist * side
    ny = (dx / ln) * dist * side
    return ((p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny))


def _toward(
    p_from: tuple[float, float],
    p_to: tuple[float, float],
    dist: float,
) -> tuple[float, float]:
    """Step from p_from toward p_to by exact Euclidean distance dist."""
    dx = p_to[0] - p_from[0]
    dy = p_to[1] - p_from[1]
    ln = math.hypot(dx, dy)
    if ln < 1e-9:
        return p_from
    return (p_from[0] + dx * (dist / ln), p_from[1] + dy * (dist / ln))


def _poly_str(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def _tao_centered(
    cx: float,
    cy: float,
    size: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = CREAM,
) -> str:
    s = size / 24.0
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _front_tao_only(
    size_in: float = 1.65,
    body_col: str = TAO_BLUE,
    glasses_col: str | None = CREAM,
) -> tuple[float, float, str, str]:
    """Subtle raw official Tao left-chest mark (1.65" × 1.65")."""
    W = size_in * 72.0
    svg = svg_wrap(size_in, size_in, _tao_centered(W * 0.5, W * 0.5, W * 0.92, body_col, glasses_col))
    return (size_in, size_in, "left_chest", svg)


# ---------------------------------------------------------------------------
# Calibrated Capital-B `Boostao` Typography Helpers (Horizontal & +90° Vertical)
# ---------------------------------------------------------------------------

def _boostao_centered(
    cx: float,
    baseline_y: float,
    font_size: float,
    fill: str = CREAM,
    bar_col: str | None = None,
    bar_h: float | None = None,
    bar_gap: float | None = None,
) -> tuple[str, dict[str, float]]:
    """Optically centered capital-B `Boostao` + optional razor-flush Tao Blue bar."""
    m = measure_wordmark("Boostao", font_size)
    ink_mid = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_mid
    ink_left = text_x + m["ink_left_offset"]
    ink_right = text_x + m["ink_right_offset"]
    ink_w = ink_right - ink_left

    parts = [
        f'<text x="{text_x:.2f}" y="{baseline_y:.2f}" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{font_size:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">Boostao</text>'
    ]
    bottom = baseline_y + m["desc_h"]

    if bar_col is not None:
        bh = bar_h if bar_h is not None else max(4.5, round(font_size * 0.11, 2))
        bgap = bar_gap if bar_gap is not None else max(8.0, round(font_size * 0.16, 2))
        bar_y = baseline_y + bgap
        parts.append(
            f'<rect x="{ink_left:.2f}" y="{bar_y:.2f}" width="{ink_w:.2f}" height="{bh:.2f}" '
            f'rx="{bh / 2.0:.2f}" fill="{bar_col}"/>'
        )
        bottom = bar_y + bh

    return "\n".join(parts), {
        "left": ink_left,
        "right": ink_right,
        "width": ink_w,
        "top": baseline_y - m["cap_h"],
        "bottom": bottom,
        "cap_h": m["cap_h"],
        "baseline_y": baseline_y,
    }


def _boostao_fit_span(
    left_x: float,
    right_x: float,
    top_y: float,
    fill: str = CREAM,
    bar_col: str | None = TAO_BLUE,
    bar_gap: float = 18.0,
    bar_h: float = 14.0,
) -> tuple[str, dict[str, float]]:
    """Render capital-B `Boostao` optically flush across [left_x .. right_x] + optional flush bar."""
    target_w = right_x - left_x
    m100 = measure_wordmark("Boostao", 100.0)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    m = measure_wordmark("Boostao", fs)

    cx = 0.5 * (left_x + right_x)
    baseline_y = top_y + m["cap_h"]
    svg, metrics = _boostao_centered(
        cx=cx,
        baseline_y=baseline_y,
        font_size=fs,
        fill=fill,
        bar_col=bar_col,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    metrics["font_size"] = fs
    return svg, metrics


def _vertical_boostao_down(
    baseline_x: float,
    panel_top: float,
    panel_bottom: float,
    fill: str = CREAM,
) -> tuple[str, dict[str, float]]:
    """Capital-B `Boostao` rotated +90° (TOP-TO-BOTTOM) with pixel-flush top & bottom alignment.

    Under translate(tx, ty) rotate(90):
      - Flat baseline lies vertically at x = baseline_x (parallel to the Tao Blue bar on its left!).
      - Cap tops (`B`, `t`) extend rightward to x = baseline_x + cap_h.
      - Top of `B` aligns flush to panel_top; bottom of final `o` aligns flush to panel_bottom.
    """
    target_h = (panel_bottom - panel_top) - 5.0
    m100 = measure_wordmark("Boostao", 100.0)
    fs = round(100.0 * (target_h / m100["ink_w"]), 2)
    m = measure_wordmark("Boostao", fs)
    tx = baseline_x
    ty = panel_top - m["ink_left_offset"]
    svg = (
        f'<g transform="translate({tx:.2f},{ty:.2f}) rotate(90)">'
        f'<text x="0" y="0" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">Boostao</text>'
        f"</g>"
    )
    return svg, {
        "baseline_x": tx,
        "right": tx + m["cap_h"],
        "width": m["cap_h"],
        "font_size": fs,
    }


def _vertical_layout_down_x(
    W: float,
    pw: float,
    outer_h: float,
    sw: float,
    bar_w: float = 12.0,
    gap_bar: float = 20.0,
    gap_text: float = 20.0,
) -> tuple[float, float, float]:
    """Optically center [window (with outer stroke) + gap_bar + bar + gap_text + +90° Boostao] in W."""
    target_h = outer_h - 5.0
    m100 = measure_wordmark("Boostao", 100.0)
    fs = 100.0 * (target_h / m100["ink_w"])
    cap_h = m100["cap_h"] * (fs / 100.0)

    outer_w = pw + sw
    total_w = outer_w + gap_bar + bar_w + gap_text + cap_h
    outer_l = (W - total_w) / 2.0
    px = round(outer_l + sw * 0.5, 2)
    outer_r = px + pw + sw * 0.5
    bar_x = round(outer_r + gap_bar, 2)
    baseline_x = round(bar_x + bar_w + gap_text, 2)
    return px, bar_x, baseline_x


# ---------------------------------------------------------------------------
# Reusable Analytically Occluded Mountain & Crescent Helpers
# ---------------------------------------------------------------------------

def _occluded_3peaks_with_facets(
    base_y: float,
    M_L: tuple[float, float],
    M_P: tuple[float, float],
    M_R: tuple[float, float],
    m_bl_x: float,
    L_L: tuple[float, float],
    L_P: tuple[float, float],
    L_R_full: tuple[float, float],
    l_bl_x: float | None,
    R_L_full: tuple[float, float],
    R_P: tuple[float, float],
    R_R: tuple[float, float],
    stroke_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    sw_main: float = 6.2,
    sw_sec: float = 5.4,
    sw_right: float | None = None,
    facet_pad_mult: float = 1.75,
) -> str:
    """Analytically occluded 3-peak Laurentian range with exact uniform-inset snow facets."""
    if sw_right is None:
        sw_right = round(sw_sec * 0.96, 2)

    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    I_MR = _intersect(R_L_full, R_P, M_P, M_R)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.28)
    R_start = _toward(I_MR, R_P, sw_right * 0.28)

    pad = sw_main * facet_pad_mult
    base_f_y = base_y - pad
    horiz_f = ((0.0, base_f_y), (1200.0, base_f_y))

    parts: list[str] = []

    # Center Hero Peak right snow facet
    m_l_in = _offset(M_L, M_P, pad, side=1)
    m_r_in = _offset(M_P, M_R, pad, side=1)
    m_top = _intersect(m_l_in[0], m_l_in[1], m_r_in[0], m_r_in[1])
    m_br = _intersect(m_r_in[0], m_r_in[1], horiz_f[0], horiz_f[1])
    m_apex = _toward(m_top, m_br, pad * 0.42)
    m_bl = (m_bl_x, base_f_y)
    parts.append(f'<polygon points="{_poly_str([m_apex, m_br, m_bl])}" fill="{accent_col}"/>')

    # Optional Left Secondary Peak snow facet (strictly outside M_L->M_P)
    if l_bl_x is not None:
        l_l_in = _offset(L_L, L_P, pad, side=1)
        l_r_in = _offset(L_P, L_R_full, pad, side=1)
        m_l_out = _offset(M_L, M_P, pad, side=-1)
        l_top_raw = _intersect(l_l_in[0], l_l_in[1], l_r_in[0], l_r_in[1])
        l_mid = _intersect(l_r_in[0], l_r_in[1], m_l_out[0], m_l_out[1])
        l_br = _intersect(m_l_out[0], m_l_out[1], horiz_f[0], horiz_f[1])
        l_apex = _toward(l_top_raw, l_mid, pad * 0.42)
        l_bl = (l_bl_x, base_f_y)
        parts.append(f'<polygon points="{_poly_str([l_apex, l_mid, l_br, l_bl])}" fill="{accent_col}"/>')

    # Left peak stroke (occluded behind M)
    parts.append(
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw_sec:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    # Right peak stroke (emerging behind M)
    parts.append(
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw_right:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    # Center Hero Peak stroke (foreground unbroken on top)
    parts.append(
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw_main:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    return "\n".join(parts)


def _occluded_2peaks_with_facets(
    base_y: float,
    M_L: tuple[float, float],
    M_P: tuple[float, float],
    M_R: tuple[float, float],
    m_bl_x: float,
    L_L: tuple[float, float],
    L_P: tuple[float, float],
    L_R_full: tuple[float, float],
    l_bl_x: float | None,
    stroke_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    sw_main: float = 6.2,
    sw_sec: float = 5.4,
    facet_pad_mult: float = 1.75,
) -> str:
    """Analytically occluded twin peaks (Hero foreground + Left secondary behind) with uniform-inset facets."""
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.28)

    pad = sw_main * facet_pad_mult
    base_f_y = base_y - pad
    horiz_f = ((0.0, base_f_y), (1200.0, base_f_y))

    parts: list[str] = []

    m_l_in = _offset(M_L, M_P, pad, side=1)
    m_r_in = _offset(M_P, M_R, pad, side=1)
    m_top = _intersect(m_l_in[0], m_l_in[1], m_r_in[0], m_r_in[1])
    m_br = _intersect(m_r_in[0], m_r_in[1], horiz_f[0], horiz_f[1])
    m_apex = _toward(m_top, m_br, pad * 0.42)
    parts.append(f'<polygon points="{_poly_str([m_apex, m_br, (m_bl_x, base_f_y)])}" fill="{accent_col}"/>')

    if l_bl_x is not None:
        l_l_in = _offset(L_L, L_P, pad, side=1)
        l_r_in = _offset(L_P, L_R_full, pad, side=1)
        m_l_out = _offset(M_L, M_P, pad, side=-1)
        l_top_raw = _intersect(l_l_in[0], l_l_in[1], l_r_in[0], l_r_in[1])
        l_mid = _intersect(l_r_in[0], l_r_in[1], m_l_out[0], m_l_out[1])
        l_br = _intersect(m_l_out[0], m_l_out[1], horiz_f[0], horiz_f[1])
        l_apex = _toward(l_top_raw, l_mid, pad * 0.42)
        parts.append(f'<polygon points="{_poly_str([l_apex, l_mid, l_br, (l_bl_x, base_f_y)])}" fill="{accent_col}"/>')

    parts.append(
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw_sec:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    parts.append(
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw_main:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    return "\n".join(parts)


def _single_peak_with_facet(
    base_y: float,
    P_L: tuple[float, float],
    P_P: tuple[float, float],
    P_R: tuple[float, float],
    bl_x: float,
    stroke_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    sw: float = 6.2,
    facet_pad_mult: float = 1.75,
) -> str:
    """Single crisp alpine peak with exact uniform-inset right-flank Tao Blue snow facet."""
    pad = sw * facet_pad_mult
    base_f_y = base_y - pad
    horiz_f = ((0.0, base_f_y), (1200.0, base_f_y))

    l_in = _offset(P_L, P_P, pad, side=1)
    r_in = _offset(P_P, P_R, pad, side=1)
    top = _intersect(l_in[0], l_in[1], r_in[0], r_in[1])
    br = _intersect(r_in[0], r_in[1], horiz_f[0], horiz_f[1])
    apex = _toward(top, br, pad * 0.42)

    facet = f'<polygon points="{_poly_str([apex, br, (bl_x, base_f_y)])}" fill="{accent_col}"/>'
    outline = (
        f'<polyline points="{P_L[0]:.2f},{P_L[1]:.2f} {P_P[0]:.2f},{P_P[1]:.2f} {P_R[0]:.2f},{P_R[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    return f"{facet}\n{outline}"


def _crescent_moon_path(
    cx: float,
    cy: float,
    R: float,
    dx: float,
    dy: float,
    r: float,
    fill: str,
) -> str:
    """True transparent two-arc SVG crescent moon (zero dark overlay hacks)."""
    d = math.hypot(dx, dy)
    if not (abs(R - r) < d < R + r):
        raise ValueError("Circles do not intersect cleanly for crescent")
    a = (R * R - r * r + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, R * R - a * a))
    ux, uy = dx / d, dy / d
    mx, my = cx + a * ux, cy + a * uy
    p1 = (mx + h * (-uy), my + h * ux)
    p2 = (mx - h * (-uy), my - h * ux)
    return (
        f'<path d="M {p1[0]:.2f} {p1[1]:.2f} '
        f'A {R:.2f} {R:.2f} 0 1 1 {p2[0]:.2f} {p2[1]:.2f} '
        f'A {r:.2f} {r:.2f} 0 0 0 {p1[0]:.2f} {p1[1]:.2f} Z" fill="{fill}"/>'
    )


def _star4(cx: float, cy: float, r_out: float, fill: str) -> str:
    """Crisp screenprint-safe 4-point star accent."""
    r_in = r_out * 0.30
    pts = [
        (cx, cy - r_out),
        (cx + r_in, cy - r_in),
        (cx + r_out, cy),
        (cx + r_in, cy + r_in),
        (cx, cy + r_out),
        (cx - r_in, cy + r_in),
        (cx - r_out, cy),
        (cx - r_in, cy - r_in),
    ]
    return f'<polygon points="{_poly_str(pts)}" fill="{fill}"/>'


def _arch_path(px: float, py: float, pw: float, ph: float) -> str:
    r = pw / 2.0
    pr = px + pw
    pb = py + ph
    return (
        f"M {px:.2f},{pb:.2f} "
        f"L {px:.2f},{py + r:.2f} "
        f"A {r:.2f},{r:.2f} 0 0 1 {pr:.2f},{py + r:.2f} "
        f"L {pr:.2f},{pb:.2f} Z"
    )


# ---------------------------------------------------------------------------
# 133: OPEN LAURENTIAN LAYERED (52 EDITORIAL SCALE × 73 3-LAYER RIDGES)
# ---------------------------------------------------------------------------

def art_133_open_laurentian_layered(variant: str) -> dict:
    """133 — Frameless wide outdoor back uniting Option 52 editorial scale with 73's 3-layer Laurentian ridges + Boostao above."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 10.4, 11.0
    W, H = bw * 72.0, bh * 72.0  # 748.8 × 792.0
    cx = W * 0.5  # 374.4

    bar_x = 48.0
    bar_r = W - 48.0  # 700.8
    bar_w = bar_r - bar_x  # 652.8
    base_y = 696.0
    y_val = 594.0  # 34pt+ dark meadow clearance strictly ABOVE tallest pine tip (696 - 68 = 628)!

    # Bold capital-B Boostao optically centered above the wide open Laurentian sky
    wm_svg, _ = _boostao_centered(
        cx=cx,
        baseline_y=124.0,
        font_size=142.0,
        fill=CREAM,
    )

    # 73's refined 3-layer Laurentian Shield ridges scaled across the wide frameless [bar_x .. bar_r] span
    cid_span = f"b7-133-span-{next(_CLIP_SEQ)}"
    cid_back = f"b7-133-back-{next(_CLIP_SEQ)}"

    # Layer 2 (Midground Cream sculpted Laurentian ridge band, smoothly undulating across bar_x..bar_r)
    fg_y0 = 492.0
    fg_top_curve = (
        f"M {bar_x - 8:.1f},{fg_y0:.1f} "
        f"C {bar_x + 92:.1f},{416.0:.1f} {bar_x + 196:.1f},{420.0:.1f} {bar_x + 306:.1f},{486.0:.1f} "
        f"C {bar_x + 412:.1f},{548.0:.1f} {bar_x + 536:.1f},{454.0:.1f} {bar_r + 8:.1f},{498.0:.1f}"
    )
    fg_band_path = (
        f"{fg_top_curve} "
        f"L {bar_r + 8:.1f},{y_val - 26:.1f} "
        f"C {bar_x + 482:.1f},{y_val - 54:.1f} {bar_x + 218:.1f},{y_val - 8:.1f} {bar_x - 8:.1f},{y_val - 36:.1f} Z"
    )

    # Exact 16pt dark-fabric separation channel between Layer 1 (back Tao Blue ridge) & Layer 2 (Cream band)
    gap = 16.0
    sky_above_fg = (
        f"M {bar_x - 10:.1f},{160.0:.1f} L {bar_r + 10:.1f},{160.0:.1f} "
        f"L {bar_r + 10:.1f},{498.0 - gap:.1f} "
        f"C {bar_x + 536:.1f},{454.0 - gap:.1f} {bar_x + 412:.1f},{548.0 - gap:.1f} {bar_x + 306:.1f},{486.0 - gap:.1f} "
        f"C {bar_x + 196:.1f},{420.0 - gap:.1f} {bar_x + 92:.1f},{416.0 - gap:.1f} {bar_x - 10:.1f},{fg_y0 - gap:.1f} Z"
    )

    # Layer 1 (Taller distant Tao Blue Laurentian massif rising gracefully behind Layer 2)
    bg_ridge_path = (
        f"M {bar_x - 8:.1f},{432.0:.1f} "
        f"C {bar_x + 84:.1f},{356.0:.1f} {bar_x + 188:.1f},{362.0:.1f} {bar_x + 286:.1f},{404.0:.1f} "
        f"C {bar_x + 394:.1f},{312.0:.1f} {bar_x + 528:.1f},{316.0:.1f} {bar_r + 8:.1f},{414.0:.1f} "
        f"L {bar_r + 8:.1f},{y_val:.1f} L {bar_x - 8:.1f},{y_val:.1f} Z"
    )

    # Layer 3 (Sweeping foreground Tao Blue foothill ribbon 16pt below Cream band, 28pt+ above pine tips)
    low_foothill = (
        f'<path d="M {bar_x + 2:.1f},{y_val - 18:.1f} '
        f'C {bar_x + 218:.1f},{y_val + 10:.1f} {bar_x + 482:.1f},{y_val - 36:.1f} {bar_r - 2:.1f},{y_val - 8:.1f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="6.0" stroke-linecap="round"/>'
    )

    defs = (
        f'<clipPath id="{cid_span}"><rect x="{bar_x:.1f}" y="290.0" width="{bar_w:.1f}" height="340.0"/></clipPath>\n'
        f'<clipPath id="{cid_back}"><path d="{sky_above_fg}"/></clipPath>'
    )

    arc_d = "M 244.0 286.0 Q 392.0 184.0 540.0 226.0"

    parts = [
        # Crisp capital-B Boostao header + flush Tao Blue hairline rule
        wm_svg,
        f'<rect x="{bar_x:.1f}" y="152.0" width="{bar_w:.1f}" height="5.0" rx="2.5" fill="{TAO_BLUE}"/>',

        # Refined small moon in open upper-left sky
        f'<circle cx="158.0" cy="264.0" r="34.0" fill="{CREAM}"/>',

        # Single soaring arc + crisp single-fold paper glider (show_keel=False!)
        f'<path d="{arc_d}" fill="none" stroke="{TAO_BLUE}" stroke-width="4.0" '
        f'stroke-dasharray="11,9" stroke-linecap="round"/>',
        paper_plane_outline(610.0, 214.0, 2.55, -15.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False),

        # 3-layer Laurentian Shield ridges cleanly clipped to editorial span [bar_x .. bar_r]
        f'<g clip-path="url(#{cid_span})">\n'
        f'  <g clip-path="url(#{cid_back})"><path d="{bg_ridge_path}" fill="{TAO_BLUE}"/></g>\n'
        f'  <path d="{fg_band_path}" fill="{CREAM}"/>\n'
        f'  {low_foothill}\n'
        f"</g>",

        # Sparse uncluttered Laurentian spruces strictly below ridge layer (34pt+ dark meadow clearance!)
        pine_tree(112.0, base_y, 68.0, CREAM),
        pine_tree(166.0, base_y, 46.0, CREAM),
        pine_tree(624.0, base_y, 66.0, CREAM),

        # Subtle Québec moose centered in open sunlit valley looking up at the glider
        moose_svg(326.0, base_y, 68.0, CREAM, looking_up=True),

        # Crisp ground baseline + bold flush Tao Blue base anchor bar
        f'<line x1="{bar_x:.1f}" y1="{base_y + 1.8:.1f}" x2="{bar_r:.1f}" y2="{base_y + 1.8:.1f}" '
        f'stroke="{CREAM}" stroke-width="5.4" stroke-linecap="round"/>',
        f'<rect x="{bar_x:.1f}" y="{base_y + 20.0:.1f}" width="{bar_w:.1f}" height="14.0" rx="7.0" fill="{TAO_BLUE}"/>',
    ]
    back = svg_wrap(bw, bh, "\n".join(parts), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 134: PATAGONIA BADGE BOOSTAO (10.2" × 6.8" HORIZONTAL OUTDOOR PATCH)
# ---------------------------------------------------------------------------

def art_134_patagonia_badge_boostao(variant: str) -> dict:
    """134 — Clean horizontal rounded-rect outdoor patch (10.2" × 6.8") + occluded peaks, sun, 2 pines, moose, glider & Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 10.2, 6.8
    W, H = bw * 72.0, bh * 72.0  # 734.4 × 489.6
    cx = W * 0.5  # 367.2

    px0, py0 = 20.0, 18.0
    pw, ph = W - 40.0, H - 36.0  # 694.4 × 453.6
    base_y = 304.0

    peaks = _occluded_3peaks_with_facets(
        base_y=base_y,
        M_L=(254.0, base_y),
        M_P=(382.0, 102.0),
        M_R=(514.0, base_y),
        m_bl_x=424.0,
        L_L=(86.0, base_y),
        L_P=(194.0, 162.0),
        L_R_full=(302.0, base_y),
        l_bl_x=204.0,
        R_L_full=(456.0, base_y),
        R_P=(560.0, 174.0),
        R_R=(656.0, base_y),
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=6.2,
        sw_sec=5.4,
    )

    wm_svg, _ = _boostao_centered(
        cx=cx,
        baseline_y=414.0,
        font_size=114.0,
        fill=CREAM,
        bar_col=TAO_BLUE,
        bar_h=11.0,
        bar_gap=15.0,
    )

    parts = [
        # Crisp rounded-rect horizontal outdoor patch border
        f'<rect x="{px0:.1f}" y="{py0:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="34.0" '
        f'fill="none" stroke="{CREAM}" stroke-width="6.6"/>',

        # Refined small winter sun in upper-left open sky
        f'<circle cx="132.0" cy="84.0" r="25.0" fill="{TAO_BLUE}"/>',

        # Crisp single-fold paper glider soaring in upper-right sky (show_keel=False!)
        f'<path d="M 464.0 104.0 Q 516.0 76.0 556.0 90.0" fill="none" stroke="{TAO_BLUE}" '
        f'stroke-width="3.6" stroke-dasharray="9,8" stroke-linecap="round"/>',
        paper_plane_outline(606.0, 88.0, 2.15, -14.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False),

        # Analytically occluded Laurentian peaks + uniform-inset Tao Blue snow facets
        peaks,

        # 2 sparse uncluttered spruces strictly inside left & right hollows (32pt+ slope clearance!)
        pine_tree(146.0, base_y, 50.0, CREAM),
        pine_tree(584.0, base_y, 50.0, CREAM),

        # Subtle Québec moose centered in open sunlit valley [254..424]
        moose_svg(322.0, base_y, 52.0, CREAM, looking_up=True),

        # Crisp interior horizon divider anchoring scene above Boostao
        f'<line x1="{px0:.1f}" y1="{base_y:.1f}" x2="{px0 + pw:.1f}" y2="{base_y:.1f}" '
        f'stroke="{CREAM}" stroke-width="5.4"/>',

        # Bold capital-B Boostao flush across the patch base
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 135: CROWNED ARCH BOOSTAO (BOLD BOOSTAO + BAR CROWNING A TALL ARCH)
# ---------------------------------------------------------------------------

def art_135_crowned_arch_boostao(variant: str) -> dict:
    """135 — Fresh architectural composition: bold Boostao + flush Tao Blue bar crowning a tall alpine arch."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.4, 11.4
    W, H = bw * 72.0, bh * 72.0  # 604.8 × 820.8

    sw = 6.4
    pw = 472.0
    px = round((W - pw) * 0.5, 2)  # 66.4
    pr = px + pw  # 538.4
    outer_l = px - sw * 0.5  # 63.2
    outer_r = pr + sw * 0.5  # 541.6

    # Crown header: bold capital-B Boostao optically flush to arch outer span + flush Tao Blue bar
    crown_svg, crown_m = _boostao_fit_span(
        left_x=outer_l,
        right_x=outer_r,
        top_y=24.0,
        fill=CREAM,
        bar_col=TAO_BLUE,
        bar_gap=18.0,
        bar_h=14.0,
    )

    # Tall arch frame cleanly below the crown bar
    py = round(crown_m["bottom"] + 30.0, 2)  # ~180.0
    pb = H - 24.0  # 796.8
    ph = pb - py  # ~616.8
    ap = _arch_path(px, py, pw, ph)
    cid = f"b7-135-arch-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>'

    floor_y = pb - 4.0
    y_mtn = floor_y - 102.0  # 28pt+ pure dark clearance strictly ABOVE tallest pine tip!

    peaks = _occluded_3peaks_with_facets(
        base_y=y_mtn,
        M_L=(px + 118.0, y_mtn),
        M_P=(px + 252.0, py + 286.0),
        M_R=(px + 402.0, y_mtn),
        m_bl_x=px + 292.0,
        L_L=(px - 18.0, y_mtn),
        L_P=(px + 96.0, py + 378.0),
        L_R_full=(px + 224.0, y_mtn),
        l_bl_x=px + 84.0,
        R_L_full=(px + 318.0, y_mtn),
        R_P=(px + 398.0, py + 388.0),
        R_R=(pr + 18.0, y_mtn),
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=6.0,
        sw_sec=5.2,
    )

    moon = f'<circle cx="{px + 138.0:.1f}" cy="{py + 178.0:.1f}" r="32.0" fill="{TAO_BLUE}"/>'
    glider_arc = (
        f'<path d="M {px + 186.0:.1f} {py + 216.0:.1f} Q {px + 254.0:.1f} {py + 158.0:.1f} {px + 306.0:.1f} {py + 178.0:.1f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="3.4" stroke-dasharray="9,8" stroke-linecap="round"/>'
    )
    glider = paper_plane_outline(
        cx=px + 348.0,
        cy=py + 170.0,
        scale=2.02,
        angle_deg=-16.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.10,
        show_keel=False,
    )

    mtn_base = (
        f'<line x1="{px:.2f}" y1="{y_mtn:.2f}" x2="{pr:.2f}" y2="{y_mtn:.2f}" '
        f'stroke="{CREAM}" stroke-width="3.8"/>'
    )

    # Sparse uncluttered foreground pines & valley moose strictly below y_mtn (ZERO slope crossings!)
    pines = "\n".join([
        pine_tree(px + 62.0, floor_y, 74.0, CREAM),
        pine_tree(px + 104.0, floor_y, 48.0, CREAM),
        pine_tree(pr - 62.0, floor_y, 70.0, CREAM),
    ])
    moose = moose_svg(px + 206.0, floor_y, 64.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{glider_arc}\n{glider}\n{peaks}\n{mtn_base}\n{pines}\n{moose}\n"
        f"</g>"
    )
    arch_frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'

    back = svg_wrap(bw, bh, "\n".join([crown_svg, scene, arch_frame]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 136: SEMICIRCLE DOME BOOSTAO (9.4" × 6.4" UPPER DOME WINDOW + FLUSH BOOSTAO)
# ---------------------------------------------------------------------------

def art_136_semicircle_dome_boostao(variant: str) -> dict:
    """136 — Semicircular upper dome window (9.4" × 6.4") on crisp flat baseline + twin peaks, sun, pines, moose, glider & flush Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 9.4, 6.4
    W, H = bw * 72.0, bh * 72.0  # 676.8 × 460.8
    cx = W * 0.5  # 338.4

    sw = 6.6
    R = 268.0
    base_y = 290.0  # Dome apex at y = 22.0
    x_l = cx - R  # 70.4
    x_r = cx + R  # 606.4
    outer_l = x_l - sw * 0.5
    outer_r = x_r + sw * 0.5

    dome_path = (
        f"M {x_l:.2f},{base_y:.2f} "
        f"A {R:.2f},{R:.2f} 0 0 1 {x_r:.2f},{base_y:.2f} Z"
    )
    cid = f"b7-136-dome-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{dome_path}"/></clipPath>'

    # Analytically occluded twin peaks inside the semicircular dome with generous hollows for sparse pines & moose
    peaks = _occluded_2peaks_with_facets(
        base_y=base_y,
        M_L=(228.0, base_y),
        M_P=(384.0, 150.0),
        M_R=(532.0, base_y),
        m_bl_x=430.0,
        L_L=(80.0, base_y),
        L_P=(202.0, 196.0),
        L_R_full=(318.0, base_y),
        l_bl_x=198.0,
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=6.2,
        sw_sec=5.4,
    )

    # Small Tao Blue winter sun & single-fold glider cleanly inside upper dome sky (32pt+ clear of peak apex & arc!)
    sun = f'<circle cx="{cx - 94.0:.1f}" cy="112.0" r="24.0" fill="{TAO_BLUE}"/>'
    glider = paper_plane_outline(
        cx=cx + 98.0,
        cy=110.0,
        scale=1.88,
        angle_deg=-15.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.05,
        show_keel=False,
    )

    # 2 sparse spruces with verified clearance from slopes, facets & dome walls!
    # Left pine inside L hollow [80..212], right pine cleanly between M_R=532 and right dome arc x=606.4!
    pines = "\n".join([
        pine_tree(152.0, base_y, 46.0, CREAM),
        pine_tree(566.0, base_y, 42.0, CREAM),
    ])

    # Subtle Québec moose in wide open central sunlit valley [228..430]
    moose = moose_svg(300.0, base_y, 56.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{sun}\n{glider}\n{peaks}\n{pines}\n{moose}\n"
        f"</g>"
    )
    dome_frame = (
        f'<path d="{dome_path}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    )

    # Optically flush capital-B Boostao + Tao Blue underline bar anchored cleanly below baseline
    wm_svg, _ = _boostao_fit_span(
        left_x=outer_l,
        right_x=outer_r,
        top_y=base_y + 20.0,
        fill=CREAM,
        bar_col=TAO_BLUE,
        bar_gap=15.0,
        bar_h=12.0,
    )

    back = svg_wrap(bw, bh, "\n".join([scene, dome_frame, wm_svg]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 137: TWO-PANE ALPINE TAO VERT (65 PROPORTION + +90° TOP-TO-BOTTOM BOOSTAO)
# ---------------------------------------------------------------------------

def art_137_two_pane_alpine_tao_vert(variant: str) -> dict:
    """137 — Tall two-pane architectural window (65 proportion): upper alpine pane + lower raw Tao pane + vertical Tao Blue bar & +90° Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.6, 11.2
    W, H = bw * 72.0, bh * 72.0  # 619.2 × 806.4

    sw = 6.2
    pw = 356.0
    ph = 740.0
    py = round((H - ph) * 0.5, 2)  # 33.2
    pb = py + ph  # 773.2
    outer_t = py - sw * 0.5
    outer_b = pb + sw * 0.5
    outer_h = outer_b - outer_t

    px, bar_x, baseline_x = _vertical_layout_down_x(
        W=W,
        pw=pw,
        outer_h=outer_h,
        sw=sw,
        bar_w=12.0,
        gap_bar=20.0,
        gap_text=20.0,
    )
    pr = px + pw

    # Two-pane architectural split: tall alpine upper pane + compact raw Tao lower pane
    upper_h = 556.0
    lower_h = ph - upper_h  # 184.0
    ym = py + upper_h  # 589.2

    cid_up = f"b7-137-up-{next(_CLIP_SEQ)}"
    cid_lo = f"b7-137-lo-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_up}"><rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{upper_h:.2f}"/></clipPath>\n'
        f'<clipPath id="{cid_lo}"><rect x="{px:.2f}" y="{ym:.2f}" width="{pw:.2f}" height="{lower_h:.2f}"/></clipPath>'
    )

    # Upper Alpine Pane: serene midnight sky + occluded 3-peak massif strictly above foreground meadow!
    upper_floor = ym - 3.0
    y_mtn = upper_floor - 96.0  # 28pt+ dark air above tallest pine tip (zero crossings!)

    moon = f'<circle cx="{px + 96.0:.1f}" cy="{py + 110.0:.1f}" r="33.0" fill="{TAO_BLUE}"/>'
    glider = paper_plane_outline(
        cx=px + 258.0,
        cy=py + 114.0,
        scale=1.90,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.10,
        show_keel=False,
    )

    peaks = _occluded_3peaks_with_facets(
        base_y=y_mtn,
        M_L=(px + 96.0, y_mtn),
        M_P=(px + 196.0, py + 236.0),
        M_R=(px + 314.0, y_mtn),
        m_bl_x=px + 224.0,
        L_L=(px - 18.0, y_mtn),
        L_P=(px + 68.0, py + 318.0),
        L_R_full=(px + 162.0, y_mtn),
        l_bl_x=px + 66.0,
        R_L_full=(px + 232.0, y_mtn),
        R_P=(px + 296.0, py + 328.0),
        R_R=(pr + 18.0, y_mtn),
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=5.8,
        sw_sec=5.0,
    )
    mtn_base = (
        f'<line x1="{px:.2f}" y1="{y_mtn:.2f}" x2="{pr:.2f}" y2="{y_mtn:.2f}" '
        f'stroke="{CREAM}" stroke-width="3.4"/>'
    )
    pines = "\n".join([
        pine_tree(px + 48.0, upper_floor, 68.0, CREAM),
        pine_tree(pr - 48.0, upper_floor, 64.0, CREAM),
    ])
    moose = moose_svg(px + 144.0, upper_floor, 58.0, CREAM, looking_up=True)

    upper_pane = (
        f'<g clip-path="url(#{cid_up})">\n'
        f"{moon}\n{glider}\n{peaks}\n{mtn_base}\n{pines}\n{moose}\n"
        f"</g>"
    )

    # Compact Lower Pane: clean centered official raw Tao Blue Tao with Cream pill glasses
    lower_pane = (
        f'<g clip-path="url(#{cid_lo})">\n'
        f'{_tao_centered(px + pw * 0.5, ym + lower_h * 0.5, 132.0, TAO_BLUE, CREAM)}\n'
        f"</g>"
    )

    frame = (
        f'<rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{ph:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>\n'
        f'<line x1="{px:.2f}" y1="{ym:.2f}" x2="{pr:.2f}" y2="{ym:.2f}" '
        f'stroke="{CREAM}" stroke-width="{sw:.2f}"/>'
    )

    vbar = (
        f'<rect x="{bar_x:.2f}" y="{outer_t:.2f}" width="12.00" height="{outer_h:.2f}" '
        f'rx="6.00" fill="{TAO_BLUE}"/>'
    )
    vtext, _ = _vertical_boostao_down(baseline_x, outer_t, outer_b, CREAM)

    back = svg_wrap(bw, bh, "\n".join([upper_pane, lower_pane, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 138: MINIMAL SKYLINE BOOSTAO (PATAGONIA / JAPANESE MINIMALISM)
# ---------------------------------------------------------------------------

def art_138_minimal_skyline_boostao(variant: str) -> dict:
    """138 — Ultra-clean frameless Patagonia/Japanese minimalism: 3-peak outline skyline, subtle snow facets, small sun, lone moose, 2 tiny spruces, single-fold glider & centered Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 10.2, 6.8
    W, H = bw * 72.0, bh * 72.0  # 734.4 × 489.6
    cx = W * 0.5  # 367.2

    wm_svg, wm = _boostao_centered(
        cx=cx,
        baseline_y=424.0,
        font_size=172.0,
        fill=CREAM,
        bar_col=TAO_BLUE,
        bar_h=9.5,
        bar_gap=18.0,
    )
    il, ir = wm["left"], wm["right"]
    iw = wm["width"]

    def rx(u: float) -> float:
        return il + u * iw

    base_y = 274.0
    sw = 6.0

    # Continuous monotonic-x 3-peak Cream outline skyline (0 crossings by construction!)
    P0 = (il, base_y)
    P1 = (rx(0.24), 132.0)   # Left peak
    P2 = (rx(0.38), 196.0)   # Left saddle
    P3 = (rx(0.55), 64.0)    # Hero central peak
    P4 = (rx(0.74), 192.0)   # Right saddle
    P5 = (rx(0.86), 144.0)   # Right minor peak
    P6 = (ir, base_y)

    pad = sw * 2.15  # ~12.9pt crisp uniform breathing channel

    # Hero Peak (P3) understated Tao Blue snow facet (stops high at y=166 so valley stays airy)
    h_l_in = _offset(P2, P3, pad, side=1)
    h_r_in = _offset(P3, P4, pad, side=1)
    h_top = _intersect(h_l_in[0], h_l_in[1], h_r_in[0], h_r_in[1])
    h_cut_y = 166.0
    h_br = _intersect(h_r_in[0], h_r_in[1], (0.0, h_cut_y), (W, h_cut_y))
    h_apex = _toward(h_top, h_br, pad * 0.35)
    h_bl = (rx(0.58), h_cut_y)

    # Left Peak (P1) understated Tao Blue snow facet (stops high at y=194)
    l_l_in = _offset(P0, P1, pad, side=1)
    l_r_in = _offset(P1, P2, pad, side=1)
    l_top = _intersect(l_l_in[0], l_l_in[1], l_r_in[0], l_r_in[1])
    l_cut_y = 194.0
    l_br = _intersect(l_r_in[0], l_r_in[1], (0.0, l_cut_y), (W, l_cut_y))
    l_apex = _toward(l_top, l_br, pad * 0.35)
    l_bl = (rx(0.265), l_cut_y)

    ridge_pts = _poly_str([P0, P1, P2, P3, P4, P5, P6])

    parts = [
        # Small refined Tao Blue winter sun in open upper-left sky
        f'<circle cx="{rx(0.105):.2f}" cy="84.0" r="22.0" fill="{TAO_BLUE}"/>',

        # Sleek single-fold paper glider soaring cleanly in open upper-right sky (show_keel=False!)
        paper_plane_outline(rx(0.84), 84.0, 1.72, -14.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False),

        # Two subtle uniform-inset Tao Blue snow facets
        f'<polygon points="{_poly_str([l_apex, l_br, l_bl])}" fill="{TAO_BLUE}"/>',
        f'<polygon points="{_poly_str([h_apex, h_br, h_bl])}" fill="{TAO_BLUE}"/>',

        # Single crisp continuous Cream 3-peak skyline
        f'<polyline points="{ridge_pts}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>',

        # 2 tiny minimalist spruces cleanly in wide open valleys (40pt+ clear of ridgeline!)
        pine_tree(rx(0.165), base_y, 38.0, CREAM),
        pine_tree(rx(0.795), base_y, 36.0, CREAM),

        # Lone calm Québec moose in wide serene center clearing
        moose_svg(rx(0.455), base_y, 50.0, CREAM, looking_up=False),

        # Crisp horizon baseline 100% optically flush with Boostao
        f'<rect x="{il:.2f}" y="{base_y - 2.0:.2f}" width="{iw:.2f}" height="5.6" rx="2.8" fill="{CREAM}"/>',

        # Bold centered capital-B Boostao + understated flush Tao Blue bar
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 139: TAO 66 VERTICAL BOOSTAO (66 CROPPED TAO WINDOW × 65 +90° BOOSTAO)
# ---------------------------------------------------------------------------

def art_139_tao66_vertical_boostao(variant: str) -> dict:
    """139 — Unites 66 (Cropped Tao Window) & 65 (+90° vertical Boostao): tall architectural Cream window with giant cropped official Tao + vertical Tao Blue bar & top-to-bottom Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 9.0, 10.6
    W, H = bw * 72.0, bh * 72.0  # 648.0 × 763.2

    sw = 7.2
    pw = 408.0
    ph = 688.0
    py = round((H - ph) * 0.5, 2)  # 37.6
    pb = py + ph  # 725.6
    outer_t = py - sw * 0.5
    outer_b = pb + sw * 0.5
    outer_h = outer_b - outer_t

    px, bar_x, baseline_x = _vertical_layout_down_x(
        W=W,
        pw=pw,
        outer_h=outer_h,
        sw=sw,
        bar_w=12.0,
        gap_bar=20.0,
        gap_text=20.0,
    )

    cid = f"b7-139-tao-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{ph:.2f}"/></clipPath>'

    # Iconic giant official Tao peering cleanly out from the bottom sill of the tall architectural window
    # Optical width at tao_size=482: 18.76 * (482/24) = 376.8pt -> clean 12pt gutter inside 400.8pt clear opening!
    tao_size = 482.0
    s = tao_size / 24.0
    tao_x = (px + pw * 0.50) - 12.0 * s
    tao_y = pb - 18.1 * s  # Pill glasses sit crisp & unobstructed right over the sill; lower cheeks crop cleanly!
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    frame = (
        f'<rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{ph:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>'
    )
    vbar = (
        f'<rect x="{bar_x:.2f}" y="{outer_t:.2f}" width="12.00" height="{outer_h:.2f}" '
        f'rx="6.00" fill="{TAO_BLUE}"/>'
    )
    vtext, _ = _vertical_boostao_down(baseline_x, outer_t, outer_b, CREAM)

    back = svg_wrap(bw, bh, "\n".join([giant_tao, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 140: MOOSE VALLEY POSTER (HORIZONTAL CREAM POSTER FRAME + HERO MOOSE)
# ---------------------------------------------------------------------------

def art_140_moose_valley_poster(variant: str) -> dict:
    """140 — Crisp horizontal Cream poster frame with open sky, sleek crescent moon, single-fold glider, sharp flanking peaks framing wide central valley for hero moose, anchored by flush Boostao below."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 10.2, 8.0
    W, H = bw * 72.0, bh * 72.0  # 734.4 × 576.0
    cx = W * 0.5  # 367.2

    sw = 6.6
    fx, fy = 36.0, 24.0
    fw = W - 2.0 * fx  # 662.4
    fh = 342.0
    fr = fx + fw  # 698.4
    fb = fy + fh  # 366.0
    outer_l = fx - sw * 0.5
    outer_r = fr + sw * 0.5
    outer_b = fb + sw * 0.5

    cid = f"b7-140-poster-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><rect x="{fx:.2f}" y="{fy:.2f}" width="{fw:.2f}" height="{fh:.2f}"/></clipPath>'

    floor_y = fb - 2.0

    # Generous open midnight sky: sleek analytical Cream crescent moon, 2 subtle stars & soaring single-fold glider
    crescent = _crescent_moon_path(cx=134.0, cy=96.0, R=30.0, dx=14.0, dy=-8.0, r=24.5, fill=CREAM)
    stars = "\n".join([
        _star4(258.0, 74.0, 9.0, TAO_BLUE),
        _star4(436.0, 68.0, 8.0, CREAM),
    ])
    glider_arc = (
        f'<path d="M 466.0 132.0 Q 518.0 98.0 554.0 106.0" fill="none" stroke="{TAO_BLUE}" '
        f'stroke-width="3.6" stroke-dasharray="9,8" stroke-linecap="round"/>'
    )
    glider = paper_plane_outline(
        cx=602.0,
        cy=98.0,
        scale=2.05,
        angle_deg=-14.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.05,
        show_keel=False,
    )

    # Sharp flanking peaks framing a wide, 100% open central valley [288 .. 446] for the hero moose silhouette!
    left_peak = _single_peak_with_facet(
        base_y=floor_y,
        P_L=(fx - 14.0, floor_y),
        P_P=(174.0, 174.0),
        P_R=(288.0, floor_y),
        bl_x=190.0,
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw=6.2,
    )
    right_peak = _single_peak_with_facet(
        base_y=floor_y,
        P_L=(446.0, floor_y),
        P_P=(560.0, 162.0),
        P_R=(fr + 14.0, floor_y),
        bl_x=576.0,
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw=6.2,
    )

    # 2 sparse flanking spruces tucked cleanly inside the open sunlit left hollows of each flanking peak
    # Left pine at x=104 (left slope at y=312 is x=61 -> 20pt+ clear; right edge 127 vs facet bl_x=190 -> 63pt clear!)
    # Right pine at x=516 (left slope at y=316 is x=473 -> 22pt+ clear; right edge 537 vs facet bl_x=576 -> 39pt clear!)
    pines = "\n".join([
        pine_tree(104.0, floor_y, 50.0, CREAM),
        pine_tree(516.0, floor_y, 48.0, CREAM),
    ])

    # Proud hero Québec moose centered cleanly in the wide open central valley [288 .. 446]
    moose = moose_svg(cx - 48.0, floor_y, 90.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{crescent}\n{stars}\n{glider_arc}\n{glider}\n"
        f"{left_peak}\n{right_peak}\n{pines}\n{moose}\n"
        f"</g>"
    )
    frame = (
        f'<rect x="{fx:.2f}" y="{fy:.2f}" width="{fw:.2f}" height="{fh:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>'
    )

    # Optically flush capital-B Boostao + Tao Blue anchor bar directly below poster frame
    wm_svg, _ = _boostao_fit_span(
        left_x=outer_l,
        right_x=outer_r,
        top_y=outer_b + 22.0,
        fill=CREAM,
        bar_col=TAO_BLUE,
        bar_gap=16.0,
        bar_h=15.0,
    )

    back = svg_wrap(bw, bh, "\n".join([scene, frame, wm_svg]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# BATCH 7 · TRACK 4 OUTDOOR & EDITORIAL REFINEMENT REGISTRY (OPTIONS 133–140)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "133",
        "slug": "133-open-laurentian-layered",
        "name": "Open Laurentian Layered",
        "sub": "Frameless 52 scale × 73 3-layer Laurentian ridges + Boostao above",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir Stocked · 2-Ink",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Frameless wide outdoor back on stocked Noir uniting Option 52's airy editorial scale with "
            "Option 73's refined 3-layer Laurentian ridges (distant Tao Blue massif, sculpted Cream ridge band "
            "with crisp separation channel, and sweeping Tao Blue foothill ribbon), crowned by capital-B Boostao, "
            "a refined small moon, a single-fold soaring glider, sparse spruces, and a valley moose."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 133 (Open Laurentian Layered).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute (Bleu Tao + lunettes Crème).\n"
            "• Dos complet (10.40\" × 11.00\"): Boostao en tête + petite lune + avion simple pli + 3 couches de crêtes laurentiennes + 3 épinettes + orignal.\n"
            "Fichiers PDF vectoriels: 133-open-laurentian-layered-front.pdf & 133-open-laurentian-layered-back.pdf."
        ),
        "builder": art_133_open_laurentian_layered,
    },
    {
        "num": "134",
        "slug": "134-patagonia-badge-boostao",
        "name": "Patagonia Badge Boostao",
        "sub": "10.2\" × 6.8\" outdoor patch — peaks, sun, 2 pines, moose & Boostao",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir Stocked · 2-Ink",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Refined Patagonia-style horizontal rounded-rect outdoor patch (10.2\" × 6.8\") on stocked Noir "
            "with analytically occluded snowcap peaks, a refined small winter sun, 2 sparse uncluttered spruces, "
            "a valley moose, a single-fold glider, and bold capital-B Boostao anchored cleanly across the base."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 134 (Patagonia Badge Boostao).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute.\n"
            "• Dos (10.20\" × 6.80\"): Écusson horizontal arrondi plein air (sommets enneigés, petit soleil, 2 épinettes, orignal, avion simple pli) + Boostao.\n"
            "Fichiers PDF vectoriels: 134-patagonia-badge-boostao-front.pdf & 134-patagonia-badge-boostao-back.pdf."
        ),
        "builder": art_134_patagonia_badge_boostao,
    },
    {
        "num": "135",
        "slug": "135-crowned-arch-boostao",
        "name": "Crowned Arch Boostao",
        "sub": "Boostao + flush Tao Blue bar crowning a tall alpine arch frame",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir Stocked · 2-Ink",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Fresh architectural outdoor composition on Noir: bold capital-B Boostao and a razor-flush Tao Blue bar "
            "crown a tall Sunlit Cream arch frame housing analytically occluded snowcap peaks, a small moon, "
            "a single-fold soaring glider, sparse spruces cleanly below the ridge line, and a valley moose."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 135 (Crowned Arch Boostao).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute.\n"
            "• Dos complet (8.40\" × 11.40\"): Boostao + barre Bleu Tao couronnant une arche verticale alpine (sommets, petite lune, avion simple pli, épinettes, orignal).\n"
            "Fichiers PDF vectoriels: 135-crowned-arch-boostao-front.pdf & 135-crowned-arch-boostao-back.pdf."
        ),
        "builder": art_135_crowned_arch_boostao,
    },
    {
        "num": "136",
        "slug": "136-semicircle-dome-boostao",
        "name": "Semicircle Dome Boostao",
        "sub": "9.4\" × 6.4\" upper dome window + twin peaks, sun, glider & Boostao",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir Stocked · 2-Ink",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Iconic semicircular upper dome window (9.4\" × 6.4\") resting on a crisp flat baseline: "
            "twin analytically occluded Laurentian peaks with Tao Blue snow facets, a small Tao Blue winter sun, "
            "a single-fold glider, 2 sparse spruces, and a valley moose, anchored by optically flush Boostao below."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 136 (Semicircle Dome Boostao).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute.\n"
            "• Dos (9.40\" × 6.40\"): Fenêtre dôme semi-circulaire (sommets jumeaux, petit soleil Bleu Tao, avion simple pli, 2 épinettes, orignal) + Boostao aligné.\n"
            "Fichiers PDF vectoriels: 136-semicircle-dome-boostao-front.pdf & 136-semicircle-dome-boostao-back.pdf."
        ),
        "builder": art_136_semicircle_dome_boostao,
    },
    {
        "num": "137",
        "slug": "137-two-pane-alpine-tao-vert",
        "name": "Two-Pane Alpine Tao Vert",
        "sub": "65-proportion two-pane window: alpine + raw Tao + +90° Boostao",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir Stocked · 2-Ink",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Tall two-pane architectural window in Option 65's iconic proportion: an upper Laurentian alpine pane "
            "(occluded snowcap peaks, small moon, single-fold glider, 2 sparse pines & moose) stacked cleanly above "
            "a compact lower Tao Blue raw Tao pane, flanked by a vertical Tao Blue bar and top-to-bottom +90° Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 137 (Two-Pane Alpine Tao Vert).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute.\n"
            "• Dos complet (8.60\" × 11.20\"): Fenêtre verticale à 2 panneaux (alpin en haut, Tao brut en bas) + barre verticale Bleu Tao + Boostao vertical (+90°).\n"
            "Fichiers PDF vectoriels: 137-two-pane-alpine-tao-vert-front.pdf & 137-two-pane-alpine-tao-vert-back.pdf."
        ),
        "builder": art_137_two_pane_alpine_tao_vert,
    },
    {
        "num": "138",
        "slug": "138-minimal-skyline-boostao",
        "name": "Minimal Skyline Boostao",
        "sub": "Frameless 3-peak outline skyline, snow facets, glider & Boostao",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir Stocked · 2-Ink",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Ultra-clean frameless Patagonia/Japanese outdoor minimalism on stocked Noir: a continuous 3-peak "
            "Cream outline skyline with subtle Tao Blue snow facets, a refined small winter sun, a sleek single-fold "
            "glider, a lone calm Québec moose, and 2 tiny spruces — locked optically flush above centered Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 138 (Minimal Skyline Boostao).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute.\n"
            "• Dos (10.20\" × 6.80\"): Crête minimaliste 3 sommets Crème + facettes neige Bleu Tao + petit soleil + avion simple pli + orignal + 2 petites épinettes + Boostao.\n"
            "Fichiers PDF vectoriels: 138-minimal-skyline-boostao-front.pdf & 138-minimal-skyline-boostao-back.pdf."
        ),
        "builder": art_138_minimal_skyline_boostao,
    },
    {
        "num": "139",
        "slug": "139-tao66-vertical-boostao",
        "name": "Tao 66 Vertical Boostao",
        "sub": "Option 66 cropped Tao window × Option 65 +90° vertical Boostao",
        "batch": 7,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir Stocked · 2-Ink",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Unites crowd-favourite Option 66 (Cropped Tao Window) and Option 65 (+90° vertical Boostao): "
            "a tall architectural Sunlit Cream window with giant cropped official Tao peering cleanly over the bottom "
            "sill, paired with a vertical Tao Blue bar and flat-baseline top-to-bottom +90° Boostao on the right."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 139 (Tao 66 Vertical Boostao).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute.\n"
            "• Dos complet (9.00\" × 10.60\"): Grande fenêtre architecturale Crème avec Tao géant recadré + barre verticale Bleu Tao + Boostao vertical (+90°).\n"
            "Fichiers PDF vectoriels: 139-tao66-vertical-boostao-front.pdf & 139-tao66-vertical-boostao-back.pdf."
        ),
        "builder": art_139_tao66_vertical_boostao,
    },
    {
        "num": "140",
        "slug": "140-moose-valley-poster",
        "name": "Moose Valley Poster",
        "sub": "Horizontal Cream poster frame — crescent, glider, flanking peaks & moose",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir Stocked · 2-Ink",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Crisp horizontal Sunlit Cream poster frame on Noir with generous open midnight sky, a sleek analytical "
            "crescent moon, a single-fold soaring glider, and sharp flanking alpine peaks with Tao Blue snow facets "
            "framing a wide central valley for the proud hero Québec moose silhouette — anchored by flush Boostao below."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 140 (Moose Valley Poster).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute.\n"
            "• Dos (10.20\" × 8.00\"): Affiche horizontale Crème (ciel ouvert, croissant de lune, avion simple pli, sommets latéraux, grande vallée centrale avec orignal) + Boostao aligné.\n"
            "Fichiers PDF vectoriels: 140-moose-valley-poster-front.pdf & 140-moose-valley-poster-back.pdf."
        ),
        "builder": art_140_moose_valley_poster,
    },
]

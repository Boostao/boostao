#!/usr/bin/env python3
"""
Boostao Apparel Batch 7 · Track 2 — Circle Portals & Option 81/84 Evolutions (Options 117–124).

Eight stocked 50× Noir Oversized 190 GSM Tees (pure 2-ink Sunlit Cream #F2EFE9 + Tao Blue #11AEED,
subtle 1.65" raw Tao left chest, zero gradients, zero tiny details) expanding Bruno's callout
favorites — Options 81 (Tao Circle Aperture) & 84 (Alpine Circle Crest):
  • 117 — Circle 81 · Tao Master         (Perfected Option 81: bold Cream circle + crisp margin + flush Boostao)
  • 118 — Circle 81 · Vertical Boostao   (81 × 65: cropped Tao circle + vertical Tao Blue rule & +90° Boostao)
  • 119 — Circle 81 · Double Ring        (Concentric Cream outer + Tao Blue inner rings + giant cropped Tao + Boostao)
  • 120 — Circle 81 · Tao & Glider Sky   (Split-circle portal: lower 70% Tao + upper 30% single-fold glider + Boostao)
  • 121 — Circle 84 · Alpine Master      (Perfected Option 84: open circular crest, small moon, snowcaps, 1+1 pines, moose, glider)
  • 122 — Circle 84 · Layered Ridges     (84 × 73: 3-layer overlapping Laurentian ridges inside circular crest + Boostao)
  • 123 — Circle 84 · Vertical Boostao   (84 × 65: circular alpine/moose/moon crest + vertical Tao Blue bar & +90° Boostao)
  • 124 — Circle 84 · Hatched Crescent   (84 crest with 45° Tao Blue architectural mountain hatching, crescent moon + Boostao)

Non-negotiable invariants enforced across all 8 sets:
  - Capital-B `Boostao` in official `Outfit` ExtraBold (weight 800) everywhere; zero lowercase `boostao`.
  - Vertical `Boostao` reads TOP-TO-BOTTOM (`rotate(90)`) with clean parallel spacing beside the vertical `TAO_BLUE` rule.
  - Every paper plane uses `show_keel=False` (clean single fold line).
  - Official unmodified `TAO_BODY` in `TAO_BLUE` (never Cream/White body).
  - Zero mountain/pine crossings, zero "MONTREAL" or fake coordinates.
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

_CLIP_SEQ = itertools.count(7200)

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
# Shared Typography, Front Chest & Analytical Geometry Helpers
# ---------------------------------------------------------------------------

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
    body_fill: str = TAO_BLUE,
    glasses_col: str | None = CREAM,
) -> tuple[float, float, str, str]:
    """Subtle left-chest raw official Tao Blue mascot (1.65" × 1.65")."""
    W = size_in * 72.0
    svg = svg_wrap(
        size_in,
        size_in,
        _tao_centered(W * 0.5, W * 0.5, W * 0.92, body_fill, glasses_col),
    )
    return (size_in, size_in, "left_chest", svg)


def _boostao_fit_span(
    left_x: float,
    right_x: float,
    top_y: float,
    text_col: str = CREAM,
    bar_col: str = TAO_BLUE,
    bar_gap: float = 20.0,
    bar_h: float = 16.0,
) -> tuple[str, dict[str, float]]:
    """Render official Title-Case `Boostao` scaled optically flush to [left_x .. right_x] + flush bar."""
    target_w = right_x - left_x
    m100 = measure_wordmark("Boostao", 100.0)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    m = measure_wordmark("Boostao", fs)

    cx = 0.5 * (left_x + right_x)
    ink_mid = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_mid
    baseline_y = top_y + m["cap_h"]
    ink_left = text_x + m["ink_left_offset"]
    ink_right = text_x + m["ink_right_offset"]
    ink_w = ink_right - ink_left

    word_svg = (
        f'<text x="{text_x:.2f}" y="{baseline_y:.2f}" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{text_col}">Boostao</text>'
    )
    bar_y = baseline_y + bar_gap
    bar_svg = (
        f'<rect x="{ink_left:.2f}" y="{bar_y:.2f}" width="{ink_w:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{bar_col}"/>'
    )
    return f"{word_svg}\n{bar_svg}", {
        "left": ink_left,
        "right": ink_right,
        "width": ink_w,
        "top": top_y,
        "baseline_y": baseline_y,
        "bar_y": bar_y,
        "bottom": bar_y + bar_h,
        "font_size": fs,
    }


def _vertical_boostao_down(
    baseline_x: float,
    panel_top: float,
    panel_bottom: float,
    fill: str = CREAM,
) -> tuple[str, dict[str, float]]:
    """Official Title-Case `Boostao` rotated +90 deg (TOP-TO-BOTTOM) flush to [panel_top .. panel_bottom]."""
    # Compensate ~4.5pt for rounded trailing 'o' optical overshoot so top of 'B' and bottom of 'o'
    # lock pixel-flush with the companion vertical Tao Blue rule and circular outer tangents.
    target_h = (panel_bottom - panel_top) - 4.5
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
        "left": baseline_x - m["desc_h"],
        "right": baseline_x + m["cap_h"],
        "cap_h": m["cap_h"],
        "font_size": fs,
    }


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
    samples = 300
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


def _intersect(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> tuple[float, float]:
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
    dx = p_to[0] - p_from[0]
    dy = p_to[1] - p_from[1]
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return p_from
    return (p_from[0] + dx * (dist / length), p_from[1] + dy * (dist / length))


def _poly_str(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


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
    sw_main: float = 6.4,
    sw_sec: float = 5.5,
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

    # Left Secondary Peak snow facet (strictly outside M_L->M_P)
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


def _crescent_moon_path(
    cx: float,
    cy: float,
    R: float,
    dx: float,
    dy: float,
    r: float,
    fill: str,
) -> str:
    """Exact analytical vector crescent moon (two circular arcs — zero mask hacks)."""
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


def _hatch_convex_45(
    edge_constraints: list[tuple[tuple[float, float], tuple[float, float], float]],
    interior_pt: tuple[float, float],
    c_min: float,
    c_max: float,
    spacing: float = 13.5,
    stroke_col: str = TAO_BLUE,
    stroke_w: float = 4.4,
    min_len: float = 12.0,
) -> str:
    """Mathematically clipped 45° parallel engraving hatch lines inside a convex mountain flank."""
    planes: list[tuple[float, float, float]] = []
    for p0, p1, margin in edge_constraints:
        dx = p1[0] - p0[0]
        dy = p1[1] - p0[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        if nx * (interior_pt[0] - p0[0]) + ny * (interior_pt[1] - p0[1]) < 0:
            nx, ny = -nx, -ny
        rhs = nx * p0[0] + ny * p0[1] + margin
        planes.append((nx, ny, rhs))

    dc = spacing * math.sqrt(2.0)
    c = math.ceil(c_min / dc) * dc
    lines: list[str] = []
    while c <= c_max:
        t_lo, t_hi = -1e6, 1e6
        for nx, ny, rhs in planes:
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
            if math.hypot(x1 - x0, y1 - y0) >= min_len:
                lines.append(
                    f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" '
                    f'stroke="{stroke_col}" stroke-width="{stroke_w:.2f}" stroke-linecap="round"/>'
                )
        c += dc
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 117: CIRCLE 81 · TAO MASTER (PERFECTED OPTION 81)
# ---------------------------------------------------------------------------

def art_117_circle81_tao_master(variant: str) -> dict:
    """117 — Perfected Option 81: giant cropped official Tao inside a bold Cream circular aperture with crisp margin + flush Boostao + Tao Blue bar."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.6, 11.2
    W, H = bw * 72.0, bh * 72.0  # 691.2 x 806.4 pt

    sw = 8.5
    cx = W * 0.50
    cy = 304.0
    r = 274.0
    r_clip = r - sw * 0.40  # Strict inner clip so zero Tao Blue leaks past the Cream ring
    outer_b = cy + r + sw * 0.5

    cid = f"b7-c117-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_clip:.2f}"/></clipPath>'

    # Perfected framing: ~29pt crisp dark Noir halo above ears, 100% intact pill glasses with ~17pt
    # pure Tao Blue cushion inside the Cream ring, and bold lower chin crop along the bottom arc!
    tao_size = 568.0
    s = tao_size / 24.0
    tao_x = cx - 12.0 * s
    tao_y = cy - 208.0
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    ring = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}"/>'
    )

    span_half = r + sw * 0.5 - 8.0  # 270.25pt half-span -> 540.5pt wide
    word_bar, _ = _boostao_fit_span(
        left_x=cx - span_half,
        right_x=cx + span_half,
        top_y=outer_b + 26.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_gap=20.0,
        bar_h=17.0,
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, ring, word_bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 118: CIRCLE 81 · VERTICAL BOOSTAO (81 × 65 UNION)
# ---------------------------------------------------------------------------

def art_118_circle81_vertical_boostao(variant: str) -> dict:
    """118 — Unites 81 and 65: giant cropped Tao inside a crisp Cream circle alongside vertical Tao Blue rule & top-to-bottom +90° Boostao."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.8, 7.8
    W, H = bw * 72.0, bh * 72.0  # 705.6 x 561.6 pt

    sw = 8.0
    r = 248.0
    r_out = r + sw * 0.5  # 252.0pt -> outer diameter 504.0pt
    r_clip = r - sw * 0.40
    cy = H * 0.50
    panel_top = cy - r_out
    panel_bottom = cy + r_out
    panel_h = panel_bottom - panel_top  # 504.0pt

    # Compute exact optical horizontal lockup width so the circle + bar + vertical Boostao center cleanly
    gap_bar = 24.0
    bar_w = 13.0
    gap_text = 20.0
    m100 = measure_wordmark("Boostao", 100.0)
    fs_est = round(100.0 * ((panel_h - 4.5) / m100["ink_w"]), 2)
    m_est = measure_wordmark("Boostao", fs_est)
    total_w = (2.0 * r_out) + gap_bar + bar_w + gap_text + m_est["cap_h"]
    left_edge = round((W - total_w) * 0.5, 2)

    cx = left_edge + r_out
    bar_x = left_edge + (2.0 * r_out) + gap_bar
    baseline_x = bar_x + bar_w + gap_text

    cid = f"b7-c118-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_clip:.2f}"/></clipPath>'

    tao_size = 514.0
    s = tao_size / 24.0
    tao_x = cx - 12.0 * s
    tao_y = cy - 188.0
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    ring = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}"/>'
    )

    vert_bar = (
        f'<rect x="{bar_x:.2f}" y="{panel_top:.2f}" width="{bar_w:.2f}" '
        f'height="{panel_h:.2f}" rx="{bar_w / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    vert_text, _ = _vertical_boostao_down(
        baseline_x=baseline_x,
        panel_top=panel_top,
        panel_bottom=panel_bottom,
        fill=CREAM,
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, ring, vert_bar, vert_text]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 119: CIRCLE 81 · DOUBLE RING (CONCENTRIC CREAM OUTER + TAO BLUE INNER)
# ---------------------------------------------------------------------------

def art_119_circle81_double_ring(variant: str) -> dict:
    """119 — Giant cropped Tao framed inside crisp concentric Cream outer + Tao Blue inner rings above optically flush Boostao."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.6, 11.2
    W, H = bw * 72.0, bh * 72.0  # 691.2 x 806.4 pt

    cx = W * 0.50
    cy = 304.0
    r_outer = 274.0
    sw_outer = 7.5
    r_inner = 250.0  # Pure ~17.5pt dark Noir matte ring between outer Cream & inner Tao Blue rings
    sw_inner = 4.8
    r_clip = r_inner - sw_inner * 0.35
    outer_b = cy + r_outer + sw_outer * 0.5

    cid = f"b7-c119-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_clip:.2f}"/></clipPath>'

    # Giant Tao strictly clipped inside the inner Tao Blue ring so the outer dark matte channel stays 100% pure
    tao_size = 516.0
    s = tao_size / 24.0
    tao_x = cx - 12.0 * s
    tao_y = cy - 189.0
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    inner_ring = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_inner:.2f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="{sw_inner:.2f}"/>'
    )
    outer_ring = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_outer:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_outer:.2f}"/>'
    )

    span_half = r_outer + sw_outer * 0.5 - 8.0
    word_bar, _ = _boostao_fit_span(
        left_x=cx - span_half,
        right_x=cx + span_half,
        top_y=outer_b + 26.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_gap=20.0,
        bar_h=15.0,
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, inner_ring, outer_ring, word_bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 120: CIRCLE 81 · TAO & GLIDER SKY (SPLIT-CIRCLE PORTAL 30/70)
# ---------------------------------------------------------------------------

def art_120_circle81_tao_glider_sky(variant: str) -> dict:
    """120 — Split-circle portal: giant Tao peeking cleanly from the lower 70% + single-fold glider in open upper 30% sky, grounded by Boostao."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.6, 11.2
    W, H = bw * 72.0, bh * 72.0  # 691.2 x 806.4 pt

    sw = 8.0
    sw_chord = 6.8
    cx = W * 0.50
    cy = 304.0
    r = 274.0
    r_clip = r - sw * 0.40
    outer_b = cy + r + sw * 0.5

    # Upper 30% sky dome [y = 30 .. 196] / Lower 70% Tao bowl [y = 196 .. 578]
    y_split = 196.0
    dy_split = cy - y_split  # 108.0
    dx_split = math.sqrt(r * r - dy_split * dy_split)  # 251.82
    x_cl = cx - dx_split
    x_cr = cx + dx_split

    # Exact circular cap & bowl clip paths
    dx_c = math.sqrt(r_clip * r_clip - dy_split * dy_split)
    sky_path = (
        f"M {cx - dx_c:.2f} {y_split:.2f} "
        f"A {r_clip:.2f} {r_clip:.2f} 0 0 1 {cx + dx_c:.2f} {y_split:.2f} Z"
    )
    bowl_path = (
        f"M {cx + dx_c:.2f} {y_split:.2f} "
        f"A {r_clip:.2f} {r_clip:.2f} 0 1 1 {cx - dx_c:.2f} {y_split:.2f} Z"
    )

    cid_sky = f"b7-c120-sky-{next(_CLIP_SEQ)}"
    cid_bowl = f"b7-c120-bowl-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_sky}"><path d="{sky_path}"/></clipPath>\n'
        f'<clipPath id="{cid_bowl}"><path d="{bowl_path}"/></clipPath>'
    )

    # Upper 30% open sky: graceful dotted Tao Blue arc + single-fold glider (show_keel=False)
    plane_cx = cx + 76.0
    plane_cy = 114.0
    trail = _cubic_bezier_dots(
        p0=(cx - 126.0, 156.0),
        c1=(cx - 64.0, 160.0),
        c2=(cx - 10.0, 130.0),
        p1=(plane_cx - 48.0, plane_cy + 10.0),
        n_dots=7,
        radius=4.2,
        fill=TAO_BLUE,
    )
    glider = paper_plane_outline(
        cx=plane_cx,
        cy=plane_cy,
        scale=2.15,
        angle_deg=-12.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.35,
        show_keel=False,
    )
    sky_pane = f'<g clip-path="url(#{cid_sky})">\n{trail}\n{glider}\n</g>'

    # Lower 70% bowl: giant official Tao peeking cleanly below transom (~22pt ear halo, ~24pt glass cushion)
    tao_size = 478.0
    s = tao_size / 24.0
    tao_x = cx - 12.0 * s
    tao_y = 172.0
    bowl_pane = (
        f'<g clip-path="url(#{cid_bowl})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    frame = (
        f'<line x1="{x_cl:.2f}" y1="{y_split:.2f}" x2="{x_cr:.2f}" y2="{y_split:.2f}" '
        f'stroke="{CREAM}" stroke-width="{sw_chord:.2f}"/>\n'
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}"/>'
    )

    span_half = r + sw * 0.5 - 8.0
    word_bar, _ = _boostao_fit_span(
        left_x=cx - span_half,
        right_x=cx + span_half,
        top_y=outer_b + 26.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_gap=20.0,
        bar_h=17.0,
    )

    back = svg_wrap(bw, bh, "\n".join([sky_pane, bowl_pane, frame, word_bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 121: CIRCLE 84 · ALPINE MASTER (PERFECTED OPTION 84)
# ---------------------------------------------------------------------------

def art_121_circle84_alpine_master(variant: str) -> dict:
    """121 — Perfected Option 84: open Cream circular crest housing refined small moon, crisp occluded snowcap peaks, sparse 1+1 spruces, valley moose, single-fold glider + flush Boostao."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.8, 10.6
    W, H = bw * 72.0, bh * 72.0  # 705.6 x 763.2 pt
    cx = W * 0.50  # 352.8

    R = 328.0
    cy = 348.0
    base_y = 554.0
    dy = base_y - cy  # 206.0
    dx = math.sqrt(R * R - dy * dy)  # 255.24
    x_l = cx - dx  # 97.56
    x_r = cx + dx  # 608.04

    circle_arc = (
        f"M {x_l:.2f} {base_y:.2f} "
        f"A {R:.2f} {R:.2f} 0 1 1 {x_r:.2f} {base_y:.2f}"
    )

    peaks = _occluded_3peaks_with_facets(
        base_y=base_y,
        M_L=(234.0, base_y),
        M_P=(366.0, 238.0),
        M_R=(498.0, base_y),
        m_bl_x=406.0,
        L_L=(114.0, base_y),
        L_P=(208.0, 326.0),
        L_R_full=(304.0, base_y),
        l_bl_x=220.0,
        R_L_full=(442.0, base_y),
        R_P=(526.0, 348.0),
        R_R=(596.0, base_y),
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=6.4,
        sw_sec=5.5,
    )

    # Optically flush Boostao + Tao Blue bar spanning the exact horizon chord footprint
    word_bar, _ = _boostao_fit_span(
        left_x=x_l + 6.0,
        right_x=x_r - 6.0,
        top_y=base_y + 34.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_gap=18.0,
        bar_h=14.5,
    )

    parts = [
        # Open Cream circular outdoor crest dome
        f'<path d="{circle_arc}" fill="none" stroke="{CREAM}" stroke-width="6.6" stroke-linecap="round"/>',

        # Refined small alpine moon cleanly inside upper-left dome
        f'<circle cx="206.0" cy="176.0" r="28.0" fill="{TAO_BLUE}"/>',

        # Single-fold paper glider soaring cleanly in upper-right dome (show_keel=False)
        paper_plane_outline(494.0, 196.0, 2.25, -15.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False),

        # Analytically occluded snowcap peaks
        peaks,

        # Sparse 1+1 Laurentian spruces with verified clearance inside left & right hollows
        pine_tree(162.0, base_y, 56.0, CREAM),
        pine_tree(548.0, base_y, 54.0, CREAM),

        # Subtle Québec moose centered in open sunlit central valley [234..406]
        moose_svg(294.0, base_y, 64.0, CREAM, looking_up=True),

        # Crisp horizon baseline anchoring the circular crest cleanly
        f'<line x1="{x_l - 8.0:.2f}" y1="{base_y + 1.5:.2f}" x2="{x_r + 8.0:.2f}" y2="{base_y + 1.5:.2f}" '
        f'stroke="{CREAM}" stroke-width="6.0" stroke-linecap="round"/>',

        # Bold Title-Case Boostao + optically flush Tao Blue bar below
        word_bar,
    ]

    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 122: CIRCLE 84 · LAYERED RIDGES (84 × 73 UNION)
# ---------------------------------------------------------------------------

def art_122_circle84_layered_ridges(variant: str) -> dict:
    """122 — Unites 84 and 73: 3-layer overlapping Laurentian ridges (Cream foreground + Tao Blue mid ridge + foothill contour) inside 84's circular crest + Boostao."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.8, 10.6
    W, H = bw * 72.0, bh * 72.0  # 705.6 x 763.2 pt
    cx = W * 0.50  # 352.8

    R = 328.0
    cy = 348.0
    base_y = 554.0
    dy = base_y - cy  # 206.0
    dx = math.sqrt(R * R - dy * dy)  # 255.24
    x_l = cx - dx  # 97.56
    x_r = cx + dx  # 608.04

    circle_arc = (
        f"M {x_l:.2f} {base_y:.2f} "
        f"A {R:.2f} {R:.2f} 0 1 1 {x_r:.2f} {base_y:.2f}"
    )

    # Strict inner circular dome clip path so every ridge sweeps seamlessly to the circle wall
    R_clip = R - 2.6
    dx_c = math.sqrt(R_clip * R_clip - dy * dy)
    dome_clip_path = (
        f"M {cx - dx_c:.2f} {base_y:.2f} "
        f"A {R_clip:.2f} {R_clip:.2f} 0 1 1 {cx + dx_c:.2f} {base_y:.2f} Z"
    )

    # 3-layer overlapping Laurentian Shield ridges strictly above open dark valley floor (y_meadow = 480)
    # Layer 2 (Foreground Cream massif upper crest):
    fg_y0 = 382.0
    fg_curve = (
        f"M 18.0,{fg_y0:.1f} "
        f"C 120.0,322.0 218.0,328.0 318.0,382.0 "
        f"C 412.0,432.0 526.0,356.0 688.0,398.0"
    )
    fg_band_path = (
        f"{fg_curve} "
        f"L 688.0,446.0 "
        f"C 526.0,420.0 374.0,468.0 206.0,438.0 "
        f"C 124.0,424.0 64.0,442.0 18.0,450.0 Z"
    )

    # 15pt crisp dark-fabric separation channel between Layer 1 (Tao Blue) and Layer 2 (Cream)!
    gap = 15.0
    sky_above_fg = (
        f"M 18.0,10.0 L 688.0,10.0 "
        f"L 688.0,{398.0 - gap:.1f} "
        f"C 526.0,{356.0 - gap:.1f} 412.0,{432.0 - gap:.1f} 318.0,{382.0 - gap:.1f} "
        f"C 218.0,{328.0 - gap:.1f} 120.0,{322.0 - gap:.1f} 18.0,{fg_y0 - gap:.1f} Z"
    )

    cid_dome = f"b7-c122-dome-{next(_CLIP_SEQ)}"
    cid_mid = f"b7-c122-mid-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_dome}"><path d="{dome_clip_path}"/></clipPath>\n'
        f'<clipPath id="{cid_mid}"><path d="{sky_above_fg}"/></clipPath>'
    )

    # Layer 1 (Taller Tao Blue Mid/Back Laurentian Ridge rising gracefully behind Cream ridge)
    mid_ridge_path = (
        "M 18.0,336.0 "
        "C 104.0,282.0 198.0,288.0 296.0,322.0 "
        "C 394.0,240.0 510.0,248.0 688.0,338.0 "
        "L 688.0,460.0 L 18.0,460.0 Z"
    )

    # Layer 3 (Crisp lower Tao Blue Laurentian foothill ribbon — 15pt below Cream band, 24pt+ above pines & moose!)
    low_foothill = (
        '<path d="M 18.0,466.0 '
        'C 64.0,458.0 124.0,440.0 206.0,454.0 '
        'C 374.0,484.0 526.0,436.0 688.0,462.0" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="6.4" stroke-linecap="round"/>'
    )

    # Refined small Cream moon + single-fold glider in serene upper sky (y = 20..248)
    moon = f'<circle cx="212.0" cy="166.0" r="28.0" fill="{CREAM}"/>'
    glider = paper_plane_outline(492.0, 174.0, 2.20, -15.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False)

    # Open dark meadow below foothill ribbon (y = 480..554): sparse 1+1 spruces + proud central moose!
    pines = "\n".join([
        pine_tree(176.0, base_y, 56.0, CREAM),
        pine_tree(530.0, base_y, 54.0, CREAM),
    ])
    moose = moose_svg(316.0, base_y, 58.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid_dome})">\n'
        f"{moon}\n{glider}\n"
        f'<g clip-path="url(#{cid_mid})">'
        f'<path d="{mid_ridge_path}" fill="{TAO_BLUE}"/>'
        f"</g>\n"
        f'<path d="{fg_band_path}" fill="{CREAM}"/>\n'
        f"{low_foothill}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )

    crest_frame = (
        f'<path d="{circle_arc}" fill="none" stroke="{CREAM}" stroke-width="6.6" stroke-linecap="round"/>\n'
        f'<line x1="{x_l - 8.0:.2f}" y1="{base_y + 1.5:.2f}" x2="{x_r + 8.0:.2f}" y2="{base_y + 1.5:.2f}" '
        f'stroke="{CREAM}" stroke-width="6.0" stroke-linecap="round"/>'
    )

    word_bar, _ = _boostao_fit_span(
        left_x=x_l + 6.0,
        right_x=x_r - 6.0,
        top_y=base_y + 34.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_gap=18.0,
        bar_h=14.5,
    )

    back = svg_wrap(bw, bh, "\n".join([scene, crest_frame, word_bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 123: CIRCLE 84 · VERTICAL BOOSTAO (84 × 65 UNION)
# ---------------------------------------------------------------------------

def art_123_circle84_vertical_boostao(variant: str) -> dict:
    """123 — Unites 84 and 65: crisp circular alpine/moose/moon crest flanked on the right by Tao Blue vertical bar & top-to-bottom +90° Boostao."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.8, 7.8
    W, H = bw * 72.0, bh * 72.0  # 705.6 x 561.6 pt

    sw = 7.0
    r = 248.0
    r_out = r + sw * 0.5  # 251.5pt -> outer diameter 503.0pt
    r_clip = r - sw * 0.40
    cy = H * 0.50
    panel_top = cy - r_out
    panel_bottom = cy + r_out
    panel_h = panel_bottom - panel_top

    gap_bar = 24.0
    bar_w = 13.0
    gap_text = 20.0
    m100 = measure_wordmark("Boostao", 100.0)
    fs_est = round(100.0 * ((panel_h - 4.5) / m100["ink_w"]), 2)
    m_est = measure_wordmark("Boostao", fs_est)
    total_w = (2.0 * r_out) + gap_bar + bar_w + gap_text + m_est["cap_h"]
    left_edge = round((W - total_w) * 0.5, 2)

    cx = left_edge + r_out
    bar_x = left_edge + (2.0 * r_out) + gap_bar
    baseline_x = bar_x + bar_w + gap_text

    # Horizon chord inside full circular crest (upper 75% alpine scene, lower 25% lake reflection bars)
    base_y = cy + 126.0
    dy = base_y - cy
    dx = math.sqrt(r * r - dy * dy)  # 213.61
    x_cl = cx - dx
    x_cr = cx + dx

    cid = f"b7-c123-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_clip:.2f}"/></clipPath>'

    peaks = _occluded_3peaks_with_facets(
        base_y=base_y,
        M_L=(cx - 98.0, base_y),
        M_P=(cx + 12.0, cy - 86.0),
        M_R=(cx + 122.0, base_y),
        m_bl_x=cx + 44.0,
        L_L=(cx - 196.0, base_y),
        L_P=(cx - 118.0, cy - 14.0),
        L_R_full=(cx - 42.0, base_y),
        l_bl_x=cx - 110.0,
        R_L_full=(cx + 76.0, base_y),
        R_P=(cx + 144.0, cy - 2.0),
        R_R=(cx + 204.0, base_y),
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=5.8,
        sw_sec=5.0,
    )

    # Refined moon + single-fold glider in open upper dome
    moon = f'<circle cx="{cx - 110.0:.2f}" cy="{cy - 130.0:.2f}" r="23.0" fill="{TAO_BLUE}"/>'
    glider = paper_plane_outline(cx + 106.0, cy - 122.0, 1.85, -15.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False)

    # Sparse 1+1 spruces + valley moose with verified clearance
    pines = "\n".join([
        pine_tree(cx - 156.0, base_y, 46.0, CREAM),
        pine_tree(cx + 162.0, base_y, 44.0, CREAM),
    ])
    moose = moose_svg(cx - 48.0, base_y, 52.0, CREAM, looking_up=True)

    # Minimal tapering Tao Blue Laurentian water-reflection bars inside the lower circular arc
    refl_bars = "\n".join([
        f'<rect x="{cx - 108.0:.2f}" y="{base_y + 30.0:.2f}" width="216.00" height="10.50" rx="5.25" fill="{TAO_BLUE}"/>',
        f'<rect x="{cx - 64.0:.2f}" y="{base_y + 58.0:.2f}" width="128.00" height="9.50" rx="4.75" fill="{TAO_BLUE}"/>',
    ])

    horizon = (
        f'<line x1="{x_cl:.2f}" y1="{base_y:.2f}" x2="{x_cr:.2f}" y2="{base_y:.2f}" '
        f'stroke="{CREAM}" stroke-width="5.4"/>'
    )

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{glider}\n{peaks}\n{pines}\n{moose}\n{horizon}\n{refl_bars}\n"
        f"</g>"
    )

    ring = (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}"/>'
    )

    vert_bar = (
        f'<rect x="{bar_x:.2f}" y="{panel_top:.2f}" width="{bar_w:.2f}" '
        f'height="{panel_h:.2f}" rx="{bar_w / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    vert_text, _ = _vertical_boostao_down(
        baseline_x=baseline_x,
        panel_top=panel_top,
        panel_bottom=panel_bottom,
        fill=CREAM,
    )

    back = svg_wrap(bw, bh, "\n".join([scene, ring, vert_bar, vert_text]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 124: CIRCLE 84 · HATCHED CRESCENT (45° TAO BLUE ARCHITECTURAL HATCHING)
# ---------------------------------------------------------------------------

def art_124_circle84_hatched_crescent(variant: str) -> dict:
    """124 — 84's circular crest with crisp 45° Tao Blue architectural mountain hatching, sleek crescent moon, sparse pines, moose, single-fold glider + flush Boostao."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.8, 10.6
    W, H = bw * 72.0, bh * 72.0  # 705.6 x 763.2 pt
    cx = W * 0.50  # 352.8

    R = 328.0
    cy = 348.0
    base_y = 554.0
    dy = base_y - cy  # 206.0
    dx = math.sqrt(R * R - dy * dy)  # 255.24
    x_l = cx - dx  # 97.56
    x_r = cx + dx  # 608.04

    circle_arc = (
        f"M {x_l:.2f} {base_y:.2f} "
        f"A {R:.2f} {R:.2f} 0 1 1 {x_r:.2f} {base_y:.2f}"
    )

    sw_main = 6.2
    sw_sec = 5.4
    sw_ridge = 4.6

    # Analytically occluded 3-peak massif with wide unhatched hollows for BOTH spruces & valley moose!
    M_L = (224.0, base_y)
    M_P = (354.0, 238.0)
    M_R = (472.0, base_y)
    M_M = (380.0, base_y)

    L_L = (108.0, base_y)
    L_P = (196.0, 328.0)
    L_R_full = (292.0, base_y)
    L_M = (198.0, base_y)

    R_L_full = (430.0, base_y)
    R_P = (530.0, 342.0)
    R_R = (600.0, base_y)
    R_M = (552.0, base_y)

    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.28)
    I_MR = _intersect(R_L_full, R_P, M_P, M_R)
    R_start = _toward(I_MR, R_P, sw_sec * 0.28)

    h_inset = 11.0
    h_base = 10.0

    hatch_m = _hatch_convex_45(
        edge_constraints=[(M_P, M_M, h_inset), (M_P, M_R, h_inset), (M_M, M_R, h_base)],
        interior_pt=((M_P[0] + M_M[0] + M_R[0]) / 3.0, (M_P[1] + M_M[1] + M_R[1]) / 3.0),
        c_min=M_P[0] + M_P[1],
        c_max=M_R[0] + base_y,
        spacing=13.5,
        stroke_col=TAO_BLUE,
        stroke_w=4.4,
    )
    hatch_l = _hatch_convex_45(
        edge_constraints=[
            (L_P, L_M, h_inset),
            (L_P, L_R_full, h_inset),
            (M_L, M_P, h_inset),
            (L_M, M_L, h_base),
        ],
        interior_pt=(0.5 * (L_M[0] + M_L[0]), base_y - 46.0),
        c_min=L_P[0] + L_P[1],
        c_max=M_L[0] + base_y,
        spacing=13.5,
        stroke_col=TAO_BLUE,
        stroke_w=4.4,
    )
    hatch_r = _hatch_convex_45(
        edge_constraints=[(R_P, R_M, h_inset), (R_P, R_R, h_inset), (R_M, R_R, h_base)],
        interior_pt=((R_P[0] + R_M[0] + R_R[0]) / 3.0, (R_P[1] + R_M[1] + R_R[1]) / 3.0),
        c_min=R_P[0] + R_P[1],
        c_max=R_R[0] + base_y,
        spacing=13.5,
        stroke_col=TAO_BLUE,
        stroke_w=4.4,
    )

    # Sleek analytical crescent moon in upper-left sky + single-fold glider in upper-right sky
    crescent = _crescent_moon_path(cx=206.0, cy=176.0, R=33.0, dx=14.5, dy=-9.5, r=27.0, fill=TAO_BLUE)
    glider = paper_plane_outline(494.0, 196.0, 2.20, -15.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False)

    word_bar, _ = _boostao_fit_span(
        left_x=x_l + 6.0,
        right_x=x_r - 6.0,
        top_y=base_y + 34.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_gap=18.0,
        bar_h=14.5,
    )

    parts = [
        # Open Cream circular outdoor crest dome
        f'<path d="{circle_arc}" fill="none" stroke="{CREAM}" stroke-width="6.6" stroke-linecap="round"/>',

        # Sleek crescent moon + single-fold glider (show_keel=False)
        crescent,
        glider,

        # Crisp 45° Tao Blue architectural mountain hatching (strictly clipped inside sunlit flanks)
        hatch_l,
        hatch_m,
        hatch_r,

        # Left Secondary Peak (occluded behind Center Peak)
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',
        f'<line x1="{L_P[0]:.2f}" y1="{L_P[1]:.2f}" x2="{L_M[0]:.2f}" y2="{L_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="{sw_ridge:.2f}" stroke-linecap="butt"/>',

        # Right Secondary Peak (emerging behind Center Peak)
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',
        f'<line x1="{R_P[0]:.2f}" y1="{R_P[1]:.2f}" x2="{R_M[0]:.2f}" y2="{R_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="{sw_ridge:.2f}" stroke-linecap="butt"/>',

        # Center Hero Peak (unbroken foreground)
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',
        f'<line x1="{M_P[0]:.2f}" y1="{M_P[1]:.2f}" x2="{M_M[0]:.2f}" y2="{M_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="{sw_ridge:.2f}" stroke-linecap="butt"/>',

        # Sparse 1+1 spruces in pure unhatched hollows (zero slope or hatch crossing!)
        pine_tree(156.0, base_y, 54.0, CREAM),
        pine_tree(514.0, base_y, 52.0, CREAM),

        # Subtle Québec moose in wide open central sunlit valley [224..380]
        moose_svg(278.0, base_y, 64.0, CREAM, looking_up=True),

        # Crisp horizon baseline anchoring the circular crest
        f'<line x1="{x_l - 8.0:.2f}" y1="{base_y + 1.5:.2f}" x2="{x_r + 8.0:.2f}" y2="{base_y + 1.5:.2f}" '
        f'stroke="{CREAM}" stroke-width="6.0" stroke-linecap="round"/>',

        # Flush Title-Case Boostao + Tao Blue bar below
        word_bar,
    ]

    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# OPTIONS REGISTRY (BATCH 7 · TRACK 2 · CIRCLE PORTALS & 81/84: 117–124)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "117",
        "slug": "117-circle81-tao-master",
        "name": "Circle 81 · Tao Master",
        "sub": "Perfected Option 81 — bold Cream aperture, crisp margin & flush Boostao",
        "batch": 7,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Circle",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Perfected evolution of Bruno's callout Option 81 on stocked Noir: giant cropped official Tao Blue "
            "mascot inside a bold Sunlit Cream circular aperture with razor-clean inner margin around ears and "
            "glasses, anchored by optically flush Title-Case Boostao and a Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 117 (Circle 81 · Tao Master).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute Bleu Tao.\n"
            "• Dos complet (9.60\" × 11.20\"): Portail circulaire Crème perfectionné (Tao géant recadré à marge nette) + Boostao aligné + barre Bleu Tao.\n"
            "Fichiers PDF vectoriels: 117-circle81-tao-master-front.pdf & 117-circle81-tao-master-back.pdf."
        ),
        "builder": art_117_circle81_tao_master,
    },
    {
        "num": "118",
        "slug": "118-circle81-vertical-boostao",
        "name": "Circle 81 · Vertical Boostao",
        "sub": "81 × 65 union — cropped Tao circle + vertical rule & +90° Boostao",
        "batch": 7,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Vertical",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Unites Bruno's Option 81 circular Tao aperture with Option 65's signature vertical typography: "
            "giant cropped official Tao inside a crisp Sunlit Cream circle flanked on the right by a flush "
            "Tao Blue vertical rule and top-to-bottom (+90°) Title-Case Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 118 (Circle 81 · Vertical Boostao).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute Bleu Tao.\n"
            "• Dos complet (9.80\" × 7.80\"): Portail circulaire Tao géant + filet vertical Bleu Tao + Boostao vertical (+90° haut-vers-bas).\n"
            "Fichiers PDF vectoriels: 118-circle81-vertical-boostao-front.pdf & 118-circle81-vertical-boostao-back.pdf."
        ),
        "builder": art_118_circle81_vertical_boostao,
    },
    {
        "num": "119",
        "slug": "119-circle81-double-ring",
        "name": "Circle 81 · Double Ring",
        "sub": "Concentric Cream outer + Tao Blue inner rings + cropped Tao & Boostao",
        "batch": 7,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Gallery",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Gallery-grade concentric framing of Option 81 on Noir: giant cropped official Tao strictly "
            "clipped inside a crisp Tao Blue inner ring separated by a pure dark Noir matte channel from a "
            "bold Sunlit Cream outer ring, anchored over optically flush Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 119 (Circle 81 · Double Ring).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute Bleu Tao.\n"
            "• Dos complet (9.60\" × 11.20\"): Double anneau concentrique Crème & Bleu Tao avec Tao géant recadré + Boostao aligné + barre Bleu Tao.\n"
            "Fichiers PDF vectoriels: 119-circle81-double-ring-front.pdf & 119-circle81-double-ring-back.pdf."
        ),
        "builder": art_119_circle81_double_ring,
    },
    {
        "num": "120",
        "slug": "120-circle81-tao-glider-sky",
        "name": "Circle 81 · Tao & Glider Sky",
        "sub": "Split-circle portal — lower 70% Tao + upper 30% single-fold glider",
        "batch": 7,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Split",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Split-circle architectural porthole on Noir: giant official Tao peeks cleanly from the lower "
            "70% circular bowl beneath a crisp transom chord while a sleek single-fold paper glider traces "
            "a dotted Tao Blue arc through the open upper 30% sky, grounded by flush Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 120 (Circle 81 · Tao & Glider Sky).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute Bleu Tao.\n"
            "• Dos complet (9.60\" × 11.20\"): Portail circulaire divisé 30/70 (avion simple pli en haut, Tao géant en bas) + Boostao aligné + barre Bleu Tao.\n"
            "Fichiers PDF vectoriels: 120-circle81-tao-glider-sky-front.pdf & 120-circle81-tao-glider-sky-back.pdf."
        ),
        "builder": art_120_circle81_tao_glider_sky,
    },
    {
        "num": "121",
        "slug": "121-circle84-alpine-master",
        "name": "Circle 84 · Alpine Master",
        "sub": "Perfected Option 84 — small moon, snowcaps, 1+1 pines, moose & Boostao",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Alpine",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Perfected evolution of Bruno's callout Option 84 on stocked Noir: open Sunlit Cream circular "
            "crest housing a refined small Tao Blue moon, crisp analytically occluded snowcap peaks, a sparse "
            "1+1 spruce pair, valley moose, and single-fold glider over optically flush Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 121 (Circle 84 · Alpine Master).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute Bleu Tao.\n"
            "• Dos complet (9.80\" × 10.60\"): Médaillon circulaire alpin perfectionné (lune, sommets enneigés, 2 épinettes, orignal, avion simple pli) + Boostao aligné.\n"
            "Fichiers PDF vectoriels: 121-circle84-alpine-master-front.pdf & 121-circle84-alpine-master-back.pdf."
        ),
        "builder": art_121_circle84_alpine_master,
    },
    {
        "num": "122",
        "slug": "122-circle84-layered-ridges",
        "name": "Circle 84 · Layered Ridges",
        "sub": "84 × 73 union — 3-layer overlapping Laurentian ridges inside crest",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Ridges",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Unites Option 84's open circular crest with Option 73's tactile Laurentian ridge layers: "
            "sculpted Cream foreground ridge, taller Tao Blue mid massif separated by a crisp dark channel, "
            "lower foothill contour, small Cream moon, sparse 1+1 spruces, valley moose, glider & flush Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 122 (Circle 84 · Layered Ridges).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute Bleu Tao.\n"
            "• Dos complet (9.80\" × 10.60\"): Médaillon circulaire à 3 strates laurentiennes superposées (Crème & Bleu Tao), lune, 2 épinettes, orignal, avion simple pli + Boostao.\n"
            "Fichiers PDF vectoriels: 122-circle84-layered-ridges-front.pdf & 122-circle84-layered-ridges-back.pdf."
        ),
        "builder": art_122_circle84_layered_ridges,
    },
    {
        "num": "123",
        "slug": "123-circle84-vertical-boostao",
        "name": "Circle 84 · Vertical Boostao",
        "sub": "84 × 65 union — circular alpine crest + vertical rule & +90° Boostao",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Vertical",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Unites Option 84's circular alpine/moose/moon crest with Option 65's bold vertical lockup: "
            "crisp full-circle outdoor emblem with snowcap peaks, sparse 1+1 spruces, valley moose, glider, "
            "and lake reflection bars flanked by a flush Tao Blue vertical rule and top-to-bottom (+90°) Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 123 (Circle 84 · Vertical Boostao).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute Bleu Tao.\n"
            "• Dos complet (9.80\" × 7.80\"): Médaillon circulaire alpin (lune, sommets, 2 épinettes, orignal, avion simple pli) + filet vertical Bleu Tao + Boostao vertical (+90°).\n"
            "Fichiers PDF vectoriels: 123-circle84-vertical-boostao-front.pdf & 123-circle84-vertical-boostao-back.pdf."
        ),
        "builder": art_123_circle84_vertical_boostao,
    },
    {
        "num": "124",
        "slug": "124-circle84-hatched-crescent",
        "name": "Circle 84 · Hatched Crescent",
        "sub": "84 crest with 45° Tao Blue mountain hatching, crescent moon & Boostao",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Engraved",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Architectural printmaking evolution of Option 84 on Noir: open Sunlit Cream circular crest filled "
            "with mathematically clipped 45° Tao Blue mountain flank hatching, a sleek analytical crescent moon, "
            "sparse 1+1 spruces in pure unhatched hollows, valley moose, single-fold glider, and flush Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 124 (Circle 84 · Hatched Crescent).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute Bleu Tao.\n"
            "• Dos complet (9.80\" × 10.60\"): Médaillon circulaire à sommets hachurés 45° Bleu Tao, croissant de lune, 2 épinettes, orignal, avion simple pli + Boostao aligné.\n"
            "Fichiers PDF vectoriels: 124-circle84-hatched-crescent-front.pdf & 124-circle84-hatched-crescent-back.pdf."
        ),
        "builder": art_124_circle84_hatched_crescent,
    },
]

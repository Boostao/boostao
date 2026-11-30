#!/usr/bin/env python3
"""
Boostao Apparel Batch 6 — Track 3: Outdoor & Patagonia-Style Laurentian Tees (Options 83–90).

8 everyday-wear Oversized 190 GSM Tees on stocked Noir (50× Stocked), pure 2-ink screenprint
(Sunlit Cream #F2EFE9 + Tao Blue #11AEED), synthesized directly from Bruno & Nic's Teams feedback:
  • Everyday Patagonia / plein-air wearability inspired by Options 52 & 54.
  • Sparse, clean spruces (never over-forested, zero mountain slopes piercing pine trunks).
  • Refined sun/moon proportions (never oversized blobs), single-fold paper planes (show_keel=False).
  • Zero "MONTREAL", zero fake coordinates, official unmodified TAO_BODY in Tao Blue.
  • Typographic exploration across lowercase `boostao`, Title Case `Boostao`, and ALL CAPS `BOOSTAO`.

Options:
  83 — Patagonia Patch Lowercase   (10.2" × 7.0" horizontal rounded outdoor patch + lowercase boostao)
  84 — Alpine Circle Crest         (Open 9.2" circular crest + moon, peaks, 1+1 pines, moose + Boostao)
  85 — Open Laurentian Lowercase   (Frameless 52 evolution + lowercase boostao + refined sun + 2+1 pines)
  86 — Crescent Nocturne Alpine    (Nocturnal Québec crescent moon + moonlit ridges + 1+1 pines + Boostao)
  87 — Minimal Ridgeline Lowercase (Japanese/Patagonia single continuous ridgeline + moose + boostao)
  88 — Diamond Trail Crest         (Architectural diamond outline + peaks, sun, glider + flush BOOSTAO)
  89 — Tall Poster Stamp Tao       (7.8" × 10.8" tall poster + 45° hatched peaks + Tao + boostao footer)
  90 — Moose Horizon Band Lower    (Wide Cream & Tao Blue horizon band + hero moose + lowercase boostao)
"""
from __future__ import annotations

import itertools
import math

from primitives import (
    CREAM,
    SWATCH_NOIR,
    TAO_BLUE,
    moose_svg,
    paper_plane_outline,
    pil_font,
    pine_tree,
    svg_wrap,
    tao_filled,
    tao_visual_bounds,
)

_CLIP_SEQ = itertools.count(6300)

NOIR_ONLY_TEE_COLORS = [
    {
        "key": "noir",
        "label": "Noir",
        "swatch": SWATCH_NOIR,
        "variant": "dark",
        "front_blank": "tee_noir_front",
        "back_blank": "tee_noir_back",
    },
]

NOIR_TEE_BLANK_LABEL = "Oversized 190 GSM Tee (50 Noir · Stocked)"


# ---------------------------------------------------------------------------
# Calibrated Outfit-ExtraBold Metrics (boostao / Boostao / BOOSTAO)
# Calibrated directly against rsvg-convert (Pango/Cairo) pixel ink bounds.
# ---------------------------------------------------------------------------

_LSB_EM = {
    "b": 0.0500,
    "B": 0.0600,
}

_RSB_EM = {
    "o": 0.0150,
    "O": 0.0190,
}


def _measure_word(
    text: str,
    font_size: float,
    tracking_em: float = -0.035,
) -> dict[str, float]:
    """Exact optical ink bounds for boostao / Boostao / BOOSTAO in Outfit-ExtraBold."""
    ref_size = 1000
    f_ref = pil_font("Outfit-ExtraBold.ttf", ref_size)
    scale = font_size / ref_size
    ls = round(font_size * tracking_em, 2)

    raw_adv = f_ref.getlength(text) * scale
    adv_w = raw_adv + max(0, len(text) - 1) * ls

    bbox = f_ref.getbbox(text, anchor="ls")
    cap_h = abs(bbox[1]) * scale
    desc_h = max(0.0, bbox[3]) * scale

    lsb = _LSB_EM.get(text[0], 0.045) * font_size
    rsb = _RSB_EM.get(text[-1], 0.016) * font_size
    if text == "Boostao":
        rsb = 0.0120 * font_size

    ink_left = lsb
    ink_right = adv_w - rsb
    return {
        "advance_w": adv_w,
        "ink_left_offset": ink_left,
        "ink_right_offset": ink_right,
        "ink_w": max(1.0, ink_right - ink_left),
        "cap_h": cap_h,
        "desc_h": desc_h,
        "letter_spacing": ls,
        "font_size": font_size,
    }


def _wordmark_centered(
    cx: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = -0.035,
    bar_col: str | None = None,
    bar_h: float | None = None,
    bar_gap: float | None = None,
) -> tuple[str, dict[str, float]]:
    """Optically centered wordmark (boostao / Boostao / BOOSTAO) + optional razor-flush accent bar."""
    m = _measure_word(text, font_size, tracking_em)
    ink_mid = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_mid
    ink_left = text_x + m["ink_left_offset"]
    ink_right = text_x + m["ink_right_offset"]
    ink_w = ink_right - ink_left

    parts = [
        f'<text x="{text_x:.2f}" y="{baseline_y:.2f}" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{font_size:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">{text}</text>'
    ]
    bottom = baseline_y + m["desc_h"]

    if bar_col is not None:
        bh = bar_h if bar_h is not None else max(4.0, round(font_size * 0.11, 2))
        bgap = bar_gap if bar_gap is not None else max(8.0, round(font_size * 0.18, 2))
        bar_y = baseline_y + bgap
        parts.append(
            f'<rect x="{ink_left:.2f}" y="{bar_y:.2f}" width="{ink_w:.2f}" height="{bh:.2f}" '
            f'rx="{bh / 2:.2f}" fill="{bar_col}"/>'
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


def _solve_font_for_width(text: str, target_w: float, tracking_em: float = -0.035) -> float:
    m100 = _measure_word(text, 100.0, tracking_em)
    return round(100.0 * (target_w / m100["ink_w"]), 2)


# ---------------------------------------------------------------------------
# Pure Analytical Geometry & Shared Primitives
# ---------------------------------------------------------------------------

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
    """Subtle raw Tao left-chest mark (1.65" × 1.65")."""
    W = size_in * 72.0
    svg = svg_wrap(size_in, size_in, _tao_centered(W * 0.5, W * 0.5, W * 0.92, body_col, glasses_col))
    return (size_in, size_in, "left_chest", svg)


def _tao_word_lockup_centered(
    cx: float,
    mid_y: float,
    tao_size: float,
    text: str,
    font_size: float,
    gap: float,
    ink_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    glasses_col: str | None = CREAM,
    tracking_em: float = -0.035,
    bar_col: str | None = None,
    bar_h: float = 7.0,
    bar_gap: float = 11.0,
) -> tuple[str, dict[str, float]]:
    """Optically centered horizontal Tao + wordmark (`boostao`/`Boostao`/`BOOSTAO`) lockup."""
    m = _measure_word(text, font_size, tracking_em)
    s = tao_size / 24.0
    tao_ink_w = 18.76 * s
    tao_ink_h = 19.15 * s
    total_w = tao_ink_w + gap + m["ink_w"]

    left_x = cx - total_w * 0.5
    tao_x = left_x - 2.62 * s
    tao_y = (mid_y - tao_ink_h * 0.5) - 2.40 * s
    tao_l, tao_t, tao_r, tao_b = tao_visual_bounds(tao_x, tao_y, tao_size)

    word_left = tao_r + gap
    text_x = word_left - m["ink_left_offset"]
    word_right = text_x + m["ink_right_offset"]
    # Optical vertical centering of lowercase/titlecase word against Tao body
    baseline_y = mid_y + 0.50 * m["cap_h"] + (0.04 * m["cap_h"] if text.islower() else 0.02 * m["cap_h"])

    parts = [
        tao_filled(tao_x, tao_y, tao_size, accent_col, glasses_col),
        f'<text x="{text_x:.2f}" y="{baseline_y:.2f}" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{font_size:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{ink_col}">{text}</text>',
    ]
    bottom = max(tao_b, baseline_y + m["desc_h"])

    if bar_col is not None:
        by = bottom + bar_gap
        parts.append(
            f'<rect x="{tao_l:.2f}" y="{by:.2f}" width="{word_right - tao_l:.2f}" '
            f'height="{bar_h:.2f}" rx="{bar_h / 2:.2f}" fill="{bar_col}"/>'
        )
        bottom = by + bar_h

    return "\n".join(parts), {
        "left": tao_l,
        "right": word_right,
        "top": tao_t,
        "bottom": bottom,
        "width": word_right - tao_l,
    }


def _front_minimal_lower_lockup(
    fw: float = 3.45,
    fh: float = 1.05,
) -> tuple[float, float, str, str]:
    """Minimal left-chest lockup: raw Tao + lowercase boostao + crisp single flush Tao Blue bar."""
    Wf, Hf = fw * 72.0, fh * 72.0
    svg_inner, _ = _tao_word_lockup_centered(
        cx=Wf * 0.5,
        mid_y=Hf * 0.42,
        tao_size=56.0,
        text="boostao",
        font_size=46.0,
        gap=12.5,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=5.8,
        bar_gap=9.0,
    )
    return (fw, fh, "left_chest", svg_wrap(fw, fh, svg_inner))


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
    sw_sec: float = 5.6,
    sw_right: float | None = None,
    facet_pad_mult: float = 1.75,
) -> str:
    """Analytically occluded 3-peak Laurentian range with exact uniform-inset snow facets.

    Zero crossing slopes: secondary slopes terminate analytically at T-junctions behind the
    foreground Center Peak with butt-cap pullback (0.28 * sw).
    """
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

    # Optional Left Secondary Peak snow facet (clipped cleanly outside M_L->M_P)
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
    # Perpendicular unit vector (-uy, ux)
    p1 = (mx + h * (-uy), my + h * ux)
    p2 = (mx - h * (-uy), my - h * ux)
    # Outer arc from p1 -> p2 going the long way around away from cutout center (large-arc=1, sweep=1)
    # Inner arc from p2 -> p1 curving along cutout circle (large-arc=0, sweep=0)
    return (
        f'<path d="M {p1[0]:.2f} {p1[1]:.2f} '
        f'A {R:.2f} {R:.2f} 0 1 1 {p2[0]:.2f} {p2[1]:.2f} '
        f'A {r:.2f} {r:.2f} 0 0 0 {p1[0]:.2f} {p1[1]:.2f} Z" fill="{fill}"/>'
    )


def _star4(cx: float, cy: float, r_out: float, fill: str) -> str:
    """Minimal geometric 4-point star for nocturnal sky accents."""
    r_in = r_out * 0.28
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


def _hatch_convex_45(
    edge_constraints: list[tuple[tuple[float, float], tuple[float, float], float]],
    interior_pt: tuple[float, float],
    c_min: float,
    c_max: float,
    spacing: float = 13.5,
    stroke_col: str = TAO_BLUE,
    stroke_w: float = 4.2,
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
# THE 8 BATCH-6 OUTDOOR & PATAGONIA-STYLE LAURENTIAN DESIGNS (OPTIONS 83–90)
# ---------------------------------------------------------------------------

def art_83_patagonia_patch_lower(variant: str) -> dict:
    """83 — Clean horizontal rounded-rect Patagonia outdoor patch (10.2" × 7.0") + lowercase boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 10.2, 7.0
    W, H = bw * 72.0, bh * 72.0  # 734.4 × 504.0
    cx = W * 0.5  # 367.2

    px0, py0 = 20.0, 18.0
    pw, ph = W - 40.0, H - 36.0  # 694.4 × 468.0
    base_y = 316.0

    peaks = _occluded_3peaks_with_facets(
        base_y=base_y,
        M_L=(256.0, base_y),
        M_P=(384.0, 108.0),
        M_R=(516.0, base_y),
        m_bl_x=426.0,
        L_L=(88.0, base_y),
        L_P=(196.0, 168.0),
        L_R_full=(304.0, base_y),
        l_bl_x=206.0,
        R_L_full=(456.0, base_y),
        R_P=(560.0, 178.0),
        R_R=(656.0, base_y),
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=6.2,
        sw_sec=5.4,
    )

    wm_svg, _ = _wordmark_centered(
        cx=cx,
        baseline_y=430.0,
        text="boostao",
        font_size=114.0,
        fill=CREAM,
        bar_col=TAO_BLUE,
        bar_h=11.0,
        bar_gap=15.0,
    )

    parts = [
        # Outer Patagonia horizontal rounded-rect patch border
        f'<rect x="{px0:.1f}" y="{py0:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="34.0" '
        f'fill="none" stroke="{CREAM}" stroke-width="6.6"/>',

        # Refined small winter sun in upper-left open sky
        f'<circle cx="132.0" cy="88.0" r="26.0" fill="{TAO_BLUE}"/>',

        # Crisp single-fold paper glider soaring in upper-right sky (NO keel line!)
        f'<path d="M 466.0 108.0 Q 518.0 80.0 558.0 94.0" fill="none" stroke="{TAO_BLUE}" '
        f'stroke-width="3.6" stroke-dasharray="9,8" stroke-linecap="round"/>',
        paper_plane_outline(608.0, 92.0, 2.20, -14.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False),

        # Analytically occluded Laurentian peaks + uniform-inset Tao Blue snow facets
        peaks,

        # 2 sparse pines with verified clearance inside left & right hollows (zero slope collision!)
        pine_tree(148.0, base_y, 52.0, CREAM),
        pine_tree(584.0, base_y, 52.0, CREAM),

        # Subtle Québec moose centered in open central sunlit valley [256..426]
        moose_svg(324.0, base_y, 54.0, CREAM, looking_up=True),

        # Crisp interior horizon divider anchoring scene above lowercase boostao
        f'<line x1="{px0:.1f}" y1="{base_y:.1f}" x2="{px0 + pw:.1f}" y2="{base_y:.1f}" '
        f'stroke="{CREAM}" stroke-width="5.4"/>',

        # Bold lowercase boostao cleanly anchored across patch base
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_84_alpine_circle_crest(variant: str) -> dict:
    """84 — Open circular outdoor crest (9.2" dia) housing refined moon, snowcap peaks, 1+1 spruces, moose, glider + Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 9.8, 10.6
    W, H = bw * 72.0, bh * 72.0  # 705.6 × 763.2
    cx = W * 0.5  # 352.8

    R = 332.0  # 9.22" diameter (9.31" with stroke)
    cy = 354.0
    base_y = 562.0
    dy = base_y - cy  # 208.0
    dx = math.sqrt(R * R - dy * dy)  # 258.77
    x_l = cx - dx  # 94.03
    x_r = cx + dx  # 611.57

    # Open circular outdoor crest arc (sweeping over the top from left horizon to right horizon)
    circle_arc = (
        f"M {x_l:.2f} {base_y:.2f} "
        f"A {R:.2f} {R:.2f} 0 1 1 {x_r:.2f} {base_y:.2f}"
    )

    peaks = _occluded_3peaks_with_facets(
        base_y=base_y,
        M_L=(236.0, base_y),
        M_P=(368.0, 248.0),
        M_R=(500.0, base_y),
        m_bl_x=408.0,
        L_L=(118.0, base_y),
        L_P=(212.0, 336.0),
        L_R_full=(308.0, base_y),
        l_bl_x=222.0,
        R_L_full=(444.0, base_y),
        R_P=(524.0, 360.0),
        R_R=(594.0, base_y),
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=6.4,
        sw_sec=5.5,
    )

    wm_svg, _ = _wordmark_centered(
        cx=cx,
        baseline_y=690.0,
        text="Boostao",
        font_size=118.0,
        fill=CREAM,
        bar_col=TAO_BLUE,
        bar_h=13.5,
        bar_gap=18.0,
    )

    parts = [
        # Open circular crest dome
        f'<path d="{circle_arc}" fill="none" stroke="{CREAM}" stroke-width="6.4" '
        f'stroke-linecap="round"/>',

        # Refined alpine moon cleanly inside upper-left crest dome
        f'<circle cx="204.0" cy="182.0" r="32.0" fill="{TAO_BLUE}"/>',

        # Single-fold paper glider soaring cleanly in upper-right crest dome (NO keel line!)
        paper_plane_outline(498.0, 206.0, 2.35, -15.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False),

        # Sharp analytically occluded snowcap peaks
        peaks,

        # Sparse 1+1 spruce pair inside guaranteed-clearance hollows
        pine_tree(168.0, base_y, 62.0, CREAM),
        pine_tree(546.0, base_y, 58.0, CREAM),

        # Subtle Québec moose in open sunlit valley [236..408]
        moose_svg(300.0, base_y, 66.0, CREAM, looking_up=True),

        # Crisp horizon baseline closing the open circular crest cleanly
        f'<line x1="{x_l - 16.0:.2f}" y1="{base_y + 1.5:.2f}" x2="{x_r + 16.0:.2f}" y2="{base_y + 1.5:.2f}" '
        f'stroke="{CREAM}" stroke-width="5.6" stroke-linecap="round"/>',

        # Bold Title Case Boostao centered below
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_85_open_laurentian_lower(variant: str) -> dict:
    """85 — Frameless evolution of Option 52 with bold lowercase boostao above, refined sun, single-fold glider & 2+1 pines."""
    front = _front_minimal_lower_lockup(3.45, 1.05)

    bw, bh = 10.4, 11.2
    W, H = bw * 72.0, bh * 72.0  # 748.8 × 806.4
    cx = W * 0.5  # 374.4

    base_y = 708.0
    bar_x, bar_r = 48.0, W - 48.0
    bar_w = bar_r - bar_x

    # Bold lowercase boostao cleanly above the open Laurentian sky
    wm_svg, wm = _wordmark_centered(
        cx=cx,
        baseline_y=124.0,
        text="boostao",
        font_size=136.0,
        fill=CREAM,
    )

    peaks = _occluded_3peaks_with_facets(
        base_y=base_y,
        M_L=(226.0, base_y),
        M_P=(394.0, 344.0),
        M_R=(554.0, base_y),
        m_bl_x=446.0,
        L_L=(52.0, base_y),
        L_P=(186.0, 444.0),
        L_R_full=(316.0, base_y),
        l_bl_x=210.0,
        R_L_full=(486.0, base_y),
        R_P=(596.0, 466.0),
        R_R=(696.0, base_y),
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=6.8,
        sw_sec=5.8,
    )

    # Single smooth soaring flight arc strictly clear of sun and peaks
    arc_d = "M 244.0 296.0 Q 394.0 192.0 546.0 236.0"

    parts = [
        # Bold lowercase boostao + crisp Tao Blue hairline rule flush to scene width
        wm_svg,
        f'<rect x="{bar_x:.1f}" y="152.0" width="{bar_w:.1f}" height="4.8" rx="2.4" fill="{TAO_BLUE}"/>',

        # Refined smaller winter sun cleanly in open upper-left sky (zero blob!)
        f'<circle cx="164.0" cy="274.0" r="36.0" fill="{TAO_BLUE}"/>',

        # Single clean soaring arc + single-fold outline paper glider (NO keel line!)
        f'<path d="{arc_d}" fill="none" stroke="{TAO_BLUE}" stroke-width="4.2" '
        f'stroke-dasharray="11,9" stroke-linecap="round"/>',
        paper_plane_outline(618.0, 224.0, 2.65, -15.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False),

        # Analytically occluded 3-peak Laurentian range + snow facets
        peaks,

        # Sparse 2+1 Laurentian spruces (verified daylight gaps & slope clearance!)
        pine_tree(110.0, base_y, 70.0, CREAM),
        pine_tree(168.0, base_y, 48.0, CREAM),
        pine_tree(616.0, base_y, 72.0, CREAM),

        # Subtle Québec moose in sunlit valley [226..446]
        moose_svg(312.0, base_y, 70.0, CREAM, looking_up=True),

        # Crisp ground line + flush Tao Blue base anchor bar
        f'<line x1="{bar_x:.1f}" y1="{base_y + 1.8:.1f}" x2="{bar_r:.1f}" y2="{base_y + 1.8:.1f}" '
        f'stroke="{CREAM}" stroke-width="5.4" stroke-linecap="round"/>',
        f'<rect x="{bar_x:.1f}" y="{base_y + 20.0:.1f}" width="{bar_w:.1f}" height="14.5" rx="7.25" fill="{TAO_BLUE}"/>',
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_86_crescent_nocturne_alpine(variant: str) -> dict:
    """86 — Nocturnal Québec outdoors tee: crisp Cream crescent moon, silhouetted alpine ridges with Tao Blue facets, 2 sparse pines, moose & Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 10.2, 10.2
    W, H = bw * 72.0, bh * 72.0  # 734.4 × 734.4
    cx = W * 0.5  # 367.2
    base_y = 518.0

    peaks = _occluded_3peaks_with_facets(
        base_y=base_y,
        M_L=(230.0, base_y),
        M_P=(384.0, 198.0),
        M_R=(536.0, base_y),
        m_bl_x=430.0,
        L_L=(118.0, base_y),
        L_P=(212.0, 294.0),
        L_R_full=(308.0, base_y),
        l_bl_x=218.0,
        R_L_full=(464.0, base_y),
        R_P=(544.0, 308.0),
        R_R=(624.0, base_y),
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=6.4,
        sw_sec=5.6,
    )

    wm_svg, _ = _wordmark_centered(
        cx=cx,
        baseline_y=646.0,
        text="Boostao",
        font_size=118.0,
        fill=CREAM,
        bar_col=TAO_BLUE,
        bar_h=13.5,
        bar_gap=18.0,
    )

    parts = [
        # Crisp analytical Cream crescent moon in upper-right night sky (illuminating right Tao Blue facets!)
        _crescent_moon_path(cx=552.0, cy=128.0, R=44.0, dx=-20.0, dy=-12.0, r=36.0, fill=CREAM),

        # Minimal sparse alpine stars in open night sky (screenprint-safe sizing)
        _star4(178.0, 118.0, 10.5, TAO_BLUE),
        _star4(264.0, 84.0, 8.0, CREAM),
        _star4(462.0, 88.0, 8.5, TAO_BLUE),

        # Dark silhouetted alpine ridges with Tao Blue moonlit facets
        peaks,

        # 2 sparse flanking spruces strictly outside L_L=118 and R_R=624 (zero slope crossing!)
        pine_tree(66.0, base_y, 74.0, CREAM),
        pine_tree(674.0, base_y, 74.0, CREAM),

        # Subtle Québec moose standing alert in the open central valley [230..430]
        moose_svg(302.0, base_y, 68.0, CREAM, looking_up=True),

        # Crisp nocturnal horizon baseline
        f'<line x1="28.0" y1="{base_y + 1.8:.2f}" x2="{W - 28.0:.2f}" y2="{base_y + 1.8:.2f}" '
        f'stroke="{CREAM}" stroke-width="5.4" stroke-linecap="round"/>',

        # Bold Title Case Boostao centered below
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_87_minimal_ridgeline_lower(variant: str) -> dict:
    """87 — Ultra-clean Japanese/Patagonia minimalism: single continuous Cream ridgeline, 2 understated Tao Blue snow facets, small sun, lone moose + 2 tiny spruces & flush lowercase boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 10.2, 6.8
    W, H = bw * 72.0, bh * 72.0  # 734.4 × 489.6
    cx = W * 0.5  # 367.2

    # Sleek lowercase boostao drives exact optical width [ink_left .. ink_right]
    wm_svg, wm = _wordmark_centered(
        cx=cx,
        baseline_y=424.0,
        text="boostao",
        font_size=176.0,
        fill=CREAM,
        bar_col=TAO_BLUE,
        bar_h=9.5,
        bar_gap=18.0,
    )
    il, ir = wm["left"], wm["right"]
    iw = wm["width"]

    def rx(u: float) -> float:
        return il + u * iw

    base_y = 272.0
    sw = 6.0

    # Single continuous monotonic-x Cream ridgeline (0 crossings by construction!)
    P0 = (il, base_y)
    P1 = (rx(0.24), 130.0)   # Left peak
    P2 = (rx(0.38), 194.0)   # Left saddle
    P3 = (rx(0.56), 62.0)    # Hero central peak
    P4 = (rx(0.75), 192.0)   # Right saddle
    P5 = (rx(0.86), 144.0)   # Right minor peak
    P6 = (ir, base_y)

    # Understated uniform-inset Tao Blue snowcap facets tucked cleanly under Left Peak (P1) & Hero Peak (P3)
    pad = sw * 2.15  # ~12.9 pt generous crisp breathing air

    # Hero Peak (P3) understated right snowcap facet (stops high at y=168 so valley stays ultra-open!)
    h_l_in = _offset(P2, P3, pad, side=1)
    h_r_in = _offset(P3, P4, pad, side=1)
    h_top = _intersect(h_l_in[0], h_l_in[1], h_r_in[0], h_r_in[1])
    h_cut_y = 166.0
    h_cut_line = ((0.0, h_cut_y), (W, h_cut_y))
    h_br = _intersect(h_r_in[0], h_r_in[1], h_cut_line[0], h_cut_line[1])
    h_apex = _toward(h_top, h_br, pad * 0.35)
    h_bl = (rx(0.59), h_cut_y)

    # Left Peak (P1) understated right snowcap facet (stops high at y=194!)
    l_l_in = _offset(P0, P1, pad, side=1)
    l_r_in = _offset(P1, P2, pad, side=1)
    l_top = _intersect(l_l_in[0], l_l_in[1], l_r_in[0], l_r_in[1])
    l_cut_y = 194.0
    l_cut_line = ((0.0, l_cut_y), (W, l_cut_y))
    l_br = _intersect(l_r_in[0], l_r_in[1], l_cut_line[0], l_cut_line[1])
    l_apex = _toward(l_top, l_br, pad * 0.35)
    l_bl = (rx(0.265), l_cut_y)

    ridge_pts = _poly_str([P0, P1, P2, P3, P4, P5, P6])

    parts = [
        # Refined small winter sun in serene upper-left open sky
        f'<circle cx="{rx(0.10):.2f}" cy="84.0" r="23.0" fill="{TAO_BLUE}"/>',

        # Two understated Tao Blue alpine snowcap facets
        f'<polygon points="{_poly_str([l_apex, l_br, l_bl])}" fill="{TAO_BLUE}"/>',
        f'<polygon points="{_poly_str([h_apex, h_br, h_bl])}" fill="{TAO_BLUE}"/>',

        # Single crisp continuous Cream ridgeline
        f'<polyline points="{ridge_pts}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>',

        # 2 tiny minimalist spruces cleanly in wide open valleys (40pt+ clear of ridgeline!)
        pine_tree(rx(0.165), base_y, 40.0, CREAM),
        pine_tree(rx(0.795), base_y, 38.0, CREAM),

        # Lone calm Québec moose in the wide serene center clearing
        moose_svg(rx(0.455), base_y, 50.0, CREAM, looking_up=False),

        # Crisp horizon baseline 100% optically flush with lowercase boostao
        f'<rect x="{il:.2f}" y="{base_y - 2.0:.2f}" width="{iw:.2f}" height="5.6" rx="2.8" fill="{CREAM}"/>',

        # Sleek lowercase boostao + understated flush Tao Blue bar beneath
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_88_diamond_trail_crest(variant: str) -> dict:
    """88 — Crisp architectural diamond outline framing occluded peaks, small sun, sparse pines, moose & single-fold glider, grounded by flush BOOSTAO."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 9.8, 11.0
    W, H = bw * 72.0, bh * 72.0  # 705.6 × 792.0
    cx = W * 0.5  # 352.8

    cy = 314.0
    D = 290.0  # Top (352.8, 24), Right (642.8, 314), Bottom (352.8, 604), Left (62.8, 314)
    base_y = 374.0
    half_chord = D - (base_y - cy)  # 230.0 -> x in [122.8 .. 582.8]
    x_l, x_r = cx - half_chord, cx + half_chord

    diamond_pts = _poly_str([
        (cx, cy - D),
        (cx + D, cy),
        (cx, cy + D),
        (cx - D, cy),
    ])

    peaks = _occluded_3peaks_with_facets(
        base_y=base_y,
        M_L=(244.0, base_y),
        M_P=(354.0, 174.0),
        M_R=(466.0, base_y),
        m_bl_x=394.0,
        L_L=(152.0, base_y),
        L_P=(226.0, 246.0),
        L_R_full=(304.0, base_y),
        l_bl_x=None,
        R_L_full=(420.0, base_y),
        R_P=(482.0, 256.0),
        R_R=(554.0, base_y),
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=6.2,
        sw_sec=5.2,
    )

    wm_svg, _ = _wordmark_centered(
        cx=cx,
        baseline_y=720.0,
        text="BOOSTAO",
        font_size=104.0,
        fill=CREAM,
        tracking_em=0.04,
        bar_col=TAO_BLUE,
        bar_h=13.0,
        bar_gap=18.0,
    )

    # Clean tapering Tao Blue reflection/trail bars inside the lower diamond V
    trail_bars = [
        (414.0, 260.0, 11.0),
        (450.0, 184.0, 10.0),
        (486.0, 112.0, 9.0),
    ]
    bars_svg = "\n".join(
        f'<rect x="{cx - w * 0.5:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{h / 2:.2f}" fill="{TAO_BLUE}"/>'
        for y, w, h in trail_bars
    )

    parts = [
        # Crisp architectural diamond outline
        f'<polygon points="{diamond_pts}" fill="none" stroke="{CREAM}" stroke-width="6.6" stroke-linejoin="round"/>',

        # Small refined winter sun inside upper-left diamond sky
        f'<circle cx="278.0" cy="152.0" r="23.0" fill="{TAO_BLUE}"/>',

        # Single-fold paper glider inside upper-right diamond sky (NO keel line; generous wall clearance!)
        paper_plane_outline(416.0, 170.0, 1.85, -14.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False),

        # Analytically occluded sharp peaks inside diamond
        peaks,

        # Sparse 1+1 spruces cleanly inside left & right hollows
        pine_tree(194.0, base_y, 46.0, CREAM),
        pine_tree(506.0, base_y, 46.0, CREAM),

        # Subtle Québec moose centered in valley clearing [244..394]
        moose_svg(298.0, base_y, 52.0, CREAM, looking_up=True),

        # Crisp horizon chord divider inside diamond
        f'<line x1="{x_l:.2f}" y1="{base_y:.2f}" x2="{x_r:.2f}" y2="{base_y:.2f}" '
        f'stroke="{CREAM}" stroke-width="5.4"/>',

        # Tapering Tao Blue reflection/trail bars inside lower chevron
        bars_svg,

        # Grounded flush ALL CAPS BOOSTAO below
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_89_tall_poster_stamp_tao(variant: str) -> dict:
    """89 — Tall editorial poster stamp (7.8" × 10.8"): open sky, small moon, single-fold glider, 45° hatched peaks, moose & Tao + lowercase boostao footer."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 7.8, 10.8
    W, H = bw * 72.0, bh * 72.0  # 561.6 × 777.6
    cx = W * 0.5  # 280.8

    fx, fy = 18.0, 18.0
    fw, fh = W - 36.0, H - 36.0  # 525.6 × 741.6
    base_y = 592.0

    sw_main = 6.0
    sw_sec = 5.2
    sw_ridge = 4.6

    # 3-peak analytically occluded alpine range with consistent right-leaning inner crest ridges
    M_L = (172.0, base_y)
    M_P = (294.0, 298.0)
    M_R = (414.0, base_y)
    M_M = (318.0, base_y)

    L_L = (52.0, base_y)
    L_P = (138.0, 396.0)
    L_R_full = (224.0, base_y)
    L_M = (146.0, base_y)

    R_L_full = (364.0, base_y)
    R_P = (436.0, 408.0)
    R_R = (510.0, base_y)
    R_M = (444.0, base_y)

    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.28)
    I_MR = _intersect(R_L_full, R_P, M_P, M_R)
    R_start = _toward(I_MR, R_P, sw_sec * 0.28)

    h_inset = 11.5
    h_base = 9.5

    hatch_m = _hatch_convex_45(
        edge_constraints=[(M_P, M_M, h_inset), (M_P, M_R, h_inset), (M_M, M_R, h_base)],
        interior_pt=((M_P[0] + M_M[0] + M_R[0]) / 3.0, (M_P[1] + M_M[1] + M_R[1]) / 3.0),
        c_min=M_P[0] + M_P[1],
        c_max=M_R[0] + base_y,
        spacing=13.5,
        stroke_col=TAO_BLUE,
        stroke_w=4.2,
    )
    hatch_l = _hatch_convex_45(
        edge_constraints=[(L_P, L_M, h_inset), (L_P, L_R_full, h_inset), (M_L, M_P, h_inset), (L_M, M_L, h_base)],
        interior_pt=(0.5 * (L_M[0] + min(M_L[0], I_LM[0])), base_y - 44.0),
        c_min=L_P[0] + L_P[1],
        c_max=M_L[0] + base_y,
        spacing=13.5,
        stroke_col=TAO_BLUE,
        stroke_w=4.2,
    )
    hatch_r = _hatch_convex_45(
        edge_constraints=[(R_P, R_M, h_inset), (R_P, R_R, h_inset), (R_M, R_R, h_base)],
        interior_pt=((R_P[0] + R_M[0] + R_R[0]) / 3.0, (R_P[1] + R_M[1] + R_R[1]) / 3.0),
        c_min=R_P[0] + R_P[1],
        c_max=R_R[0] + base_y,
        spacing=13.5,
        stroke_col=TAO_BLUE,
        stroke_w=4.2,
    )

    footer_lockup, _ = _tao_word_lockup_centered(
        cx=cx,
        mid_y=668.0,
        tao_size=92.0,
        text="boostao",
        font_size=86.0,
        gap=22.0,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=8.5,
        bar_gap=13.0,
    )

    parts = [
        # Tall editorial poster stamp border
        f'<rect x="{fx:.1f}" y="{fy:.1f}" width="{fw:.1f}" height="{fh:.1f}" rx="18.0" '
        f'fill="none" stroke="{CREAM}" stroke-width="6.0"/>',

        # Generous open sky: small refined moon + subtle soaring arc + single-fold glider (NO keel!)
        f'<circle cx="144.0" cy="136.0" r="28.0" fill="{TAO_BLUE}"/>',
        f'<path d="M 190.0 218.0 Q 290.0 144.0 366.0 176.0" fill="none" stroke="{TAO_BLUE}" '
        f'stroke-width="3.6" stroke-dasharray="10,9" stroke-linecap="round"/>',
        paper_plane_outline(418.0, 174.0, 2.25, -15.0, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=False),

        # Mathematically clipped 45° Tao Blue engraving hatch lines inside sunlit flanks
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

        # Single sparse pine in open left hollow + moose in wide central valley [172..318]
        pine_tree(106.0, base_y, 50.0, CREAM),
        moose_svg(218.0, base_y, 56.0, CREAM, looking_up=True),

        # Crisp poster footer divider
        f'<line x1="{fx:.1f}" y1="{base_y:.1f}" x2="{fx + fw:.1f}" y2="{base_y:.1f}" '
        f'stroke="{CREAM}" stroke-width="5.0"/>',

        # Crisp bottom footer pairing raw Tao + lowercase boostao
        footer_lockup,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_90_moose_horizon_band_lower(variant: str) -> dict:
    """90 — Wide clean Cream & Tao Blue horizon band across back with distant snowcap peaks, 3 sparse pines, hero Québec moose & bold lowercase boostao flush below."""
    front = _front_minimal_lower_lockup(3.45, 1.05)

    bw, bh = 10.6, 6.8
    W, H = bw * 72.0, bh * 72.0  # 763.2 × 489.6
    cx = W * 0.5  # 381.6

    # Bold lowercase boostao optically centered; wide horizon band locks 100% flush to [il .. ir]
    wm_svg, wm = _wordmark_centered(
        cx=cx,
        baseline_y=460.0,
        text="boostao",
        font_size=182.0,
        fill=CREAM,
    )
    il, ir = wm["left"], wm["right"]  # ~59.0 .. 704.2
    iw = wm["width"]                  # ~645.2

    base_y = 278.0

    # Subtle distant occluded snowcap peaks leaving a grand wide clearing for the HERO Québec moose
    peaks = _occluded_3peaks_with_facets(
        base_y=base_y,
        M_L=(226.0, base_y),
        M_P=(412.0, 96.0),
        M_R=(576.0, base_y),
        m_bl_x=478.0,
        L_L=(62.0, base_y),
        L_P=(154.0, 142.0),
        L_R_full=(264.0, base_y),
        l_bl_x=196.0,
        R_L_full=(516.0, base_y),
        R_P=(618.0, 152.0),
        R_R=(702.0, base_y),
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        sw_main=5.8,
        sw_sec=5.0,
    )

    parts = [
        # Refined small winter sun in upper-left sky
        f'<circle cx="102.0" cy="80.0" r="23.0" fill="{TAO_BLUE}"/>',

        # Subtle distant snowcap peaks
        peaks,

        # 3 sparse pines (2 left + 1 right, mathematically clear of every slope, facet & neighbor!)
        pine_tree(116.0, base_y, 48.0, CREAM),
        pine_tree(162.0, base_y, 36.0, CREAM),
        pine_tree(634.0, base_y, 58.0, CREAM),

        # HERO Québec moose silhouette standing proud in the wide open clearing [226..478]
        moose_svg(302.0, base_y, 104.0, CREAM, looking_up=False),

        # Wide clean Cream & Tao Blue horizon band 100% optically flush to lowercase boostao
        f'<rect x="{il:.2f}" y="{base_y - 2.0:.2f}" width="{iw:.2f}" height="8.5" rx="4.25" fill="{CREAM}"/>',
        f'<rect x="{il:.2f}" y="{base_y + 15.0:.2f}" width="{iw:.2f}" height="14.0" rx="7.0" fill="{TAO_BLUE}"/>',

        # Bold lowercase boostao flush below the horizon band
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# Batch 6 Track 3 Outdoor & Patagonia-Style Laurentian Registry (Options 83–90)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "83",
        "slug": "83-patagonia-patch-lower",
        "name": "Patagonia Patch Lowercase",
        "sub": "10.2\" × 7.0\" outdoor patch — peaks, sun, 2 pines, moose & boostao",
        "batch": 6,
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
            "Inspired directly by Bruno's Patagonia plein-air feel: a crisp horizontal rounded-rect "
            "outdoor patch (10.2\" × 7.0\") on stocked Noir framing analytically occluded Laurentian "
            "peaks with Tao Blue snow facets, a refined small winter sun, 2 sparse spruces, a subtle "
            "valley moose, a single-fold paper glider, and bold lowercase boostao cleanly anchored across the base."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 83 (Patagonia Patch Lowercase).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule (Bleu Tao + lunettes Crème).\n"
            "• Dos (10.20\" × 7.00\"): Écusson horizontal arrondi plein air (sommets laurentiens, petit soleil, 2 épinettes, orignal, avion simple pli) + boostao minuscule.\n"
            "Fichiers PDF vectoriels: 83-patagonia-patch-lower-front.pdf & 83-patagonia-patch-lower-back.pdf."
        ),
        "builder": art_83_patagonia_patch_lower,
    },
    {
        "num": "84",
        "slug": "84-alpine-circle-crest",
        "name": "Alpine Circle Crest",
        "sub": "Open circular crest — moon, snowcap peaks, 2 pines, moose & Boostao",
        "batch": 6,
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
            "Classic everyday plein-air emblem on Noir: a raw Tao icon anchors the left chest while "
            "the back opens into a crisp circular outdoor crest resting on a clean horizon bar, "
            "framing a refined Tao Blue moon, sharp occluded snowcap peaks, a sparse 1+1 spruce pair, "
            "a valley moose, a single-fold glider, and bold Title Case Boostao centered below."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 84 (Alpine Circle Crest).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule.\n"
            "• Dos complet (9.80\" × 10.60\"): Médaillon circulaire ouvert (lune, sommets enneigés, 2 épinettes, orignal, avion simple pli) + Boostao.\n"
            "Fichiers PDF vectoriels: 84-alpine-circle-crest-front.pdf & 84-alpine-circle-crest-back.pdf."
        ),
        "builder": art_84_alpine_circle_crest,
    },
    {
        "num": "85",
        "slug": "85-open-laurentian-lower",
        "name": "Open Laurentian Lowercase",
        "sub": "Frameless 52 evolution — lowercase boostao, sun, glider & 2+1 pines",
        "batch": 6,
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
            "Frameless evolution of Nic & Bruno's favourite Option 52 distilled to pure 2-ink screenprint: "
            "minimal left-chest Tao + lowercase boostao lockup pairs with a wide open Noir back featuring "
            "bold lowercase boostao above a refined winter sun, single soaring arc to a single-fold glider, "
            "occluded Laurentian peaks with snow facets, sparse 2+1 spruces, subtle moose, and flush base bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 85 (Open Laurentian Lowercase).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.45\" × 1.05\"): Lockup minimal Tao + boostao minuscule + barre alignée.\n"
            "• Dos complet (10.40\" × 11.20\"): boostao minuscule + petit soleil + arc & avion simple pli + sommets + 3 épinettes (2+1) + orignal.\n"
            "Fichiers PDF vectoriels: 85-open-laurentian-lower-front.pdf & 85-open-laurentian-lower-back.pdf."
        ),
        "builder": art_85_open_laurentian_lower,
    },
    {
        "num": "86",
        "slug": "86-crescent-nocturne-alpine",
        "name": "Crescent Nocturne Alpine",
        "sub": "Nocturnal tee — Cream crescent, moonlit ridges, 2 pines & Boostao",
        "batch": 6,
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
            "Nocturnal Laurentian camp-night mood tailored for stocked Noir cotton: an exact vector "
            "Cream crescent moon and three quiet stars hang over dark silhouetted alpine ridges lit "
            "by Tao Blue facets, framed by 2 sparse flanking pines, a valley moose, and bold Boostao below."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 86 (Crescent Nocturne Alpine).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule.\n"
            "• Dos complet (10.20\" × 10.20\"): Croissant de lune Crème + étoiles minimales + crêtes nocturnes Bleu Tao + 2 épinettes + orignal + Boostao.\n"
            "Fichiers PDF vectoriels: 86-crescent-nocturne-alpine-front.pdf & 86-crescent-nocturne-alpine-back.pdf."
        ),
        "builder": art_86_crescent_nocturne_alpine,
    },
    {
        "num": "87",
        "slug": "87-minimal-ridgeline-lower",
        "name": "Minimal Ridgeline Lowercase",
        "sub": "Single continuous ridgeline, 2 snow facets, moose & flush boostao",
        "batch": 6,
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
            "Ultra-clean Japanese outdoor minimalism on Noir: one unbroken continuous Cream ridgeline "
            "with two understated Tao Blue upper snowcap facets, a refined small winter sun, a lone "
            "standing Québec moose and 2 tiny spruces — all locked 100% optically flush over sleek lowercase boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 87 (Minimal Ridgeline Lowercase).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule.\n"
            "• Dos (10.20\" × 6.80\"): Crête continue minimaliste Crème + 2 facettes neige Bleu Tao + petit soleil + orignal + 2 petites épinettes + boostao minuscule.\n"
            "Fichiers PDF vectoriels: 87-minimal-ridgeline-lower-front.pdf & 87-minimal-ridgeline-lower-back.pdf."
        ),
        "builder": art_87_minimal_ridgeline_lower,
    },
    {
        "num": "88",
        "slug": "88-diamond-trail-crest",
        "name": "Diamond Trail Crest",
        "sub": "Diamond outline — peaks, sun, pines, moose, glider & flush BOOSTAO",
        "batch": 6,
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
            "Trailhead park-sign architecture reimagined for everyday streetwear: a razor-sharp "
            "Cream diamond outline frames occluded Laurentian peaks, a small Tao Blue sun, sparse "
            "1+1 spruces, a valley moose, a single-fold glider, and tapering Tao Blue water-reflection "
            "bars inside the lower chevron — grounded by bold ALL CAPS BOOSTAO below."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 88 (Diamond Trail Crest).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule.\n"
            "• Dos complet (9.80\" × 11.00\"): Losange architectural Crème (sommets, petit soleil, 2 épinettes, orignal, avion simple pli, barres reflets) + BOOSTAO.\n"
            "Fichiers PDF vectoriels: 88-diamond-trail-crest-front.pdf & 88-diamond-trail-crest-back.pdf."
        ),
        "builder": art_88_diamond_trail_crest,
    },
    {
        "num": "89",
        "slug": "89-tall-poster-stamp-tao",
        "name": "Tall Poster Stamp Tao",
        "sub": "7.8\" × 10.8\" poster — open sky, 45° hatched peaks & Tao + boostao",
        "batch": 6,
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
            "Gallery-poster outdoor stamp (7.8\" × 10.8\") with generous open Noir night sky, a small "
            "Tao Blue moon, a single-fold soaring paper glider, mathematically clipped 45° engraved "
            "Tao Blue alpine peaks, a single sparse pine, a valley moose, and a crisp bottom footer "
            "pairing raw Tao with lowercase boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 89 (Tall Poster Stamp Tao).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule.\n"
            "• Dos complet (7.80\" × 10.80\"): Affiche verticale encadrée (ciel ouvert, petite lune, avion simple pli, sommets hachurés 45°, orignal) + pied de page Tao + boostao.\n"
            "Fichiers PDF vectoriels: 89-tall-poster-stamp-tao-front.pdf & 89-tall-poster-stamp-tao-back.pdf."
        ),
        "builder": art_89_tall_poster_stamp_tao,
    },
    {
        "num": "90",
        "slug": "90-moose-horizon-band-lower",
        "name": "Moose Horizon Band Lowercase",
        "sub": "Wide Cream & Tao Blue horizon band — hero moose & flush boostao",
        "batch": 6,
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
            "Wide panoramic Québec wilderness tee on Noir: subtle distant snowcap peaks and 3 sparse "
            "spruces frame a bold hero Québec moose silhouette in the wide open central clearing, "
            "resting on a crisp Cream and Tao Blue horizon band locked 100% optically flush over bold lowercase boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 90 (Moose Horizon Band Lowercase).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.45\" × 1.05\"): Lockup minimal Tao + boostao minuscule + barre alignée.\n"
            "• Dos (10.60\" × 6.80\"): Large bande horizon Crème & Bleu Tao + sommets lointains + 3 épinettes + grand orignal silhouette + boostao minuscule aligné.\n"
            "Fichiers PDF vectoriels: 90-moose-horizon-band-lower-front.pdf & 90-moose-horizon-band-lower-back.pdf."
        ),
        "builder": art_90_moose_horizon_band_lower,
    },
]

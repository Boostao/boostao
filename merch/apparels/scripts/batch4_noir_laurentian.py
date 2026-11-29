#!/usr/bin/env python3
"""
Boostao Apparel Batch 4 — Noir Laurentian & Alpine Tees (Options 52–57).

6 high-contrast Oversized 190 GSM Tees on stocked Noir (50× Stocked) synthesized
from Nic, Bruno & François's unanimous feedback:
  • Unanimous tee blank: Oversized 190 GSM Tee in Noir (zero beige Naturel, zero Charbon).
  • Zero "MONTREAL", zero fake cities or coordinates anywhere.
  • Sparse, clean pines (never dense forests) + exact analytical mountain junctions.
  • Mug 27 45° architectural hatching crossover + Option 33 refined + 15 × 16 × 20 sweet spot.

Options:
  52 — Noir Laurentian Editorial     (Back hero · Option 33 refined, zero "MONTREAL")
  53 — Noir Alpine Manifesto         (Back hero · Frameless alpine + THINK. BUILD. LAUNCH.)
  54 — Noir Alpine Sun Arch          (Back hero · Bruno's 15 × 16 × 20 sweet spot)
  55 — Noir Winter Sun Peak          (Back hero · Option 20 elevated + raw Tao beneath)
  56 — Noir Hatched Alpine           (Back hero · Mug 27 45° architectural hatching crossover)
  57 — Noir Laurentian Chest Hero    (Front hero · Low-profile ridgeline + back-neck Tao)
"""
from __future__ import annotations

import itertools
import math

from primitives import (
    CREAM,
    SKY,
    SWATCH_NOIR,
    TAO_BLUE,
    WHITE,
    alpine_scene,
    boostao_lockup,
    boostao_wordmark,
    boostao_wordmark_bar,
    measure_wordmark,
    moose_svg,
    paper_plane_outline,
    pine_tree,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)

_CLIP_SEQ = itertools.count(1)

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
# Pure Analytical Geometry & Shared Composition Helpers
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
    """Offset line (p1 -> p2) perpendicularly by dist. side=+1 right-hand normal, -1 left-hand."""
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
    """Advance from p_from toward p_to by exact Euclidean distance dist."""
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
    body_fill: str,
    glasses_stroke: str | None = CREAM,
) -> str:
    s = size / 24.0
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _front_tao_only(
    size_in: float = 1.65,
    body_col: str = TAO_BLUE,
    glasses_col: str | None = CREAM,
) -> tuple[float, float, str, str]:
    """Standalone raw Tao left-chest mark (1.65" × 1.65")."""
    W = size_in * 72.0
    svg = svg_wrap(size_in, size_in, _tao_centered(W * 0.5, W * 0.5, W * 0.92, body_col, glasses_col))
    return (size_in, size_in, "left_chest", svg)


def _front_tao_boostao_lockup(
    fw: float = 3.60,
    fh: float = 1.22,
    ink_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    rule_col: str = CREAM,
    glasses_col: str | None = CREAM,
) -> tuple[float, float, str, str]:
    """Optically aligned Tao + Boostao + flush double-bar left-chest lockup."""
    Wf = fw * 72.0
    target_w = round(Wf - 30.0, 1)
    tao_s, fs, gap = solve_lockup_scale_for_width(target_w)
    lock, _ = boostao_lockup(
        x=(Wf - target_w) / 2.0,
        y=12.0,
        tao_size=tao_s,
        ink_col=ink_col,
        accent_col=accent_col,
        glasses_col=glasses_col,
        bar_style="flush_pair",
        rule_col=rule_col,
        font_size=fs,
        gap=gap,
        bar_h=6.8,
        rule_h=2.6,
    )
    return (fw, fh, "left_chest", svg_wrap(fw, fh, lock))


def _display_header(
    cx: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = 0.12,
) -> str:
    ls = round(font_size * tracking_em, 2)
    safe = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (
        f'<text x="{cx:.2f}" y="{baseline_y:.2f}" text-anchor="middle" '
        f'font-family="Outfit" font-weight="800" font-size="{font_size:.2f}" '
        f'letter-spacing="{ls:.2f}" fill="{fill}">{safe}</text>'
    )


def _hatch_convex_45(
    edge_constraints: list[tuple[tuple[float, float], tuple[float, float], float]],
    interior_pt: tuple[float, float],
    c_min: float,
    c_max: float,
    spacing: float = 14.5,
    stroke_col: str = TAO_BLUE,
    stroke_w: float = 4.6,
    min_len: float = 14.0,
) -> str:
    """Generate mathematically clipped 45° parallel engraving hatch lines inside a convex region.

    Every edge constraint is (p0, p1, inset_margin). Half-planes orient automatically toward
    interior_pt, guaranteeing exact uniform clearance from every adjacent Cream outline.
    """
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

    # Global 45° grid (x + y = c) so hatching aligns harmoniously across all peaks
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
# THE 6 BATCH-4 NOIR LAURENTIAN & ALPINE TEE DESIGNS (OPTIONS 52–57)
# ---------------------------------------------------------------------------

def art_52_noir_laurentian_33_clean(variant: str) -> dict:
    """52 — Option 33 Refined (Zero 'MONTREAL'): Raw Tao left chest + open Laurentian editorial back on Noir."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 10.6, 11.4
    W = bw * 72.0  # 763.2
    cx = W * 0.5   # 381.6

    scene_svg, sm = alpine_scene(
        x=34.0,
        y=316.0,
        width=695.2,
        height=414.0,
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        show_sun=False,
        show_plane=False,
        show_moose=True,
        show_trees=True,
        show_baseline=False,
        stroke_w=6.8,
    )
    base_y = sm["base_y"]
    bar_x, bar_w = sm["left"], sm["width"]

    # Clean Daylight-on-Noir sky layer strictly above peaks (L_P y=493, M_P y=422, R_P y=514)
    sky_layer = [
        f'<circle cx="182.0" cy="284.0" r="68.0" fill="{SKY}"/>',
        f'<circle cx="182.0" cy="284.0" r="41.0" fill="{TAO_BLUE}"/>',
        f'<rect x="446.0" y="310.0" width="152.0" height="20.0" rx="10.0" fill="{SKY}"/>',
        f'<rect x="524.0" y="340.0" width="122.0" height="15.0" rx="7.5" fill="{SKY}"/>',
    ]

    # Single smooth soaring flight arc (zero self-crossing, strictly clear of sun, clouds & peaks)
    arc_d = "M 272.0 304.0 Q 418.0 176.0 564.0 226.0"

    parts = [
        # Crisp BOOSTAO editorial display header + hairline accent rule
        _display_header(cx, 128.0, "BOOSTAO", 112.0, CREAM, tracking_em=0.11),
        f'<rect x="{bar_x:.1f}" y="154.0" width="{bar_w:.1f}" height="4.4" rx="2.2" fill="{TAO_BLUE}"/>',

        # Sun + subtle sky cloud wisps
        "\n".join(sky_layer),

        # Single soaring dashed arc + zero-bleed outline paper plane
        f'<path d="{arc_d}" fill="none" stroke="{TAO_BLUE}" stroke-width="4.4" '
        f'stroke-dasharray="12,10" stroke-linecap="round"/>',
        paper_plane_outline(634.0, 214.0, 2.85, -16.0, CREAM, TAO_BLUE, stroke_w=2.05),

        # Exact-occlusion Laurentian peaks + snow facets + sparse 2+2 spruces + valley moose
        scene_svg,

        # Clean flush base bar pair anchoring the entire composition (ZERO "MONTREAL", ZERO fine print!)
        f'<rect x="{bar_x:.1f}" y="{base_y + 16.0:.1f}" width="{bar_w:.1f}" height="15.5" rx="7.75" fill="{TAO_BLUE}"/>',
        f'<rect x="{bar_x:.1f}" y="{base_y + 42.0:.1f}" width="{bar_w:.1f}" height="5.0" rx="2.5" fill="{SKY}"/>',
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_53_noir_laurentian_tbl_back(variant: str) -> dict:
    """53 — Frameless alpine_scene directly over bold THINK. BUILD. LAUNCH. (zero redundant Boostao on back)."""
    front = _front_tao_boostao_lockup(3.60, 1.22, CREAM, TAO_BLUE, CREAM, CREAM)

    bw, bh = 10.4, 10.8
    W = bw * 72.0  # 748.8
    cx = W * 0.5   # 374.4

    scene_svg, sm = alpine_scene(
        x=26.0,
        y=18.0,
        width=696.8,
        height=414.0,
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        show_sun=True,
        show_plane=True,
        show_moose=True,
        show_trees=True,
        show_baseline=True,
        stroke_w=6.6,
    )
    base_y = sm["base_y"]  # ~418.2

    # Bold stacked manifesto centered cleanly beneath the horizon
    fs = 88.0
    ls = 1.5
    m_launch = measure_wordmark("LAUNCH.", fs, letter_spacing=ls)
    bar_w = m_launch["ink_w"]
    bar_x = cx - bar_w * 0.5

    y1 = base_y + 106.0   # ~524.2
    y2 = y1 + 92.0        # ~616.2
    y3 = y2 + 92.0        # ~708.2
    bar_y = y3 + 26.0     # ~734.2

    parts = [
        scene_svg,
        f'<text x="{cx:.2f}" y="{y1:.2f}" text-anchor="middle" font-family="Outfit" font-weight="800" '
        f'font-size="{fs:.1f}" letter-spacing="{ls:.1f}" fill="{CREAM}">THINK.</text>',
        f'<text x="{cx:.2f}" y="{y2:.2f}" text-anchor="middle" font-family="Outfit" font-weight="800" '
        f'font-size="{fs:.1f}" letter-spacing="{ls:.1f}" fill="{CREAM}">BUILD.</text>',
        f'<text x="{cx:.2f}" y="{y3:.2f}" text-anchor="middle" font-family="Outfit" font-weight="800" '
        f'font-size="{fs:.1f}" letter-spacing="{ls:.1f}" fill="{TAO_BLUE}">LAUNCH.</text>',
        f'<rect x="{bar_x:.2f}" y="{bar_y:.2f}" width="{bar_w:.2f}" height="12.5" rx="6.25" fill="{TAO_BLUE}"/>',
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_54_noir_alpine_sun_arch(variant: str) -> dict:
    """54 — Bruno's 15 × 16 × 20 sweet spot on Noir: Open Cream architectural arch + eclipsed winter sun + glider + Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 9.8, 10.6
    W = bw * 72.0  # 705.6
    cx = W * 0.5   # 352.8

    # Open architectural arch portal resting on crisp horizon ground line
    R = 256.0
    ax_l = cx - R   # 96.8
    ax_r = cx + R   # 608.8
    arch_top = 24.0
    spring_y = arch_top + R  # 280.0
    base_y = 548.0

    sw_main = 6.8
    sw_sec = 5.8

    # Analytically occluded twin peaks inside arch portal:
    # Hero Foreground Peak (right-of-center, wide valley for moose)
    M_L = (256.0, base_y)
    M_P = (394.0, 250.0)
    M_R = (548.0, base_y)

    # Secondary Left Peak (occluded cleanly behind Hero Peak)
    L_L = (126.0, base_y)
    L_P = (224.0, 336.0)
    L_R_full = (324.0, base_y)

    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.28)

    # Exact exterior sky clipPath so bold Tao Blue winter sun tucks cleanly behind BOTH peaks
    # with uniform 10.5pt dark-fabric halo clearance (ZERO ink overlap!)
    halo = 10.5
    m_l_out = _offset(M_L, M_P, halo, side=-1)
    m_r_out = _offset(M_P, M_R, halo, side=-1)
    l_l_out = _offset(L_L, L_P, halo, side=-1)
    l_r_out = _offset(L_P, L_R_full, halo, side=-1)

    horiz_b = ((0.0, base_y), (W, base_y))
    p_ll_base = _intersect(l_l_out[0], l_l_out[1], horiz_b[0], horiz_b[1])
    p_l_apex = _intersect(l_l_out[0], l_l_out[1], l_r_out[0], l_r_out[1])
    p_valley = _intersect(l_r_out[0], l_r_out[1], m_l_out[0], m_l_out[1])
    p_m_apex = _intersect(m_l_out[0], m_l_out[1], m_r_out[0], m_r_out[1])
    p_mr_base = _intersect(m_r_out[0], m_r_out[1], horiz_b[0], horiz_b[1])

    clip_sky = f"b4-arch-sky-{next(_CLIP_SEQ)}"
    sky_poly = _poly_str([
        (0.0, 0.0), (W, 0.0), (W, base_y),
        p_mr_base, p_m_apex, p_valley, p_l_apex, p_ll_base,
        (0.0, base_y),
    ])
    defs = f'<clipPath id="{clip_sky}"><polygon points="{sky_poly}"/></clipPath>'

    # Open architectural arch (no bottom close stroke — rests cleanly on the horizon bar)
    arch_d = (
        f"M {ax_l:.2f} {base_y:.2f} "
        f"L {ax_l:.2f} {spring_y:.2f} "
        f"A {R:.2f} {R:.2f} 0 0 1 {ax_r:.2f} {spring_y:.2f} "
        f"L {ax_r:.2f} {base_y:.2f}"
    )

    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=676.0,
        font_size=114.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=14.0,
        bar_gap=20.0,
    )

    parts = [
        # Bold Tao Blue winter sun eclipsed cleanly behind both peaks inside the arch
        f'<g clip-path="url(#{clip_sky})">'
        f'<circle cx="312.0" cy="212.0" r="94.0" fill="{TAO_BLUE}"/>'
        f"</g>",

        # Open Cream architectural arch portal
        f'<path d="{arch_d}" fill="none" stroke="{CREAM}" stroke-width="6.6" '
        f'stroke-linejoin="round" stroke-linecap="butt"/>',

        # Crisp zero-bleed soaring glider inside upper-right arch sky (36pt clear of dome & sun!)
        paper_plane_outline(496.0, 184.0, 2.35, -16.0, CREAM, TAO_BLUE, stroke_w=2.05),

        # Secondary Left Peak (right slope stops cleanly behind Hero Peak)
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',

        # Hero Foreground Peak (unbroken on top)
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',

        # 2 sparse Laurentian spruces inside the open left hollow (17pt+ clear of slopes!)
        pine_tree(176.0, base_y, 64.0, CREAM),
        pine_tree(218.0, base_y, 46.0, CREAM),

        # Subtle Québec moose centered in sunlit foreground valley looking up at the glider
        moose_svg(334.0, base_y, 70.0, CREAM, looking_up=True),

        # Crisp horizon baseline grounding arch legs, peaks, spruces & moose
        f'<line x1="{ax_l - 18.0:.2f}" y1="{base_y + 1.5:.2f}" x2="{ax_r + 18.0:.2f}" y2="{base_y + 1.5:.2f}" '
        f'stroke="{CREAM}" stroke-width="5.6" stroke-linecap="round"/>',

        # Bold centered Boostao + flush Tao Blue bar cleanly below
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_55_noir_winter_sun_peak(variant: str) -> dict:
    """55 — Option 20 Elevated on Noir Tee: Boostao+bar front + oversized winter sun halo, single peak, moose, glider & raw Tao back."""
    # Front Left Chest: 3.40" x 0.95" Boostao + flush Tao Blue bar
    fw, fh = 3.40, 0.95
    Wf = fw * 72.0
    front_wm, _ = boostao_wordmark_bar(
        cx=Wf * 0.5,
        baseline_y=45.0,
        font_size=54.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=7.2,
        bar_gap=10.5,
    )
    front = (fw, fh, "left_chest", svg_wrap(fw, fh, front_wm))

    # Back Full Print: 9.8" x 9.2" (705.6 x 662.4 pt)
    bw, bh = 9.8, 9.2
    W = bw * 72.0  # 705.6
    cx = W * 0.5   # 352.8
    base_y = 468.0

    # Single crisp foreground Cream peak centered on cx
    P_L = (160.0, base_y)
    P_P = (cx, 174.0)
    P_R = (W - 160.0, base_y)  # 545.6

    # Exterior clipPath leaving crisp 11.0pt dark-fabric halo gap outside both peak slopes
    halo_gap = 11.0
    p_l_out = _offset(P_L, P_P, halo_gap, side=-1)
    p_r_out = _offset(P_P, P_R, halo_gap, side=-1)
    p_apex_out = _intersect(p_l_out[0], p_l_out[1], p_r_out[0], p_r_out[1])
    horiz_b = ((0.0, base_y), (W, base_y))
    p_l_base_out = _intersect(p_l_out[0], p_l_out[1], horiz_b[0], horiz_b[1])
    p_r_base_out = _intersect(p_r_out[0], p_r_out[1], horiz_b[0], horiz_b[1])

    clip_id = f"b4-sun-halo-{next(_CLIP_SEQ)}"
    sky_poly = _poly_str([
        (0.0, 0.0), (W, 0.0), (W, base_y),
        p_r_base_out, p_apex_out, p_l_base_out,
        (0.0, base_y),
    ])
    defs = f'<clipPath id="{clip_id}"><polygon points="{sky_poly}"/></clipPath>'

    parts = [
        # Oversized bold Tao Blue winter sun halo clipped cleanly behind foreground peak
        f'<g clip-path="url(#{clip_id})">'
        f'<circle cx="{cx:.2f}" cy="256.0" r="164.0" fill="{TAO_BLUE}"/>'
        f"</g>",

        # Single crisp foreground Cream peak (drawn unbroken on top)
        f'<polyline points="{P_L[0]:.2f},{P_L[1]:.2f} {P_P[0]:.2f},{P_P[1]:.2f} {P_R[0]:.2f},{P_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="7.6" stroke-linejoin="round" stroke-linecap="butt"/>',

        # Sparse 1+1 flanking Laurentian spruces (23.5pt clear of P_L and P_R!)
        pine_tree(96.0, base_y, 90.0, CREAM),
        pine_tree(W - 96.0, base_y, 90.0, CREAM),

        # Subtle Québec moose centered in the open valley looking up at the glider
        moose_svg(cx - 42.0, base_y, 82.0, CREAM, looking_up=True),

        # Crisp arc-free paper plane soaring in upper-right sky (30pt+ clear of sun halo!)
        paper_plane_outline(574.0, 126.0, 2.65, -15.0, CREAM, TAO_BLUE, stroke_w=2.1),

        # Crisp horizon baseline grounding flanking pines, peak & moose
        f'<line x1="44.0" y1="{base_y + 1.8:.2f}" x2="{W - 44.0:.2f}" y2="{base_y + 1.8:.2f}" '
        f'stroke="{CREAM}" stroke-width="5.6" stroke-linecap="round"/>',

        # Raw Tao (1.50" = 108pt) centered cleanly beneath (ZERO redundant back text!)
        _tao_centered(cx, 578.0, 108.0, TAO_BLUE, CREAM),
    ]
    back = svg_wrap(bw, bh, "\n".join(parts), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_56_noir_alpine_hatched_back(variant: str) -> dict:
    """56 — Mug 27 Architectural Hatching Crossover on Noir Tee: 45° TAO_BLUE engraved flanks + sun + glider + Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 10.4, 9.6
    W = bw * 72.0  # 748.8
    cx = W * 0.5   # 374.4
    base_y = 468.0

    sw_main = 6.4
    sw_sec = 5.6
    sw_ridge = 5.0

    # 3-peak analytically occluded Laurentian range with consistent right-leaning inner crest ridges
    # Center Hero Peak (foreground)
    M_L = (244.0, base_y)
    M_P = (392.0, 148.0)
    M_R = (534.0, base_y)
    M_M = (420.0, base_y)  # Inner ridge leaving wide sunlit valley [244..420] for moose

    # Left Secondary Peak (occluded behind Center Hero Peak; inner ridge leans right consistently!)
    L_L = (118.0, base_y)
    L_P = (204.0, 232.0)
    L_R_full = (306.0, base_y)
    L_M = (212.0, base_y)  # Right-leaning crest ridge strictly left of M_L=244 (32pt base!)

    # Right Secondary Peak (occluded behind Center Hero Peak; generous hatched right flank)
    R_L_full = (470.0, base_y)
    R_P = (552.0, 246.0)
    R_R = (636.0, base_y)
    R_M = (560.0, base_y)  # Right-leaning crest ridge strictly right of M_R=534 (76pt base!)

    # Exact analytical slope intersections with butt-cap pullback
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.28)

    I_MR = _intersect(R_L_full, R_P, M_P, M_R)
    R_start = _toward(I_MR, R_P, sw_sec * 0.28)

    # Mathematically clipped 45° parallel TAO_BLUE engraving hatch lines inside sunlit right flanks
    # Generous inset margin (12.0pt) ensures crisp separation from every 5.0-6.4pt Cream stroke!
    h_inset = 12.0
    h_base_inset = 10.0

    # 1) Center Hero Peak sunlit right flank: triangle (M_P, M_M, M_R)
    hatch_m = _hatch_convex_45(
        edge_constraints=[
            (M_P, M_M, h_inset),
            (M_P, M_R, h_inset),
            (M_M, M_R, h_base_inset),
        ],
        interior_pt=((M_P[0] + M_M[0] + M_R[0]) / 3.0, (M_P[1] + M_M[1] + M_R[1]) / 3.0),
        c_min=M_P[0] + M_P[1],
        c_max=M_R[0] + base_y,
        spacing=14.0,
        stroke_col=TAO_BLUE,
        stroke_w=4.4,
    )

    # 2) Left Secondary Peak sunlit right flank: quad clipped by L_P->L_M, L_P->I_LM, M_L->M_P (outer!), base_y
    l_in_x = 0.5 * (L_M[0] + min(M_L[0], I_LM[0]))
    l_in_y = base_y - 48.0
    hatch_l = _hatch_convex_45(
        edge_constraints=[
            (L_P, L_M, h_inset),
            (L_P, L_R_full, h_inset),
            (M_L, M_P, h_inset),
            (L_M, M_L, h_base_inset),
        ],
        interior_pt=(l_in_x, l_in_y),
        c_min=L_P[0] + L_P[1],
        c_max=M_L[0] + base_y,
        spacing=14.0,
        stroke_col=TAO_BLUE,
        stroke_w=4.4,
    )

    # 3) Right Secondary Peak sunlit right flank: triangle (R_P, R_M, R_R)
    hatch_r = _hatch_convex_45(
        edge_constraints=[
            (R_P, R_M, h_inset),
            (R_P, R_R, h_inset),
            (R_M, R_R, h_base_inset),
        ],
        interior_pt=((R_P[0] + R_M[0] + R_R[0]) / 3.0, (R_P[1] + R_M[1] + R_R[1]) / 3.0),
        c_min=R_P[0] + R_P[1],
        c_max=R_R[0] + base_y,
        spacing=14.0,
        stroke_col=TAO_BLUE,
        stroke_w=4.4,
    )

    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=598.0,
        font_size=112.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=14.0,
        bar_gap=20.0,
    )

    parts = [
        # Crisp Tao Blue winter sun floating cleanly in upper-left sky
        f'<circle cx="176.0" cy="112.0" r="38.0" fill="{TAO_BLUE}"/>',

        # Single clean gliding paper plane in upper-right sky (zero cluttered double arcs!)
        f'<path d="M 420.0 112.0 Q 486.0 74.0 544.0 104.0" fill="none" stroke="{TAO_BLUE}" '
        f'stroke-width="3.8" stroke-dasharray="10,9" stroke-linecap="round"/>',
        paper_plane_outline(602.0, 102.0, 2.40, -14.0, CREAM, TAO_BLUE, stroke_w=2.05),

        # Mathematically clipped 45° parallel Tao Blue architectural hatch lines (drawn BEFORE outlines)
        hatch_l,
        hatch_m,
        hatch_r,

        # Left Secondary Peak (outer silhouette + inner ridge, occluded cleanly behind Hero Peak)
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',
        f'<line x1="{L_P[0]:.2f}" y1="{L_P[1]:.2f}" x2="{L_M[0]:.2f}" y2="{L_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="{sw_ridge:.2f}" stroke-linecap="butt"/>',

        # Right Secondary Peak (outer silhouette + inner ridge, emerging cleanly behind Hero Peak)
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',
        f'<line x1="{R_P[0]:.2f}" y1="{R_P[1]:.2f}" x2="{R_M[0]:.2f}" y2="{R_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="{sw_ridge:.2f}" stroke-linecap="butt"/>',

        # Center Hero Peak (foreground on top — unbroken silhouette + inner ridge)
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',
        f'<line x1="{M_P[0]:.2f}" y1="{M_P[1]:.2f}" x2="{M_M[0]:.2f}" y2="{M_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="{sw_ridge:.2f}" stroke-linecap="butt"/>',

        # Clean sparse flanking spruce pairs strictly outside L_L=118 and R_R=636 (14pt+ clearance!)
        pine_tree(48.0, base_y, 68.0, CREAM),
        pine_tree(84.0, base_y, 44.0, CREAM),
        pine_tree(668.0, base_y, 44.0, CREAM),
        pine_tree(702.0, base_y, 68.0, CREAM),

        # Subtle Québec moose in the wide sunlit foreground valley [244..420] looking up at the glider
        moose_svg(308.0, base_y, 68.0, CREAM, looking_up=True),

        # Crisp architectural horizon baseline
        f'<line x1="28.0" y1="{base_y + 1.8:.2f}" x2="{W - 28.0:.2f}" y2="{base_y + 1.8:.2f}" '
        f'stroke="{CREAM}" stroke-width="5.4" stroke-linecap="round"/>',

        # Bold optically aligned Boostao + flush Tao Blue bar cleanly below
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_57_noir_laurentian_chest_hero(variant: str) -> dict:
    """57 — Front-Hero Alpine Tee + Back-Neck Tao (TAO_BLUE + WHITE glasses, per François!)."""
    # Front Center Chest: 9.6" x 5.8" (691.2 x 417.6 pt)
    fw, fh = 9.6, 5.8
    W = fw * 72.0  # 691.2
    cx = W * 0.5   # 345.6

    # Measure bold Boostao so ridgeline horizon is 100% optically flush with [ink_left .. ink_right]
    wm_fs = 152.0
    m = measure_wordmark("Boostao", wm_fs)
    ink_center = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_center
    ink_left = text_x + m["ink_left_offset"]
    ink_right = text_x + m["ink_right_offset"]
    ink_w = ink_right - ink_left  # ~549 pt

    horiz_y = 232.0
    baseline_y = 364.0
    sw_main = 6.0
    sw_sec = 5.2
    pad = sw_main * 1.75  # ~10.5 pt uniform breathing gap

    def rx(u: float) -> float:
        return ink_left + u * ink_w

    # Low-profile 3-peak analytically occluded Laurentian ridgeline spanning exact [ink_left .. ink_right]
    M_L = (rx(0.28), horiz_y)
    M_P = (rx(0.54), 56.0)
    M_R = (rx(0.77), horiz_y)

    L_L = (rx(0.01), horiz_y)
    L_P = (rx(0.20), 108.0)
    L_R_full = (rx(0.39), horiz_y)

    R_L_full = (rx(0.67), horiz_y)
    R_P = (rx(0.84), 118.0)
    R_R = (rx(0.99), horiz_y)

    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.28)

    I_MR = _intersect(R_L_full, R_P, M_P, M_R)
    R_start = _toward(I_MR, R_P, sw_sec * 0.28)

    # Exact uniform-inset Tao Blue snow facets (guaranteed breathing gap from strokes & baseline)
    base_f_y = horiz_y - pad
    horiz_f = ((0.0, base_f_y), (W, base_f_y))

    # Center Hero Peak right snow facet (wide valley left for moose: M_L=0.28 to bl=0.63!)
    m_l_in = _offset(M_L, M_P, pad, side=1)
    m_r_in = _offset(M_P, M_R, pad, side=1)
    m_top = _intersect(m_l_in[0], m_l_in[1], m_r_in[0], m_r_in[1])
    m_br = _intersect(m_r_in[0], m_r_in[1], horiz_f[0], horiz_f[1])
    m_apex = _toward(m_top, m_br, pad * 0.42)
    m_bl = (rx(0.63), base_f_y)

    # Left Secondary Peak snow facet (clipped cleanly outside M_L->M_P!)
    l_l_in = _offset(L_L, L_P, pad, side=1)
    l_r_in = _offset(L_P, L_R_full, pad, side=1)
    m_l_out = _offset(M_L, M_P, pad, side=-1)
    l_top_raw = _intersect(l_l_in[0], l_l_in[1], l_r_in[0], l_r_in[1])
    l_mid = _intersect(l_r_in[0], l_r_in[1], m_l_out[0], m_l_out[1])
    l_br = _intersect(m_l_out[0], m_l_out[1], horiz_f[0], horiz_f[1])
    l_apex = _toward(l_top_raw, l_mid, pad * 0.42)
    l_bl = (rx(0.22), base_f_y)

    front_parts = [
        # Crisp Tao Blue winter sun floating cleanly in open upper-left sky
        f'<circle cx="{rx(0.11):.2f}" cy="54.0" r="28.0" fill="{TAO_BLUE}"/>',

        # Uniform-inset Tao Blue snow facets
        f'<polygon points="{_poly_str([l_apex, l_mid, l_br, l_bl])}" fill="{TAO_BLUE}"/>',
        f'<polygon points="{_poly_str([m_apex, m_br, m_bl])}" fill="{TAO_BLUE}"/>',

        # Left Secondary Peak (occluded cleanly behind Center Peak)
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',

        # Right Secondary Peak (emerging cleanly from behind Center Peak)
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',

        # Center Hero Peak (drawn LAST on top — razor-sharp unbroken foreground peak)
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',

        # Clean sparse 1+1 spruces strictly inside left & right hollows (zero slope/facet collision!)
        # Left hollow: L_L=0.01 to l_bl=0.22 -> tree at rx(0.12), h=54 (half_w=23.8 = 0.043*ink_w -> 17pt+ clear!)
        # Right hollow: M_R=0.77 to R_R=0.99 -> tree at rx(0.87), h=54 (22pt+ clear of M_R and R_R!)
        pine_tree(rx(0.12), horiz_y, 54.0, CREAM),
        pine_tree(rx(0.87), horiz_y, 54.0, CREAM),

        # Subtle Québec moose centered in the sunlit central valley [0.28..0.63] looking up
        moose_svg(rx(0.415), horiz_y, 54.0, CREAM, looking_up=True),

        # Horizon bar 100% optically flush with [ink_left .. ink_right]
        f'<rect x="{ink_left:.2f}" y="{horiz_y - 2.5:.2f}" width="{ink_w:.2f}" height="6.8" rx="3.4" fill="{CREAM}"/>',

        # Bold optically flush Boostao + flush Tao Blue accent bar beneath
        boostao_wordmark(text_x, baseline_y, wm_fs, CREAM, m["letter_spacing"]),
        f'<rect x="{ink_left:.2f}" y="{baseline_y + 20.0:.2f}" width="{ink_w:.2f}" height="12.5" rx="6.25" fill="{TAO_BLUE}"/>',
    ]
    front = (fw, fh, "center_chest", svg_wrap(fw, fh, "\n".join(front_parts)))

    # Back Neck: standalone Tao (1.45" × 1.45", TAO_BLUE + crisp WHITE glasses per François!)
    bw, bh = 1.45, 1.45
    Wb = bw * 72.0
    back_svg = svg_wrap(bw, bh, _tao_centered(Wb * 0.5, Wb * 0.5, Wb * 0.92, TAO_BLUE, WHITE))
    back = (bw, bh, "back_neck", back_svg)
    return {"front": front, "back": back}


# ---------------------------------------------------------------------------
# Batch 4 Noir Laurentian & Alpine Registry (Options 52–57)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "52",
        "slug": "52-noir-laurentian-33-clean",
        "name": "Noir Laurentian Editorial",
        "sub": "Option 33 refined on Noir — crisp BOOSTAO, peaks, cloud & glider with zero city text",
        "batch": 4,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 3 Col",
        "setup_badge": "Noir Stocked · 3-Ink",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE), ("Daylight Sky", SKY)],
        "desc": (
            "Nic's #1 favourite Option 33 layout refined strictly to team feedback: all extraneous "
            "city/coordinate fine print stripped completely. Raw Tao sits quietly on the left chest, "
            "while the full Noir back opens into crisp BOOSTAO typography, concentric Daylight Sky "
            "and Tao Blue sun, subtle sky cloud, single soaring glider arc, analytically occluded "
            "peaks with snow facets, sparse 2+2 spruces, subtle valley moose, and flush base bars."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 52 (Noir Laurentian Editorial).\n"
            "Décoration: Sérigraphie 3 couleurs (Crème #F2EFE9, Bleu Tao #11AEED, Ciel Daylight #E2F2FD).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule (Bleu Tao + lunettes Crème).\n"
            "• Dos complet (10.60\" × 11.40\"): BOOSTAO + soleil & nuage subtil + avion en papier + chaîne alpine + orignal + barres alignées.\n"
            "Fichiers PDF vectoriels: 52-noir-laurentian-33-clean-front.pdf & 52-noir-laurentian-33-clean-back.pdf."
        ),
        "builder": art_52_noir_laurentian_33_clean,
    },
    {
        "num": "53",
        "slug": "53-noir-laurentian-tbl-back",
        "name": "Noir Alpine Manifesto",
        "sub": "Left-chest Tao + Boostao + frameless alpine peaks over bold THINK. BUILD. LAUNCH.",
        "batch": 4,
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
            "Zero redundant wordmarks: an optically flush Tao + Boostao lockup anchors the front left "
            "chest, letting the full Noir back dedicate itself to the frameless Laurentian alpine "
            "scene (winter sun, soaring glider arc, sparse spruces, subtle valley moose) stacked "
            "directly over monumental THINK. BUILD. LAUNCH. typography."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 53 (Noir Alpine Manifesto).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.22\"): Lockup Tao + Boostao + double barre alignée.\n"
            "• Dos complet (10.40\" × 10.80\"): Scène alpine sans cadre (sommets, soleil, avion, épinettes, orignal) + THINK. BUILD. LAUNCH.\n"
            "Fichiers PDF vectoriels: 53-noir-laurentian-tbl-back-front.pdf & 53-noir-laurentian-tbl-back-back.pdf."
        ),
        "builder": art_53_noir_laurentian_tbl_back,
    },
    {
        "num": "54",
        "slug": "54-noir-alpine-sun-arch",
        "name": "Noir Alpine Sun Arch",
        "sub": "Bruno's 15 × 16 × 20 sweet spot — open Cream arch, eclipsed winter sun, glider & Boostao",
        "batch": 4,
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
            "Synthesizes Bruno's favourite zone between Options 15, 16 and 20 onto stocked Noir cotton. "
            "A raw Tao icon anchors the left chest while the back pairs an open Cream architectural "
            "arch portal with an eclipsed Tao Blue winter sun behind analytically occluded peaks, "
            "2 sparse spruces, a valley moose watching a soaring glider, and bold Boostao below."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 54 (Noir Alpine Sun Arch).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule.\n"
            "• Dos complet (9.80\" × 10.60\"): Arche architecturale Crème + soleil d'hiver Bleu Tao derrière sommets + 2 épinettes + orignal + avion + Boostao.\n"
            "Fichiers PDF vectoriels: 54-noir-alpine-sun-arch-front.pdf & 54-noir-alpine-sun-arch-back.pdf."
        ),
        "builder": art_54_noir_alpine_sun_arch,
    },
    {
        "num": "55",
        "slug": "55-noir-winter-sun-peak",
        "name": "Noir Winter Sun Peak",
        "sub": "Option 20 elevated on Noir tee — oversized winter sun behind single peak + raw Tao",
        "batch": 4,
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
            "Elevates Option 20's iconic eclipsed winter sun onto the Noir Oversized Tee with zero "
            "redundant text: Boostao + flush Tao Blue bar sits cleanly on the left chest, while the "
            "back features an oversized Tao Blue sun halo clipped with razor clearance behind one "
            "bold Cream peak, 1+1 flanking pines, valley moose, arc-free glider, and raw Tao beneath."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 55 (Noir Winter Sun Peak).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.40\" × 0.95\"): Boostao Crème + barre alignée Bleu Tao.\n"
            "• Dos complet (9.80\" × 9.20\"): Grand soleil Bleu Tao derrière sommet Crème + 2 épinettes + orignal + avion + Tao brut.\n"
            "Fichiers PDF vectoriels: 55-noir-winter-sun-peak-front.pdf & 55-noir-winter-sun-peak-back.pdf."
        ),
        "builder": art_55_noir_winter_sun_peak,
    },
    {
        "num": "56",
        "slug": "56-noir-alpine-hatched-back",
        "name": "Noir Hatched Alpine",
        "sub": "Mug 27 45° architectural hatching crossover on Noir tee + winter sun, glider & Boostao",
        "batch": 4,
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
            "Brings Nic & François's favourite Mug Option 27 architectural engraving style onto the "
            "Noir Oversized Tee. Crisp Cream mountain outlines and inner crest ridges enclose "
            "mathematically clipped 45° parallel Tao Blue hatch lines on every sunlit right flank, "
            "paired with a winter sun, soaring glider, sparse flanking spruces, subtle moose, and Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 56 (Noir Hatched Alpine).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule.\n"
            "• Dos complet (10.40\" × 9.60\"): Sommets Crème avec hachures architecturales 45° Bleu Tao + soleil + avion + épinettes + orignal + Boostao.\n"
            "Fichiers PDF vectoriels: 56-noir-alpine-hatched-back-front.pdf & 56-noir-alpine-hatched-back-back.pdf."
        ),
        "builder": art_56_noir_alpine_hatched_back,
    },
    {
        "num": "57",
        "slug": "57-noir-laurentian-chest-hero",
        "name": "Noir Laurentian Chest Hero",
        "sub": "Front-hero low-profile Laurentian ridgeline over flush Boostao + crisp back-neck Tao",
        "batch": 4,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 3 Col",
        "setup_badge": "Front-Hero + Back-Neck Tao",
        "setup_same": True,
        "hero_side": "front",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE), ("Pure White (Tao)", WHITE)],
        "desc": (
            "Front-forward Laurentian statement on stocked Noir: a sleek low-profile 3-peak ridgeline "
            "with Tao Blue winter sun, snow facets, sparse 1+1 spruces, and a sunlit valley moose "
            "locked 100% optically flush across bold Boostao on center chest — finished with a crisp "
            "standalone Tao mark (Tao Blue + Pure White glasses, per François) on the back neck."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 57 (Noir Laurentian Chest Hero).\n"
            "Décoration: Sérigraphie 3 couleurs (Crème #F2EFE9, Bleu Tao #11AEED, Blanc Pur #FFFFFF pour lunettes Tao nuque).\n"
            "• Poitrine centre (9.60\" × 5.80\"): Crête laurentienne basse (sommets, soleil, orignal, 2 épinettes) alignée sur Boostao.\n"
            "• Nuque dos (1.45\" × 1.45\"): Icône Tao seule (Bleu Tao #11AEED + lunettes Blanc Pur #FFFFFF).\n"
            "Fichiers PDF vectoriels: 57-noir-laurentian-chest-hero-front.pdf & 57-noir-laurentian-chest-hero-back.pdf."
        ),
        "builder": art_57_noir_laurentian_chest_hero,
    },
]

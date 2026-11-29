#!/usr/bin/env python3
"""
Boostao Apparel Batch 2 — Alpine & Québec Collection (Options 15–20).

Expands Bruno's top favorites ("02 Laurentian Workshop" & "06 Midnight Alpine Emblem")
into 6 distinct, museum-grade Alpine & Québec apparel concepts:
  15 — Frameless Laurentian Tee     (Oversized Tee · Screenprint · 1-Ink Swap)
  16 — Alpine Arch Crest            (Crewneck · Screenprint · 100% Identical Setup)
  17 — Moose Clearing Chest         (Oversized Tee · Screenprint · 1-Ink Swap)
  18 — Ridgeline Panorama           (Crewneck · Screenprint · 100% Identical Setup)
  19 — Alpine Micro Crest           (Oversized Tee · Embroidery · 100% Identical Setup)
  20 — Winter Sun Moose Crew        (Crewneck · Embroidery · 100% Identical Setup)

Strict guarantees:
  • ZERO text other than "Boostao" (or pure zero-text emblems).
  • Exact analytical mountain slope intersections & uniform perpendicular-inset snow facets.
  • Zero lines piercing pine tree trunks/bases, zero colliding arcs, zero paper-plane bleed.
  • Optically flush underline bars measured from real Outfit-ExtraBold font metrics.
"""
from __future__ import annotations

import itertools
import math

from primitives import (
    BLUEPRINT,
    CREAM,
    CREW_BLANK_LABEL,
    CREW_COLORS,
    TAO_BLUE,
    TEE_BLANK_LABEL,
    TEE_COLORS,
    WHITE,
    alpine_scene,
    boostao_lockup,
    boostao_wordmark,
    boostao_wordmark_bar,
    measure_wordmark,
    moose_svg,
    paper_plane_outline,
    paper_plane_solid,
    pine_tree,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)

_LOCAL_CLIP_COUNTER = itertools.count(1)


# ---------------------------------------------------------------------------
# Pure Analytical Geometry Helpers (Zero-Overlap Alpine Construction)
# ---------------------------------------------------------------------------

def _intersect(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> tuple[float, float]:
    """Analytical intersection of lines (p1, p2) and (p3, p4)."""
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
    """Perpendicular offset of line (p1 -> p2) by dist. side=+1 right-hand normal, -1 left-hand."""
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


def _right_snow_facet(
    p_left: tuple[float, float],
    p_apex: tuple[float, float],
    p_right: tuple[float, float],
    base_y: float,
    pad: float,
    bl_x: float,
) -> list[tuple[float, float]]:
    """Exact uniform-inset triangular right-slope snow facet strictly inside an unoccluded peak."""
    horiz_a = (0.0, base_y - pad)
    horiz_b = (1000.0, base_y - pad)
    left_in = _offset(p_left, p_apex, pad, side=1)
    right_in = _offset(p_apex, p_right, pad, side=1)
    top_raw = _intersect(left_in[0], left_in[1], right_in[0], right_in[1])
    br = _intersect(right_in[0], right_in[1], horiz_a, horiz_b)
    apex = _toward(top_raw, br, pad * 0.38)
    bl = (bl_x, base_y - pad)
    return [apex, br, bl]


def _poly_str(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)


# ---------------------------------------------------------------------------
# THE 6 BATCH-2 ALPINE & QUÉBEC APPAREL DESIGNS (OPTIONS 15–20)
# ---------------------------------------------------------------------------

def art_15_frameless_laurentian_tee(variant: str) -> dict:
    """15 — Oversized Tee: Frameless Midnight-Alpine magic on Tee (Same Screens · 1-Ink Swap)."""
    ink = BLUEPRINT if variant == "light" else CREAM
    accent = TAO_BLUE

    # Front Left Chest: 1.80" x 1.80" standalone official Tao mark
    fw, fh = 1.80, 1.80
    front = svg_wrap(fw, fh, tao_filled(10.0, 10.0, 110.0, TAO_BLUE, WHITE))

    # Back Full Editorial Print: 10.0" x 8.0" (720.0 x 576.0 pt)
    # Frameless alpine_scene (peaks, sun, single clean plane arc, pines, moose)
    # anchored over bold optically flush-underlined Boostao.
    bw, bh = 10.0, 8.0
    W = bw * 72.0
    cx = W / 2.0

    scene_svg, sm = alpine_scene(
        x=48.0,
        y=18.0,
        width=624.0,
        height=360.0,
        stroke_col=ink,
        accent_col=accent,
        show_sun=True,
        show_plane=True,
        show_moose=True,
        show_trees=True,
        show_baseline=True,
        stroke_w=6.2,
    )

    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=sm["base_y"] + 124.0,
        font_size=112.0,
        text_col=ink,
        bar_col=accent,
        bar_h=14.0,
        bar_gap=20.0,
        rule_col=ink,
        rule_h=4.6,
    )

    back = svg_wrap(bw, bh, f"{scene_svg}\n{wm_svg}")
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_16_alpine_arch_crest(variant: str) -> dict:
    """16 — Crewneck (Bleu Marin + Noir): Architectural rounded-arch alpine window + Boostao."""
    # Front Left Chest: 1.80" x 1.80" standalone Tao (strict 2-color Tao Blue + Cream)
    fw, fh = 1.80, 1.80
    front = svg_wrap(fw, fh, tao_filled(10.0, 10.0, 110.0, TAO_BLUE, CREAM))

    # Back Architectural Arch Crest: 9.4" x 9.8" (676.8 x 705.6 pt)
    bw, bh = 9.4, 9.8
    W = bw * 72.0
    cx = W / 2.0  # 338.4

    # Rounded architectural arch frame: width 476, semicircle R = 238, straight legs to y = 508
    R = 238.0
    ax_l = cx - R      # 100.4
    ax_r = cx + R      # 576.4
    arch_top = 24.0
    spring_y = arch_top + R  # 262.0
    arch_bot = 508.0

    # Inner alpine scene grounded at base_y = 480.0 (28pt clean margin inside arch bottom)
    base_y = 480.0
    sw_main = 6.2
    sw_sec = 5.4
    pad = sw_main * 1.78

    # Twin occluded peaks inside the arch:
    # Hero Foreground Peak (right-of-center, wide open sunlit valley for moose!)
    M_L = (254.0, base_y)
    M_P = (380.0, 234.0)
    M_R = (522.0, base_y)

    # Secondary Left Peak (occluded behind Hero Peak, framing spruce pair in left hollow!)
    L_L = (134.0, base_y)
    L_P = (224.0, 300.0)
    L_R_full = (318.0, base_y)

    # Exact analytical intersection behind Hero Peak's left ridge
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.28)

    # Hero Peak right snow facet (strictly inside M_P->M_R and base_y - pad, clear of moose!)
    m_facet = _right_snow_facet(M_L, M_P, M_R, base_y, pad, bl_x=414.0)

    # Bold centered Boostao + optically flush Tao Blue bar anchored below the arch
    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=630.0,
        font_size=108.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=13.5,
        bar_gap=20.0,
    )

    arch_d = (
        f"M {ax_l:.2f} {arch_bot:.2f} "
        f"L {ax_l:.2f} {spring_y:.2f} "
        f"A {R:.2f} {R:.2f} 0 0 1 {ax_r:.2f} {spring_y:.2f} "
        f"L {ax_r:.2f} {arch_bot:.2f} Z"
    )

    parts = [
        # Architectural rounded-arch window frame
        f'<path d="{arch_d}" fill="none" stroke="{CREAM}" stroke-width="6.2" stroke-linejoin="round"/>',

        # Rising Tao Blue winter sun centered harmoniously inside the arch dome
        f'<circle cx="{cx:.2f}" cy="146.00" r="52.00" fill="{TAO_BLUE}"/>',

        # Uniform-inset Tao Blue snow facet on hero peak
        f'<polygon points="{_poly_str(m_facet)}" fill="{TAO_BLUE}"/>',

        # Secondary Left Peak (right slope terminates cleanly behind Hero Peak)
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',

        # Hero Foreground Peak (drawn on top, unbroken)
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="round"/>',

        # Spruce pair in the open left hollow (mathematically clear of L_L->L_P and M_L=254)
        # Tree 1: cx=182, h=54 -> [158.2..205.8] (L slope at y=472 is x=138 -> 20pt clear!)
        # Tree 2: cx=222, h=40 -> [204.4..239.6] (M_L=254 -> 14.4pt clear!)
        pine_tree(182.0, base_y, 54.0, CREAM),
        pine_tree(222.0, base_y, 40.0, CREAM),

        # Subtle Québec moose centered in the sunlit hero valley [254..414]
        moose_svg(300.0, base_y, 60.0, CREAM, looking_up=True),

        # Crisp interior horizon ground baseline
        f'<line x1="128.00" y1="{base_y + 1.5:.2f}" x2="548.80" y2="{base_y + 1.5:.2f}" '
        f'stroke="{CREAM}" stroke-width="4.8" stroke-linecap="round"/>',

        # Bold centered Boostao + flush Tao Blue underline bar
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_17_moose_clearing_chest(variant: str) -> dict:
    """17 — Oversized Tee: Clean horizontal Québec horizon on center chest + back-neck glider."""
    ink = BLUEPRINT if variant == "light" else CREAM
    accent = TAO_BLUE

    # Front Center Chest: 8.8" x 3.2" (633.6 x 230.4 pt)
    fw, fh = 8.8, 3.2
    W = fw * 72.0
    cx = W / 2.0

    # Measure Boostao sized boldly for full 8.8" center-chest presence (~510pt visual width),
    # with the single horizon baseline 100% optically flush with [ink_left .. ink_right].
    wm_fs = 132.0
    m = measure_wordmark("Boostao", wm_fs)
    ink_center_offset = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_center_offset
    ink_left = text_x + m["ink_left_offset"]
    ink_right = text_x + m["ink_right_offset"]
    ink_w = ink_right - ink_left

    horiz_y = 104.0
    baseline_y = 216.0

    # Distribute 3 clean non-overlapping spruce trees + moose + Tao Blue winter sun across ink_w (~476pt):
    t1_x = ink_left + ink_w * 0.078
    t2_x = ink_left + ink_w * 0.236
    t3_x = ink_left + ink_w * 0.398
    moose_x = ink_left + ink_w * 0.540
    sun_cx = ink_left + ink_w * 0.885
    sun_cy = horiz_y - 54.0

    front_parts = [
        # Tao Blue winter sun floating cleanly in open right sky
        f'<circle cx="{sun_cx:.2f}" cy="{sun_cy:.2f}" r="36.00" fill="{accent}"/>',

        # 3 crisp, well-separated Laurentian spruce trees grounded on horizon
        pine_tree(t1_x, horiz_y, 56.0, ink),
        pine_tree(t2_x, horiz_y, 84.0, ink),
        pine_tree(t3_x, horiz_y, 64.0, ink),

        # Subtle Québec moose standing in the clearing looking up toward the winter sun
        moose_svg(moose_x, horiz_y, 72.0, ink, looking_up=True),

        # Single crisp horizon baseline optically locked [ink_left .. ink_right]
        f'<rect x="{ink_left:.2f}" y="{horiz_y - 3.0:.2f}" width="{ink_w:.2f}" height="7.00" rx="3.50" fill="{ink}"/>',

        # Bold optically aligned Boostao anchored cleanly beneath horizon
        boostao_wordmark(text_x, baseline_y, wm_fs, ink, m["letter_spacing"]),
    ]
    front = svg_wrap(fw, fh, "\n".join(front_parts))

    # Back Neck Yoke: 1.75" x 0.90" — small crisp solid paper plane (Tao Blue w/ fabric knockout fold)
    bw, bh = 1.75, 0.90
    back = svg_wrap(
        bw, bh,
        paper_plane_solid(bw * 36.0 + 2.0, bh * 36.0 + 1.0, 1.85, -12.0, TAO_BLUE, None),
    )
    return {
        "front": (fw, fh, "center_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_18_ridgeline_panorama(variant: str) -> dict:
    """18 — Crewneck (Bleu Marin + Noir): Wide architectural ridgeline panorama + soaring glider."""
    # Front Left Chest: 3.45" x 1.15" — optically aligned Tao + Boostao lockup (2-color: Tao Blue + Cream)
    fw, fh = 3.45, 1.15
    W_f = fw * 72.0
    tao_s_f, fs_f, gap_f = solve_lockup_scale_for_width(216.0)
    front_lockup, _ = boostao_lockup(
        x=(W_f - 216.0) / 2.0,
        y=13.0,
        tao_size=tao_s_f,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=CREAM,
        bar_style="flush_pair",
        rule_col=CREAM,
        font_size=fs_f,
        gap=gap_f,
        bar_h=6.4,
        rule_h=2.4,
    )
    front = svg_wrap(fw, fh, front_lockup)

    # Back Wide Upper-Back Panorama: 10.2" x 5.2" (734.4 x 374.4 pt)
    bw, bh = 10.2, 5.2
    W = bw * 72.0
    cx = W / 2.0

    base_y = 224.0
    sw_hero = 5.6
    sw_mid = 5.0
    sw_far = 4.5
    pad = sw_hero * 1.78  # ~10.0 pt uniform breathing gap

    # 4-peak architectural Laurentian ridgeline (pure geometry, ZERO moose, ZERO trees)
    # Peak 2 (Left-Center Hero Foreground — drawn LAST on top)
    P2_L = (164.0, base_y)
    P2_P = (292.0, 74.0)
    P2_R = (420.0, base_y)

    # Peak 3 (Right-Center Secondary — behind P2 on left, in front of P4 on right)
    P3_L_full = (348.0, base_y)
    P3_P = (468.0, 98.0)
    P3_R = (588.0, base_y)

    # Peak 1 (Far Left Background — behind P2)
    P1_L = (36.0, base_y)
    P1_P = (138.0, 126.0)
    P1_R_full = (238.0, base_y)

    # Peak 4 (Far Right Background — behind P3)
    P4_L_full = (518.0, base_y)
    P4_P = (608.0, 138.0)
    P4_R = (698.0, base_y)

    # Exact analytical slope intersections with butt-cap pullback
    I_12 = _intersect(P1_P, P1_R_full, P2_L, P2_P)
    P1_stop = _toward(I_12, P1_P, sw_far * 0.28)

    I_23 = _intersect(P3_L_full, P3_P, P2_P, P2_R)
    P3_start = _toward(I_23, P3_P, sw_mid * 0.28)

    I_34 = _intersect(P4_L_full, P4_P, P3_P, P3_R)
    P4_start = _toward(I_34, P4_P, sw_far * 0.28)

    # Exact uniform-inset Tao Blue snow facets for all 4 peaks:
    # Peak 1 facet (clipped cleanly outside Peak 2's left slope!)
    horiz_a = (0.0, base_y - pad)
    horiz_b = (800.0, base_y - pad)
    p1_left_in = _offset(P1_L, P1_P, pad, side=1)
    p1_right_in = _offset(P1_P, P1_R_full, pad, side=1)
    p2_left_out = _offset(P2_L, P2_P, pad, side=-1)
    p1_top_raw = _intersect(p1_left_in[0], p1_left_in[1], p1_right_in[0], p1_right_in[1])
    p1_mid = _intersect(p1_right_in[0], p1_right_in[1], p2_left_out[0], p2_left_out[1])
    p1_br = _intersect(p2_left_out[0], p2_left_out[1], horiz_a, horiz_b)
    p1_apex = _toward(p1_top_raw, p1_mid, pad * 0.38)
    p1_bl = (126.0, base_y - pad)
    f1 = [p1_apex, p1_mid, p1_br, p1_bl]

    # Peaks 2, 3, 4 facets (unoccluded on their right faces!)
    f2 = _right_snow_facet(P2_L, P2_P, P2_R, base_y, pad, bl_x=326.0)
    f3 = _right_snow_facet(P3_L_full, P3_P, P3_R, base_y, pad, bl_x=496.0)
    f4 = _right_snow_facet(P4_L_full, P4_P, P4_R, base_y, pad, bl_x=626.0)

    # Optically centered Boostao + flush Tao Blue underline bar below panorama
    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=320.0,
        font_size=92.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=11.0,
        bar_gap=18.0,
    )

    parts = [
        # Single clean soaring flight arc + zero-bleed glider gliding high above the eastern ridge
        f'<path d="M 342.0 64.0 Q 434.0 18.0 518.0 54.0" fill="none" stroke="{TAO_BLUE}" '
        f'stroke-width="3.4" stroke-dasharray="9.5,8.5" stroke-linecap="round"/>',
        paper_plane_outline(568.0, 54.0, 1.95, -10.0, CREAM, TAO_BLUE, stroke_w=2.05),

        # Uniform-inset Tao Blue snow facets (drawn BEFORE mountain strokes)
        f'<polygon points="{_poly_str(f1)}" fill="{TAO_BLUE}"/>',
        f'<polygon points="{_poly_str(f2)}" fill="{TAO_BLUE}"/>',
        f'<polygon points="{_poly_str(f3)}" fill="{TAO_BLUE}"/>',
        f'<polygon points="{_poly_str(f4)}" fill="{TAO_BLUE}"/>',

        # Peak 1 (far left background)
        f'<path d="M {P1_L[0]:.2f} {P1_L[1]:.2f} L {P1_P[0]:.2f} {P1_P[1]:.2f} L {P1_stop[0]:.2f} {P1_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_far:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',

        # Peak 4 (far right background)
        f'<path d="M {P4_start[0]:.2f} {P4_start[1]:.2f} L {P4_P[0]:.2f} {P4_P[1]:.2f} L {P4_R[0]:.2f} {P4_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_far:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',

        # Peak 3 (mid-right foreground over P4, occluded behind P2)
        f'<path d="M {P3_start[0]:.2f} {P3_start[1]:.2f} L {P3_P[0]:.2f} {P3_P[1]:.2f} L {P3_R[0]:.2f} {P3_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_mid:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',

        # Peak 2 (hero foreground on top, unbroken)
        f'<polyline points="{P2_L[0]:.2f},{P2_L[1]:.2f} {P2_P[0]:.2f},{P2_P[1]:.2f} {P2_R[0]:.2f},{P2_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_hero:.2f}" stroke-linejoin="round" stroke-linecap="round"/>',

        # Crisp wide architectural horizon baseline spanning full ridgeline
        f'<line x1="34.00" y1="{base_y + 1.5:.2f}" x2="700.40" y2="{base_y + 1.5:.2f}" '
        f'stroke="{CREAM}" stroke-width="4.6" stroke-linecap="round"/>',

        # Centered Boostao + flush Tao Blue datum bar
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_19_alpine_micro_crest(variant: str) -> dict:
    """19 — Oversized Tee: Quiet-luxury zero-text alpine micro-crest (100% Identical Tao Blue + White)."""
    # Front Left Chest: 2.40" x 1.65" (172.8 x 118.8 pt) — ZERO TEXT!
    # Engineered for razor-sharp contrast on BOTH Naturel AND Gris Charbon:
    # Solid Tao Blue outer mountain silhouettes + Tao Blue winter sun + Tao Blue horizon bar,
    # with crisp White snow-peak facets nested strictly INSIDE the Tao Blue bodies so White
    # never floats unanchored against Naturel yet gleams brightly on Charbon!
    fw, fh = 2.40, 1.65
    base_y = 95.0

    # Symmetrical optical span inside 172.8pt canvas: x = 16.0 .. 156.8 (16.0pt left & right margin!)
    # Right-of-center Hero Peak (solid Tao Blue foreground triangle, right foot flush at 156.8!)
    M_L = (56.0, base_y)
    M_P = (104.0, 22.0)
    M_R = (156.8, base_y)

    # Left Secondary Peak (solid Tao Blue, cleanly separated by a 5.5pt fabric valley gap behind M_L->M_P!)
    L_L = (16.0, base_y)
    L_P = (50.0, 46.0)
    L_R_full = (84.0, base_y)

    # Clip Left Peak strictly outside M_L->M_P offset outward by 5.5pt so both peaks stay cleanly separated
    sep_gap = 5.5
    m_left_out = _offset(M_L, M_P, sep_gap, side=-1)
    horiz_base = ((0.0, base_y), (200.0, base_y))
    L_clip_top = _intersect(L_P, L_R_full, m_left_out[0], m_left_out[1])
    L_clip_bot = _intersect(m_left_out[0], m_left_out[1], horiz_base[0], horiz_base[1])

    # Crisp White snow-cap facet strictly inset INSIDE Hero Peak (pad = 6.2pt from outer Tao Blue edges)
    pad_m = 6.2
    m_l_in = _offset(M_L, M_P, pad_m, side=1)
    m_r_in = _offset(M_P, M_R, pad_m, side=1)
    m_snow_top = _intersect(m_l_in[0], m_l_in[1], m_r_in[0], m_r_in[1])
    # Sunlit left-shoulder snow facet inside Hero Peak (ends cleanly at y = 85)
    m_snow_y = 85.0
    h_snow = ((0.0, m_snow_y), (200.0, m_snow_y))
    m_snow_bl = _intersect(m_l_in[0], m_l_in[1], h_snow[0], h_snow[1])
    m_snow_mid = (101.0, 56.0)
    m_snow_br = (88.0, m_snow_y)

    # Crisp White snow-cap facet strictly inset INSIDE Left Secondary Peak (pad = 5.4pt)
    pad_l = 5.4
    l_l_in = _offset(L_L, L_P, pad_l, side=1)
    l_r_in = _offset(L_P, L_R_full, pad_l, side=1)
    l_snow_top = _intersect(l_l_in[0], l_l_in[1], l_r_in[0], l_r_in[1])
    l_snow_y = 85.0
    h_lsnow = ((0.0, l_snow_y), (200.0, l_snow_y))
    l_snow_bl = _intersect(l_l_in[0], l_l_in[1], h_lsnow[0], h_lsnow[1])
    l_snow_br = (48.5, l_snow_y)

    front_parts = [
        # Bold Tao Blue winter sun in open upper-right sky (right edge flush at 156.8!)
        f'<circle cx="142.80" cy="29.00" r="14.00" fill="{TAO_BLUE}"/>',

        # Left Secondary Peak (solid Tao Blue, cleanly separated from Hero Peak)
        f'<polygon points="{L_L[0]:.2f},{L_L[1]:.2f} {L_P[0]:.2f},{L_P[1]:.2f} '
        f'{L_clip_top[0]:.2f},{L_clip_top[1]:.2f} {L_clip_bot[0]:.2f},{L_clip_bot[1]:.2f}" fill="{TAO_BLUE}"/>',

        # White sunlit ridge highlight strictly inside Left Peak
        f'<polygon points="{l_snow_top[0]:.2f},{l_snow_top[1]:.2f} '
        f'{l_snow_br[0]:.2f},{l_snow_br[1]:.2f} {l_snow_bl[0]:.2f},{l_snow_bl[1]:.2f}" fill="{WHITE}"/>',

        # Foreground Hero Peak (solid Tao Blue)
        f'<polygon points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" fill="{TAO_BLUE}"/>',

        # White sunlit ridge highlight strictly inside Hero Peak
        f'<polygon points="{m_snow_top[0]:.2f},{m_snow_top[1]:.2f} '
        f'{m_snow_mid[0]:.2f},{m_snow_mid[1]:.2f} '
        f'{m_snow_br[0]:.2f},{m_snow_br[1]:.2f} '
        f'{m_snow_bl[0]:.2f},{m_snow_bl[1]:.2f}" fill="{WHITE}"/>',

        # Crisp Tao Blue horizon anchor bar 100% flush with [L_L.x .. M_R.x] = [16.0 .. 156.8]
        f'<rect x="16.00" y="102.50" width="140.80" height="7.40" rx="3.70" fill="{TAO_BLUE}"/>',
    ]
    front = svg_wrap(fw, fh, "\n".join(front_parts))

    # Back Neck Yoke: 2.85" x 0.68" — crisp Boostao + flush Tao Blue bar
    bw, bh = 2.85, 0.68
    back_svg, _ = boostao_wordmark_bar(
        cx=bw * 36.0,
        baseline_y=29.0,
        font_size=30.0,
        text_col=TAO_BLUE,
        bar_col=TAO_BLUE,
        bar_h=4.6,
        bar_gap=7.8,
    )
    back = svg_wrap(bw, bh, back_svg)
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_20_winter_sun_moose_crew(variant: str) -> dict:
    """20 — Crewneck (Bleu Marin + Noir): Minimalist winter sun halo, single peak, moose & glider."""
    # Front Left Chest: 1.80" x 1.80" standalone Tao (strict 2-thread Tao Blue + Cream)
    fw, fh = 1.80, 1.80
    front = svg_wrap(fw, fh, tao_filled(10.0, 10.0, 110.0, TAO_BLUE, CREAM))

    # Back Frameless Emblem: 9.6" x 8.2" (691.2 x 590.4 pt)
    bw, bh = 9.6, 8.2
    W = bw * 72.0
    cx = W / 2.0  # 345.6
    base_y = 392.0

    # Single crisp foreground peak centered on cx
    P_L = (162.0, base_y)
    P_P = (cx, 144.0)
    P_R = (W - 162.0, base_y)  # 529.2

    # Compute exact exterior clipPath for the large Tao Blue winter sun halo behind the peak:
    # Leaves a clean 9.5pt dark-fabric halo gap outside both peak slopes so ZERO stitches overlap!
    halo_gap = 9.5
    p_l_out = _offset(P_L, P_P, halo_gap, side=-1)
    p_r_out = _offset(P_P, P_R, halo_gap, side=-1)
    p_apex_out = _intersect(p_l_out[0], p_l_out[1], p_r_out[0], p_r_out[1])
    horiz_b = ((0.0, base_y), (W, base_y))
    p_l_base_out = _intersect(p_l_out[0], p_l_out[1], horiz_b[0], horiz_b[1])
    p_r_base_out = _intersect(p_r_out[0], p_r_out[1], horiz_b[0], horiz_b[1])

    clip_id = f"sun-halo-clip-{next(_LOCAL_CLIP_COUNTER)}"
    sky_poly = (
        f"0,0 {W:.2f},0 {W:.2f},{base_y:.2f} "
        f"{p_r_base_out[0]:.2f},{p_r_base_out[1]:.2f} "
        f"{p_apex_out[0]:.2f},{p_apex_out[1]:.2f} "
        f"{p_l_base_out[0]:.2f},{p_l_base_out[1]:.2f} "
        f"0,{base_y:.2f}"
    )
    defs = f'<clipPath id="{clip_id}"><polygon points="{sky_poly}"/></clipPath>'

    # Bold centered Boostao + optically flush Tao Blue underline bar
    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=518.0,
        font_size=110.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=13.5,
        bar_gap=20.0,
    )

    parts = [
        # Large bold Tao Blue winter sun halo behind the single peak (cleanly occluded outside peak!)
        f'<g clip-path="url(#{clip_id})">'
        f'<circle cx="{cx:.2f}" cy="218.00" r="138.00" fill="{TAO_BLUE}"/>'
        f"</g>",

        # Single crisp foreground mountain peak (drawn unbroken on top)
        f'<polyline points="{P_L[0]:.2f},{P_L[1]:.2f} {P_P[0]:.2f},{P_P[1]:.2f} {P_R[0]:.2f},{P_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="7.0" stroke-linejoin="round" stroke-linecap="round"/>',

        # Symmetrical flanking spruce pair (strictly outside P_L=162 and P_R=529.2, >22pt clearance!)
        # Left spruce: cx=102, h=82 -> right edge 138.1 (23.9pt clear of P_L!)
        # Right spruce: cx=589.2, h=82 -> left edge 553.1 (23.9pt clear of P_R!)
        pine_tree(102.0, base_y, 82.0, CREAM),
        pine_tree(W - 102.0, base_y, 82.0, CREAM),

        # Subtle Québec moose standing centered in the open valley looking up at the glider
        moose_svg(cx - 38.0, base_y, 72.0, CREAM, looking_up=True),

        # Clean zero-bleed soaring glider in upper-right sky (ZERO arc clutter!)
        paper_plane_outline(538.0, 108.0, 2.40, -14.0, CREAM, TAO_BLUE, stroke_w=2.1),

        # Clean horizon baseline grounding spruce pair, peak, and moose
        f'<line x1="62.00" y1="{base_y + 1.8:.2f}" x2="{W - 62.0:.2f}" y2="{base_y + 1.8:.2f}" '
        f'stroke="{CREAM}" stroke-width="5.2" stroke-linecap="round"/>',

        # Bold Boostao centered cleanly below
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts), defs=defs)
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


# ---------------------------------------------------------------------------
# Batch 2 Alpine & Québec Option Registry (Options 15–20)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "15",
        "slug": "15-frameless-laurentian-tee",
        "name": "Frameless Laurentian Tee",
        "sub": "Frameless Midnight Alpine magic on the oversized tee + standalone Tao chest",
        "batch": 2,
        "category": "alpine",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Same Screens · 1-Ink Swap",
        "setup_same": False,
        "hero_side": "back",
        "colors": TEE_COLORS,
        "swatches": [("Tao Blue (Both)", TAO_BLUE), ("Blueprint Navy (Naturel)", BLUEPRINT), ("Sunlit Cream (Charbon)", CREAM)],
        "desc": (
            "Brings the fan-favourite frameless Midnight Alpine aesthetic directly onto the heavyweight "
            "oversized tee. A quiet standalone Tao mark sits on the left chest, while the full back "
            "unfolds a spotless frameless Laurentian range (winter sun, exact-junction peaks, single "
            "glider flight arc, separated spruce clusters, and subtle valley moose) anchored over bold "
            "flush-underlined Boostao typography. Same screens across both colours with a clean 1-ink swap."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 15 (Frameless Laurentian Tee).\n"
            "Décoration: Sérigraphie 2 couleurs — mêmes écrans pour les 50 unités (1 changement d'encre: Bleu Marin #092338 sur Naturel → Crème #F2EFE9 sur Gris Charbon; Bleu Tao #11AEED identique).\n"
            "• Poitrine gauche (1.80\" × 1.80\"): Logo Tao seul.\n"
            "• Dos complet (10.00\" × 8.00\"): Scène alpine sans cadre (sommets, soleil d'hiver, avion en papier, épinettes, orignal) + Boostao souligné.\n"
            "Fichiers PDF vectoriels: 15-frameless-laurentian-tee-{front,back}-{light,dark}.pdf."
        ),
        "builder": art_15_frameless_laurentian_tee,
    },
    {
        "num": "16",
        "slug": "16-alpine-arch-crest",
        "name": "Alpine Arch Crest",
        "sub": "Architectural rounded-arch mountain window on crewneck + standalone Tao chest",
        "batch": 2,
        "category": "alpine",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": CREW_COLORS,
        "swatches": [("Tao Blue Ink", TAO_BLUE), ("Sunlit Cream Ink", CREAM)],
        "desc": (
            "Architectural Québec poster poise on a heavyweight crewneck. A crisp rounded-arch window "
            "on the back frames a rising Tao Blue winter sun, mathematically occluded twin peaks, a "
            "Laurentian spruce pair, and a subtle valley moose, anchored below by bold optically flush "
            "Boostao typography. Finished with a clean standalone Tao left chest — 100% identical "
            "2-colour setup on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 16 (Alpine Arch Crest).\n"
            "Décoration: Sérigraphie 2 couleurs 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Crème #F2EFE9).\n"
            "• Poitrine gauche (1.80\" × 1.80\"): Logo Tao seul.\n"
            "• Dos complet (9.40\" × 9.80\"): Arche architecturale alpine (soleil d'hiver, sommets, épinettes, orignal) + Boostao.\n"
            "Fichiers PDF vectoriels: 16-alpine-arch-crest-front.pdf & 16-alpine-arch-crest-back.pdf."
        ),
        "builder": art_16_alpine_arch_crest,
    },
    {
        "num": "17",
        "slug": "17-moose-clearing-chest",
        "name": "Moose Clearing Chest",
        "sub": "Clean horizontal Québec horizon center-chest graphic + back-neck paper plane",
        "batch": 2,
        "category": "alpine",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Same Screens · 1-Ink Swap",
        "setup_same": False,
        "hero_side": "front",
        "colors": TEE_COLORS,
        "swatches": [("Tao Blue (Both)", TAO_BLUE), ("Blueprint Navy (Naturel)", BLUEPRINT), ("Sunlit Cream (Charbon)", CREAM)],
        "desc": (
            "Front-forward Laurentian editorial restraint. A single horizon baseline optically locked to "
            "the exact width of Boostao carries three crisp spruce silhouettes, a subtle Québec moose "
            "glancing up, and an electric Tao Blue winter sun across the center chest — completed by a "
            "minimal solid Tao Blue paper plane below the back collar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 17 (Moose Clearing Chest).\n"
            "Décoration: Sérigraphie 2 couleurs — mêmes écrans pour les 50 unités (1 changement d'encre: Bleu Marin #092338 sur Naturel → Crème #F2EFE9 sur Gris Charbon; Bleu Tao #11AEED identique).\n"
            "• Poitrine centre (8.80\" × 3.20\"): Horizon québécois (3 épinettes, orignal, soleil d'hiver Bleu Tao) + Boostao aligné.\n"
            "• Nuque dos (1.75\" × 0.90\"): Petit avion en papier plein (Bleu Tao #11AEED).\n"
            "Fichiers PDF vectoriels: 17-moose-clearing-chest-{front,back}-{light,dark}.pdf."
        ),
        "builder": art_17_moose_clearing_chest,
    },
    {
        "num": "18",
        "slug": "18-ridgeline-panorama",
        "name": "Ridgeline Panorama",
        "sub": "Wide low-profile architectural alpine ridgeline & glider + left-chest lockup",
        "batch": 2,
        "category": "alpine",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": CREW_COLORS,
        "swatches": [("Tao Blue Ink", TAO_BLUE), ("Sunlit Cream Ink", CREAM)],
        "desc": (
            "Pure architectural alpine geometry — no wildlife, just four mathematically occluded peaks "
            "with uniform Tao Blue snow facets spanning the upper back beneath a single soaring paper "
            "plane and optically centered Boostao typography. Paired with a flush left-chest Tao + "
            "Boostao lockup; 100% identical 2-colour setup on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 18 (Ridgeline Panorama).\n"
            "Décoration: Sérigraphie 2 couleurs 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Crème #F2EFE9).\n"
            "• Poitrine gauche (3.45\" × 1.15\"): Lockup Tao + Boostao + double barre alignée.\n"
            "• Haut du dos (10.20\" × 5.20\"): Crête alpine panoramique (4 sommets, facettes enneigées, avion en papier) + Boostao.\n"
            "Fichiers PDF vectoriels: 18-ridgeline-panorama-front.pdf & 18-ridgeline-panorama-back.pdf."
        ),
        "builder": art_18_ridgeline_panorama,
    },
    {
        "num": "19",
        "slug": "19-alpine-micro-crest",
        "name": "Alpine Micro Crest",
        "sub": "Quiet-luxury zero-text embroidered alpine chest crest + back-neck Boostao",
        "batch": 2,
        "category": "alpine",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TEE_COLORS,
        "swatches": [("Tao Blue Thread", TAO_BLUE), ("Crisp White Thread", WHITE)],
        "desc": (
            "Weekend quiet luxury with Laurentian roots. A zero-text 2.40\" embroidered micro-crest on "
            "the left chest pairs twin geometric Tao Blue peaks (with crisp White sunlit snow ridges "
            "nested strictly inside the blue silhouettes so contrast stays razor-sharp on BOTH Naturel "
            "and Gris Charbon) beside a Tao Blue winter sun, balanced by a subtle Boostao back-neck mark."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 19 (Alpine Micro Crest).\n"
            "Décoration: Broderie 2 fils 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Blanc #FFFFFF, aucun changement de fil).\n"
            "• Poitrine gauche (2.40\" × 1.65\"): Micro-écusson alpin géométrique sans texte (deux sommets + soleil d'hiver).\n"
            "• Nuque dos (2.85\" × 0.68\"): Boostao + barre alignée (Bleu Tao #11AEED).\n"
            "Fichiers PDF vectoriels: 19-alpine-micro-crest-front.pdf & 19-alpine-micro-crest-back.pdf."
        ),
        "builder": art_19_alpine_micro_crest,
    },
    {
        "num": "20",
        "slug": "20-winter-sun-moose-crew",
        "name": "Winter Sun Moose Crew",
        "sub": "Minimalist Tao Blue winter sun halo behind single peak, moose & clean glider",
        "batch": 2,
        "category": "alpine",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": CREW_COLORS,
        "swatches": [("Tao Blue Thread", TAO_BLUE), ("Sunlit Cream Thread", CREAM)],
        "desc": (
            "A serene, distilled evolution of Midnight Alpine engineered for lush 2-thread embroidery. "
            "A bold Tao Blue winter sun halo glows cleanly behind a single unbroken Cream peak (with "
            "zero stitch overlap), flanked by a symmetrical spruce pair while a subtle valley moose "
            "gazes up at a clean, arc-free paper glider above bold Boostao typography. Standalone Tao "
            "chest; 100% identical setup on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 20 (Winter Sun Moose Crew).\n"
            "Décoration: Broderie 2 fils 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Crème #F2EFE9).\n"
            "• Poitrine gauche (1.80\" × 1.80\"): Logo Tao seul.\n"
            "• Dos (9.60\" × 8.20\"): Halo solaire d'hiver Bleu Tao derrière un sommet unique, paire d'épinettes, orignal, avion en papier et Boostao.\n"
            "Fichiers PDF vectoriels: 20-winter-sun-moose-crew-front.pdf & 20-winter-sun-moose-crew-back.pdf."
        ),
        "builder": art_20_winter_sun_moose_crew,
    },
]

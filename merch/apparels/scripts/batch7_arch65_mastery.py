#!/usr/bin/env python3
"""
Boostao Apparel Batch 7 — Track 1: Option 65 & Option 73 Mastery (Options 109–116).

8 refined tall vertical window streetwear tees on stocked 50× Noir Oversized 190 GSM
Tees (pure 2-ink Sunlit Cream #F2EFE9 + Tao Blue #11AEED, subtle 1.65" raw Tao left
chest, zero gradients, zero extra text):

  • 109 — Arch 65 · Dual Facets        (Exact 65 arch & +90° Boostao + inset Tao Blue facets in both peaks)
  • 110 — Arch 73 · Reworked Ridges    (Refined airy 3-layer Laurentian ridges in 65 arch & +90° Boostao)
  • 111 — Arch 65 · Hatched Peaks      (Mathematically clipped 45° Tao Blue architectural slope hatching)
  • 112 — Arch 65 · Snowcap Peaks      (Mid-century Sépaq jagged Cream snowcaps + Tao Blue sunlit flanks)
  • 113 — Arch 65 · Crescent Night     (True transparent Tao Blue crescent moon + 3 quiet night stars)
  • 114 — Arch 65 · Wide Clearing      (Wider arch proportion, generous moose clearing, asymmetric 3 peaks)
  • 115 — Arch 65 · Topo Contours      (Concentric Cream & Tao Blue topographic curves inside twin peaks)
  • 116 — Rect 65 · Merrell Frame      (Tall 12pt rounded-corner rectangle frame housing 65's beloved scene)

Team consensus rules enforced on every set:
  1. Official capital-B `Boostao` in Outfit-ExtraBold (never lowercase).
  2. All vertical `Boostao` rotated +90° (top-to-bottom) with razor-even 20pt parallel spacing.
  3. Every paper glider uses `show_keel=False` (single blue fold line).
  4. Zero mountain slopes crossing pine trunks, canopies, or foreground peaks.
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

_CLIP_SEQ = itertools.count(7100)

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
    ln = math.hypot(dx, dy)
    nx = (-dy / ln) * dist * side
    ny = (dx / ln) * dist * side
    return ((p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny))


def _toward(
    p_from: tuple[float, float],
    p_to: tuple[float, float],
    dist: float,
) -> tuple[float, float]:
    """Move from p_from toward p_to by exact Euclidean distance dist."""
    dx = p_to[0] - p_from[0]
    dy = p_to[1] - p_from[1]
    ln = math.hypot(dx, dy)
    if ln < 1e-9:
        return p_from
    return (p_from[0] + dx * (dist / ln), p_from[1] + dy * (dist / ln))


def _ray(a: tuple[float, float], b: tuple[float, float], t: float) -> tuple[float, float]:
    """Linear interpolation from a to b at parameter t."""
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _poly_str(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def _inset_triangle(
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
    inset_ab: float,
    inset_bc: float,
    inset_ca: float,
) -> list[tuple[float, float]]:
    """Compute exact perpendicular-inset triangle strictly inside (a, b, c)."""
    cx = (a[0] + b[0] + c[0]) / 3.0
    cy = (a[1] + b[1] + c[1]) / 3.0

    def _inward_line(p0: tuple[float, float], p1: tuple[float, float], d: float):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        if nx * (cx - p0[0]) + ny * (cy - p0[1]) < 0:
            nx, ny = -nx, -ny
        return ((p0[0] + nx * d, p0[1] + ny * d), (p1[0] + nx * d, p1[1] + ny * d))

    l_ab = _inward_line(a, b, inset_ab)
    l_bc = _inward_line(b, c, inset_bc)
    l_ca = _inward_line(c, a, inset_ca)
    p_a = _intersect(l_ca[0], l_ca[1], l_ab[0], l_ab[1])
    p_b = _intersect(l_ab[0], l_ab[1], l_bc[0], l_bc[1])
    p_c = _intersect(l_bc[0], l_bc[1], l_ca[0], l_ca[1])
    return [p_a, p_b, p_c]


def _inset_convex_quad(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    insets: tuple[float, float, float, float],
) -> list[tuple[float, float]]:
    """Compute exact perpendicular-inset convex quad strictly inside (p0, p1, p2, p3)."""
    pts = [p0, p1, p2, p3]
    cx = sum(p[0] for p in pts) / 4.0
    cy = sum(p[1] for p in pts) / 4.0

    lines = []
    for i in range(4):
        a = pts[i]
        b = pts[(i + 1) % 4]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        if nx * (cx - a[0]) + ny * (cy - a[1]) < 0:
            nx, ny = -nx, -ny
        d = insets[i]
        lines.append(((a[0] + nx * d, a[1] + ny * d), (b[0] + nx * d, b[1] + ny * d)))

    out = []
    for i in range(4):
        l_prev = lines[(i - 1) % 4]
        l_curr = lines[i]
        out.append(_intersect(l_prev[0], l_prev[1], l_curr[0], l_curr[1]))
    return out


def _hatch_convex_45(
    edge_constraints: list[tuple[tuple[float, float], tuple[float, float], float]],
    interior_pt: tuple[float, float],
    c_min: float,
    c_max: float,
    spacing: float = 13.5,
    stroke_col: str = TAO_BLUE,
    stroke_w: float = 4.2,
    min_len: float = 10.0,
) -> str:
    """Mathematically clipped 45° parallel architectural hatch lines strictly inside a convex region."""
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


def _crescent_moon(
    cx: float,
    cy: float,
    r: float,
    fill: str,
    cut_dx: float = 0.40,
    cut_dy: float = -0.24,
    cut_r_ratio: float = 0.84,
) -> str:
    """True transparent two-arc SVG crescent moon (zero fake dark overlay circle)."""
    r2 = r * cut_r_ratio
    ox = cx + r * cut_dx
    oy = cy + r * cut_dy
    d = math.hypot(ox - cx, oy - cy)
    a = (r * r - r2 * r2 + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, r * r - a * a))
    ux, uy = (ox - cx) / d, (oy - cy) / d
    mx, my = cx + a * ux, cy + a * uy
    p1x, p1y = mx - h * uy, my + h * ux
    p2x, p2y = mx + h * uy, my - h * ux
    path_d = (
        f"M {p1x:.2f},{p1y:.2f} "
        f"A {r:.2f},{r:.2f} 0 1 1 {p2x:.2f},{p2y:.2f} "
        f"A {r2:.2f},{r2:.2f} 0 0 0 {p1x:.2f},{p1y:.2f} Z"
    )
    return f'<path d="{path_d}" fill="{fill}"/>'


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
    """Subtle raw Tao left-chest mark (1.65" × 1.65")."""
    W = size_in * 72.0
    svg = svg_wrap(size_in, size_in, _tao_centered(W * 0.5, W * 0.5, W * 0.92, body_fill, glasses_col))
    return (size_in, size_in, "left_chest", svg)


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


def _vertical_wordmark_down(
    baseline_x: float,
    panel_top: float,
    panel_bottom: float,
    fill: str = CREAM,
) -> tuple[str, float]:
    """Title-Case Boostao rotated +90 deg (top-to-bottom), pixel-flush top & bottom with flat baseline facing left.

    Returns (svg_snippet, cap_height_pt).
    """
    word = "Boostao"
    # Compensate 5pt for rounded 'o' optical overshoot so top of 'B' and bottom of 'o' align flush
    target_h = (panel_bottom - panel_top) - 5.0
    m100 = measure_wordmark(word, 100.0)
    fs = round(100.0 * (target_h / m100["ink_w"]), 2)
    m = measure_wordmark(word, fs)
    tx = baseline_x
    ty = panel_top - m["ink_left_offset"]
    svg = (
        f'<g transform="translate({tx:.2f},{ty:.2f}) rotate(90)">'
        f'<text x="0" y="0" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">{word}</text>'
        f"</g>"
    )
    return svg, m["cap_h"]


def _arch65_sky_clip(
    px: float,
    py: float,
    pr: float,
    base_y: float,
    L_L: tuple[float, float],
    L_P: tuple[float, float],
    L_R_full: tuple[float, float],
    M_L: tuple[float, float],
    M_P: tuple[float, float],
    M_R: tuple[float, float],
    halo: float = 10.0,
) -> tuple[str, str]:
    """Exact exterior sky clipPath with uniform dark-fabric halo clearance behind twin peaks."""
    m_l_out = _offset(M_L, M_P, halo, side=-1)
    m_r_out = _offset(M_P, M_R, halo, side=-1)
    l_l_out = _offset(L_L, L_P, halo, side=-1)
    l_r_out = _offset(L_P, L_R_full, halo, side=-1)
    horiz_b = ((px - 60.0, base_y), (pr + 60.0, base_y))

    p_ll_base = _intersect(l_l_out[0], l_l_out[1], horiz_b[0], horiz_b[1])
    p_l_apex = _intersect(l_l_out[0], l_l_out[1], l_r_out[0], l_r_out[1])
    p_valley = _intersect(l_r_out[0], l_r_out[1], m_l_out[0], m_l_out[1])
    p_m_apex = _intersect(m_l_out[0], m_l_out[1], m_r_out[0], m_r_out[1])
    p_mr_base = _intersect(m_r_out[0], m_r_out[1], horiz_b[0], horiz_b[1])

    cid_sky = f"b7-sky-{next(_CLIP_SEQ)}"
    sky_poly = _poly_str([
        (px - 60.0, py - 20.0), (pr + 60.0, py - 20.0), (pr + 60.0, base_y),
        p_mr_base, p_m_apex, p_valley, p_l_apex, p_ll_base,
        (px - 60.0, base_y),
    ])
    return cid_sky, f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'


def _arch65_lockup_chrome(
    px: float,
    py: float,
    pw: float,
    ph: float,
    bar_w: float = 12.0,
    gap: float = 20.0,
) -> tuple[str, str]:
    """Return (vert_bar_svg, vert_text_svg) with razor-even parallel spacing matching Option 65."""
    pr = px + pw
    pb = py + ph
    bar_x = pr + gap
    vert_bar = (
        f'<rect x="{bar_x:.2f}" y="{py:.2f}" width="{bar_w:.2f}" '
        f'height="{ph:.2f}" rx="{bar_w / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )
    vert_text, _ = _vertical_wordmark_down(
        baseline_x=bar_x + bar_w + gap,
        panel_top=py,
        panel_bottom=pb,
        fill=CREAM,
    )
    return vert_bar, vert_text


def _arch65_twin_peaks(px: float, py: float, pr: float, base_y: float) -> dict:
    """Signature Option 65 twin peak coordinates & analytical intersection."""
    L_L = (px + 4.0, base_y)
    L_P = (px + 94.0, py + 432.0)
    L_R_full = (px + 186.0, base_y)

    M_L = (px + 128.0, base_y)
    M_P = (px + 240.0, py + 324.0)
    M_R = (pr - 4.0, base_y)

    sw_main = 6.2
    sw_sec = 5.4
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.30)

    return {
        "L_L": L_L,
        "L_P": L_P,
        "L_R_full": L_R_full,
        "M_L": M_L,
        "M_P": M_P,
        "M_R": M_R,
        "I_LM": I_LM,
        "L_stop": L_stop,
        "sw_main": sw_main,
        "sw_sec": sw_sec,
    }


# ---------------------------------------------------------------------------
# 109: ARCH 65 · DUAL FACETS
# ---------------------------------------------------------------------------

def art_109_arch65_dual_facets(variant: str) -> dict:
    """109 — Exact 65 arch & +90° Boostao adding clean inset Tao Blue sunlit snow facets inside both peaks."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.4, 11.2
    px, py, pw, ph = 24.0, 28.0, 356.0, 748.0
    pr, pb = px + pw, py + ph
    base_y = pb - 3.0
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b7-arch109-{next(_CLIP_SEQ)}"
    pk = _arch65_twin_peaks(px, py, pr, base_y)
    L_L, L_P, L_R_full = pk["L_L"], pk["L_P"], pk["L_R_full"]
    M_L, M_P, M_R = pk["M_L"], pk["M_P"], pk["M_R"]
    I_LM, L_stop = pk["I_LM"], pk["L_stop"]

    cid_sky, sky_def = _arch65_sky_clip(px, py, pr, base_y, L_L, L_P, L_R_full, M_L, M_P, M_R, halo=10.0)
    defs = f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>\n{sky_def}'

    # Hero Peak right sunlit facet: ridge spine M_P -> M_M=(px+286, base_y) strictly right of moose (px+186..253)!
    M_M = (px + 286.0, base_y)
    facet_m = _inset_triangle(M_P, M_M, M_R, inset_ab=10.0, inset_bc=9.0, inset_ca=10.0)

    # Left Peak upper-right sunlit facet strictly ABOVE pines (terminating cleanly on angled alpine cut near I_LM!)
    # I_LM is around (px+153, py+636); pines top out at py+670 -> 34pt+ clearance!
    L_ridge_bot = (px + 104.0, I_LM[1] - 6.0)
    facet_l = _inset_triangle(L_P, L_ridge_bot, I_LM, inset_ab=9.0, inset_bc=8.0, inset_ca=9.0)

    # Balanced Tao Blue moon with 10pt halo behind peaks
    sun = (
        f'<g clip-path="url(#{cid_sky})">'
        f'<circle cx="{px + pw * 0.41:.1f}" cy="{py + 228.0:.1f}" r="66.0" fill="{TAO_BLUE}"/>'
        f"</g>"
    )

    glider = paper_plane_outline(
        cx=px + 276.0,
        cy=py + 162.0,
        scale=1.95,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    p1_line = (
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{pk["sw_sec"]:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p2_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{pk["sw_main"]:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    m_ridge = (
        f'<line x1="{M_P[0]:.2f}" y1="{M_P[1]:.2f}" x2="{M_M[0]:.2f}" y2="{M_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="4.4" stroke-linecap="butt"/>'
    )
    l_ridge = (
        f'<line x1="{L_P[0]:.2f}" y1="{L_P[1]:.2f}" x2="{L_ridge_bot[0]:.2f}" y2="{L_ridge_bot[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="3.8" stroke-linecap="round"/>'
    )

    pines = "\n".join([
        pine_tree(px + 54.0, base_y, 72.0, CREAM),
        pine_tree(px + 92.0, base_y, 48.0, CREAM),
    ])
    moose = moose_svg(px + 186.0, base_y, 62.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{sun}\n{glider}\n"
        f'<polygon points="{_poly_str(facet_l)}" fill="{TAO_BLUE}"/>\n'
        f'<polygon points="{_poly_str(facet_m)}" fill="{TAO_BLUE}"/>\n'
        f"{l_ridge}\n{p1_line}\n{m_ridge}\n{p2_line}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar, vtext = _arch65_lockup_chrome(px, py, pw, ph)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 110: ARCH 73 · REWORKED RIDGES (Nic's specific request)
# ---------------------------------------------------------------------------

def art_110_arch73_reworked_ridges(variant: str) -> dict:
    """110 — Nic's reworked Option 73: 65's exact arch & +90° Boostao housing airy, crisp 3-layer Laurentian ridges."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.4, 11.2
    px, py, pw, ph = 24.0, 28.0, 356.0, 748.0
    pr, pb = px + pw, py + ph
    base_y = pb - 3.0
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b7-arch110-{next(_CLIP_SEQ)}"
    cid_mid_clip = f"b7-mid110-{next(_CLIP_SEQ)}"
    cid_back_clip = f"b7-back110-{next(_CLIP_SEQ)}"

    # Layer 1 (Foreground): Crisp airy Cream outline Laurentian peak-ridge with open dark Noir interior!
    # Sweeps gracefully from left sidewall (well above pine tips) up into an asymmetric twin Laurentian ridge,
    # descending into a wide open valley clearing for the moose & sparse pines — ZERO chunky filled slab!
    fg_y_l = py + 542.0
    fg_y_r = py + 550.0
    fg_curve = (
        f"M {px - 10:.1f},{fg_y_l:.1f} "
        f"C {px + 44:.1f},{py + 468:.1f} {px + 92:.1f},{py + 468:.1f} {px + 144:.1f},{py + 528:.1f} "
        f"C {px + 180:.1f},{py + 566:.1f} {px + 214:.1f},{py + 564:.1f} {px + 248:.1f},{py + 520:.1f} "
        f"C {px + 280:.1f},{py + 478:.1f} {px + 318:.1f},{py + 482:.1f} {pr + 10:.1f},{fg_y_r:.1f}"
    )

    # Exact 14pt dark-fabric halo clip strictly ABOVE Layer 1 so Layer 2 (Tao Blue) never touches Layer 1!
    g1 = 14.0
    above_fg = (
        f"M {px - 10:.1f},{py - 10:.1f} L {pr + 10:.1f},{py - 10:.1f} "
        f"L {pr + 10:.1f},{fg_y_r - g1:.1f} "
        f"C {px + 318:.1f},{py + 482 - g1:.1f} {px + 280:.1f},{py + 478 - g1:.1f} {px + 248:.1f},{py + 520 - g1:.1f} "
        f"C {px + 214:.1f},{py + 564 - g1:.1f} {px + 180:.1f},{py + 566 - g1:.1f} {px + 144:.1f},{py + 528 - g1:.1f} "
        f"C {px + 92:.1f},{py + 468 - g1:.1f} {px + 44:.1f},{py + 468 - g1:.1f} {px - 10:.1f},{fg_y_l - g1:.1f} Z"
    )

    # Layer 2 (Mid): Sleek sculpted TAO_BLUE Laurentian ridge rising gracefully behind the foreground saddle!
    # Airy, refined silhouette (higher saddle, crisp sculptural crest — never chunky!)
    mid_y_l = py + 454.0
    mid_y_r = py + 462.0
    mid_top_curve = (
        f"M {px - 10:.1f},{mid_y_l:.1f} "
        f"C {px + 52:.1f},{py + 408:.1f} {px + 102:.1f},{py + 432:.1f} {px + 150:.1f},{py + 412:.1f} "
        f"C {px + 196:.1f},{py + 356:.1f} {px + 248:.1f},{py + 356:.1f} {px + 296:.1f},{py + 422:.1f} "
        f"C {px + 320:.1f},{py + 452:.1f} {px + 342:.1f},{py + 460:.1f} {pr + 10:.1f},{mid_y_r:.1f}"
    )
    mid_ridge_fill = f"{mid_top_curve} L {pr + 10:.1f},{py + 620:.1f} L {px - 10:.1f},{py + 620:.1f} Z"

    # Exact 12pt dark-fabric halo clip strictly ABOVE Layer 2 so Layer 3 (subtle back peak) has razor-clean separation!
    g2 = 12.0
    above_mid = (
        f"M {px - 10:.1f},{py - 10:.1f} L {pr + 10:.1f},{py - 10:.1f} "
        f"L {pr + 10:.1f},{mid_y_r - g2:.1f} "
        f"C {px + 342:.1f},{py + 460 - g2:.1f} {px + 320:.1f},{py + 452 - g2:.1f} {px + 296:.1f},{py + 422 - g2:.1f} "
        f"C {px + 248:.1f},{py + 356 - g2:.1f} {px + 196:.1f},{py + 356 - g2:.1f} {px + 150:.1f},{py + 412 - g2:.1f} "
        f"C {px + 102:.1f},{py + 432 - g2:.1f} {px + 52:.1f},{py + 408 - g2:.1f} {px - 10:.1f},{mid_y_l - g2:.1f} Z"
    )

    defs = (
        f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>\n'
        f'<clipPath id="{cid_mid_clip}"><path d="{above_fg}"/></clipPath>\n'
        f'<clipPath id="{cid_back_clip}"><path d="{above_mid}"/></clipPath>'
    )

    # Layer 3 (Back): Subtle distant Cream outline alpine peak rising serenely behind Layer 2!
    back_peak = (
        f'<g clip-path="url(#{cid_back_clip})">'
        f'<path d="M {px + 36:.1f},{py + 432:.1f} '
        f'C {px + 86:.1f},{py + 356:.1f} {px + 124:.1f},{py + 308:.1f} {px + 162:.1f},{py + 306:.1f} '
        f'C {px + 202:.1f},{py + 308:.1f} {px + 240:.1f},{py + 352:.1f} {px + 290:.1f},{py + 436:.1f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="4.6" stroke-linecap="round"/>'
        f"</g>"
    )

    # Refined Cream full moon high-left (balances the Tao Blue mid ridge) + single-fold glider upper-right
    moon = f'<circle cx="{px + 114.0:.1f}" cy="{py + 188.0:.1f}" r="42.0" fill="{CREAM}"/>'
    glider = paper_plane_outline(
        cx=px + 266.0,
        cy=py + 168.0,
        scale=1.92,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    mid_ridge = (
        f'<g clip-path="url(#{cid_mid_clip})">'
        f'<path d="{mid_ridge_fill}" fill="{TAO_BLUE}"/>'
        f"</g>"
    )
    fg_outline = (
        f'<path d="{fg_curve}" fill="none" stroke="{CREAM}" '
        f'stroke-width="6.0" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # Generous dark clearing below y = py + 566 -> 100pt+ above tallest pine (py + 670)!
    pines = "\n".join([
        pine_tree(px + 52.0, base_y, 74.0, CREAM),
        pine_tree(px + 90.0, base_y, 48.0, CREAM),
        pine_tree(pr - 52.0, base_y, 68.0, CREAM),
    ])
    moose = moose_svg(px + 166.0, base_y, 62.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{glider}\n"
        f"{back_peak}\n{mid_ridge}\n{fg_outline}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar, vtext = _arch65_lockup_chrome(px, py, pw, ph)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 111: ARCH 65 · HATCHED PEAKS
# ---------------------------------------------------------------------------

def art_111_arch65_hatched_peaks(variant: str) -> dict:
    """111 — 65's exact arch & +90° Boostao with mathematically clipped 45° Tao Blue architectural slope hatching."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.4, 11.2
    px, py, pw, ph = 24.0, 28.0, 356.0, 748.0
    pr, pb = px + pw, py + ph
    base_y = pb - 3.0
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b7-arch111-{next(_CLIP_SEQ)}"
    pk = _arch65_twin_peaks(px, py, pr, base_y)
    L_L, L_P, L_R_full = pk["L_L"], pk["L_P"], pk["L_R_full"]
    M_L, M_P, M_R = pk["M_L"], pk["M_P"], pk["M_R"]
    I_LM, L_stop = pk["I_LM"], pk["L_stop"]

    cid_sky, sky_def = _arch65_sky_clip(px, py, pr, base_y, L_L, L_P, L_R_full, M_L, M_P, M_R, halo=10.0)
    defs = f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>\n{sky_def}'

    # Crisp Cream ridge spines partitioning sunlit right flanks strictly clear of moose & pines
    M_M = (px + 286.0, base_y)
    L_M = (px + 99.0, I_LM[1] - 4.0)

    h_inset = 10.0
    hatch_m = _hatch_convex_45(
        edge_constraints=[
            (M_P, M_M, h_inset),
            (M_P, M_R, h_inset),
            (M_M, M_R, 10.0),
        ],
        interior_pt=((M_P[0] + M_M[0] + M_R[0]) / 3.0, (M_P[1] + M_M[1] + M_R[1]) / 3.0),
        c_min=M_P[0] + M_P[1],
        c_max=M_R[0] + base_y,
        spacing=12.0,
        stroke_col=TAO_BLUE,
        stroke_w=4.2,
    )
    hatch_l = _hatch_convex_45(
        edge_constraints=[
            (L_P, L_M, 9.0),
            (L_P, L_R_full, 9.0),
            (L_M, I_LM, 8.0),
        ],
        interior_pt=((L_P[0] + L_M[0] + I_LM[0]) / 3.0, (L_P[1] + L_M[1] + I_LM[1]) / 3.0),
        c_min=L_P[0] + L_P[1],
        c_max=I_LM[0] + I_LM[1],
        spacing=11.5,
        stroke_col=TAO_BLUE,
        stroke_w=4.0,
    )

    moon = (
        f'<g clip-path="url(#{cid_sky})">'
        f'<circle cx="{px + 134.0:.1f}" cy="{py + 216.0:.1f}" r="54.0" fill="{TAO_BLUE}"/>'
        f"</g>"
    )
    glider = paper_plane_outline(
        cx=px + 274.0,
        cy=py + 164.0,
        scale=1.95,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    p1_line = (
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{pk["sw_sec"]:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p2_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{pk["sw_main"]:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    m_ridge = (
        f'<line x1="{M_P[0]:.2f}" y1="{M_P[1]:.2f}" x2="{M_M[0]:.2f}" y2="{M_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="4.4" stroke-linecap="butt"/>'
    )
    l_ridge = (
        f'<line x1="{L_P[0]:.2f}" y1="{L_P[1]:.2f}" x2="{L_M[0]:.2f}" y2="{L_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="3.8" stroke-linecap="round"/>'
    )

    pines = "\n".join([
        pine_tree(px + 54.0, base_y, 72.0, CREAM),
        pine_tree(px + 90.0, base_y, 48.0, CREAM),
    ])
    moose = moose_svg(px + 186.0, base_y, 62.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{glider}\n"
        f"{hatch_l}\n{hatch_m}\n"
        f"{l_ridge}\n{p1_line}\n{m_ridge}\n{p2_line}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar, vtext = _arch65_lockup_chrome(px, py, pw, ph)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 112: ARCH 65 · SNOWCAP PEAKS
# ---------------------------------------------------------------------------

def art_112_arch65_snowcap_peaks(variant: str) -> dict:
    """112 — 65's exact arch & +90° Boostao with mid-century Sépaq jagged Cream snowcaps + Tao Blue sunlit flanks."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.4, 11.2
    px, py, pw, ph = 24.0, 28.0, 356.0, 748.0
    pr, pb = px + pw, py + ph
    base_y = pb - 3.0
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b7-arch112-{next(_CLIP_SEQ)}"
    pk = _arch65_twin_peaks(px, py, pr, base_y)
    L_L, L_P, L_R_full = pk["L_L"], pk["L_P"], pk["L_R_full"]
    M_L, M_P, M_R = pk["M_L"], pk["M_P"], pk["M_R"]
    I_LM, L_stop = pk["I_LM"], pk["L_stop"]

    cid_sky, sky_def = _arch65_sky_clip(px, py, pr, base_y, L_L, L_P, L_R_full, M_L, M_P, M_R, halo=10.0)
    defs = f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>\n{sky_def}'

    # Mid-century Sépaq jagged Cream snowcaps strictly following exact slope rays
    mc_l = _ray(M_P, M_L, 0.28)
    mc_r = _ray(M_P, M_R, 0.28)
    mc_poly = [
        M_P,
        mc_l,
        (M_P[0] - 13.0, mc_l[1] + 20.0),
        (M_P[0] + 1.0, mc_l[1] - 4.0),
        (M_P[0] + 15.0, mc_r[1] + 22.0),
        mc_r,
    ]

    lc_l = _ray(L_P, L_L, 0.30)
    lc_r = _ray(L_P, L_R_full, 0.30)
    lc_poly = [
        L_P,
        lc_l,
        (L_P[0] - 8.0, lc_l[1] + 16.0),
        (L_P[0] + 6.0, lc_l[1] - 2.0),
        lc_r,
    ]

    # Tao Blue sunlit right flanks strictly BELOW jagged snowcaps (12pt+ dark channel) & strictly clear of moose/pines!
    M_M = (px + 286.0, base_y)
    m_cut_y = mc_r[1] + 34.0
    m_top_l = _intersect(M_P, M_M, (px, m_cut_y), (pr, m_cut_y))
    m_top_r = _intersect(M_P, M_R, (px, m_cut_y - 14.0), (pr, m_cut_y - 14.0))
    m_flank = _inset_convex_quad(m_top_l, m_top_r, M_R, M_M, (8.0, 10.0, 9.0, 9.5))

    # Left peak sunlit flank below snowcap & strictly above I_LM / pines
    l_top_y = lc_r[1] + 24.0
    L_M_bot = (px + 106.0, I_LM[1] - 8.0)
    l_top_l = _intersect(L_P, L_M_bot, (px, l_top_y), (pr, l_top_y))
    l_top_r = _intersect(L_P, L_R_full, (px, l_top_y - 10.0), (pr, l_top_y - 10.0))
    l_flank = _inset_convex_quad(l_top_l, l_top_r, I_LM, L_M_bot, (7.0, 9.0, 8.0, 8.5))

    # Refined small Tao Blue sun high in open arch dome
    sun = (
        f'<g clip-path="url(#{cid_sky})">'
        f'<circle cx="{px + 124.0:.1f}" cy="{py + 206.0:.1f}" r="42.0" fill="{TAO_BLUE}"/>'
        f"</g>"
    )
    glider = paper_plane_outline(
        cx=px + 272.0,
        cy=py + 164.0,
        scale=1.95,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    p1_line = (
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{pk["sw_sec"]:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p2_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{pk["sw_main"]:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    pines = "\n".join([
        pine_tree(px + 54.0, base_y, 72.0, CREAM),
        pine_tree(px + 90.0, base_y, 48.0, CREAM),
    ])
    moose = moose_svg(px + 186.0, base_y, 62.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{sun}\n{glider}\n"
        f'<polygon points="{_poly_str(l_flank)}" fill="{TAO_BLUE}"/>\n'
        f'<polygon points="{_poly_str(m_flank)}" fill="{TAO_BLUE}"/>\n'
        f'<polygon points="{_poly_str(lc_poly)}" fill="{CREAM}"/>\n'
        f'<polygon points="{_poly_str(mc_poly)}" fill="{CREAM}"/>\n'
        f"{p1_line}\n{p2_line}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar, vtext = _arch65_lockup_chrome(px, py, pw, ph)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 113: ARCH 65 · CRESCENT NIGHT
# ---------------------------------------------------------------------------

def art_113_arch65_crescent_night(variant: str) -> dict:
    """113 — 65's exact arch & +90° Boostao with sleek Tao Blue crescent moon + 3 quiet night stars in the arch dome."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.4, 11.2
    px, py, pw, ph = 24.0, 28.0, 356.0, 748.0
    pr, pb = px + pw, py + ph
    base_y = pb - 3.0
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b7-arch113-{next(_CLIP_SEQ)}"
    pk = _arch65_twin_peaks(px, py, pr, base_y)
    L_L, L_P, L_R_full = pk["L_L"], pk["L_P"], pk["L_R_full"]
    M_L, M_P, M_R = pk["M_L"], pk["M_P"], pk["M_R"]
    L_stop = pk["L_stop"]

    defs = f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>'

    # Sleek true transparent Tao Blue crescent moon + 3 subtle pinpoint night stars high in the arch dome
    crescent = _crescent_moon(
        cx=px + 136.0,
        cy=py + 216.0,
        r=54.0,
        fill=TAO_BLUE,
        cut_dx=0.40,
        cut_dy=-0.24,
        cut_r_ratio=0.84,
    )
    stars = "\n".join([
        f'<circle cx="{px + 188.0:.1f}" cy="{py + 82.0:.1f}" r="4.4" fill="{CREAM}"/>',
        f'<circle cx="{px + 106.0:.1f}" cy="{py + 122.0:.1f}" r="3.8" fill="{CREAM}"/>',
        f'<circle cx="{px + 244.0:.1f}" cy="{py + 114.0:.1f}" r="3.8" fill="{CREAM}"/>',
    ])

    glider = paper_plane_outline(
        cx=px + 274.0,
        cy=py + 178.0,
        scale=1.95,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    p1_line = (
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{pk["sw_sec"]:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p2_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{pk["sw_main"]:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    pines = "\n".join([
        pine_tree(px + 56.0, base_y, 76.0, CREAM),
        pine_tree(px + 94.0, base_y, 50.0, CREAM),
    ])
    moose = moose_svg(px + 206.0, base_y, 64.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{stars}\n{crescent}\n{glider}\n"
        f"{p1_line}\n{p2_line}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar, vtext = _arch65_lockup_chrome(px, py, pw, ph)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 114: ARCH 65 · WIDE CLEARING
# ---------------------------------------------------------------------------

def art_114_arch65_wide_clearing(variant: str) -> dict:
    """114 — Wider arch proportion giving generous moose clearing, asymmetric 3-peak skyline, medium moon & +90° Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 9.0, 11.2
    W, H = bw * 72.0, bh * 72.0  # 648.0 x 806.4 pt
    pw, ph = 400.0, 748.0
    py = 28.0
    pb = py + ph
    gap = 20.0
    bar_w = 12.0

    # Measure exact Boostao width so the wider arch + bar + Boostao lockup stays optically centered in W
    _, cap_h = _vertical_wordmark_down(0.0, py, pb, CREAM)
    total_w = pw + gap + bar_w + gap + cap_h
    px = round((W - total_w) / 2.0, 2)
    pr = px + pw
    base_y = pb - 3.0
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b7-arch114-{next(_CLIP_SEQ)}"

    # Asymmetric 3-peak Laurentian skyline with generous 218pt central clearing for the moose!
    # 1) Center-Left Hero Massif (foreground, wide open moose valley)
    M_L = (px + 114.0, base_y)
    M_P = (px + 226.0, py + 320.0)
    M_R = (px + 332.0, base_y)

    # 2) Left Secondary Peak (occluded behind Hero, clean open left pine hollow)
    L_L = (px + 4.0, base_y)
    L_P = (px + 84.0, py + 452.0)
    L_R_full = (px + 168.0, base_y)
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, 5.4 * 0.30)

    # 3) Right Shoulder Peak (occluded behind Hero's right slope, descending cleanly to right arch corner)
    R_L_full = (px + 250.0, base_y)
    R_P = (px + 336.0, py + 436.0)
    R_R = (pr - 4.0, base_y)
    I_MR = _intersect(R_L_full, R_P, M_P, M_R)
    R_start = _toward(I_MR, R_P, 5.0 * 0.30)

    # Exact exterior sky clipPath with 10pt dark-fabric halo behind all 3 peaks
    halo = 10.0
    l_l_out = _offset(L_L, L_P, halo, side=-1)
    l_r_out = _offset(L_P, L_R_full, halo, side=-1)
    m_l_out = _offset(M_L, M_P, halo, side=-1)
    m_r_out = _offset(M_P, M_R, halo, side=-1)
    r_l_out = _offset(R_L_full, R_P, halo, side=-1)
    r_r_out = _offset(R_P, R_R, halo, side=-1)
    horiz_b = ((px - 60.0, base_y), (pr + 60.0, base_y))

    p_ll = _intersect(l_l_out[0], l_l_out[1], horiz_b[0], horiz_b[1])
    p_la = _intersect(l_l_out[0], l_l_out[1], l_r_out[0], l_r_out[1])
    p_v1 = _intersect(l_r_out[0], l_r_out[1], m_l_out[0], m_l_out[1])
    p_ma = _intersect(m_l_out[0], m_l_out[1], m_r_out[0], m_r_out[1])
    p_v2 = _intersect(m_r_out[0], m_r_out[1], r_l_out[0], r_l_out[1])
    p_ra = _intersect(r_l_out[0], r_l_out[1], r_r_out[0], r_r_out[1])
    p_rr = _intersect(r_r_out[0], r_r_out[1], horiz_b[0], horiz_b[1])

    cid_sky = f"b7-sky114-{next(_CLIP_SEQ)}"
    sky_poly = _poly_str([
        (px - 60.0, py - 20.0), (pr + 60.0, py - 20.0), (pr + 60.0, base_y),
        p_rr, p_ra, p_v2, p_ma, p_v1, p_la, p_ll,
        (px - 60.0, base_y),
    ])
    defs = (
        f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>\n'
        f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'
    )

    moon = (
        f'<g clip-path="url(#{cid_sky})">'
        f'<circle cx="{px + 148.0:.1f}" cy="{py + 224.0:.1f}" r="58.0" fill="{TAO_BLUE}"/>'
        f"</g>"
    )
    glider = paper_plane_outline(
        cx=px + 306.0,
        cy=py + 174.0,
        scale=1.98,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    l_line = (
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.4" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    r_line = (
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.0" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    m_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="6.2" stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    # Sparse pines strictly inside left hollow & single smaller spruce strictly inside right shoulder hollow
    pines = "\n".join([
        pine_tree(px + 48.0, base_y, 74.0, CREAM),
        pine_tree(px + 82.0, base_y, 48.0, CREAM),
        pine_tree(px + 362.0, base_y, 50.0, CREAM),
    ])
    # Moose centered in the wide 218pt central valley clearing!
    moose = moose_svg(px + 190.0, base_y, 68.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{glider}\n"
        f"{l_line}\n{r_line}\n{m_line}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar, vtext = _arch65_lockup_chrome(px, py, pw, ph, bar_w=bar_w, gap=gap)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 115: ARCH 65 · TOPO CONTOURS
# ---------------------------------------------------------------------------

def art_115_arch65_topo_contours(variant: str) -> dict:
    """115 — 65's exact arch & +90° Boostao with crisp concentric alternating Cream & Tao Blue topo contours inside peaks."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.4, 11.2
    px, py, pw, ph = 24.0, 28.0, 356.0, 748.0
    pr, pb = px + pw, py + ph
    base_y = pb - 3.0
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b7-arch115-{next(_CLIP_SEQ)}"
    pk = _arch65_twin_peaks(px, py, pr, base_y)
    L_L, L_P, L_R_full = pk["L_L"], pk["L_P"], pk["L_R_full"]
    M_L, M_P, M_R = pk["M_L"], pk["M_P"], pk["M_R"]
    I_LM, L_stop = pk["I_LM"], pk["L_stop"]

    # Clean upper interior clip regions strictly inset 10pt from peak strokes & strictly above pines/moose!
    y_clear_m = base_y - 98.0  # 36pt+ clear above moose antlers (base_y - 62)
    m_cl = _intersect(M_L, M_P, (px, y_clear_m), (pr, y_clear_m))
    m_cr = _intersect(M_P, M_R, (px, y_clear_m), (pr, y_clear_m))
    m_tri_inset = _inset_triangle(M_P, m_cl, m_cr, inset_ab=10.5, inset_bc=4.0, inset_ca=10.5)

    # Left peak interior strictly inset from L_L->L_P, L_P->L_R_full, M_L->M_P, and above y_clear_l = base_y - 98
    y_clear_l = base_y - 98.0  # 26pt+ clear above tallest pine (base_y - 72)
    l_cl = _intersect(L_L, L_P, (px, y_clear_l), (pr, y_clear_l))
    l_cm = _intersect(M_L, M_P, (px, y_clear_l), (pr, y_clear_l))
    l_quad_inset = _inset_convex_quad(L_P, I_LM, l_cm, l_cl, (10.0, 10.0, 4.0, 10.0))

    cid_m_topo = f"b7-mtopo115-{next(_CLIP_SEQ)}"
    cid_l_topo = f"b7-ltopo115-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>\n'
        f'<clipPath id="{cid_m_topo}"><polygon points="{_poly_str(m_tri_inset)}"/></clipPath>\n'
        f'<clipPath id="{cid_l_topo}"><polygon points="{_poly_str(l_quad_inset)}"/></clipPath>'
    )

    # Concentric smooth topographic elevation arcs echoing downward inside Hero Peak (alternating Tao Blue & Cream)
    # Starting at dy=86 ensures ZERO tiny clipped dots near the acute apex!
    m_arcs: list[str] = []
    for idx, dy in enumerate([86.0, 128.0, 170.0, 212.0, 254.0, 296.0]):
        col = TAO_BLUE if idx % 2 == 0 else CREAM
        y_edge = M_P[1] + dy
        span_x = 22.0 + dy * 0.44
        sag = 24.0 + dy * 0.11
        m_arcs.append(
            f'<path d="M {M_P[0] - span_x:.1f},{y_edge + sag:.1f} '
            f'Q {M_P[0] - span_x * 0.14:.1f},{y_edge - sag * 0.68:.1f} '
            f'{M_P[0] + span_x:.1f},{y_edge + sag * 0.80:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="4.0" stroke-linecap="round"/>'
        )
    m_topo_group = f'<g clip-path="url(#{cid_m_topo})">\n' + "\n".join(m_arcs) + "\n</g>"

    # Concentric topographic arcs inside Left Peak (alternating Tao Blue & Cream, zero apex specks or clip grazes!)
    l_arcs: list[str] = []
    for idx, dy in enumerate([84.0, 126.0, 168.0]):
        col = TAO_BLUE if idx % 2 == 0 else CREAM
        y_edge = L_P[1] + dy
        span_x = 20.0 + dy * 0.44
        sag = 20.0 + dy * 0.10
        l_arcs.append(
            f'<path d="M {L_P[0] - span_x:.1f},{y_edge + sag * 0.80:.1f} '
            f'Q {L_P[0] + span_x * 0.12:.1f},{y_edge - sag * 0.64:.1f} '
            f'{L_P[0] + span_x:.1f},{y_edge + sag:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="3.8" stroke-linecap="round"/>'
        )
    l_topo_group = f'<g clip-path="url(#{cid_l_topo})">\n' + "\n".join(l_arcs) + "\n</g>"

    # Crisp small Tao Blue sun high in open arch dome
    sun = f'<circle cx="{px + 126.0:.1f}" cy="{py + 206.0:.1f}" r="42.0" fill="{TAO_BLUE}"/>'
    glider = paper_plane_outline(
        cx=px + 272.0,
        cy=py + 164.0,
        scale=1.95,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    p1_line = (
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{pk["sw_sec"]:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p2_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{pk["sw_main"]:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    pines = "\n".join([
        pine_tree(px + 54.0, base_y, 72.0, CREAM),
        pine_tree(px + 90.0, base_y, 48.0, CREAM),
    ])
    moose = moose_svg(px + 202.0, base_y, 62.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{sun}\n{glider}\n"
        f"{l_topo_group}\n{m_topo_group}\n"
        f"{p1_line}\n{p2_line}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar, vtext = _arch65_lockup_chrome(px, py, pw, ph)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 116: RECT 65 · MERRELL FRAME
# ---------------------------------------------------------------------------

def art_116_rect65_merrell_frame(variant: str) -> dict:
    """116 — Tall architectural rectangle window (12pt rounded corners) housing 65's beloved scene + +90° Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.4, 11.2
    px, py, pw, ph = 24.0, 28.0, 356.0, 748.0
    pr, pb = px + pw, py + ph
    base_y = pb - 3.0
    sw = 6.0
    corner_r = 12.0

    cid = f"b7-rect116-{next(_CLIP_SEQ)}"
    # Anchor outer mountain bases cleanly inside the 12pt rounded bottom corners (px+10 .. pr-10)
    L_L = (px + 10.0, base_y)
    L_P = (px + 96.0, py + 432.0)
    L_R_full = (px + 186.0, base_y)
    M_L = (px + 128.0, base_y)
    M_P = (px + 240.0, py + 324.0)
    M_R = (pr - 10.0, base_y)
    sw_main, sw_sec = 6.2, 5.4
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.30)

    cid_sky, sky_def = _arch65_sky_clip(px, py, pr, base_y, L_L, L_P, L_R_full, M_L, M_P, M_R, halo=10.0)
    defs = (
        f'<clipPath id="{cid}">'
        f'<rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{ph:.2f}" rx="{corner_r:.1f}" ry="{corner_r:.1f}"/>'
        f"</clipPath>\n{sky_def}"
    )

    # Elevated moon & soaring single-fold glider taking full advantage of the tall rectangular upper sky
    moon = (
        f'<g clip-path="url(#{cid_sky})">'
        f'<circle cx="{px + pw * 0.40:.1f}" cy="{py + 210.0:.1f}" r="68.0" fill="{TAO_BLUE}"/>'
        f"</g>"
    )
    glider = paper_plane_outline(
        cx=px + 278.0,
        cy=py + 144.0,
        scale=1.95,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    p1_line = (
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    p2_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    pines = "\n".join([
        pine_tree(px + 58.0, base_y, 74.0, CREAM),
        pine_tree(px + 94.0, base_y, 48.0, CREAM),
    ])
    moose = moose_svg(px + 206.0, base_y, 64.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{glider}\n"
        f"{p1_line}\n{p2_line}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = (
        f'<rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{ph:.2f}" '
        f'rx="{corner_r:.1f}" ry="{corner_r:.1f}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}"/>'
    )
    vbar, vtext = _arch65_lockup_chrome(px, py, pw, ph)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# OPTIONS REGISTRY (BATCH 7 · TRACK 1 — OPTION 65 & 73 MASTERY: 109–116)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "109",
        "slug": "109-arch65-dual-facets",
        "name": "Arch 65 · Dual Facets",
        "sub": "Exact 65 arch & +90° Boostao + inset Tao Blue sunlit facets inside both peaks",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Arch",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Option 65's acclaimed tall arch silhouette and top-to-bottom Boostao lockup elevated with "
            "cleanly inset Tao Blue sunlit snow facets inside both peaks, a balanced full moon, "
            "single-fold glider, sparse spruces, and looking-up moose."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 109 (Arch 65 · Dual Facets).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Arche verticale 65 avec facettes enneigées Bleu Tao dans les deux sommets, lune équilibrée, avion pli unique, sapins, orignal + barre verticale + Boostao (+90°).\n"
            "Fichiers PDF vectoriels: 109-arch65-dual-facets-front.pdf & 109-arch65-dual-facets-back.pdf."
        ),
        "builder": art_109_arch65_dual_facets,
    },
    {
        "num": "110",
        "slug": "110-arch73-reworked-ridges",
        "name": "Arch 73 · Reworked Ridges",
        "sub": "Refined 3-layer Laurentian ridges inside 65's exact arch & +90° Boostao",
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
            "Nic's reworked Option 73 inside Option 65's exact arch and top-to-bottom Boostao: "
            "an airy Cream foreground Laurentian ridge outline, a sculpted Tao Blue mid ridge with "
            "razor-clean dark halo separation, a subtle back summit, Cream moon, single-fold glider, pines & moose."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 110 (Arch 73 · Reworked Ridges).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Arche verticale 65 abritant 3 crêtes laurentiennes superposées aérées, lune Crème, avion pli unique, sapins, orignal + barre verticale + Boostao (+90°).\n"
            "Fichiers PDF vectoriels: 110-arch73-reworked-ridges-front.pdf & 110-arch73-reworked-ridges-back.pdf."
        ),
        "builder": art_110_arch73_reworked_ridges,
    },
    {
        "num": "111",
        "slug": "111-arch65-hatched-peaks",
        "name": "Arch 65 · Hatched Peaks",
        "sub": "Exact 65 arch & +90° Boostao with clipped 45° Tao Blue architectural hatching",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Hatch",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Option 65's tall arch window and top-to-bottom Boostao enhanced with mathematically clipped "
            "45° Tao Blue architectural slope hatching across both sunlit flanks, balanced moon, "
            "single-fold glider, clean foreground pines, and looking-up moose."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 111 (Arch 65 · Hatched Peaks).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Arche verticale 65 avec hachures architecturales 45° Bleu Tao sur les versants, lune affinée, avion pli unique, sapins, orignal + barre verticale + Boostao (+90°).\n"
            "Fichiers PDF vectoriels: 111-arch65-hatched-peaks-front.pdf & 111-arch65-hatched-peaks-back.pdf."
        ),
        "builder": art_111_arch65_hatched_peaks,
    },
    {
        "num": "112",
        "slug": "112-arch65-snowcap-peaks",
        "name": "Arch 65 · Snowcap Peaks",
        "sub": "Exact 65 arch & +90° Boostao with Sépaq jagged Cream snowcaps + blue flanks",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Sépaq",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Mid-century Sépaq alpine heritage inside Option 65's exact arch and top-to-bottom Boostao: "
            "crisp jagged Cream snowcaps crowning both twin peaks above separated Tao Blue sunlit flanks, "
            "small winter sun, single-fold glider, sparse pines & moose."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 112 (Arch 65 · Snowcap Peaks).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Arche verticale 65 avec cimes enneigées dentelées Crème et versants Bleu Tao, petit soleil, avion pli unique, sapins, orignal + barre verticale + Boostao (+90°).\n"
            "Fichiers PDF vectoriels: 112-arch65-snowcap-peaks-front.pdf & 112-arch65-snowcap-peaks-back.pdf."
        ),
        "builder": art_112_arch65_snowcap_peaks,
    },
    {
        "num": "113",
        "slug": "113-arch65-crescent-night",
        "name": "Arch 65 · Crescent Night",
        "sub": "Exact 65 arch & +90° Boostao with Tao Blue crescent moon + 3 quiet night stars",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Night",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Nocturnal edition of Option 65's beloved arch and top-to-bottom Boostao: swapping the full "
            "disc for a true transparent Tao Blue crescent moon and three quiet Cream pinpoint stars high "
            "in the arch dome above twin crisp peaks, sparse pines, moose & single-fold glider."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 113 (Arch 65 · Crescent Night).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Arche verticale 65 nocturne (croissant de lune Bleu Tao, 3 étoiles fines, sommets épurés, avion pli unique, sapins, orignal) + barre verticale + Boostao (+90°).\n"
            "Fichiers PDF vectoriels: 113-arch65-crescent-night-front.pdf & 113-arch65-crescent-night-back.pdf."
        ),
        "builder": art_113_arch65_crescent_night,
    },
    {
        "num": "114",
        "slug": "114-arch65-wide-clearing",
        "name": "Arch 65 · Wide Clearing",
        "sub": "Wider arch clearing, asymmetric 3-peak alpine skyline, moon & +90° Boostao",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Wide",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "A slightly wider arch proportion opening generous breathing room around the central moose "
            "clearing, anchored by an asymmetric 3-peak Laurentian skyline, refined medium Tao Blue moon, "
            "single-fold glider, sparse flanking pines, and razor-even top-to-bottom Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 114 (Arch 65 · Wide Clearing).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (9.00\" × 11.20\"): Arche élargie offrant une vaste clairière autour de l'orignal, 3 sommets asymétriques, lune équilibrée, avion pli unique, sapins + barre verticale + Boostao (+90°).\n"
            "Fichiers PDF vectoriels: 114-arch65-wide-clearing-front.pdf & 114-arch65-wide-clearing-back.pdf."
        ),
        "builder": art_114_arch65_wide_clearing,
    },
    {
        "num": "115",
        "slug": "115-arch65-topo-contours",
        "name": "Arch 65 · Topo Contours",
        "sub": "Exact 65 arch & +90° Boostao with concentric Cream & Tao Blue topo curves",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Topo",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Cartographic Laurentian elevation inside Option 65's exact arch and top-to-bottom Boostao: "
            "crisp concentric topographic curves alternating Tao Blue and Cream cleanly inside both twin "
            "peaks above the open pine & moose clearing, small sun, and single-fold glider."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 115 (Arch 65 · Topo Contours).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Arche verticale 65 avec courbes de niveau topographiques Crème & Bleu Tao dans les sommets, petit soleil, avion pli unique, sapins, orignal + barre verticale + Boostao (+90°).\n"
            "Fichiers PDF vectoriels: 115-arch65-topo-contours-front.pdf & 115-arch65-topo-contours-back.pdf."
        ),
        "builder": art_115_arch65_topo_contours,
    },
    {
        "num": "116",
        "slug": "116-rect65-merrell-frame",
        "name": "Rect 65 · Merrell Frame",
        "sub": "Tall 12pt rounded rectangle window with 65's peaks, moon, moose & +90° Boostao",
        "batch": 7,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Rect",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Architectural Merrell-inspired frame swap of Option 65: trading the semi-circle dome for "
            "a crisp tall rectangle with soft 12pt rounded corners, preserving 65's iconic twin peaks, "
            "Tao Blue moon, single-fold glider, sparse pines, moose & razor-even top-to-bottom Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 116 (Rect 65 · Merrell Frame).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Cadre rectangulaire vertical aux coins arrondis (12pt) avec scène signature 65 (lune, avion pli unique, sommets, sapins, orignal) + barre verticale + Boostao (+90°).\n"
            "Fichiers PDF vectoriels: 116-rect65-merrell-frame-front.pdf & 116-rect65-merrell-frame-back.pdf."
        ),
        "builder": art_116_rect65_merrell_frame,
    },
]

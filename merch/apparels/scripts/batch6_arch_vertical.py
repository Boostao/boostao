#!/usr/bin/env python3
"""
Boostao Apparel Batch 6 — Arch & Vertical Window Collection (Options 67–74).

8 refined tall vertical window streetwear back designs + subtle raw Tao left-chest
front prints on stocked 50× Oversized 190 GSM Noir Tees (pure 2-ink Sunlit Cream
#F2EFE9 + Tao Blue #11AEED, zero gradients, zero fake cities/coords):

  • 67 — Arch 65 Refined (CAPS)         (Direct perfected fix of Option 65 + vertical BOOSTAO)
  • 68 — Arch Window (Lowercase)        (Perfected tall arch + tight-tracked vertical lowercase boostao)
  • 69 — Arch Window (Title Case)       (Asymmetric 3-peak Laurentian arch + vertical Title Case Boostao)
  • 70 — Merrell Night (Lowercase)      (Direct homage to Nic's Merrell tee: starry rect + snowcaps + boostao)
  • 71 — Arch Hatched Peaks             (Mug 27 45° Tao Blue architectural hatching + crescent + Boostao)
  • 72 — Chamfered Snowcap (CAPS)       (Mid-century Sépaq snowcap peaks in chamfered rect + vertical BOOSTAO)
  • 73 — Arch Layered Ridges            (Soft overlapping Laurentian Cream + Tao Blue ridges + boostao)
  • 74 — Tall Sky Horizon Portal        (Generous open sky rounded-rect portal + low peaks + Boostao)

All surgical critiques from Bruno & Nic applied:
  1. 100% clean pine-trunk / mountain separation (ZERO slopes crossing pine trunks or canopies).
  2. Refined medium-small full moons, suns & true transparent SVG crescent moons.
  3. Upgraded artful mountain signatures (multi-peak, snowcaps, 45° hatching, layered ridges).
  4. Single-fold origami paper planes (`show_keel=False` on EVERY `paper_plane_outline`).
  5. Optical vertical typography exploring lowercase `boostao`, Title Case `Boostao`, and `BOOSTAO`.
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
    pine_tree,
    svg_wrap,
    tao_filled,
)

_CLIP_SEQ = itertools.count(6000)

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
    """Mathematically clipped 45° parallel engraving hatch lines inside a convex region."""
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
    cut_dx: float = 0.42,
    cut_dy: float = -0.26,
    cut_r_ratio: float = 0.86,
) -> str:
    """True transparent two-arc SVG crescent moon (ZERO fake dark overlay circle!)."""
    r2 = r * cut_r_ratio
    ox = cx + r * cut_dx
    oy = cy + r * cut_dy
    d = math.hypot(ox - cx, oy - cy)
    a = (r * r - r2 * r2 + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, r * r - a * a))
    ux, uy = (ox - cx) / d, (oy - cy) / d
    mx, my = cx + a * ux, cy + a * uy
    # Two intersection points P1 and P2
    p1x, p1y = mx - h * uy, my + h * ux
    p2x, p2y = mx + h * uy, my - h * ux
    # Outer arc from P1 -> P2 going the long way (sweep=1, large-arc=1),
    # Inner arc from P2 -> P1 concave around cut center (sweep=0, large-arc=0).
    path_d = (
        f"M {p1x:.2f},{p1y:.2f} "
        f"A {r:.2f},{r:.2f} 0 1 1 {p2x:.2f},{p2y:.2f} "
        f"A {r2:.2f},{r2:.2f} 0 0 0 {p1x:.2f},{p1y:.2f} Z"
    )
    return f'<path d="{path_d}" fill="{fill}"/>'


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
        x = u**3 * p0[0] + 3 * u**2 * t * c1[0] + 3 * u * t**2 * c2[0] + t**3 * p1[0]
        y = u**3 * p0[1] + 3 * u**2 * t * c1[1] + 3 * u * t**2 * c2[1] + t**3 * p1[1]
        pts.append((x, y))
        if i > 0:
            cum.append(cum[-1] + math.hypot(x - pts[-2][0], y - pts[-2][1]))
    total = cum[-1]
    out: list[str] = []
    for k in range(n_dots):
        target = (k / max(1, n_dots - 1)) * total
        idx = 0
        while idx < samples and cum[idx + 1] < target:
            idx += 1
        seg = max(1e-6, cum[idx + 1] - cum[idx])
        frac = (target - cum[idx]) / seg
        dx = pts[idx][0] + frac * (pts[idx + 1][0] - pts[idx][0])
        dy = pts[idx][1] + frac * (pts[idx + 1][1] - pts[idx][1])
        out.append(f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="{radius:.2f}" fill="{fill}"/>')
    return "\n".join(out)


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


# ---------------------------------------------------------------------------
# Calibrated Vertical Typography Engine (rsvg-convert Pango/Cairo exact!)
# ---------------------------------------------------------------------------

# Empirically calibrated at font_size=100 against rsvg-convert (Outfit-ExtraBold):
#   (text, tracking_em) -> (ink_left_100, ink_w_100, asc_100)
_VERT_METRICS_100: dict[tuple[str, float], tuple[float, float, float]] = {
    ("BOOSTAO", -0.015): (6.0, 475.0, 73.0),
    ("BOOSTAO", 0.010): (6.0, 490.0, 73.0),
    ("Boostao", -0.020): (6.0, 368.0, 71.0),
    ("Boostao", -0.010): (6.0, 374.0, 71.0),
    ("boostao", -0.015): (5.0, 367.0, 73.0),
    ("boostao", -0.005): (5.0, 373.0, 73.0),
}


def _vertical_wordmark(
    text: str,
    left_x: float,
    panel_top: float,
    panel_bottom: float,
    fill: str,
    tracking_em: float,
) -> tuple[str, float]:
    """Vertical Outfit-ExtraBold wordmark rotated -90° (bottom-to-top), 100% flush with panel_top..panel_bottom."""
    ink_left_100, ink_w_100, asc_100 = _VERT_METRICS_100[(text, tracking_em)]
    target_h = panel_bottom - panel_top
    fs = round(100.0 * (target_h / ink_w_100), 2)
    ls = round(fs * tracking_em, 2)
    ink_left = ink_left_100 * (fs / 100.0)
    asc = asc_100 * (fs / 100.0)

    # After rotate(-90) around (tx, ty):
    #   local +x maps to screen -y (upward from panel_bottom to panel_top)
    #   local -y (ascenders) maps to screen -x (leftward from baseline tx to left_x)
    tx = left_x + asc
    ty = panel_bottom + ink_left
    svg = (
        f'<g transform="translate({tx:.2f},{ty:.2f}) rotate(-90)">'
        f'<text x="0" y="0" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
        f'letter-spacing="{ls:.2f}" fill="{fill}">{text}</text>'
        f"</g>"
    )
    return svg, left_x + asc


def _vertical_layout_x(
    W: float,
    pw: float,
    ph: float,
    text: str,
    tracking_em: float,
    bar_w: float = 12.0,
    gap_bar: float = 20.0,
    gap_text: float = 18.0,
) -> tuple[float, float | None, float]:
    """Compute optically centered (px, bar_x, text_left_x) for window + optional bar + vertical wordmark."""
    _, ink_w_100, asc_100 = _VERT_METRICS_100[(text, tracking_em)]
    fs = 100.0 * (ph / ink_w_100)
    word_w = asc_100 * (fs / 100.0)
    if bar_w > 0.0:
        total_w = pw + gap_bar + bar_w + gap_text + word_w
        px = round((W - total_w) / 2.0, 2)
        bar_x = round(px + pw + gap_bar, 2)
        text_x = round(bar_x + bar_w + gap_text, 2)
        return px, bar_x, text_x
    total_w = pw + gap_text + word_w
    px = round((W - total_w) / 2.0, 2)
    text_x = round(px + pw + gap_text, 2)
    return px, None, text_x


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


def _chamfer_rect_path(px: float, py: float, pw: float, ph: float, c: float = 36.0) -> str:
    pr = px + pw
    pb = py + ph
    return (
        f"M {px + c:.2f},{py:.2f} "
        f"L {pr - c:.2f},{py:.2f} "
        f"L {pr:.2f},{py + c:.2f} "
        f"L {pr:.2f},{pb - c:.2f} "
        f"L {pr - c:.2f},{pb:.2f} "
        f"L {px + c:.2f},{pb:.2f} "
        f"L {px:.2f},{pb - c:.2f} "
        f"L {px:.2f},{py + c:.2f} Z"
    )


def _rounded_rect_path(px: float, py: float, pw: float, ph: float, r: float = 64.0) -> str:
    pr = px + pw
    pb = py + ph
    return (
        f"M {px + r:.2f},{py:.2f} "
        f"L {pr - r:.2f},{py:.2f} "
        f"A {r:.2f},{r:.2f} 0 0 1 {pr:.2f},{py + r:.2f} "
        f"L {pr:.2f},{pb - r:.2f} "
        f"A {r:.2f},{r:.2f} 0 0 1 {pr - r:.2f},{pb:.2f} "
        f"L {px + r:.2f},{pb:.2f} "
        f"A {r:.2f},{r:.2f} 0 0 1 {px:.2f},{pb - r:.2f} "
        f"L {px:.2f},{py + r:.2f} "
        f"A {r:.2f},{r:.2f} 0 0 1 {px + r:.2f},{py:.2f} Z"
    )


# ---------------------------------------------------------------------------
# 67: ARCH 65 REFINED (CAPS) — Direct perfected fix of Option 65
# ---------------------------------------------------------------------------

def art_67_arch_65_refined_caps(variant: str) -> dict:
    """67 — Direct perfected fix of Option 65: clean pine clearance, refined moon, 3-peak alpine, single-fold glider, vertical BOOSTAO."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.4, 11.2
    W, H = bw * 72.0, bh * 72.0  # 604.8 x 806.4 pt
    pw, ph = 352.0, 744.0
    py = round((H - ph) / 2.0, 2)
    pb = py + ph
    px, bar_x, text_x = _vertical_layout_x(W, pw, ph, "BOOSTAO", -0.015, bar_w=12.0, gap_bar=20.0, gap_text=18.0)
    pr = px + pw
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b6-arch67-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>'

    # Clean midground valley floor strictly ABOVE all foreground pines (tallest pine top = pb - 84)
    # Center Hero Peak left leg lands cleanly in open corridor x = px+116 (strictly right of left pines [<=px+98] & left of moose [>=px+148]!)
    # Left & Right peak outer legs exit cleanly into arch sidewalls well above pines!
    floor_y = pb - 4.0
    # Hero center massif
    M_P = (px + 206.0, py + 310.0)
    M_L = (px + 112.0, floor_y - 98.0)  # Terminates cleanly onto foothills band ABOVE pines!
    # Wait: let's route M_L cleanly down to floor_y at px+116 (18pt clear of left pine at px+80/w=24 -> right edge px+98!)
    # AND M_R exits into right wall at y = pb - 160 (92pt ABOVE right pine top!)
    M_L = (px + 118.0, floor_y)
    M_R = (pr + 34.0, floor_y - 122.0)  # Slope crosses x=pr at y = pb - 149 (well above right pine!)
    # Inner ridge crest on hero peak (stops strictly above right pine x <= pr - 88)
    M_M = (px + 236.0, floor_y - 96.0)

    # Left secondary peak (occluded behind Hero Peak; left slope hits left arch wall at y = pb - 208!)
    L_L = (px - 22.0, floor_y - 186.0)
    L_P = (px + 94.0, py + 404.0)
    L_R_full = (px + 204.0, floor_y - 60.0)
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, 2.2)

    # Right secondary shoulder peak (emerging cleanly behind Hero Peak; exits right wall well above right pine!)
    R_L_full = (px + 226.0, floor_y - 110.0)
    R_P = (px + 298.0, py + 412.0)
    R_R = (pr + 28.0, floor_y - 184.0)
    I_MR = _intersect(R_L_full, R_P, M_P, M_R)
    R_start = _toward(I_MR, R_P, 2.2)

    # Crisp Tao Blue shaded facet strictly inside Hero Peak right flank with natural angled alpine shadow cut
    # Clipped strictly inside right arch inner wall (x <= pr - 11.0) & strictly above right pine & moose!
    cut_line = ((px, floor_y - 102.0), (pr, floor_y - 152.0))
    cut_l = _intersect(M_P, M_M, cut_line[0], cut_line[1])
    cut_r_raw = _intersect(M_P, M_R, cut_line[0], cut_line[1])
    # Inset strictly from M_P->M_M, M_P->M_R, bottom cut_line, AND right arch wall (pr - 11.0)!
    wall_x = pr - 11.0
    if cut_r_raw[0] > wall_x:
        # 4-point quad clipped cleanly at wall_x
        p_top_m = _offset(M_P, M_M, 9.5, side=-1)
        p_top_r = _offset(M_P, M_R, 9.5, side=+1)
        # Re-orient normals inward using centroid
        hero_facet_raw = _inset_triangle(M_P, cut_l, cut_r_raw, inset_ab=9.5, inset_bc=8.0, inset_ca=9.5)
        f_top, f_bl, f_br = hero_facet_raw
        if f_br[0] > wall_x:
            f_wall_top = _intersect(f_top, f_br, (wall_x, py), (wall_x, pb))
            f_wall_bot = _intersect(f_bl, f_br, (wall_x, py), (wall_x, pb))
            hero_facet_pts = [f_top, f_bl, f_wall_bot, f_wall_top]
        else:
            hero_facet_pts = hero_facet_raw
    else:
        hero_facet_pts = _inset_triangle(M_P, cut_l, cut_r_raw, inset_ab=9.5, inset_bc=8.0, inset_ca=9.5)

    # Refined medium-small Tao Blue full moon (r=46, generous dark sky all around!)
    moon = f'<circle cx="{px + 114.0:.1f}" cy="{py + 188.0:.1f}" r="46.0" fill="{TAO_BLUE}"/>'

    # Single-fold origami glider (show_keel=False!)
    glider = paper_plane_outline(
        cx=px + 258.0,
        cy=py + 174.0,
        scale=1.90,
        angle_deg=-20.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    # Crisp ridge crease inside Hero Peak stopping cleanly at cut_l (zero overlap with moose or pines)
    m_ridge = (
        f'<line x1="{M_P[0]:.2f}" y1="{M_P[1]:.2f}" x2="{cut_l[0]:.2f}" y2="{cut_l[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="4.4" stroke-linecap="round"/>'
    )
    # Clean crisp right shoulder line from M_P down to wall
    m_outline = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.8" stroke-linejoin="round" stroke-linecap="round"/>'
    )
    l_outline = (
        f'<polyline points="{L_L[0]:.2f},{L_L[1]:.2f} {L_P[0]:.2f},{L_P[1]:.2f} {L_stop[0]:.2f},{L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.2" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    r_outline = (
        f'<polyline points="{R_start[0]:.2f},{R_start[1]:.2f} {R_P[0]:.2f},{R_P[1]:.2f} {R_R[0]:.2f},{R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.0" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    facet = f'<polygon points="{_poly_str(hero_facet_pts)}" fill="{TAO_BLUE}"/>'

    pines = "\n".join([
        pine_tree(px + 44.0, floor_y, 74.0, CREAM),
        pine_tree(px + 82.0, floor_y, 50.0, CREAM),
        pine_tree(pr - 46.0, floor_y, 68.0, CREAM),
    ])
    moose = moose_svg(px + 164.0, floor_y, 58.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{glider}\n{facet}\n{l_outline}\n{r_outline}\n{m_ridge}\n{m_outline}\n{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar = (
        f'<rect x="{bar_x:.2f}" y="{py:.2f}" width="12.00" height="{ph:.2f}" '
        f'rx="6.00" fill="{TAO_BLUE}"/>'
    )
    vtext, _ = _vertical_wordmark("BOOSTAO", text_x, py, pb, CREAM, -0.015)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 68: ARCH WINDOW LOWERCASE — Tight-tracked vertical lowercase `boostao`
# ---------------------------------------------------------------------------

def art_68_arch_window_lowercase(variant: str) -> dict:
    """68 — Perfected tall arch window + refined moon + occluded peaks + moose + single-fold glider + bold lowercase boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.6, 11.2
    W, H = bw * 72.0, bh * 72.0  # 619.2 x 806.4 pt
    pw, ph = 342.0, 744.0
    py = round((H - ph) / 2.0, 2)
    pb = py + ph
    px, bar_x, text_x = _vertical_layout_x(W, pw, ph, "boostao", -0.005, bar_w=12.0, gap_bar=18.0, gap_text=18.0)
    pr = px + pw
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b6-arch68-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>'

    floor_y = pb - 4.0

    # Clean elevated 3-peak alpine massif with uniform dark separation above foreground valley
    # Mountain silhouette rests cleanly on an alpine saddle line at y_base = floor_y - 102 (18pt+ clear of tallest pine!)
    y_mtn = floor_y - 104.0

    # Center Hero Peak
    M_L = (px + 72.0, y_mtn)
    M_P = (px + 186.0, py + 318.0)
    M_R = (px + 306.0, y_mtn)
    M_M = (px + 206.0, y_mtn)

    # Left Peak (occluded behind M)
    L_L = (px - 24.0, y_mtn)
    L_P = (px + 68.0, py + 412.0)
    L_R_full = (px + 162.0, y_mtn)
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, 2.2)

    # Right Peak (occluded behind M)
    R_L_full = (px + 224.0, y_mtn)
    R_P = (px + 288.0, py + 422.0)
    R_R = (pr + 26.0, y_mtn)
    I_MR = _intersect(R_L_full, R_P, M_P, M_R)
    R_start = _toward(I_MR, R_P, 2.2)

    # Sunlit Tao Blue faceted right flanks (exact uniform inset from every Cream stroke!)
    facet_m = _inset_triangle(M_P, M_M, M_R, 9.0, 7.5, 9.0)
    facet_r = _inset_triangle(R_P, (px + 296.0, y_mtn), R_R, 8.0, 7.5, 8.0)

    moon = f'<circle cx="{px + 108.0:.1f}" cy="{py + 182.0:.1f}" r="42.0" fill="{TAO_BLUE}"/>'
    glider = paper_plane_outline(
        cx=px + 248.0,
        cy=py + 168.0,
        scale=1.88,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    # Subtle alpine treeline horizon framing the mountain base cleanly above the foreground pines
    mtn_base_rule = (
        f'<line x1="{px:.2f}" y1="{y_mtn:.2f}" x2="{pr:.2f}" y2="{y_mtn:.2f}" '
        f'stroke="{CREAM}" stroke-width="3.6"/>'
    )
    l_line = (
        f'<polyline points="{L_L[0]:.2f},{L_L[1]:.2f} {L_P[0]:.2f},{L_P[1]:.2f} {L_stop[0]:.2f},{L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.2" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    r_line = (
        f'<polyline points="{R_start[0]:.2f},{R_start[1]:.2f} {R_P[0]:.2f},{R_P[1]:.2f} {R_R[0]:.2f},{R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.0" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    m_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.8" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    m_ridge = (
        f'<line x1="{M_P[0]:.2f}" y1="{M_P[1]:.2f}" x2="{M_M[0]:.2f}" y2="{M_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="4.2" stroke-linecap="butt"/>'
    )

    pines = "\n".join([
        pine_tree(px + 45.0, floor_y, 74.0, CREAM),
        pine_tree(px + 84.0, floor_y, 50.0, CREAM),
        pine_tree(pr - 46.0, floor_y, 68.0, CREAM),
    ])
    moose = moose_svg(px + 150.0, floor_y, 58.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{glider}\n"
        f'<polygon points="{_poly_str(facet_m)}" fill="{TAO_BLUE}"/>\n'
        f'<polygon points="{_poly_str(facet_r)}" fill="{TAO_BLUE}"/>\n'
        f"{l_line}\n{r_line}\n{m_ridge}\n{m_line}\n{mtn_base_rule}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar = (
        f'<rect x="{bar_x:.2f}" y="{py:.2f}" width="12.00" height="{ph:.2f}" '
        f'rx="6.00" fill="{TAO_BLUE}"/>'
    )
    vtext, _ = _vertical_wordmark("boostao", text_x, py, pb, CREAM, -0.005)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 69: ARCH WINDOW TITLE CASE — Asymmetric 3-peak Laurentian range + Boostao
# ---------------------------------------------------------------------------

def art_69_arch_window_titlecase(variant: str) -> dict:
    """69 — Tall arch window with asymmetric 3-peak Laurentian range, smaller moon, clean sparse pines, moose, single-fold glider & vertical Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.6, 11.2
    W, H = bw * 72.0, bh * 72.0  # 619.2 x 806.4 pt
    pw, ph = 344.0, 744.0
    py = round((H - ph) / 2.0, 2)
    pb = py + ph
    px, bar_x, text_x = _vertical_layout_x(W, pw, ph, "Boostao", -0.010, bar_w=10.5, gap_bar=18.0, gap_text=18.0)
    pr = px + pw
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b6-arch69-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>'

    floor_y = pb - 4.0
    y_mtn = floor_y - 104.0

    # Asymmetric 3-peak cascade descending left-to-right (Hero on left, mid pinnacle center-right, low spur far-right!)
    # 1) Dominant Left-of-Center Hero Massif (foreground)
    H_L = (px - 22.0, y_mtn)
    H_P = (px + 124.0, py + 306.0)
    H_R = (px + 258.0, y_mtn)
    H_M = (px + 148.0, y_mtn)

    # 2) Secondary Mid-Right Peak (occluded behind Hero)
    S_L_full = (px + 146.0, y_mtn)
    S_P = (px + 242.0, py + 382.0)
    S_R = (px + 332.0, y_mtn)
    S_M = (px + 256.0, y_mtn)
    I_HS = _intersect(S_L_full, S_P, H_P, H_R)
    S_start = _toward(I_HS, S_P, 2.2)

    # 3) Third Far-Right Spur Peak (occluded behind Secondary)
    T_L_full = (px + 254.0, y_mtn)
    T_P = (px + 312.0, py + 452.0)
    T_R = (pr + 36.0, y_mtn)
    I_ST = _intersect(T_L_full, T_P, S_P, S_R)
    T_start = _toward(I_ST, T_P, 2.2)

    # Facets strictly inside each peak's right flank (clean uniform inset!)
    facet_h = _inset_triangle(H_P, H_M, H_R, 9.5, 7.5, 9.5)
    facet_s = _inset_triangle(S_P, S_M, S_R, 8.5, 7.5, 8.5)

    # Smaller moon in upper-right sky + single-fold glider soaring toward it from upper-left!
    moon = f'<circle cx="{px + 248.0:.1f}" cy="{py + 170.0:.1f}" r="36.0" fill="{TAO_BLUE}"/>'
    glider = paper_plane_outline(
        cx=px + 108.0,
        cy=py + 216.0,
        scale=1.85,
        angle_deg=-16.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    mtn_base = (
        f'<line x1="{px:.2f}" y1="{y_mtn:.2f}" x2="{pr:.2f}" y2="{y_mtn:.2f}" '
        f'stroke="{CREAM}" stroke-width="3.6"/>'
    )
    t_line = (
        f'<polyline points="{T_start[0]:.2f},{T_start[1]:.2f} {T_P[0]:.2f},{T_P[1]:.2f} {T_R[0]:.2f},{T_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="4.8" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    s_line = (
        f'<polyline points="{S_start[0]:.2f},{S_start[1]:.2f} {S_P[0]:.2f},{S_P[1]:.2f} {S_R[0]:.2f},{S_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.2" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    s_ridge = (
        f'<line x1="{S_P[0]:.2f}" y1="{S_P[1]:.2f}" x2="{S_M[0]:.2f}" y2="{S_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="3.8" stroke-linecap="butt"/>'
    )
    h_line = (
        f'<polyline points="{H_L[0]:.2f},{H_L[1]:.2f} {H_P[0]:.2f},{H_P[1]:.2f} {H_R[0]:.2f},{H_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.8" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    h_ridge = (
        f'<line x1="{H_P[0]:.2f}" y1="{H_P[1]:.2f}" x2="{H_M[0]:.2f}" y2="{H_M[1]:.2f}" '
        f'stroke="{CREAM}" stroke-width="4.4" stroke-linecap="butt"/>'
    )

    pines = "\n".join([
        pine_tree(px + 46.0, floor_y, 74.0, CREAM),
        pine_tree(pr - 84.0, floor_y, 48.0, CREAM),
        pine_tree(pr - 46.0, floor_y, 74.0, CREAM),
    ])
    moose = moose_svg(px + 132.0, floor_y, 60.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{glider}\n"
        f'<polygon points="{_poly_str(facet_h)}" fill="{TAO_BLUE}"/>\n'
        f'<polygon points="{_poly_str(facet_s)}" fill="{TAO_BLUE}"/>\n'
        f"{t_line}\n{s_ridge}\n{s_line}\n{h_ridge}\n{h_line}\n{mtn_base}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar = (
        f'<rect x="{bar_x:.2f}" y="{py:.2f}" width="10.50" height="{ph:.2f}" '
        f'rx="5.25" fill="{TAO_BLUE}"/>'
    )
    vtext, _ = _vertical_wordmark("Boostao", text_x, py, pb, CREAM, -0.010)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 70: MERRELL NIGHT LOWERCASE — Direct homage to Nic's Merrell tee photo
# ---------------------------------------------------------------------------

def art_70_merrell_night_lowercase(variant: str) -> dict:
    """70 — Direct homage to Nic's Merrell photo: tall Cream rect, starry night sky, smaller moon, snowcap peaks, clean foreground pine pair, moose & vertical lowercase boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.4, 11.2
    W, H = bw * 72.0, bh * 72.0  # 604.8 x 806.4 pt
    pw, ph = 334.0, 744.0
    py = round((H - ph) / 2.0, 2)
    pb = py + ph
    # Direct Merrell spacing: crisp negative space between rectangle and bold vertical lowercase `boostao`
    px, _, text_x = _vertical_layout_x(W, pw, ph, "boostao", -0.005, bar_w=0.0, gap_bar=0.0, gap_text=24.0)
    pr = px + pw
    sw = 6.4

    cid = f"b6-merrell70-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{ph:.2f}"/></clipPath>'

    floor_y = pb - 4.0

    # 1) Upper starry midnight sky (generous dark space with crisp screenprint-safe Cream & Tao Blue star dots)
    moon = (
        f'<circle cx="{px + 86.0:.1f}" cy="{py + 88.0:.1f}" r="40.0" fill="{CREAM}"/>'
    )
    # 11 clean screenprint-safe stars (r = 3.2..5.2 pt) scattered cleanly in upper sky above mountains
    stars_spec = [
        (px + 178, py + 52, 4.4, TAO_BLUE),
        (px + 266, py + 64, 5.0, CREAM),
        (px + 224, py + 112, 3.6, CREAM),
        (px + 294, py + 132, 4.4, TAO_BLUE),
        (px + 162, py + 152, 3.8, CREAM),
        (px + 54, py + 186, 4.2, TAO_BLUE),
        (px + 244, py + 194, 4.8, TAO_BLUE),
        (px + 134, py + 224, 3.4, CREAM),
        (px + 296, py + 232, 3.8, CREAM),
        (px + 64, py + 264, 3.6, CREAM),
        (px + 196, py + 258, 4.2, TAO_BLUE),
    ]
    stars = "\n".join(
        f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="{sc}"/>'
        for sx, sy, sr, sc in stars_spec
    )

    # 2) Bold Merrell-inspired dual snowcap alpine peaks in the middle band (strictly above foreground pines!)
    # Left Hero Peak apex=(px+128, py+296), Right Peak apex=(px+250, py+366)
    # Mountain ridge exits cleanly into left wall at y=py+426 and right wall at y=py+454
    # Tallest foreground pines reach y = pb - 160 = py + 584 -> 130pt+ pure clearance!
    p1_l = (px - 16.0, py + 432.0)
    p1_a = (px + 128.0, py + 296.0)
    p1_s = (px + 218.0, py + 394.0)  # Exact saddle meeting right peak
    p2_a = (px + 250.0, py + 362.0)
    p2_r = (pr + 16.0, py + 452.0)

    # Bold Cream jagged snowcap crowns computed strictly along the exact mountain slope rays!
    def _ray(a: tuple[float, float], b: tuple[float, float], t: float) -> tuple[float, float]:
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    c1_l = _ray(p1_a, p1_l, 0.36)
    c1_r = _ray(p1_a, p1_s, 0.48)
    cap1 = _poly_str([
        p1_a,
        c1_l,
        (p1_a[0] - 24.0, c1_l[1] + 18.0),
        (p1_a[0] - 4.0, c1_l[1] - 2.0),
        (p1_a[0] + 18.0, c1_r[1] + 20.0),
        c1_r,
    ])
    c2_l = _ray(p2_a, p1_s, 0.72)
    c2_r = _ray(p2_a, p2_r, 0.38)
    cap2 = _poly_str([
        p2_a,
        c2_l,
        (p2_a[0] - 8.0, c2_l[1] + 16.0),
        (p2_a[0] + 12.0, c2_r[1] - 2.0),
        c2_r,
    ])

    # Crisp Tao Blue shaded mountain flank polygons cleanly BELOW snowcaps and ABOVE treeline (y <= py + 514)
    y_mtn_floor = py + 516.0
    mtn_outline = (
        f'<polyline points="{p1_l[0]:.1f},{p1_l[1]:.1f} {p1_a[0]:.1f},{p1_a[1]:.1f} '
        f'{p1_s[0]:.1f},{p1_s[1]:.1f} {p2_a[0]:.1f},{p2_a[1]:.1f} {p2_r[0]:.1f},{p2_r[1]:.1f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.8" stroke-linejoin="round"/>'
    )
    # Sculpted Tao Blue ridge accents descending from below each snowcap
    ridge_accent_1 = (
        f'<polygon points="{p1_a[0] + 18:.1f},{p1_a[1] + 78:.1f} '
        f'{p1_a[0] + 54:.1f},{p1_a[1] + 58:.1f} '
        f'{p1_s[0] - 12:.1f},{p1_s[1] + 10:.1f} '
        f'{p1_a[0] + 32:.1f},{y_mtn_floor - 18:.1f}" fill="{TAO_BLUE}"/>'
    )
    ridge_accent_2 = (
        f'<polygon points="{p2_a[0] + 12:.1f},{p2_a[1] + 44:.1f} '
        f'{p2_a[0] + 44:.1f},{p2_a[1] + 56:.1f} '
        f'{pr - 10:.1f},{p2_r[1] + 6:.1f} '
        f'{p2_a[0] + 30:.1f},{y_mtn_floor - 14:.1f}" fill="{TAO_BLUE}"/>'
    )
    # Expressive Merrell-style angular ridge crease strokes in Cream
    ridge_creases = (
        f'<polyline points="{p1_a[0] - 24:.1f},{p1_a[1] + 74:.1f} {p1_a[0] - 58:.1f},{y_mtn_floor - 28:.1f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="4.2" stroke-linecap="round"/>\n'
        f'<polyline points="{p1_a[0] + 2:.1f},{p1_a[1] + 64:.1f} {p1_a[0] + 16:.1f},{y_mtn_floor - 14:.1f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="4.2" stroke-linecap="round"/>'
    )

    # 3) Cleanly separated foreground valley with paired Laurentian pines + proud central moose!
    # Gentle rolling Tao Blue distant valley contour cleanly ABOVE pine tips (y = py + 558 -> 30pt clear of pines & 42pt below mountain ridges!)
    hills = (
        f'<path d="M {px:.1f},{py + 566:.1f} Q {px + pw * 0.28:.1f},{py + 544:.1f} {px + pw * 0.50:.1f},{py + 564:.1f} '
        f'Q {px + pw * 0.72:.1f},{py + 584:.1f} {pr:.1f},{py + 558:.1f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="4.4" stroke-linecap="round"/>'
    )
    # Pines grounded cleanly on floor_y with generous dark margin from walls & ZERO line crossings!
    pines = "\n".join([
        pine_tree(px + 58.0, floor_y, 114.0, CREAM),
        pine_tree(pr - 58.0, floor_y, 114.0, CREAM),
    ])
    moose = moose_svg(px + 124.0, floor_y, 82.0, CREAM, looking_up=False)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{stars}\n"
        f"{ridge_accent_1}\n{ridge_accent_2}\n"
        f'<polygon points="{cap1}" fill="{CREAM}"/>\n'
        f'<polygon points="{cap2}" fill="{CREAM}"/>\n'
        f"{mtn_outline}\n{ridge_creases}\n"
        f"{hills}\n{pines}\n{moose}\n"
        f"</g>"
    )
    frame = (
        f'<rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{ph:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>'
    )
    vtext, _ = _vertical_wordmark("boostao", text_x, py, pb, CREAM, -0.005)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 71: ARCH HATCHED PEAKS — Mug 27 45° Tao Blue architectural hatching crossover
# ---------------------------------------------------------------------------

def art_71_arch_hatched_peaks(variant: str) -> dict:
    """71 — Tall arch window with mathematically clipped 45° Tao Blue slope hatching, crisp crescent moon, sparse pines, moose, single-fold glider & vertical Boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.6, 11.2
    W, H = bw * 72.0, bh * 72.0  # 619.2 x 806.4 pt
    pw, ph = 344.0, 744.0
    py = round((H - ph) / 2.0, 2)
    pb = py + ph
    px, bar_x, text_x = _vertical_layout_x(W, pw, ph, "Boostao", -0.010, bar_w=10.5, gap_bar=18.0, gap_text=18.0)
    pr = px + pw
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b6-arch71-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>'

    floor_y = pb - 4.0
    y_mtn = floor_y - 104.0

    # 3-peak analytically occluded alpine massif sitting cleanly on y_mtn (18pt+ above tallest foreground pine!)
    # Notice L_M (px+54) is strictly LEFT of M_L (px+94), giving a crisp 40pt sunlit right flank on the left peak!
    M_L = (px + 94.0, y_mtn)
    M_P = (px + 188.0, py + 312.0)
    M_R = (px + 302.0, y_mtn)
    M_M = (px + 206.0, y_mtn)

    L_L = (px - 22.0, y_mtn)
    L_P = (px + 48.0, py + 408.0)
    L_R_full = (px + 150.0, y_mtn)
    L_M = (px + 54.0, y_mtn)
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, 2.2)

    R_L_full = (px + 224.0, y_mtn)
    R_P = (px + 288.0, py + 414.0)
    R_R = (pr + 28.0, y_mtn)
    R_M = (px + 294.0, y_mtn)
    I_MR = _intersect(R_L_full, R_P, M_P, M_R)
    R_start = _toward(I_MR, R_P, 2.2)

    # Mathematically clipped 45° parallel Tao Blue architectural hatching (Mug 27 crossover!)
    h_inset = 10.5
    h_base = 9.0
    hatch_m = _hatch_convex_45(
        edge_constraints=[(M_P, M_M, h_inset), (M_P, M_R, h_inset), (M_M, M_R, h_base)],
        interior_pt=((M_P[0] + M_M[0] + M_R[0]) / 3.0, (M_P[1] + M_M[1] + M_R[1]) / 3.0),
        c_min=M_P[0] + M_P[1],
        c_max=M_R[0] + y_mtn,
        spacing=13.0,
        stroke_col=TAO_BLUE,
        stroke_w=4.2,
    )
    hatch_r = _hatch_convex_45(
        edge_constraints=[(R_P, R_M, h_inset), (R_P, R_R, h_inset), (R_M, R_R, h_base), ((pr, py), (pr, pb), 8.5)],
        interior_pt=((R_P[0] + R_M[0] + pr) / 3.0, (R_P[1] + y_mtn * 2.0) / 3.0),
        c_min=R_P[0] + R_P[1],
        c_max=pr + y_mtn,
        spacing=13.0,
        stroke_col=TAO_BLUE,
        stroke_w=4.2,
    )
    # Left peak sunlit right flank strictly inside quad (L_P, L_M, M_L, I_LM)
    l_in = (0.5 * (L_M[0] + M_L[0]), y_mtn - 38.0)
    hatch_l = _hatch_convex_45(
        edge_constraints=[
            (L_P, L_M, h_inset),
            (L_P, L_R_full, h_inset),
            (M_L, M_P, h_inset),
            (L_M, M_L, h_base),
        ],
        interior_pt=l_in,
        c_min=L_P[0] + L_P[1],
        c_max=M_L[0] + y_mtn,
        spacing=13.0,
        stroke_col=TAO_BLUE,
        stroke_w=4.2,
    )

    # Crisp true transparent SVG crescent moon + single-fold glider
    crescent = _crescent_moon(px + 114.0, py + 178.0, 40.0, TAO_BLUE, cut_dx=0.42, cut_dy=-0.24, cut_r_ratio=0.84)
    glider = paper_plane_outline(
        cx=px + 252.0,
        cy=py + 164.0,
        scale=1.88,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    mtn_base = (
        f'<line x1="{px:.2f}" y1="{y_mtn:.2f}" x2="{pr:.2f}" y2="{y_mtn:.2f}" '
        f'stroke="{CREAM}" stroke-width="3.6"/>'
    )
    l_line = (
        f'<polyline points="{L_L[0]:.2f},{L_L[1]:.2f} {L_P[0]:.2f},{L_P[1]:.2f} {L_stop[0]:.2f},{L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.2" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    l_ridge = f'<line x1="{L_P[0]:.2f}" y1="{L_P[1]:.2f}" x2="{L_M[0]:.2f}" y2="{L_M[1]:.2f}" stroke="{CREAM}" stroke-width="4.0"/>'
    r_line = (
        f'<polyline points="{R_start[0]:.2f},{R_start[1]:.2f} {R_P[0]:.2f},{R_P[1]:.2f} {R_R[0]:.2f},{R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.2" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    r_ridge = f'<line x1="{R_P[0]:.2f}" y1="{R_P[1]:.2f}" x2="{R_M[0]:.2f}" y2="{R_M[1]:.2f}" stroke="{CREAM}" stroke-width="4.0"/>'
    m_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.8" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    m_ridge = f'<line x1="{M_P[0]:.2f}" y1="{M_P[1]:.2f}" x2="{M_M[0]:.2f}" y2="{M_M[1]:.2f}" stroke="{CREAM}" stroke-width="4.4"/>'

    pines = "\n".join([
        pine_tree(px + 45.0, floor_y, 74.0, CREAM),
        pine_tree(px + 84.0, floor_y, 50.0, CREAM),
        pine_tree(pr - 46.0, floor_y, 68.0, CREAM),
    ])
    moose = moose_svg(px + 152.0, floor_y, 58.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{crescent}\n{glider}\n"
        f"{hatch_l}\n{hatch_m}\n{hatch_r}\n"
        f"{l_ridge}\n{l_line}\n{r_ridge}\n{r_line}\n{m_ridge}\n{m_line}\n{mtn_base}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar = (
        f'<rect x="{bar_x:.2f}" y="{py:.2f}" width="10.50" height="{ph:.2f}" '
        f'rx="5.25" fill="{TAO_BLUE}"/>'
    )
    vtext, _ = _vertical_wordmark("Boostao", text_x, py, pb, CREAM, -0.010)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 72: CHAMFERED SNOWCAP VERTICAL — Mid-century Sépaq snowcap peaks + BOOSTAO
# ---------------------------------------------------------------------------

def art_72_rect_snowcap_vertical(variant: str) -> dict:
    """72 — Chamfered tall vertical rectangle with mid-century Sépaq jagged Cream snowcaps + Tao Blue sunlit flanks, crisp small sun, moose in open clearing & vertical BOOSTAO."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.4, 11.2
    W, H = bw * 72.0, bh * 72.0  # 604.8 x 806.4 pt
    pw, ph = 352.0, 744.0
    py = round((H - ph) / 2.0, 2)
    pb = py + ph
    px, bar_x, text_x = _vertical_layout_x(W, pw, ph, "BOOSTAO", -0.015, bar_w=12.0, gap_bar=20.0, gap_text=18.0)
    pr = px + pw
    sw = 6.2

    cp = _chamfer_rect_path(px, py, pw, ph, c=38.0)
    cid = f"b6-chamfer72-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{cp}"/></clipPath>'

    floor_y = pb - 4.0
    y_mtn = floor_y - 116.0  # Generous open foreground clearing for moose & flanking pines!

    # Crisp small mid-century Sépaq sun in upper-left sky
    sun = f'<circle cx="{px + 104.0:.1f}" cy="{py + 136.0:.1f}" r="38.0" fill="{TAO_BLUE}"/>'

    # 3 bold mid-century Sépaq snowcap peaks resting cleanly on y_mtn
    # Center Hero Massif
    M_L = (px + 54.0, y_mtn)
    M_P = (px + 180.0, py + 258.0)
    M_R = (px + 312.0, y_mtn)

    # Left Peak (occluded behind M)
    L_L = (px - 24.0, y_mtn)
    L_P = (px + 66.0, py + 368.0)
    L_R_full = (px + 162.0, y_mtn)
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, 2.2)

    # Right Peak (occluded behind M)
    R_L_full = (px + 226.0, y_mtn)
    R_P = (px + 294.0, py + 378.0)
    R_R = (pr + 34.0, y_mtn)
    I_MR = _intersect(R_L_full, R_P, M_P, M_R)
    R_start = _toward(I_MR, R_P, 2.2)

    # Jagged Sépaq Cream snowcaps calculated right along each peak's exact slope rays!
    def _slope_pt(apex: tuple[float, float], base: tuple[float, float], t: float) -> tuple[float, float]:
        return (apex[0] + (base[0] - apex[0]) * t, apex[1] + (base[1] - apex[1]) * t)

    # Center Hero snowcap (top ~34% of peak)
    mc_l = _slope_pt(M_P, M_L, 0.34)
    mc_r = _slope_pt(M_P, M_R, 0.34)
    mc_poly = [
        M_P,
        mc_l,
        (M_P[0] - 20.0, mc_l[1] + 22.0),
        (M_P[0] - 2.0, mc_l[1] - 4.0),
        (M_P[0] + 18.0, mc_r[1] + 24.0),
        mc_r,
    ]
    # Left snowcap (top ~32%)
    lc_l = _slope_pt(L_P, L_L, 0.32)
    lc_r = _slope_pt(L_P, L_R_full, 0.32)
    lc_poly = [
        L_P,
        lc_l,
        (L_P[0] - 8.0, lc_l[1] + 16.0),
        (L_P[0] + 8.0, lc_l[1] + 2.0),
        lc_r,
    ]
    # Right snowcap (top ~32%)
    rc_l = _slope_pt(R_P, R_L_full, 0.32)
    rc_r = _slope_pt(R_P, R_R, 0.32)
    rc_poly = [
        R_P,
        rc_l,
        (R_P[0] - 6.0, rc_l[1] + 14.0),
        (R_P[0] + 12.0, rc_r[1] + 2.0),
        rc_r,
    ]

    # Tao Blue sunlit right flank polygons strictly BELOW the jagged snowcap with crisp 11pt dark channel!
    m_flank_top = (M_P[0] + 18.0, mc_r[1] + 38.0)
    m_flank_r_top = _slope_pt(M_P, M_R, 0.42)
    m_flank = [
        m_flank_top,
        (m_flank_r_top[0] - 8.0, m_flank_r_top[1] + 5.0),
        (M_R[0] - 14.0, y_mtn - 9.0),
        (M_P[0] + 32.0, y_mtn - 9.0),
    ]
    r_flank_r_top = _slope_pt(R_P, R_R, 0.44)
    r_flank = [
        (R_P[0] + 10.0, rc_r[1] + 22.0),
        (r_flank_r_top[0] - 6.0, r_flank_r_top[1] + 6.0),
        (pr - 8.0, y_mtn - 9.0),
        (R_P[0] + 16.0, y_mtn - 9.0),
    ]

    # Clean architectural outlines
    mtn_base = (
        f'<line x1="{px:.2f}" y1="{y_mtn:.2f}" x2="{pr:.2f}" y2="{y_mtn:.2f}" '
        f'stroke="{CREAM}" stroke-width="4.2"/>'
    )
    l_line = (
        f'<polyline points="{L_L[0]:.2f},{L_L[1]:.2f} {L_P[0]:.2f},{L_P[1]:.2f} {L_stop[0]:.2f},{L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.2" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    r_line = (
        f'<polyline points="{R_start[0]:.2f},{R_start[1]:.2f} {R_P[0]:.2f},{R_P[1]:.2f} {R_R[0]:.2f},{R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.2" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    m_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="6.0" stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    # Wide open clearing below y_mtn: 1+1 balanced spruces cleanly inside chamfered corners + proud standing moose!
    pines = "\n".join([
        pine_tree(px + 68.0, floor_y, 78.0, CREAM),
        pine_tree(pr - 68.0, floor_y, 78.0, CREAM),
    ])
    moose = moose_svg(px + 138.0, floor_y, 70.0, CREAM, looking_up=False)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{sun}\n"
        f'<polygon points="{_poly_str(m_flank)}" fill="{TAO_BLUE}"/>\n'
        f'<polygon points="{_poly_str(r_flank)}" fill="{TAO_BLUE}"/>\n'
        f'<polygon points="{_poly_str(lc_poly)}" fill="{CREAM}"/>\n'
        f'<polygon points="{_poly_str(rc_poly)}" fill="{CREAM}"/>\n'
        f'<polygon points="{_poly_str(mc_poly)}" fill="{CREAM}"/>\n'
        f"{l_line}\n{r_line}\n{m_line}\n{mtn_base}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{cp}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>'
    vbar = (
        f'<rect x="{bar_x:.2f}" y="{py:.2f}" width="12.00" height="{ph:.2f}" '
        f'rx="6.00" fill="{TAO_BLUE}"/>'
    )
    vtext, _ = _vertical_wordmark("BOOSTAO", text_x, py, pb, CREAM, -0.015)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 73: ARCH LAYERED RIDGES — Overlapping Cream + taller Tao Blue Laurentian ridges
# ---------------------------------------------------------------------------

def art_73_arch_layered_ridges(variant: str) -> dict:
    """73 — Tall arch window with soft overlapping layered Laurentian mountain ridges (Cream foreground + taller Tao Blue back ridge with crisp separation gap!), small moon, pines, moose, glider & lowercase boostao."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.6, 11.2
    W, H = bw * 72.0, bh * 72.0  # 619.2 x 806.4 pt
    pw, ph = 342.0, 744.0
    py = round((H - ph) / 2.0, 2)
    pb = py + ph
    px, bar_x, text_x = _vertical_layout_x(W, pw, ph, "boostao", -0.005, bar_w=11.0, gap_bar=18.0, gap_text=18.0)
    pr = px + pw
    sw = 6.0

    ap = _arch_path(px, py, pw, ph)
    cid = f"b6-arch73-{next(_CLIP_SEQ)}"
    cid_back_ridge = f"b6-ridge73-clip-{next(_CLIP_SEQ)}"

    floor_y = pb - 4.0
    y_val = floor_y - 102.0  # Clean valley floor strictly above pines & moose!

    # Foreground Cream soft Laurentian rolling massif curve (y around py+445..525)
    # Using smooth cubic Beziers for authentic soft-domed Laurentian Shield ridges!
    fg_y0 = py + 474.0
    fg_curve = (
        f"M {px - 10:.1f},{fg_y0:.1f} "
        f"C {px + 48:.1f},{py + 412:.1f} {px + 108:.1f},{py + 416:.1f} {px + 162:.1f},{py + 468:.1f} "
        f"C {px + 214:.1f},{py + 516:.1f} {px + 276:.1f},{py + 448:.1f} {pr + 10:.1f},{py + 486:.1f}"
    )
    fg_fill_path = f"{fg_curve} L {pr + 10:.1f},{y_val:.1f} L {px - 10:.1f},{y_val:.1f} Z"

    # ClipPath for the TALLER TAO_BLUE back ridge: strictly ABOVE (fg_curve shifted upward by 14pt!)
    # Guarantees a razor-clean 14pt dark-fabric separation channel between back & front ridges!
    gap = 14.0
    sky_above_fg = (
        f"M {px - 10:.1f},{py - 10:.1f} L {pr + 10:.1f},{py - 10:.1f} "
        f"L {pr + 10:.1f},{py + 486 - gap:.1f} "
        f"C {px + 276:.1f},{py + 448 - gap:.1f} {px + 214:.1f},{py + 516 - gap:.1f} {px + 162:.1f},{py + 468 - gap:.1f} "
        f"C {px + 108:.1f},{py + 416 - gap:.1f} {px + 48:.1f},{py + 412 - gap:.1f} {px - 10:.1f},{fg_y0 - gap:.1f} Z"
    )
    defs = (
        f'<clipPath id="{cid}"><path d="{ap}"/></clipPath>\n'
        f'<clipPath id="{cid_back_ridge}"><path d="{sky_above_fg}"/></clipPath>'
    )

    # Taller Back Laurentian Ridge (TAO_BLUE solid silhouette rising high on right & mid-left!)
    bg_ridge_path = (
        f"M {px - 10:.1f},{py + 420:.1f} "
        f"C {px + 44:.1f},{py + 356:.1f} {px + 96:.1f},{py + 362:.1f} {px + 148:.1f},{py + 392:.1f} "
        f"C {px + 206:.1f},{py + 304:.1f} {px + 278:.1f},{py + 308:.1f} {pr + 10:.1f},{py + 396:.1f} "
        f"L {pr + 10:.1f},{y_val:.1f} L {px - 10:.1f},{y_val:.1f} Z"
    )
    # Subtle Cream inner topographic contour highlight on the foreground ridge?
    # Even cleaner: keep foreground ridge as a crisp bold Cream outline + open dark interior
    # OR solid Cream silhouette with a slim dark separation channel above the pines!
    # Wait: solid Cream silhouette right above white/Cream pines would create a bright Cream band right above Cream pines —
    # keeping the foreground ridge as a bold sculpted Cream ridge band (height ~46pt, clipped cleanly above y_val - 18)
    # OR solid Cream ridge with an open dark meadow below `y_val` (18pt clear above pines) looks AMAZING!
    # Wait: let's check both! A solid TAO_BLUE taller back ridge + a crisp bold sculpted CREAM foreground ridge band
    # (filled CREAM down to a soft undulating lower contour strictly ABOVE the pine tips, leaving rich dark Noir sky & meadow!)
    fg_band_path = (
        f"M {px - 10:.1f},{fg_y0:.1f} "
        f"C {px + 48:.1f},{py + 412:.1f} {px + 108:.1f},{py + 416:.1f} {px + 162:.1f},{py + 468:.1f} "
        f"C {px + 214:.1f},{py + 516:.1f} {px + 276:.1f},{py + 448:.1f} {pr + 10:.1f},{py + 486:.1f} "
        f"L {pr + 10:.1f},{y_val - 26:.1f} "
        f"C {px + 250:.1f},{y_val - 48:.1f} {px + 110:.1f},{y_val - 10:.1f} {px - 10:.1f},{y_val - 34:.1f} Z"
    )
    # And a slim third distant/lower TAO_BLUE foothill ribbon strictly above y_val (14pt below fg_band, 18pt above pines!)
    low_foothill = (
        f'<path d="M {px - 10:.1f},{y_val - 14:.1f} '
        f'C {px + 110:.1f},{y_val + 8:.1f} {px + 250:.1f},{y_val - 30:.1f} {pr + 10:.1f},{y_val - 8:.1f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="5.2" stroke-linecap="round"/>'
    )

    # Small crisp Cream moon + single-fold glider high in open sky
    moon = f'<circle cx="{px + 106.0:.1f}" cy="{py + 168.0:.1f}" r="34.0" fill="{CREAM}"/>'
    glider = paper_plane_outline(
        cx=px + 246.0,
        cy=py + 156.0,
        scale=1.88,
        angle_deg=-18.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    pines = "\n".join([
        pine_tree(px + 45.0, floor_y, 72.0, CREAM),
        pine_tree(px + 82.0, floor_y, 48.0, CREAM),
        pine_tree(pr - 46.0, floor_y, 66.0, CREAM),
    ])
    moose = moose_svg(px + 148.0, floor_y, 58.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{glider}\n"
        f'<g clip-path="url(#{cid_back_ridge})">'
        f'<path d="{bg_ridge_path}" fill="{TAO_BLUE}"/>'
        f"</g>\n"
        f'<path d="{fg_band_path}" fill="{CREAM}"/>\n'
        f"{low_foothill}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{ap}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar = (
        f'<rect x="{bar_x:.2f}" y="{py:.2f}" width="11.00" height="{ph:.2f}" '
        f'rx="5.50" fill="{TAO_BLUE}"/>'
    )
    vtext, _ = _vertical_wordmark("boostao", text_x, py, pb, CREAM, -0.005)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 74: TALL SKY HORIZON ARCH — Rounded-rect portal, generous sky, low alpine
# ---------------------------------------------------------------------------

def art_74_tall_sky_horizon_arch(variant: str) -> dict:
    """74 — Generous sky breathing room inside tall rounded-rect portal: low refined alpine silhouette at bottom, small moon + single-fold glider soaring high, moose in valley, vertical Boostao + slim Tao Blue rule."""
    front = _front_tao_only(1.65, TAO_BLUE, CREAM)

    bw, bh = 8.6, 11.2
    W, H = bw * 72.0, bh * 72.0  # 619.2 x 806.4 pt
    pw, ph = 344.0, 744.0
    py = round((H - ph) / 2.0, 2)
    pb = py + ph
    px, bar_x, text_x = _vertical_layout_x(W, pw, ph, "Boostao", -0.010, bar_w=7.5, gap_bar=18.0, gap_text=18.0)
    pr = px + pw
    sw = 5.8

    rp = _rounded_rect_path(px, py, pw, ph, r=64.0)
    cid = f"b6-portal74-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{rp}"/></clipPath>'

    floor_y = pb - 6.0
    # Top ~62% of the portal is pure serene open midnight sky!
    # Low refined alpine silhouette sits gracefully in the lower band (y = py+495..pb-96)
    y_mtn = floor_y - 96.0  # 20pt+ above foreground pines & moose!

    # Small crisp Tao Blue full moon high in open upper-left sky
    moon = f'<circle cx="{px + 104.0:.1f}" cy="{py + 146.0:.1f}" r="34.0" fill="{TAO_BLUE}"/>'

    # Minimal elegant dotted flight arc leading cleanly to a soaring single-fold glider in open mid-upper sky
    trail = _cubic_bezier_dots(
        p0=(px + 72.0, py + 318.0),
        c1=(px + 118.0, py + 286.0),
        c2=(px + 168.0, py + 258.0),
        p1=(px + 204.0, py + 240.0),
        n_dots=5,
        radius=3.6,
        fill=TAO_BLUE,
    )
    glider = paper_plane_outline(
        cx=px + 248.0,
        cy=py + 216.0,
        scale=2.02,
        angle_deg=-22.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    # Low refined 3-peak alpine horizon at the bottom (elegant horizontal proportion, peaks 110–154pt tall)
    M_L = (px + 78.0, y_mtn)
    M_P = (px + 186.0, y_mtn - 148.0)
    M_R = (px + 302.0, y_mtn)
    M_M = (px + 206.0, y_mtn)

    L_L = (px - 16.0, y_mtn)
    L_P = (px + 74.0, y_mtn - 98.0)
    L_R_full = (px + 166.0, y_mtn)
    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, 2.0)

    R_L_full = (px + 224.0, y_mtn)
    R_P = (px + 292.0, y_mtn - 88.0)
    R_R = (pr + 22.0, y_mtn)
    I_MR = _intersect(R_L_full, R_P, M_P, M_R)
    R_start = _toward(I_MR, R_P, 2.0)

    facet_m = _inset_triangle(M_P, M_M, M_R, 8.5, 7.0, 8.5)

    mtn_base = (
        f'<line x1="{px:.2f}" y1="{y_mtn:.2f}" x2="{pr:.2f}" y2="{y_mtn:.2f}" '
        f'stroke="{CREAM}" stroke-width="3.4"/>'
    )
    l_line = (
        f'<polyline points="{L_L[0]:.2f},{L_L[1]:.2f} {L_P[0]:.2f},{L_P[1]:.2f} {L_stop[0]:.2f},{L_stop[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="4.8" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    r_line = (
        f'<polyline points="{R_start[0]:.2f},{R_start[1]:.2f} {R_P[0]:.2f},{R_P[1]:.2f} {R_R[0]:.2f},{R_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="4.6" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    m_line = (
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.4" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    m_ridge = f'<line x1="{M_P[0]:.2f}" y1="{M_P[1]:.2f}" x2="{M_M[0]:.2f}" y2="{M_M[1]:.2f}" stroke="{CREAM}" stroke-width="3.8"/>'

    # Foreground valley: sparse crisp pines cleanly inside rounded corners + moose gazing high into open sky!
    pines = "\n".join([
        pine_tree(px + 72.0, floor_y, 66.0, CREAM),
        pine_tree(pr - 72.0, floor_y, 66.0, CREAM),
    ])
    moose = moose_svg(px + 144.0, floor_y, 56.0, CREAM, looking_up=True)

    scene = (
        f'<g clip-path="url(#{cid})">\n'
        f"{moon}\n{trail}\n{glider}\n"
        f'<polygon points="{_poly_str(facet_m)}" fill="{TAO_BLUE}"/>\n'
        f"{l_line}\n{r_line}\n{m_ridge}\n{m_line}\n{mtn_base}\n"
        f"{pines}\n{moose}\n"
        f"</g>"
    )
    frame = f'<path d="{rp}" fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    vbar = (
        f'<rect x="{bar_x:.2f}" y="{py:.2f}" width="7.50" height="{ph:.2f}" '
        f'rx="3.75" fill="{TAO_BLUE}"/>'
    )
    vtext, _ = _vertical_wordmark("Boostao", text_x, py, pb, CREAM, -0.010)

    back = svg_wrap(bw, bh, "\n".join([scene, frame, vbar, vtext]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# OPTIONS REGISTRY (BATCH 6 · TRACK 1 — ARCH & VERTICAL WINDOWS: 67–74)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "67",
        "slug": "67-arch-65-refined-caps",
        "name": "Arch 65 Refined · CAPS",
        "sub": "Perfected Option 65: clean pines, refined moon & vertical BOOSTAO",
        "batch": 6,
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
            "Direct surgical upgrade of Option 65 on Noir: 100% clean pine-trunk separation with zero mountain "
            "slope crossings, a refined medium-small Tao Blue full moon, sharper analytically occluded 3-peak "
            "Laurentian signature, single-fold glider, vertical Tao Blue bar & bold vertical BOOSTAO."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 67 (Arch 65 Refined · CAPS).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Fenêtre arche verticale perfectionnée (lune affinée, avion pli unique, 3 sommets alpins sans croisement, sapins, orignal) + barre verticale + BOOSTAO vertical.\n"
            "Fichiers PDF vectoriels: 67-arch-65-refined-caps-front.pdf & 67-arch-65-refined-caps-back.pdf."
        ),
        "builder": art_67_arch_65_refined_caps,
    },
    {
        "num": "68",
        "slug": "68-arch-window-lowercase",
        "name": "Arch Window · Lowercase",
        "sub": "Tall arch window, occluded peaks & tight-tracked lowercase boostao",
        "batch": 6,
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
            "Tall arched alpine window with refined moon, single-fold origami glider, cleanly occluded 3-peak "
            "Laurentian silhouette strictly clear of foreground pines & moose, paired with a crisp vertical "
            "Tao Blue accent bar and bold tight-tracked lowercase boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 68 (Arch Window · Lowercase).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.60\" × 11.20\"): Fenêtre arche verticale (lune affinée, avion, 3 sommets, sapins, orignal) + barre Bleu Tao + boostao minuscule vertical serré.\n"
            "Fichiers PDF vectoriels: 68-arch-window-lowercase-front.pdf & 68-arch-window-lowercase-back.pdf."
        ),
        "builder": art_68_arch_window_lowercase,
    },
    {
        "num": "69",
        "slug": "69-arch-window-titlecase",
        "name": "Arch Window · Title Case",
        "sub": "Asymmetric 3-peak Laurentian arch, small moon & vertical Boostao",
        "batch": 6,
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
            "Tall arched window showcasing an asymmetric cascading 3-peak Laurentian massif, smaller moon in "
            "upper-right sky, soaring single-fold glider, cleanly separated sparse pines & moose, anchored by "
            "a vertical Tao Blue bar and bold Title Case Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 69 (Arch Window · Title Case).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.60\" × 11.20\"): Fenêtre arche asymétrique à 3 sommets, lune fine, avion, sapins, orignal + barre Bleu Tao + Boostao vertical.\n"
            "Fichiers PDF vectoriels: 69-arch-window-titlecase-front.pdf & 69-arch-window-titlecase-back.pdf."
        ),
        "builder": art_69_arch_window_titlecase,
    },
    {
        "num": "70",
        "slug": "70-merrell-night-lowercase",
        "name": "Merrell Night · Lowercase",
        "sub": "Nic's night tee homage: starry rect, snowcaps & lowercase boostao",
        "batch": 6,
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
            "Direct homage to Nic's vertical outdoor tee reference: a tall Sunlit Cream rectangular frame holding "
            "a crisp moon, subtle starry midnight sky, bold jagged snowcap peaks with Tao Blue ridges, cleanly "
            "separated foreground spruces & moose, paired with bold vertical lowercase boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 70 (Merrell Night · Lowercase).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Cadre rectangulaire vertical étoilé, lune, sommets enneigés, sapins symétriques, orignal + boostao minuscule vertical.\n"
            "Fichiers PDF vectoriels: 70-merrell-night-lowercase-front.pdf & 70-merrell-night-lowercase-back.pdf."
        ),
        "builder": art_70_merrell_night_lowercase,
    },
    {
        "num": "71",
        "slug": "71-arch-hatched-peaks",
        "name": "Arch Hatched Peaks · Title Case",
        "sub": "Mug 27 45° Tao Blue slope hatching, crescent moon & Boostao",
        "batch": 6,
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
            "Mug 27 architectural hatching crossover inside a tall Noir arch window: mathematically clipped 45° "
            "Tao Blue slope engraving lines across three occluded peaks, a true transparent crescent moon, "
            "single-fold glider, clean foreground pines & moose, and bold vertical Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 71 (Arch Hatched Peaks · Title Case).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.60\" × 11.20\"): Arche verticale avec hachures architecturales 45° Bleu Tao, croissant de lune, avion, sapins, orignal + Boostao vertical.\n"
            "Fichiers PDF vectoriels: 71-arch-hatched-peaks-front.pdf & 71-arch-hatched-peaks-back.pdf."
        ),
        "builder": art_71_arch_hatched_peaks,
    },
    {
        "num": "72",
        "slug": "72-rect-snowcap-vertical",
        "name": "Chamfered Snowcap · CAPS",
        "sub": "Mid-century Sépaq snowcap peaks in chamfered rect + BOOSTAO",
        "batch": 6,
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
            "Mid-century Parks Québec architectural silhouette inside a tall 45°-chamfered vertical rectangle: "
            "crisp small Tao Blue sun, bold jagged Cream snowcap summits with sunlit Tao Blue flanks, standing "
            "moose in an open clearing, vertical Tao Blue bar & monumental BOOSTAO."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 72 (Chamfered Snowcap · CAPS).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Cadre chanfreiné vertical style Sépaq (sommets enneigés Crème + flancs Bleu Tao, petit soleil, orignal) + barre + BOOSTAO vertical.\n"
            "Fichiers PDF vectoriels: 72-rect-snowcap-vertical-front.pdf & 72-rect-snowcap-vertical-back.pdf."
        ),
        "builder": art_72_rect_snowcap_vertical,
    },
    {
        "num": "73",
        "slug": "73-arch-layered-ridges",
        "name": "Arch Layered Ridges · Lowercase",
        "sub": "Overlapping Laurentian Cream & Tao Blue ridges + lowercase boostao",
        "batch": 6,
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
            "Soft rolling Laurentian Shield ridges inside a tall arched window: a taller Tao Blue distant ridge "
            "rising cleanly behind a sculptural Sunlit Cream foreground massif with a crisp dark separation "
            "channel, small moon, single-fold glider, clean pines & moose, plus vertical lowercase boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 73 (Arch Layered Ridges · Lowercase).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.60\" × 11.20\"): Fenêtre arche aux crêtes laurentiennes superposées (Crème + Bleu Tao séparés), petite lune, avion, sapins, orignal + boostao minuscule vertical.\n"
            "Fichiers PDF vectoriels: 73-arch-layered-ridges-front.pdf & 73-arch-layered-ridges-back.pdf."
        ),
        "builder": art_73_arch_layered_ridges,
    },
    {
        "num": "74",
        "slug": "74-tall-sky-horizon-arch",
        "name": "Tall Sky Horizon · Title Case",
        "sub": "Generous open sky rounded-rect portal, low peaks & vertical Boostao",
        "batch": 6,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Portal",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Editorial breathing room inside a tall rounded-rectangle portal: vast open midnight sky framing "
            "a small Tao Blue moon and high-soaring single-fold glider above a low refined alpine horizon, "
            "sparse pines & valley moose, paired with a slim Tao Blue rule and vertical Title Case Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 74 (Tall Sky Horizon · Title Case).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.60\" × 11.20\"): Portail vertical à grand ciel ouvert, petite lune, avion en papier haut, horizon alpin bas, sapins, orignal + filet Bleu Tao + Boostao vertical.\n"
            "Fichiers PDF vectoriels: 74-tall-sky-horizon-arch-front.pdf & 74-tall-sky-horizon-arch-back.pdf."
        ),
        "builder": art_74_tall_sky_horizon_arch,
    },
]

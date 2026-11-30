#!/usr/bin/env python3
"""
Boostao Apparel Batch 5 — Nic's Noir Streetwear Trio (Options 64–66).

Three locked-in high-contrast Oversized 190 GSM Tees on stocked Noir (50× Noir,
pure 2-ink Sunlit Cream #F2EFE9 + Tao Blue #11AEED, zero gradients, zero tiny details):
  • 64 — Noir TBL Centered + Glider   (46 × 48 blend: center-aligned big THINK./BUILD./LAUNCH. + compact glider)
  • 65 — Noir Cropped Arch Window     (54 sun-arch signature, clean pines, 1-fold glider & flush vertical Boostao)
  • 66 — Noir Cropped Tao Window      (Giant cropped official Tao staring from a bold Cream poster window + heavy flush BOOSTAO)
"""
from __future__ import annotations

import itertools
import math

from primitives import (
    CREAM,
    SWATCH_NOIR,
    TAO_BLUE,
    boostao_lockup,
    measure_wordmark,
    moose_svg,
    paper_plane_outline,
    pil_font,
    pine_tree,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)

_CLIP_SEQ = itertools.count(700)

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

_OPTICAL_LSB = {
    "T": 0.0180,
    "B": 0.0620,
    "L": 0.0620,
}
_OPTICAL_RSB = {
    ".": 0.0520,
    "K": 0.0080,
    "D": 0.0270,
    "H": 0.0620,
    "O": 0.0320,
}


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


def _measure_display(
    text: str,
    font_size: float,
    tracking_em: float = -0.02,
) -> dict[str, float]:
    """Exact optical ink bounds for Outfit-ExtraBold uppercase display words."""
    ref_size = 1000
    f_ref = pil_font("Outfit-ExtraBold.ttf", ref_size)
    scale = font_size / ref_size
    ls = round(font_size * tracking_em, 2)

    raw_adv = f_ref.getlength(text) * scale
    adv_w = raw_adv + max(0, len(text) - 1) * ls

    bbox = f_ref.getbbox(text, anchor="ls")
    cap_h = abs(bbox[1]) * scale

    lsb = _OPTICAL_LSB.get(text[0], 0.04) * font_size
    rsb = _OPTICAL_RSB.get(text[-1], 0.04) * font_size
    ink_left = lsb
    ink_right = adv_w - rsb
    return {
        "advance_w": adv_w,
        "ink_left_offset": ink_left,
        "ink_right_offset": ink_right,
        "ink_w": max(1.0, ink_right - ink_left),
        "cap_h": cap_h,
        "letter_spacing": ls,
    }


def _display_centered(
    cx: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = -0.02,
) -> tuple[str, dict[str, float]]:
    m = _measure_display(text, font_size, tracking_em)
    ink_mid = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_mid
    ink_left = text_x + m["ink_left_offset"]
    ink_right = text_x + m["ink_right_offset"]
    svg = (
        f'<text x="{text_x:.2f}" y="{baseline_y:.2f}" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{font_size:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">{text}</text>'
    )
    return svg, {
        "left": ink_left,
        "right": ink_right,
        "width": ink_right - ink_left,
        "top": baseline_y - m["cap_h"],
        "bottom": baseline_y,
        "cap_h": m["cap_h"],
    }


def _tao_centered(
    cx: float,
    cy: float,
    size: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = CREAM,
) -> str:
    s = size / 24.0
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _front_tao_boostao_bar(
    width_in: float = 3.6,
    glasses_col: str = CREAM,
) -> tuple[float, float, str, str]:
    """Crisp left-chest Tao + Boostao + single optically flush Tao Blue bar."""
    fw, fh = width_in, 1.15
    Wf, Hf = fw * 72.0, fh * 72.0
    target_w = round(Wf - 26.0, 2)
    tao_s, fs, gap = solve_lockup_scale_for_width(target_w)
    _, probe = boostao_lockup(
        x=0.0,
        y=0.0,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=glasses_col,
        bar_style="single",
        font_size=fs,
        gap=gap,
        bar_h=6.8,
    )
    y0 = max(6.0, (Hf - probe["height"]) / 2.0)
    lock, _ = boostao_lockup(
        x=(Wf - target_w) / 2.0,
        y=y0,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=glasses_col,
        bar_style="single",
        font_size=fs,
        gap=gap,
        bar_h=6.8,
    )
    return (fw, fh, "left_chest", svg_wrap(fw, fh, lock))


def _front_tao_only(
    size_in: float = 1.65,
    body_fill: str = TAO_BLUE,
    glasses_col: str | None = CREAM,
) -> tuple[float, float, str, str]:
    W = size_in * 72.0
    svg = svg_wrap(size_in, size_in, _tao_centered(W * 0.5, W * 0.5, W * 0.92, body_fill, glasses_col))
    return (size_in, size_in, "left_chest", svg)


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
    samples = 400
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


def _vertical_wordmark_down(
    word: str,
    baseline_x: float,
    panel_top: float,
    panel_bottom: float,
    fill: str,
) -> str:
    """Title-Case Boostao rotated +90 deg (reading top-to-bottom) with pixel-flush top & bottom alignment."""
    # Compensate ~5pt for rounded 'o' optical overshoot so top of 'B' and bottom of 'o' align pixel-flush
    # with panel_top..panel_bottom!
    target_h = (panel_bottom - panel_top) - 5.0
    m100 = measure_wordmark(word, 100.0)
    fs = round(100.0 * (target_h / m100["ink_w"]), 2)
    m = measure_wordmark(word, fs)
    tx = baseline_x
    ty = panel_top - m["ink_left_offset"]
    return (
        f'<g transform="translate({tx:.2f},{ty:.2f}) rotate(90)">'
        f'<text x="0" y="0" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">{word}</text>'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 64: NOIR TBL CENTERED + GLIDER (46 × 48 BLEND WINNER)
# ---------------------------------------------------------------------------

def art_64_noir_tbl_centered_glider(variant: str) -> dict:
    """64 — 46 × 48 Blend: Center-aligned monumental THINK./BUILD./LAUNCH. + compact glider."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.6, 9.2
    W, H = bw * 72.0, bh * 72.0  # 763.2 x 662.4 pt
    cx = W * 0.5
    target_w = 640.0

    m100 = _measure_display("LAUNCH.", 100.0, tracking_em=-0.02)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)

    line_step = round(fs * 1.03, 1)
    bar_gap = 40.0
    bar_h = 20.0
    block_h = cap_h + 2.0 * line_step + bar_gap + bar_h
    top_y = (H - block_h) / 2.0 - 8.0
    y1 = top_y + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _display_centered(cx, y1, "THINK.", fs, CREAM, tracking_em=-0.02)
    s2, _ = _display_centered(cx, y2, "BUILD.", fs, CREAM, tracking_em=-0.02)
    s3, m3 = _display_centered(cx, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=-0.02)

    bar_y = y3 + bar_gap
    bar = (
        f'<rect x="{m3["left"]:.2f}" y="{bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    plane_cx = m3["right"] + 16.0
    plane_cy = y2 - cap_h * 0.52

    p0 = (m3["right"] + 16.0, y3 - cap_h * 0.20)
    c1 = (m3["right"] + 30.0, y3 - cap_h * 0.64)
    c2 = (plane_cx - 10.0, plane_cy + 48.0)
    p1 = (plane_cx - 22.0, plane_cy + 16.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=6, radius=4.0, fill=TAO_BLUE)

    glider = paper_plane_outline(
        cx=plane_cx,
        cy=plane_cy,
        scale=2.05,
        angle_deg=-36.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.3,
        show_keel=True,
    )

    back = svg_wrap(bw, bh, "\n".join([s1, s2, s3, bar, trail, glider]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 65: NOIR CROPPED ARCH WINDOW (REFINED FROM BRUNO + NIC FEEDBACK)
# ---------------------------------------------------------------------------

def art_65_noir_cropped_arch_window(variant: str) -> dict:
    """65 — Refined Option 54 Sun-Arch in tall vertical window + Tao Blue bar + flush vertical Boostao (+90°)."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 8.4, 11.2
    px = 24.0
    py = 28.0
    pw = 356.0
    ph = 748.0
    pb = py + ph
    pr = px + pw
    r_arch = pw / 2.0  # 178 pt
    sw = 6.0
    base_y = pb - 3.0

    arch_path = (
        f"M {px:.2f},{pb:.2f} "
        f"L {px:.2f},{py + r_arch:.2f} "
        f"A {r_arch:.2f},{r_arch:.2f} 0 0 1 {pr:.2f},{py + r_arch:.2f} "
        f"L {pr:.2f},{pb:.2f} Z"
    )
    cid = f"arch-final-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{arch_path}"/></clipPath>'

    # Boostao Option 54 signature twin peaks (analytically occluded, wide open hollows for pines & moose)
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

    # Exact exterior sky clipPath with uniform 10pt dark-fabric halo clearance behind BOTH peaks
    halo = 10.0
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

    cid_sky = f"sky-final-{next(_CLIP_SEQ)}"
    sky_poly = _poly_str([
        (px - 60.0, py - 20.0), (pr + 60.0, py - 20.0), (pr + 60.0, base_y),
        p_mr_base, p_m_apex, p_valley, p_l_apex, p_ll_base,
        (px - 60.0, base_y),
    ])
    defs += f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'

    # Refined sun/moon sizing (r=78pt, generous arch breathing room, clean 10pt halo behind Hero Peak)
    sun_cx = px + pw * 0.43
    sun_cy = py + 244.0
    sun = f'<g clip-path="url(#{cid_sky})"><circle cx="{sun_cx:.1f}" cy="{sun_cy:.1f}" r="78.0" fill="{TAO_BLUE}"/></g>'

    # Single-fold crisp glider (show_keel=False — removes the 2nd little blue line)
    glider = paper_plane_outline(
        cx=px + 276.0,
        cy=py + 168.0,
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

    # 2 sparse Laurentian spruces strictly inside open left valley (zero slope crossing any pine trunk!)
    pines = "\n".join([
        pine_tree(px + 56.0, base_y, 76.0, CREAM),
        pine_tree(px + 94.0, base_y, 50.0, CREAM),
    ])

    moose = moose_svg(
        x=px + 206.0,
        baseline_y=base_y,
        height=64.0,
        fill=CREAM,
        looking_up=True,
    )

    clipped_scene = (
        f'<g clip-path="url(#{cid})">'
        f'{sun}\n{glider}\n'
        f'{p1_line}\n{p2_line}\n'
        f'{pines}\n{moose}'
        f'</g>'
    )

    arch_frame = (
        f'<path d="{arch_path}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    )

    bar_x = pr + 20.0
    bar_w = 12.0
    vert_bar = (
        f'<rect x="{bar_x:.2f}" y="{py:.2f}" width="{bar_w:.2f}" '
        f'height="{ph:.2f}" rx="{bar_w / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Pixel-flush flat-baseline Title-Case Boostao (+90° top-to-bottom) hugging the vertical Tao Blue bar
    vert_text = _vertical_wordmark_down(
        word="Boostao",
        baseline_x=bar_x + bar_w + 20.0,
        panel_top=py,
        panel_bottom=pb,
        fill=CREAM,
    )

    back = svg_wrap(
        bw,
        bh,
        "\n".join([clipped_scene, arch_frame, vert_bar, vert_text]),
        defs=defs,
    )
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 66: NOIR CROPPED TAO WINDOW (GIANT CROPPED OFFICIAL TAO POSTER)
# ---------------------------------------------------------------------------

def art_66_noir_cropped_tao_window(variant: str) -> dict:
    """66 — Giant Cropped 'Staring' Tao Window + heavy flush BOOSTAO bar on Noir (2-ink)."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.8, 10.6
    W, H = bw * 72.0, bh * 72.0  # 705.6 x 763.2 pt

    wx, wy = 44.0, 36.0
    ww = W - 2.0 * wx  # 617.6 pt
    wh = 532.0
    wb = wy + wh

    cid = f"tao-crop-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}"/></clipPath>'

    tao_size = 760.0
    s = tao_size / 24.0
    tao_x = (wx + ww * 0.50) - 12.0 * s + 18.0
    tao_y = wy - 18.0
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    frame = (
        f'<rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="7.0" stroke-linejoin="miter"/>'
    )

    m100 = _measure_display("BOOSTAO", 100.0, tracking_em=0.015)
    fs = round(100.0 * (ww / m100["ink_w"]), 2)
    m_b = _measure_display("BOOSTAO", fs, tracking_em=0.015)
    b_baseline = wb + 26.0 + m_b["cap_h"]
    b_svg, _ = _display_centered(W * 0.5, b_baseline, "BOOSTAO", fs, CREAM, tracking_em=0.015)

    bar_y = b_baseline + 22.0
    bar_h = 18.0
    bar = (
        f'<rect x="{wx:.2f}" y="{bar_y:.2f}" width="{ww:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, frame, b_svg, bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 107 & 108: TITLE-CASE THINK. / BUILD. / LAUNCH. PREVIEWS (64 & 94 VARIANTS)
# ---------------------------------------------------------------------------

def _display_flush_left_title(
    ink_left: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = -0.025,
) -> tuple[str, dict[str, float]]:
    m = _measure_display(text, font_size, tracking_em)
    text_x = ink_left - m["ink_left_offset"]
    ink_right = text_x + m["ink_right_offset"]
    svg = (
        f'<text x="{text_x:.2f}" y="{baseline_y:.2f}" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{font_size:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">{text}</text>'
    )
    return svg, {
        "left": ink_left,
        "right": ink_right,
        "width": ink_right - ink_left,
        "top": baseline_y - m["cap_h"],
        "bottom": baseline_y,
        "cap_h": m["cap_h"],
    }


def art_107_noir_tbl_64_titlecase(variant: str) -> dict:
    """107 — Option 64 in Title-Case: Think. / Build. / Launch. (Outfit ExtraBold) + compact single-fold glider."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.6, 9.2
    W, H = bw * 72.0, bh * 72.0  # 763.2 x 662.4 pt
    cx = W * 0.5
    target_w = 620.0
    tr = -0.025

    m100 = _measure_display("Launch.", 100.0, tracking_em=tr)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)

    line_step = round(fs * 0.98, 1)
    bar_gap = 38.0
    bar_h = 20.0
    block_h = cap_h + 2.0 * line_step + bar_gap + bar_h
    top_y = (H - block_h) / 2.0 - 8.0
    y1 = top_y + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _display_centered(cx, y1, "Think.", fs, CREAM, tracking_em=tr)
    s2, _ = _display_centered(cx, y2, "Build.", fs, CREAM, tracking_em=tr)
    s3, m3 = _display_centered(cx, y3, "Launch.", fs, TAO_BLUE, tracking_em=tr)

    bar_y = y3 + bar_gap
    bar = (
        f'<rect x="{m3["left"]:.2f}" y="{bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    plane_cx = m3["right"] + 16.0
    plane_cy = y2 - cap_h * 0.42

    p0 = (m3["right"] + 14.0, y3 - cap_h * 0.18)
    c1 = (m3["right"] + 28.0, y3 - cap_h * 0.60)
    c2 = (plane_cx - 10.0, plane_cy + 46.0)
    p1 = (plane_cx - 22.0, plane_cy + 16.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=6, radius=4.0, fill=TAO_BLUE)

    glider = paper_plane_outline(
        cx=plane_cx,
        cy=plane_cy,
        scale=2.05,
        angle_deg=-36.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.3,
        show_keel=False,
    )

    back = svg_wrap(bw, bh, "\n".join([s1, s2, s3, bar, trail, glider]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_108_noir_poster_94_titlecase(variant: str) -> dict:
    """108 — Option 94 Framed Conf Poster in Title-Case: Think. / Build. / Launch. (Outfit ExtraBold)."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.2, 10.8
    W, H = bw * 72.0, bh * 72.0  # 734.4 x 777.6 pt

    fx, fy = 26.0, 26.0
    fw_box = W - 2.0 * fx  # 682.4 pt
    fh_box = H - 2.0 * fy  # 725.6 pt
    pad_x = 46.0
    inner_left = fx + pad_x
    inner_right = fx + fw_box - pad_x
    inner_w = inner_right - inner_left  # 590.4 pt

    frame = (
        f'<rect x="{fx:.2f}" y="{fy:.2f}" width="{fw_box:.2f}" height="{fh_box:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="6.5" stroke-linejoin="miter"/>'
    )

    tr = -0.025
    m100 = _measure_display("Launch.", 100.0, tracking_em=tr)
    fs = round(100.0 * ((inner_w - 8.0) / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)
    line_step = round(fs * 0.98, 1)

    y1 = fy + 58.0 + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _display_flush_left_title(inner_left, y1, "Think.", fs, CREAM, tracking_em=tr)
    s2, _ = _display_flush_left_title(inner_left, y2, "Build.", fs, CREAM, tracking_em=tr)
    s3, _ = _display_flush_left_title(inner_left, y3, "Launch.", fs, TAO_BLUE, tracking_em=tr)

    # Top-right single-fold glider + 4-dot trail (same gallery pocket as Option 94)
    plane_cx = inner_right - 34.0
    plane_cy = fy + 92.0
    plane_scale = 2.05
    plane_angle = -26.0
    rad = math.radians(plane_angle)
    tx_v = -7.5 * plane_scale
    ty_v = 1.5 * plane_scale
    tail_x = plane_cx + tx_v * math.cos(rad) - ty_v * math.sin(rad)
    tail_y = plane_cy + tx_v * math.sin(rad) + ty_v * math.cos(rad)
    rev_x, rev_y = -math.cos(rad), -math.sin(rad)
    p1 = (tail_x + rev_x * 18.0, tail_y + rev_y * 18.0)
    p0 = (plane_cx - 72.0, plane_cy + 42.0)
    c1 = (p0[0] + 22.0, p0[1] - 6.0)
    c2 = (p1[0] + rev_x * 24.0, p1[1] + rev_y * 24.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=4, radius=3.6, fill=TAO_BLUE)
    glider = paper_plane_outline(
        cx=plane_cx,
        cy=plane_cy,
        scale=plane_scale,
        angle_deg=plane_angle,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.15,
        show_keel=False,
    )

    rule_y = y3 + 42.0
    rule_h = 8.0
    rule = (
        f'<rect x="{inner_left:.2f}" y="{rule_y:.2f}" width="{inner_w:.2f}" '
        f'height="{rule_h:.2f}" rx="{rule_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Bottom-right raw Tao mark + bottom-left minimalist Cream pill bar (exact Option 94 footer)
    tao_opt_h = 112.0
    tao_size = tao_opt_h * (24.0 / 19.15)
    s_t = tao_size / 24.0
    tao_opt_w = 18.76 * s_t
    tao_bottom = fy + fh_box - 40.0
    tao_x = (inner_right - tao_opt_w) - 2.62 * s_t
    tao_y = (tao_bottom - tao_opt_h) - 2.40 * s_t
    tao_svg = tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)

    pill_bar = (
        f'<rect x="{inner_left:.2f}" y="{tao_bottom - 14.0:.2f}" width="118.0" '
        f'height="12.0" rx="6.0" fill="{CREAM}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([frame, s1, s2, s3, trail, glider, rule, tao_svg, pill_bar]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 149, 150, 151: OPTION 116 RECTANGLE REFINEMENTS (ZERO DOUBLE PARALLEL LINES)
# ---------------------------------------------------------------------------

def _build_rect116_variant(
    mode: str = "shared_blue_wall",
    word_col: str = CREAM,
) -> dict:
    """Option 116 tall 12pt-rounded rectangle scene with clean single-edge right side:
      - 'shared_blue_wall': 3-sided Cream '[' frame + bold Tao Blue bar IS the shared right wall!
      - 'no_bar':           Full 12pt-rounded Cream rectangle + zero extra bar (Boostao hugs rectangle cleanly).
    """
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 8.4, 11.2
    px, py, pw, ph = 28.0, 28.0, 356.0, 748.0
    pr, pb = px + pw, py + ph
    base_y = pb - 3.0
    sw = 6.0
    corner_r = 12.0

    L_L = (px + 10.0, base_y)
    L_P = (px + 96.0, py + 432.0)
    L_R_full = (px + 186.0, base_y)
    M_L = (px + 128.0, base_y)
    M_P = (px + 240.0, py + 324.0)
    M_R = (pr - 10.0, base_y)
    sw_main, sw_sec = 6.2, 5.4

    I_LM = _intersect(L_P, L_R_full, M_L, M_P)
    L_stop = _toward(I_LM, L_P, sw_sec * 0.30)

    # Exact 10pt sky halo clip behind twin peaks
    halo = 10.0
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

    cid = f"r116-v-{next(_CLIP_SEQ)}"
    cid_sky = f"r116-sky-{next(_CLIP_SEQ)}"
    sky_poly = _poly_str([
        (px - 60.0, py - 20.0), (pr + 60.0, py - 20.0), (pr + 60.0, base_y),
        p_mr_base, p_m_apex, p_valley, p_l_apex, p_ll_base,
        (px - 60.0, base_y),
    ])
    defs = (
        f'<clipPath id="{cid}">'
        f'<rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{ph:.2f}" rx="{corner_r:.1f}" ry="{corner_r:.1f}"/>'
        f'</clipPath>'
        f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'
    )

    moon = (
        f'<g clip-path="url(#{cid_sky})">'
        f'<circle cx="{px + pw * 0.40:.1f}" cy="{py + 210.0:.1f}" r="68.0" fill="{TAO_BLUE}"/>'
        f'</g>'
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

    interior = (
        f'<g clip-path="url(#{cid})">'
        f'{moon}\n{glider}\n{p1_line}\n{p2_line}\n{pines}\n{moose}'
        f'</g>'
    )

    if mode == "shared_blue_wall":
        # 3-sided Cream '[' frame connects seamlessly into the Tao Blue vertical spine (zero gap!)
        bar_w = 12.0
        bar_x = pr - bar_w * 0.5
        join_x = bar_x + bar_w * 0.5
        frame_d = (
            f"M {join_x:.2f},{py:.2f} "
            f"L {px + corner_r:.2f},{py:.2f} "
            f"A {corner_r:.2f},{corner_r:.2f} 0 0 0 {px:.2f},{py + corner_r:.2f} "
            f"L {px:.2f},{pb - corner_r:.2f} "
            f"A {corner_r:.2f},{corner_r:.2f} 0 0 0 {px + corner_r:.2f},{pb:.2f} "
            f"L {join_x:.2f},{pb:.2f}"
        )
        frame_svg = (
            f'<path d="{frame_d}" fill="none" stroke="{CREAM}" '
            f'stroke-width="{sw:.2f}" stroke-linecap="butt" stroke-linejoin="round"/>'
            f'<rect x="{bar_x:.2f}" y="{py - 3.0:.2f}" width="{bar_w:.2f}" '
            f'height="{ph + 6.0:.2f}" rx="{bar_w / 2.0:.2f}" fill="{TAO_BLUE}"/>'
        )
        wm_baseline_x = bar_x + bar_w + 22.0
    else:
        # Full 12pt-rounded Cream rectangle — zero extra vertical bar!
        frame_svg = (
            f'<rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{ph:.2f}" '
            f'rx="{corner_r:.1f}" ry="{corner_r:.1f}" fill="none" stroke="{CREAM}" '
            f'stroke-width="{sw:.2f}"/>'
        )
        wm_baseline_x = pr + 26.0

    vert_text = _vertical_wordmark_down(
        word="Boostao",
        baseline_x=wm_baseline_x,
        panel_top=py,
        panel_bottom=pb,
        fill=word_col,
    )

    back = svg_wrap(bw, bh, "\n".join([interior, frame_svg, vert_text]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_149_rect116_shared_blue_wall(variant: str) -> dict:
    return _build_rect116_variant(mode="shared_blue_wall", word_col=CREAM)


def art_150_rect116_no_bar_cream(variant: str) -> dict:
    return _build_rect116_variant(mode="no_bar", word_col=CREAM)


def art_151_rect116_no_bar_blue(variant: str) -> dict:
    return _build_rect116_variant(mode="no_bar", word_col=TAO_BLUE)


# ---------------------------------------------------------------------------
# OPTIONS REGISTRY (BATCH 5 · NIC'S NOIR TRIO: 64–66)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "64",
        "slug": "64-noir-tbl-centered-glider",
        "name": "Noir TBL Centered + Glider",
        "sub": "46 × 48 blend · Center-aligned THINK. / BUILD. / LAUNCH. + compact takeoff glider",
        "batch": 5,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Centered",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Center-aligned monumental THINK. / BUILD. / LAUNCH. with balanced Tao Blue underline bar and a "
            "compact origami glider taking off cleanly from the end of LAUNCH."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 64 (Noir TBL Centered + Glider).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.60\" × 9.20\"): THINK. / BUILD. / LAUNCH. centré monumental + petit avion en papier.\n"
            "Fichiers PDF vectoriels: 64-noir-tbl-centered-glider-front.pdf & 64-noir-tbl-centered-glider-back.pdf."
        ),
        "builder": art_64_noir_tbl_centered_glider,
    },
    {
        "num": "65",
        "slug": "65-noir-cropped-arch-window",
        "name": "Noir Cropped Arch Window",
        "sub": "Option 54 sun-arch signature in tall vertical window + flush vertical Boostao (+90°)",
        "batch": 5,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Arch",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Refined Option 54 outdoor signature inside a tall vertical arch window: analytically occluded "
            "twin peaks, refined winter sun with 10pt halo, clean pines & moose, single-fold paper glider, "
            "and pixel-flush vertical Boostao hugging the Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 65 (Noir Cropped Arch Window).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Fenêtre arche verticale (soleil éclipsé, avion simple pli, sommets signature, sapins, orignal) + barre verticale + Boostao vertical.\n"
            "Fichiers PDF vectoriels: 65-noir-cropped-arch-window-front.pdf & 65-noir-cropped-arch-window-back.pdf."
        ),
        "builder": art_65_noir_cropped_arch_window,
    },
    {
        "num": "66",
        "slug": "66-noir-cropped-tao-window",
        "name": "Noir Cropped Tao Window",
        "sub": "Giant cropped official Tao staring from a bold Cream window + heavy flush BOOSTAO",
        "batch": 5,
        "category": "architectural",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Poster",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Bold streetwear poster crop on Noir: a massive official Tao Blue Tao cropped tightly inside a "
            "heavy Sunlit Cream window so the ears and pill glasses stare straight out, anchored by monumental "
            "flush BOOSTAO + Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 66 (Noir Cropped Tao Window).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (9.80\" × 10.60\"): Fenêtre recadrée Tao géant + BOOSTAO massif aligné + barre Bleu Tao.\n"
            "Fichiers PDF vectoriels: 66-noir-cropped-tao-window-front.pdf & 66-noir-cropped-tao-window-back.pdf."
        ),
        "builder": art_66_noir_cropped_tao_window,
    },
    {
        "num": "107",
        "slug": "107-noir-tbl-64-titlecase",
        "name": "Noir TBL Centered (Title-Case)",
        "sub": "Option 64 in Title-Case · Think. / Build. / Launch. (Outfit) + compact single-fold glider",
        "batch": 5,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Title-Case",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": "Option 64 rendered in Title-Case (Think. / Build. / Launch.) using true Outfit ExtraBold with compact single-fold glider.",
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 107 (Noir TBL Centered · Title-Case).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.60\" × 9.20\"): Think. / Build. / Launch. centré en Outfit + petit avion en papier simple pli.\n"
            "Fichiers PDF vectoriels: 107-noir-tbl-64-titlecase-front.pdf & 107-noir-tbl-64-titlecase-back.pdf."
        ),
        "builder": art_107_noir_tbl_64_titlecase,
    },
    {
        "num": "108",
        "slug": "108-noir-poster-94-titlecase",
        "name": "Framed Poster · Think. Build. Launch.",
        "sub": "Option 94 in Title-Case · Cream poster frame + Think. / Build. / Launch., corner Tao & glider",
        "batch": 5,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Poster",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": "Option 94 framed conference poster rendered in Title-Case (Think. / Build. / Launch.) using true Outfit ExtraBold.",
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 108 (Framed Poster · Think. Build. Launch.).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.20\" × 10.80\"): Cadre affiche Crème, Think. / Build. / Launch. en Outfit, avion simple pli & Tao en coin.\n"
            "Fichiers PDF vectoriels: 108-noir-poster-94-titlecase-front.pdf & 108-noir-poster-94-titlecase-back.pdf."
        ),
        "builder": art_108_noir_poster_94_titlecase,
    },
    {
        "num": "149",
        "slug": "149-rect116-shared-blue-wall",
        "name": "Rect 116 · Shared Blue Wall",
        "sub": "116 refined · 3-sided Cream frame + single shared Tao Blue right wall & +90° Boostao",
        "batch": 5,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Rect",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": "Eliminates Option 116's double parallel vertical lines by merging them into one seamless Tao Blue right wall that frames the scene and underlines Boostao.",
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 149 (Rect 116 · Shared Blue Wall).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Cadre rectangulaire Crème 3 côtés relié sans coupure à la barre verticale Bleu Tao + Boostao +90°.\n"
            "Fichiers PDF vectoriels: 149-rect116-shared-blue-wall-front.pdf & 149-rect116-shared-blue-wall-back.pdf."
        ),
        "builder": art_149_rect116_shared_blue_wall,
    },
    {
        "num": "150",
        "slug": "150-rect116-no-bar-cream",
        "name": "Rect 116 · Clean No-Bar",
        "sub": "116 refined · Pure 12pt-rounded Cream rectangle + flush +90° Boostao (zero extra bar)",
        "batch": 5,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Rect",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": "Drops the redundant vertical blue bar so the flat baseline of +90° Boostao sits cleanly right beside the 12pt-rounded Cream rectangle.",
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 150 (Rect 116 · Clean No-Bar).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Cadre rectangulaire arrondi 12pt Crème + Boostao +90° Crème (sans double barre).\n"
            "Fichiers PDF vectoriels: 150-rect116-no-bar-cream-front.pdf & 150-rect116-no-bar-cream-back.pdf."
        ),
        "builder": art_150_rect116_no_bar_cream,
    },
    {
        "num": "151",
        "slug": "151-rect116-no-bar-blue",
        "name": "Rect 116 · Tao Blue Boostao",
        "sub": "116 refined · Pure Cream rectangle + electric Tao Blue +90° Boostao (zero extra bar)",
        "batch": 5,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Rect",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": "Zero-bar rounded rectangle paired with electric Tao Blue vertical Boostao to echo the Tao Blue winter moon.",
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 151 (Rect 116 · Tao Blue Boostao).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Cadre rectangulaire arrondi 12pt Crème + Boostao +90° Bleu Tao (sans double barre).\n"
            "Fichiers PDF vectoriels: 151-rect116-no-bar-blue-front.pdf & 151-rect116-no-bar-blue-back.pdf."
        ),
        "builder": art_151_rect116_no_bar_blue,
    },
]

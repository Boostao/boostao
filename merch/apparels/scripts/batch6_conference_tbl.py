#!/usr/bin/env python3
"""
Boostao Apparel Batch 6 — Track 4: Conference & THINK. BUILD. LAUNCH. Tees (Options 91–98).

8 high-contrast conference & manifesto tees on C'est Beau's stocked Oversized 190 GSM Tee
in Noir (50× Stocked), directly incorporating Bruno & Nic's Teams feedback:
  • Option 64 validated as the flagship conference tee ("big letter smaller plane",
    subtle left-chest front, punchy editorial back, lowercase explorations).
  • EVERY paper glider uses `show_keel=False` (clean single Tao Blue fold line, zero 2nd keel).
  • Zero "MONTREAL", zero fake coordinates, official unmodified 24×24 Tao mark.
  • Optically calibrated Outfit-ExtraBold uppercase & lowercase typography (flush bars <0.5pt).

Options:
  • 91 — Conf 64 Refined Glider     (Perfected 64: centered THINK./BUILD./LAUNCH. + clean single-fold glider)
  • 92 — Lowercase TBL + Glider     (Tight-tracked lowercase think./build./launch. + single-fold glider)
  • 93 — Vertical boostao · TBL     (Merrell-style vertical spine bar + vertical lowercase boostao + TBL)
  • 94 — Framed Conf Poster · TBL   (Editorial Cream poster frame + TBL + corner raw Tao + top-right glider)
  • 95 — Alpine Crown · TBL         (Occluded 3-peak Québec alpine crown + winter sun above monumental TBL)
  • 96 — Gros Lowercase boostao     (10.6" monumental lowercase boostao + flush bar + micro THINK · BUILD · LAUNCH)
  • 97 — Monumental Tao · TBL       (5.8" raw electric Tao + White glasses above one-line THINK. BUILD. LAUNCH.)
  • 98 — Stepped Diagonal · TBL     (Swiss stepped staircase THINK. -> BUILD. -> LAUNCH. + soaring glider)
"""
from __future__ import annotations

import math

from primitives import (
    CREAM,
    SWATCH_NOIR,
    TAO_BLUE,
    WHITE,
    _line_intersect,
    _move_toward,
    _offset_line,
    boostao_lockup,
    paper_plane_outline,
    pil_font,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
    tao_visual_bounds,
)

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

# Calibrated optical sidebearings (fraction of font_size) directly measured from
# rsvg-convert (Pango/Cairo) at 400pt for Outfit-ExtraBold uppercase & lowercase.
_OPTICAL_LSB = {
    "T": 0.0175,
    "B": 0.0625,
    "L": 0.0625,
    "t": 0.0100,
    "b": 0.0500,
    "l": 0.0500,
}
_OPTICAL_RSB = {
    ".": 0.0535,
    "K": 0.0120,
    "D": 0.0285,
    "H": 0.0645,
    "O": 0.0320,
    "o": 0.0200,
}


# ---------------------------------------------------------------------------
# Precision Optical Typography & Brand Primitives (Uppercase + Lowercase)
# ---------------------------------------------------------------------------

def _measure_text(
    text: str,
    font_size: float,
    tracking_em: float = -0.020,
    font_file: str = "Outfit-ExtraBold.ttf",
) -> dict[str, float]:
    """Exact optical ink bounds for Outfit-ExtraBold uppercase & lowercase text."""
    ref_size = 1000
    f_ref = pil_font(font_file, ref_size)
    scale = font_size / ref_size
    ls = round(font_size * tracking_em, 2)

    raw_adv = f_ref.getlength(text) * scale
    adv_w = raw_adv + max(0, len(text) - 1) * ls

    bbox = f_ref.getbbox(text, anchor="ls")
    cap_h = abs(bbox[1]) * scale
    desc_h = max(0.0, bbox[3]) * scale

    lsb = _OPTICAL_LSB.get(text[0], 0.040) * font_size
    rsb = _OPTICAL_RSB.get(text[-1], 0.035) * font_size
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
    }


def _text_flush_left(
    ink_left: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = -0.020,
) -> tuple[str, dict[str, float]]:
    """Render Outfit-ExtraBold text with its exact optical left edge on ink_left."""
    m = _measure_text(text, font_size, tracking_em)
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


def _text_flush_right(
    ink_right: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = -0.020,
) -> tuple[str, dict[str, float]]:
    """Render Outfit-ExtraBold text with its exact optical right edge on ink_right."""
    m = _measure_text(text, font_size, tracking_em)
    ink_left = ink_right - m["ink_w"]
    return _text_flush_left(ink_left, baseline_y, text, font_size, fill, tracking_em)


def _text_centered(
    cx: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = -0.020,
) -> tuple[str, dict[str, float]]:
    """Render Outfit-ExtraBold text optically centered on cx."""
    m = _measure_text(text, font_size, tracking_em)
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
    """Place official 24×24 Tao mark so its exact optical center sits on (cx, cy)."""
    s = size / 24.0
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _tao_by_bottom_right(
    opt_right: float,
    opt_bottom: float,
    opt_height: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = CREAM,
) -> tuple[str, dict[str, float]]:
    """Place official Tao mark flush to opt_right & opt_bottom with exact optical height."""
    size = opt_height * (24.0 / 19.15)
    s = size / 24.0
    opt_w = 18.76 * s
    opt_left = opt_right - opt_w
    opt_top = opt_bottom - opt_height
    x = opt_left - 2.62 * s
    y = opt_top - 2.40 * s
    svg = tao_filled(x, y, size, body_fill, glasses_stroke)
    return svg, {
        "left": opt_left,
        "right": opt_right,
        "top": opt_top,
        "bottom": opt_bottom,
        "width": opt_w,
        "height": opt_height,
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


def _glider_tail_point(
    cx: float,
    cy: float,
    scale: float,
    angle_deg: float,
    backoff: float,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Return (end_pt, reverse_heading_unit) cleanly behind a glider's tail notch V=(-7.5, 1.5)."""
    rad = math.radians(angle_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    tail_x = cx + (-7.5 * cos_a - 1.5 * sin_a) * scale
    tail_y = cy + (-7.5 * sin_a + 1.5 * cos_a) * scale
    p_end = (tail_x - backoff * cos_a, tail_y - backoff * sin_a)
    return p_end, (-cos_a, -sin_a)


# ---------------------------------------------------------------------------
# Subtle Left-Chest Front Lockups (Boostao / boostao / Raw Tao)
# ---------------------------------------------------------------------------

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


def _front_tao_lowercase_boostao_bar(
    width_in: float = 3.6,
    glasses_col: str = CREAM,
) -> tuple[float, float, str, str]:
    """Crisp left-chest Tao + lowercase boostao + single optically flush Tao Blue bar."""
    fw, fh = width_in, 1.15
    Wf, Hf = fw * 72.0, fh * 72.0
    target_w = round(Wf - 26.0, 2)

    tracking_em = -0.035
    tao_ratio = 1.14
    gap_ratio = 0.28
    m100 = _measure_text("boostao", 100.0, tracking_em=tracking_em)
    tao_ink_w_100 = (18.76 / 24.0) * (100.0 * tao_ratio)
    total_100 = tao_ink_w_100 + 100.0 * gap_ratio + m100["ink_w"]
    k = target_w / total_100

    fs = round(100.0 * k, 2)
    tao_size = round(fs * tao_ratio, 2)
    gap = round(fs * gap_ratio, 2)
    m = _measure_text("boostao", fs, tracking_em=tracking_em)

    s = tao_size / 24.0
    tao_opt_h = 19.15 * s
    bar_h = 6.8
    top_gap = max(6.0, round(fs * 0.22, 2))
    total_h = tao_opt_h + top_gap + bar_h

    x0 = (Wf - target_w) / 2.0
    y0 = max(6.0, (Hf - total_h) / 2.0)

    tao_x = x0 - 2.62 * s
    tao_y = y0 - 2.40 * s
    tao_left, tao_top, tao_right, tao_bottom = tao_visual_bounds(tao_x, tao_y, tao_size)
    tao_mid_y = 0.5 * (tao_top + tao_bottom)

    # Align lowercase 'boostao' optical mass cleanly to Tao center
    baseline_y = tao_mid_y + 0.50 * m["cap_h"] + 0.02 * m["cap_h"]
    word_left = tao_right + gap
    word_svg, wm = _text_flush_left(word_left, baseline_y, "boostao", fs, CREAM, tracking_em=tracking_em)

    bar_y = max(tao_bottom, baseline_y + m["desc_h"]) + top_gap
    bar_w = wm["right"] - tao_left
    bar = (
        f'<rect x="{tao_left:.2f}" y="{bar_y:.2f}" width="{bar_w:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )
    parts = [
        tao_filled(tao_x, tao_y, tao_size, TAO_BLUE, glasses_col),
        word_svg,
        bar,
    ]
    return (fw, fh, "left_chest", svg_wrap(fw, fh, "\n".join(parts)))


def _front_lowercase_boostao_bar_only(
    width_in: float = 3.4,
) -> tuple[float, float, str, str]:
    """Clean left-chest lowercase boostao + optically flush Tao Blue bar."""
    fw, fh = width_in, 1.05
    Wf, Hf = fw * 72.0, fh * 72.0
    target_w = round(Wf - 24.0, 2)
    tracking_em = -0.035

    m100 = _measure_text("boostao", 100.0, tracking_em=tracking_em)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    m = _measure_text("boostao", fs, tracking_em=tracking_em)

    bar_h = 7.4
    bar_gap = 12.0
    total_h = m["cap_h"] + bar_gap + bar_h
    top_y = (Hf - total_h) / 2.0
    baseline_y = top_y + m["cap_h"]

    word_svg, wm = _text_centered(Wf * 0.5, baseline_y, "boostao", fs, CREAM, tracking_em=tracking_em)
    bar_y = baseline_y + bar_gap
    bar = (
        f'<rect x="{wm["left"]:.2f}" y="{bar_y:.2f}" width="{wm["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )
    return (fw, fh, "left_chest", svg_wrap(fw, fh, "\n".join([word_svg, bar])))


def _front_tao_only(
    size_in: float = 1.65,
    glasses_col: str = CREAM,
) -> tuple[float, float, str, str]:
    """Standalone raw official Tao left-chest mark."""
    W = size_in * 72.0
    svg = svg_wrap(size_in, size_in, _tao_centered(W * 0.5, W * 0.5, W * 0.92, TAO_BLUE, glasses_col))
    return (size_in, size_in, "left_chest", svg)


# ---------------------------------------------------------------------------
# 91: CONF 64 REFINED GLIDER (PERFECTED CONFERENCE HERO)
# ---------------------------------------------------------------------------

def art_91_conf_64_refined_glider(variant: str) -> dict:
    """91 — Perfected Option 64: centered THINK./BUILD./LAUNCH. + clean single-fold glider + flush bar."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.6, 9.2
    W, H = bw * 72.0, bh * 72.0  # 763.2 x 662.4 pt
    cx = W * 0.5
    target_w = 604.0  # Leaves clean breathing room on right for soaring glider without shifting center

    m100 = _measure_text("LAUNCH.", 100.0, tracking_em=-0.020)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)

    line_step = round(fs * 1.04, 1)
    bar_gap = 38.0
    bar_h = 19.0
    block_h = cap_h + 2.0 * line_step + bar_gap + bar_h
    top_y = (H - block_h) / 2.0 - 6.0
    y1 = top_y + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _text_centered(cx, y1, "THINK.", fs, CREAM, tracking_em=-0.020)
    s2, m2 = _text_centered(cx, y2, "BUILD.", fs, CREAM, tracking_em=-0.020)
    s3, m3 = _text_centered(cx, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=-0.020)

    bar_y = y3 + bar_gap
    bar = (
        f'<rect x="{m3["left"]:.2f}" y="{bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Compact crisp single-fold glider (show_keel=False!) taking off cleanly in the right pocket
    plane_cx = m3["right"] + 30.0
    plane_cy = y2 - cap_h * 0.56
    plane_scale = 2.20
    plane_angle = -34.0

    p1, rev = _glider_tail_point(plane_cx, plane_cy, plane_scale, plane_angle, backoff=22.0)
    p0 = (m3["right"] + 16.0, y3 - cap_h * 0.24)
    c1 = (p0[0] + 24.0, p0[1] - 42.0)
    c2 = (p1[0] + rev[0] * 30.0, p1[1] + rev[1] * 30.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=6, radius=4.1, fill=TAO_BLUE)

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

    back = svg_wrap(bw, bh, "\n".join([s1, s2, s3, bar, trail, glider]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 92: LOWERCASE TBL + GLIDER (NIC'S LOWERCASE REQUEST)
# ---------------------------------------------------------------------------

def art_92_lowercase_tbl_glider(variant: str) -> dict:
    """92 — Bold tight-tracked lowercase think./build./launch. + single-fold glider + flush bar."""
    front = _front_tao_lowercase_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.6, 9.2
    W, H = bw * 72.0, bh * 72.0  # 763.2 x 662.4 pt
    cx = W * 0.5
    target_w = 594.0
    tr = -0.030

    m100 = _measure_text("launch.", 100.0, tracking_em=tr)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    asc_h = m100["cap_h"] * (fs / 100.0)

    # Crisp lowercase stack spacing (think/build/launch have zero descenders!)
    line_step = round(fs * 0.90, 1)
    bar_gap = 34.0
    bar_h = 19.0
    block_h = asc_h + 2.0 * line_step + bar_gap + bar_h
    top_y = (H - block_h) / 2.0 - 6.0
    y1 = top_y + asc_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _text_centered(cx, y1, "think.", fs, CREAM, tracking_em=tr)
    s2, _ = _text_centered(cx, y2, "build.", fs, CREAM, tracking_em=tr)
    s3, m3 = _text_centered(cx, y3, "launch.", fs, TAO_BLUE, tracking_em=tr)

    bar_y = y3 + bar_gap
    bar = (
        f'<rect x="{m3["left"]:.2f}" y="{bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Compact single-fold glider launching cleanly off the period of launch.
    plane_cx = m3["right"] + 32.0
    plane_cy = y2 - asc_h * 0.44
    plane_scale = 2.25
    plane_angle = -35.0

    p1, rev = _glider_tail_point(plane_cx, plane_cy, plane_scale, plane_angle, backoff=22.0)
    p0 = (m3["right"] + 15.0, y3 - asc_h * 0.18)
    c1 = (p0[0] + 26.0, p0[1] - 48.0)
    c2 = (p1[0] + rev[0] * 32.0, p1[1] + rev[1] * 32.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=6, radius=4.2, fill=TAO_BLUE)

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

    back = svg_wrap(bw, bh, "\n".join([s1, s2, s3, bar, trail, glider]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 93: VERTICAL BOOSTAO SPINE · TBL (MERRELL SPINE MEETS CONFERENCE)
# ---------------------------------------------------------------------------

def art_93_vertical_boostao_tbl(variant: str) -> dict:
    """93 — Tall vertical lowercase boostao + vertical Tao Blue spine bar + left-aligned TBL + glider."""
    front = _front_tao_only(size_in=1.65, glasses_col=CREAM)

    bw, bh = 10.6, 9.2
    W, H = bw * 72.0, bh * 72.0  # 763.2 x 662.4 pt

    # Right-column monumental stacked THINK. / BUILD. / LAUNCH.
    fs = 128.0
    tr = -0.020
    m_l = _measure_text("LAUNCH.", fs, tracking_em=tr)
    cap_h = m_l["cap_h"]
    line_step = 150.0
    stack_h = cap_h + 2.0 * line_step  # 392.5 pt

    # Solve vertical lowercase 'boostao' font size so its exact ink height == stack_h
    tr_v = -0.030
    mv100 = _measure_text("boostao", 100.0, tracking_em=tr_v)
    fs_v = round(100.0 * (stack_h / mv100["ink_w"]), 2)
    mv = _measure_text("boostao", fs_v, tracking_em=tr_v)
    vert_w = mv["cap_h"]  # Rotated -90deg horizontal footprint

    gap_text_bar = 22.0
    bar_w = 14.0
    gap_bar_tbl = 34.0
    total_w = vert_w + gap_text_bar + bar_w + gap_bar_tbl + m_l["ink_w"]

    left_x = (W - total_w) / 2.0
    top_y = (H - stack_h) / 2.0 - 6.0
    bot_y = top_y + stack_h

    # Vertical lowercase 'boostao' reading bottom-to-top, flush [top_y .. bot_y]
    vx = left_x + vert_w
    vy = bot_y + mv["ink_left_offset"]
    vert_boostao = (
        f'<g transform="translate({vx:.2f},{vy:.2f}) rotate(-90)">'
        f'<text x="0" y="0" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs_v:.2f}" '
        f'letter-spacing="{mv["letter_spacing"]:.2f}" fill="{CREAM}">boostao</text>'
        f"</g>"
    )

    # Tall vertical Tao Blue spine bar flush [top_y .. bot_y]
    bar_x = left_x + vert_w + gap_text_bar
    vert_bar = (
        f'<rect x="{bar_x:.2f}" y="{top_y:.2f}" width="{bar_w:.2f}" '
        f'height="{stack_h:.2f}" rx="{bar_w / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Left-aligned THINK. / BUILD. / LAUNCH.
    tbl_x = bar_x + bar_w + gap_bar_tbl
    y1 = top_y + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, m1 = _text_flush_left(tbl_x, y1, "THINK.", fs, CREAM, tracking_em=tr)
    s2, m2 = _text_flush_left(tbl_x, y2, "BUILD.", fs, CREAM, tracking_em=tr)
    s3, m3 = _text_flush_left(tbl_x, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=tr)

    # Compact single-fold glider soaring in the wide open pocket right of THINK./BUILD.
    plane_cx = m3["right"] - 22.0
    plane_cy = y1 + 14.0
    plane_scale = 2.45
    plane_angle = -26.0

    p1, rev = _glider_tail_point(plane_cx, plane_cy, plane_scale, plane_angle, backoff=24.0)
    p0 = (m2["right"] + 30.0, y2 - cap_h * 0.30)
    c1 = (p0[0] + 44.0, p0[1] - 26.0)
    c2 = (p1[0] + rev[0] * 40.0, p1[1] + rev[1] * 40.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=6, radius=4.3, fill=TAO_BLUE)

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

    back = svg_wrap(bw, bh, "\n".join([vert_boostao, vert_bar, s1, s2, s3, trail, glider]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 94: FRAMED CONFERENCE POSTER · TBL
# ---------------------------------------------------------------------------

def art_94_framed_conf_poster_tbl(variant: str) -> dict:
    """94 — Editorial Cream poster frame enclosing TBL, bottom-right raw Tao, top-right tiny glider."""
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

    # Size THINK. / BUILD. / LAUNCH. cleanly inside inner_w
    tr = -0.020
    m100 = _measure_text("LAUNCH.", 100.0, tracking_em=tr)
    fs = round(100.0 * ((inner_w - 8.0) / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)
    line_step = round(fs * 1.08, 1)

    y1 = fy + 58.0 + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _text_flush_left(inner_left, y1, "THINK.", fs, CREAM, tracking_em=tr)
    s2, _ = _text_flush_left(inner_left, y2, "BUILD.", fs, CREAM, tracking_em=tr)
    s3, _ = _text_flush_left(inner_left, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=tr)

    # Tiny crisp single-fold glider tucked cleanly in the top-right gallery pocket
    plane_cx = inner_right - 34.0
    plane_cy = fy + 92.0
    plane_scale = 2.05
    plane_angle = -26.0
    p1, rev = _glider_tail_point(plane_cx, plane_cy, plane_scale, plane_angle, backoff=18.0)
    p0 = (plane_cx - 72.0, plane_cy + 42.0)
    c1 = (p0[0] + 22.0, p0[1] - 6.0)
    c2 = (p1[0] + rev[0] * 24.0, p1[1] + rev[1] * 24.0)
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

    # Full-inner-width Tao Blue architectural divider rule below LAUNCH.
    rule_y = y3 + 44.0
    rule_h = 8.0
    rule = (
        f'<rect x="{inner_left:.2f}" y="{rule_y:.2f}" width="{inner_w:.2f}" '
        f'height="{rule_h:.2f}" rx="{rule_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Crisp raw Tao mark tucked cleanly in the bottom-right corner inside the frame
    tao_opt_h = 112.0
    tao_bottom = fy + fh_box - 40.0
    tao_svg, tm = _tao_by_bottom_right(
        opt_right=inner_right,
        opt_bottom=tao_bottom,
        opt_height=tao_opt_h,
        body_fill=TAO_BLUE,
        glasses_stroke=CREAM,
    )

    # Subtle bottom-left architectural bar balancing the raw Tao in the footer band
    accent_bar_h = 14.0
    accent_bar_y = tao_bottom - accent_bar_h
    accent_bar_w = 136.0
    accent_bar = (
        f'<rect x="{inner_left:.2f}" y="{accent_bar_y:.2f}" width="{accent_bar_w:.2f}" '
        f'height="{accent_bar_h:.2f}" rx="{accent_bar_h / 2.0:.2f}" fill="{CREAM}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([frame, s1, s2, s3, trail, glider, rule, accent_bar, tao_svg]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 95: ALPINE CROWN · TBL (QUÉBEC OUTDOOR MEETS CONFERENCE CLARITY)
# ---------------------------------------------------------------------------

def _compact_alpine_crown(
    x: float,
    y: float,
    width: float,
    height: float,
    stroke_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    stroke_w: float = 5.6,
) -> tuple[str, float]:
    """Crisp 3-peak occluded alpine silhouette + small winter sun + horizon rule (zero crossing strokes)."""
    sx = width / 600.0
    sy = height / 210.0

    def px(u: float) -> float:
        return x + u * sx

    def py(v: float) -> float:
        return y + v * sy

    base_y = py(202.0)

    # Foreground center peak + occluded left & right secondary peaks
    M_L = (px(166.0), base_y)
    M_P = (px(312.0), py(24.0))
    M_R = (px(456.0), base_y)

    L_L = (px(12.0), base_y)
    L_P = (px(134.0), py(78.0))
    L_R_full = (px(252.0), base_y)

    R_L_full = (px(382.0), base_y)
    R_P = (px(486.0), py(86.0))
    R_R = (px(588.0), base_y)

    I_LM = _line_intersect(L_P, L_R_full, M_L, M_P)
    I_MR = _line_intersect(R_L_full, R_P, M_P, M_R)

    sw_main = stroke_w
    sw_sec = round(stroke_w * 0.88, 2)
    L_stop = _move_toward(I_LM, L_P, sw_sec * 0.30)
    R_start = _move_toward(I_MR, R_P, sw_sec * 0.30)

    # Exact uniform-inset Tao Blue snow facets (guaranteed zero touch with mountain strokes)
    pad = sw_main * 1.85
    base_facet_y = base_y - pad
    horiz_a = (px(0.0), base_facet_y)
    horiz_b = (px(600.0), base_facet_y)

    # Center peak shaded right snow facet
    m_right_in = _offset_line(M_P, M_R, pad, side=1)
    m_left_in = _offset_line(M_L, M_P, pad, side=1)
    m_top_raw = _line_intersect(m_left_in[0], m_left_in[1], m_right_in[0], m_right_in[1])
    m_br = _line_intersect(m_right_in[0], m_right_in[1], horiz_a, horiz_b)
    m_apex = _move_toward(m_top_raw, m_br, pad * 0.50)
    m_bl = (px(344.0), base_facet_y)

    # Left peak shaded right snow facet (strictly outside center peak's left slope!)
    l_right_in = _offset_line(L_P, L_R_full, pad, side=1)
    l_left_in = _offset_line(L_L, L_P, pad, side=1)
    m_left_out = _offset_line(M_L, M_P, pad, side=-1)
    l_top_raw = _line_intersect(l_left_in[0], l_left_in[1], l_right_in[0], l_right_in[1])
    l_mid = _line_intersect(l_right_in[0], l_right_in[1], m_left_out[0], m_left_out[1])
    l_br = _line_intersect(m_left_out[0], m_left_out[1], horiz_a, horiz_b)
    l_apex = _move_toward(l_top_raw, l_mid, pad * 0.50)
    l_bl = (px(138.0), base_facet_y)

    # Refined compact winter sun sitting cleanly in open upper-right sky pocket (generous clearance!)
    sun_cx = px(442.0)
    sun_cy = py(44.0)
    sun_r = 25.0 * min(sx, sy)

    parts = [
        f'<circle cx="{sun_cx:.2f}" cy="{sun_cy:.2f}" r="{sun_r:.2f}" fill="{accent_col}"/>',
        (
            f'<polygon points="{l_apex[0]:.2f},{l_apex[1]:.2f} {l_mid[0]:.2f},{l_mid[1]:.2f} '
            f'{l_br[0]:.2f},{l_br[1]:.2f} {l_bl[0]:.2f},{l_bl[1]:.2f}" fill="{accent_col}"/>'
        ),
        (
            f'<polygon points="{m_apex[0]:.2f},{m_apex[1]:.2f} {m_br[0]:.2f},{m_br[1]:.2f} '
            f'{m_bl[0]:.2f},{m_bl[1]:.2f}" fill="{accent_col}"/>'
        ),
        (
            f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
            f'fill="none" stroke="{stroke_col}" stroke-width="{sw_sec:.2f}" '
            f'stroke-linejoin="round" stroke-linecap="butt"/>'
        ),
        (
            f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
            f'fill="none" stroke="{stroke_col}" stroke-width="{sw_sec:.2f}" '
            f'stroke-linejoin="round" stroke-linecap="butt"/>'
        ),
        (
            f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
            f'fill="none" stroke="{stroke_col}" stroke-width="{sw_main:.2f}" '
            f'stroke-linejoin="round" stroke-linecap="round"/>'
        ),
        (
            f'<line x1="{x:.2f}" y1="{base_y + sw_main * 0.28:.2f}" '
            f'x2="{x + width:.2f}" y2="{base_y + sw_main * 0.28:.2f}" '
            f'stroke="{stroke_col}" stroke-width="{max(4.4, sw_main * 0.85):.2f}" stroke-linecap="round"/>'
        ),
    ]
    return "\n".join(parts), base_y + sw_main * 0.28


def art_95_alpine_crown_tbl(variant: str) -> dict:
    """95 — Compact occluded 3-peak alpine crown + winter sun above monumental THINK./BUILD./LAUNCH."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.4, 10.6
    W, H = bw * 72.0, bh * 72.0  # 748.8 x 763.2 pt
    cx = W * 0.5
    span_w = 626.0
    left_x = cx - span_w * 0.5

    # Compact occluded 3-peak alpine silhouette + winter sun spanning exact LAUNCH. width
    crown_h = 192.0
    crown_top = 26.0
    crown_svg, horizon_y = _compact_alpine_crown(
        x=left_x,
        y=crown_top,
        width=span_w,
        height=crown_h,
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=5.8,
    )

    # Monumental centered THINK. / BUILD. / LAUNCH. directly beneath alpine horizon (zero Boostao on back!)
    tr = -0.020
    m100 = _measure_text("LAUNCH.", 100.0, tracking_em=tr)
    fs = round(100.0 * (span_w / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)
    line_step = round(fs * 1.02, 1)

    y1 = horizon_y + 42.0 + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _text_centered(cx, y1, "THINK.", fs, CREAM, tracking_em=tr)
    s2, _ = _text_centered(cx, y2, "BUILD.", fs, CREAM, tracking_em=tr)
    s3, m3 = _text_centered(cx, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=tr)

    bar_y = y3 + 34.0
    bar_h = 18.0
    bar = (
        f'<rect x="{m3["left"]:.2f}" y="{bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([crown_svg, s1, s2, s3, bar]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 96: GROS LOWERCASE BOOSTAO · MICRO TBL
# ---------------------------------------------------------------------------

def art_96_gros_lowercase_boostao_tbl(variant: str) -> dict:
    """96 — 10.6" monumental tight-tracked lowercase boostao + flush Tao Blue bar + micro THINK · BUILD · LAUNCH."""
    front = _front_tao_only(size_in=1.65, glasses_col=CREAM)

    bw, bh = 11.0, 4.4
    W, H = bw * 72.0, bh * 72.0  # 792.0 x 316.8 pt
    cx = W * 0.5

    # Exact 10.6" (763.2pt) monumental tight-tracked lowercase 'boostao'
    target_w = 10.6 * 72.0  # 763.2 pt
    tr = -0.035
    m100 = _measure_text("boostao", 100.0, tracking_em=tr)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    m_b = _measure_text("boostao", fs, tracking_em=tr)

    bar_gap = 26.0
    bar_h = 20.0
    sub_gap = 34.0
    sub_fs = 31.0
    sub_tr = 0.14
    sub_cap_h = _measure_text("THINK", sub_fs, tracking_em=sub_tr)["cap_h"]

    total_h = m_b["cap_h"] + bar_gap + bar_h + sub_gap + sub_cap_h
    top_y = (H - total_h) / 2.0 - 2.0
    baseline_y = top_y + m_b["cap_h"]

    b_svg, bm = _text_centered(cx, baseline_y, "boostao", fs, CREAM, tracking_em=tr)

    bar_y = baseline_y + bar_gap
    bar = (
        f'<rect x="{bm["left"]:.2f}" y="{bar_y:.2f}" width="{bm["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Clean micro THINK · BUILD · LAUNCH centered optically beneath the bar
    sub_baseline = bar_y + bar_h + sub_gap + sub_cap_h
    dot_r = 4.4
    dot_gap = 20.0
    m_t = _measure_text("THINK", sub_fs, tracking_em=sub_tr)
    m_bu = _measure_text("BUILD", sub_fs, tracking_em=sub_tr)
    m_la = _measure_text("LAUNCH", sub_fs, tracking_em=sub_tr)
    sub_total_w = m_t["ink_w"] + m_bu["ink_w"] + m_la["ink_w"] + 2.0 * (2.0 * dot_gap + 2.0 * dot_r)
    sx = cx - sub_total_w * 0.5
    mid_y = sub_baseline - sub_cap_h * 0.50

    t_svg, tm = _text_flush_left(sx, sub_baseline, "THINK", sub_fs, CREAM, tracking_em=sub_tr)
    d1_x = tm["right"] + dot_gap + dot_r
    bu_svg, bum = _text_flush_left(d1_x + dot_r + dot_gap, sub_baseline, "BUILD", sub_fs, CREAM, tracking_em=sub_tr)
    d2_x = bum["right"] + dot_gap + dot_r
    la_svg, _ = _text_flush_left(d2_x + dot_r + dot_gap, sub_baseline, "LAUNCH", sub_fs, TAO_BLUE, tracking_em=sub_tr)

    dot1 = f'<circle cx="{d1_x:.2f}" cy="{mid_y:.2f}" r="{dot_r:.2f}" fill="{TAO_BLUE}"/>'
    dot2 = f'<circle cx="{d2_x:.2f}" cy="{mid_y:.2f}" r="{dot_r:.2f}" fill="{TAO_BLUE}"/>'

    back = svg_wrap(bw, bh, "\n".join([b_svg, bar, t_svg, dot1, bu_svg, dot2, la_svg]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 97: MONUMENTAL RAW TAO · ONE-LINE TBL (61 × TBL SYNTHESIS)
# ---------------------------------------------------------------------------

def art_97_monumental_tao_tbl(variant: str) -> dict:
    """97 — Huge 5.8" raw electric Tao (White glasses) above crisp one-line THINK. BUILD. LAUNCH."""
    front = _front_lowercase_boostao_bar_only(width_in=3.4)

    bw, bh = 10.2, 9.6
    W, H = bw * 72.0, bh * 72.0  # 734.4 x 691.2 pt
    cx = W * 0.5

    # Exact 5.8" optical height raw electric Tao (TAO_BLUE + crisp WHITE glasses)
    tao_opt_h = 5.8 * 72.0  # 417.6 pt
    tao_size = tao_opt_h * (24.0 / 19.15)  # 523.36 pt
    tao_top = 30.0
    tao_cy = tao_top + tao_opt_h * 0.5
    tao_bottom = tao_top + tao_opt_h  # 447.6 pt
    tao_svg = _tao_centered(cx, tao_cy, tao_size, TAO_BLUE, WHITE)

    # Crisp one-line THINK. BUILD. LAUNCH. (Cream + Tao Blue LAUNCH.) with mathematically symmetric word gaps
    tbl_tr = 0.015
    word_gap = 24.0
    target_line_w = 664.0
    m100_t = _measure_text("THINK.", 100.0, tracking_em=tbl_tr)
    m100_b = _measure_text("BUILD.", 100.0, tracking_em=tbl_tr)
    m100_l = _measure_text("LAUNCH.", 100.0, tracking_em=tbl_tr)
    words_100 = m100_t["ink_w"] + m100_b["ink_w"] + m100_l["ink_w"]
    tbl_fs = round(100.0 * ((target_line_w - 2.0 * word_gap) / words_100), 2)

    mt = _measure_text("THINK.", tbl_fs, tracking_em=tbl_tr)
    mb = _measure_text("BUILD.", tbl_fs, tracking_em=tbl_tr)
    ml = _measure_text("LAUNCH.", tbl_fs, tracking_em=tbl_tr)
    actual_w = mt["ink_w"] + mb["ink_w"] + ml["ink_w"] + 2.0 * word_gap
    start_x = cx - actual_w * 0.5

    tbl_baseline = tao_bottom + 72.0 + mt["cap_h"]
    t_svg, tm = _text_flush_left(start_x, tbl_baseline, "THINK.", tbl_fs, CREAM, tracking_em=tbl_tr)
    b_svg, bm = _text_flush_left(tm["right"] + word_gap, tbl_baseline, "BUILD.", tbl_fs, CREAM, tracking_em=tbl_tr)
    l_svg, lm = _text_flush_left(bm["right"] + word_gap, tbl_baseline, "LAUNCH.", tbl_fs, TAO_BLUE, tracking_em=tbl_tr)

    # Optically flush Cream datum bar grounding the one-line manifesto (echoes Option 61)
    bar_y = tbl_baseline + 32.0
    bar_h = 13.0
    bar = (
        f'<rect x="{tm["left"]:.2f}" y="{bar_y:.2f}" width="{lm["right"] - tm["left"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{CREAM}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([tao_svg, t_svg, b_svg, l_svg, bar]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 98: STEPPED DIAGONAL · TBL (SWISS STAIRCASE TYPOGRAPHY + SOARING GLIDER)
# ---------------------------------------------------------------------------

def art_98_stepped_diagonal_tbl(variant: str) -> dict:
    """98 — Modern Swiss stepped staircase THINK. (left) -> BUILD. (center) -> LAUNCH. (right) + soaring glider."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.8, 9.2
    W, H = bw * 72.0, bh * 72.0  # 777.6 x 662.4 pt
    margin_x = 28.0
    tr = -0.020
    fs = 114.0

    m_t = _measure_text("THINK.", fs, tracking_em=tr)
    m_b = _measure_text("BUILD.", fs, tracking_em=tr)
    m_l = _measure_text("LAUNCH.", fs, tracking_em=tr)
    cap_h = m_l["cap_h"]

    # Pure linear Swiss diagonal step: THINK. flush-left, LAUNCH. flush-right, BUILD. exact midpoint
    x_left_1 = margin_x
    x_right_3 = W - margin_x
    x_left_3 = x_right_3 - m_l["ink_w"]
    x_left_2 = 0.5 * (x_left_1 + x_left_3)

    line_step = 148.0
    bar_gap = 34.0
    bar_h = 16.0
    block_h = cap_h + 2.0 * line_step + bar_gap + bar_h
    top_y = (H - block_h) / 2.0 - 6.0
    y1 = top_y + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, m1 = _text_flush_left(x_left_1, y1, "THINK.", fs, CREAM, tracking_em=tr)
    s2, m2 = _text_flush_left(x_left_2, y2, "BUILD.", fs, CREAM, tracking_em=tr)
    s3, m3 = _text_flush_right(x_right_3, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=tr)

    # Flush Tao Blue anchor bar directly beneath LAUNCH.
    bar_y = y3 + bar_gap
    bar = (
        f'<rect x="{m3["left"]:.2f}" y="{bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Compact soaring single-fold glider ascending cleanly into the open upper-right gallery pocket
    plane_cx = W - margin_x - 62.0
    plane_cy = y1 - 8.0
    plane_scale = 2.65
    plane_angle = -24.0

    p1, rev = _glider_tail_point(plane_cx, plane_cy, plane_scale, plane_angle, backoff=24.0)
    p0 = (m2["right"] + 38.0, y2 - cap_h * 0.22)
    c1 = (p0[0] + 44.0, p0[1] - 34.0)
    c2 = (p1[0] + rev[0] * 50.0, p1[1] + rev[1] * 50.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=7, radius=4.4, fill=TAO_BLUE)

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

    back = svg_wrap(bw, bh, "\n".join([s1, s2, s3, bar, trail, glider]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# BATCH 6 TRACK 4 REGISTRY — CONFERENCE & THINK. BUILD. LAUNCH. (OPTIONS 91–98)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "91",
        "slug": "91-conf-64-refined-glider",
        "name": "Conf 64 Refined Glider",
        "sub": "Perfected 64 · Centered THINK. / BUILD. / LAUNCH. + single-fold glider",
        "batch": 6,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Conf",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Perfected conference edition of Option 64 on stocked Noir: subtle Tao + Boostao left-chest "
            "lockup paired with centered monumental THINK. / BUILD. / LAUNCH., a flush Tao Blue bar, and "
            "a crisp single-fold compact origami glider (zero double-keel) taking off cleanly on the right."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 91 (Conf 64 Refined Glider).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.60\" × 9.20\"): THINK. / BUILD. / LAUNCH. centré monumental + barre alignée + avion origami pli unique.\n"
            "Fichiers PDF vectoriels: 91-conf-64-refined-glider-front.pdf & 91-conf-64-refined-glider-back.pdf."
        ),
        "builder": art_91_conf_64_refined_glider,
    },
    {
        "num": "92",
        "slug": "92-lowercase-tbl-glider",
        "name": "Lowercase TBL + Glider",
        "sub": "Tight-tracked lowercase think. / build. / launch. + single-fold glider",
        "batch": 6,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Lower",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Direct answer to Nic's lowercase test on stocked Noir: Tao + lowercase boostao on the left "
            "chest, and centered tight-tracked lowercase think. / build. / launch. on the back with a "
            "compact single-fold glider launching off the period and an optically flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 92 (Lowercase TBL + Glider).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + boostao minuscule + barre alignée Bleu Tao.\n"
            "• Dos complet (10.60\" × 9.20\"): think. / build. / launch. en minuscules serrées centrées + avion origami pli unique + barre alignée.\n"
            "Fichiers PDF vectoriels: 92-lowercase-tbl-glider-front.pdf & 92-lowercase-tbl-glider-back.pdf."
        ),
        "builder": art_92_lowercase_tbl_glider,
    },
    {
        "num": "93",
        "slug": "93-vertical-boostao-tbl",
        "name": "Vertical boostao · TBL",
        "sub": "Vertical lowercase boostao + Tao Blue spine bar & left-aligned TBL",
        "batch": 6,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Spine",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Merrell vertical spine architecture meets conference clarity on stocked Noir: raw Tao left-chest "
            "hit up front, and a tall vertical lowercase boostao + vertical Tao Blue spine bar framing "
            "left-aligned THINK. / BUILD. / LAUNCH. and a compact single-fold glider on the back."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 93 (Vertical boostao · TBL).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute Bleu Tao.\n"
            "• Dos complet (10.60\" × 9.20\"): boostao minuscule vertical + barre verticale Bleu Tao + THINK. / BUILD. / LAUNCH. aligné à gauche + avion pli unique.\n"
            "Fichiers PDF vectoriels: 93-vertical-boostao-tbl-front.pdf & 93-vertical-boostao-tbl-back.pdf."
        ),
        "builder": art_93_vertical_boostao_tbl,
    },
    {
        "num": "94",
        "slug": "94-framed-conf-poster-tbl",
        "name": "Framed Conf Poster · TBL",
        "sub": "Cream poster frame + THINK. / BUILD. / LAUNCH., corner Tao & glider",
        "batch": 6,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Poster",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Swiss gallery poster discipline on stocked Noir: subtle Tao + Boostao left-chest lockup, "
            "and a crisp Sunlit Cream rectangular poster frame on the back enclosing monumental THINK. / "
            "BUILD. / LAUNCH., a tiny single-fold glider top-right, and a crisp raw Tao mark tucked bottom-right."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 94 (Framed Conf Poster · TBL).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.20\" × 10.80\"): Cadre éditorial Crème + THINK. / BUILD. / LAUNCH. + petit avion haut-droite + Tao brut bas-droite.\n"
            "Fichiers PDF vectoriels: 94-framed-conf-poster-tbl-front.pdf & 94-framed-conf-poster-tbl-back.pdf."
        ),
        "builder": art_94_framed_conf_poster_tbl,
    },
    {
        "num": "95",
        "slug": "95-alpine-crown-tbl",
        "name": "Alpine Crown · TBL",
        "sub": "Occluded 3-peak alpine crown & winter sun above THINK. / BUILD. / LAUNCH.",
        "batch": 6,
        "category": "tbl",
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
            "Bridges conference legibility and Québec outdoor identity on stocked Noir: Tao + Boostao on "
            "the left chest, then a compact occluded 3-peak alpine silhouette with Tao Blue snow facets "
            "and winter sun crowning monumental THINK. / BUILD. / LAUNCH. — zero redundant Boostao on back."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 95 (Alpine Crown · TBL).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.40\" × 10.60\"): Couronne alpine 3 sommets avec facettes Bleu Tao & soleil d'hiver au-dessus de THINK. / BUILD. / LAUNCH.\n"
            "Fichiers PDF vectoriels: 95-alpine-crown-tbl-front.pdf & 95-alpine-crown-tbl-back.pdf."
        ),
        "builder": art_95_alpine_crown_tbl,
    },
    {
        "num": "96",
        "slug": "96-gros-lowercase-boostao-tbl",
        "name": "Gros Lowercase boostao",
        "sub": "10.6\" lowercase boostao + flush bar & micro THINK · BUILD · LAUNCH",
        "batch": 6,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Gros",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Nic's 'un gros BOOSTAO' tested in razor-tight lowercase across the upper back: raw Tao left-chest "
            "mark up front, paired with a full 10.6\" bold lowercase boostao underscored by an optically flush "
            "Tao Blue bar and crisp wide-tracked micro THINK · BUILD · LAUNCH below."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 96 (Gros Lowercase boostao).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute Bleu Tao.\n"
            "• Haut du dos (11.00\" × 4.40\"): Gros boostao minuscule (10.6\" de large) + barre alignée Bleu Tao + micro THINK · BUILD · LAUNCH.\n"
            "Fichiers PDF vectoriels: 96-gros-lowercase-boostao-tbl-front.pdf & 96-gros-lowercase-boostao-tbl-back.pdf."
        ),
        "builder": art_96_gros_lowercase_boostao_tbl,
    },
    {
        "num": "97",
        "slug": "97-monumental-tao-tbl",
        "name": "Monumental Tao · TBL",
        "sub": "5.8\" raw electric Tao (White glasses) above crisp one-line THINK. BUILD. LAUNCH.",
        "batch": 6,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 3 Col",
        "setup_badge": "Noir 3-Ink Icon",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Tao Blue", TAO_BLUE), ("Crisp White", WHITE), ("Sunlit Cream", CREAM)],
        "desc": (
            "Unites Nic's two hits — Option 61 Monumental Raw Tao and THINK. BUILD. LAUNCH.: clean lowercase "
            "boostao + flush bar on the left chest, and a massive 5.8\" raw electric Tao (Tao Blue + crisp "
            "White glasses) centered above one-line THINK. BUILD. LAUNCH. and a flush Sunlit Cream datum bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 97 (Monumental Tao · TBL).\n"
            "Décoration: Sérigraphie 3 couleurs (Bleu Tao #11AEED, Blanc Pur #FFFFFF, Crème #F2EFE9).\n"
            "• Poitrine gauche (3.40\" × 1.05\"): boostao minuscule Crème + barre Bleu Tao alignée.\n"
            "• Dos complet (10.20\" × 9.60\"): Grand Tao brut 5.8\" (Bleu Tao + lunettes blanches) au-dessus de THINK. BUILD. LAUNCH. sur une ligne + barre Crème.\n"
            "Fichiers PDF vectoriels: 97-monumental-tao-tbl-front.pdf & 97-monumental-tao-tbl-back.pdf."
        ),
        "builder": art_97_monumental_tao_tbl,
    },
    {
        "num": "98",
        "slug": "98-stepped-diagonal-tbl",
        "name": "Stepped Diagonal · TBL",
        "sub": "Swiss stepped THINK. → BUILD. → LAUNCH. + compact single-fold glider",
        "batch": 6,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Swiss",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Modern Swiss stepped staircase composition on stocked Noir: Tao + Boostao left-chest lockup, "
            "with THINK. (left), BUILD. (center), and Tao Blue LAUNCH. (right + flush bar) stepping cleanly "
            "across the back while a compact single-fold glider soars into the open upper-right sky."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 98 (Stepped Diagonal · TBL).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.80\" × 9.20\"): Escalier typographique suisse THINK. → BUILD. → LAUNCH. + barre alignée + avion origami pli unique.\n"
            "Fichiers PDF vectoriels: 98-stepped-diagonal-tbl-front.pdf & 98-stepped-diagonal-tbl-back.pdf."
        ),
        "builder": art_98_stepped_diagonal_tbl,
    },
]

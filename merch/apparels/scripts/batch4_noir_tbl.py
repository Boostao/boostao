#!/usr/bin/env python3
"""
Boostao Apparel Batch 4 — Noir THINK. BUILD. LAUNCH. Oversized Tee Series (Options 46–51).

Designed directly from François, Nic, and Bruno's Teams convergence feedback:
  • Unanimous blank: Oversized 190 GSM Tee in Noir (50× Stocked) — zero Naturel, zero Charbon.
  • Zero "MONTREAL" or fake coordinates anywhere.
  • Zero redundant "Boostao" on back when front chest already carries Boostao.
  • Official 24×24 Tao mark, zero-bleed paper glider, optically flush typography, and
    Bruno's 5 minimal Workshop room icons (all sourced from primitives.py).

Options:
  • 46 — Pure Stacked Manifesto      (Front: Tao+Boostao+bar · Back: Monumental THINK./BUILD./LAUNCH.)
  • 47 — TBL + Raw Tao Hero          (Front: Boostao+bar · Back: THINK./BUILD./LAUNCH. + raw Tao)
  • 48 — TBL Glider Takeoff          (Front: Tao+Boostao · Back: THINK./BUILD./LAUNCH. + dotted arc & glider)
  • 49 — TBL Shoulder-Blade Band     (Front: Raw Tao · Back: Wide horizontal THINK · BUILD · LAUNCH + Tao)
  • 50 — Five Icons × TBL Synthesis  (Front: Tao+Boostao+bar · Back: 5 room icons + THINK./BUILD./LAUNCH.)
  • 51 — TBL + Tao Front Hero        (Front-only center chest lockup + Boostao baseline rule · Blank back)
"""
from __future__ import annotations

import math

from primitives import (
    CREAM,
    TAO_BLUE,
    WHITE,
    boostao_lockup,
    boostao_wordmark,
    boostao_wordmark_bar,
    measure_wordmark,
    paper_plane_outline,
    pil_font,
    room_icon,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)

NOIR_ONLY_TEE_COLORS = [
    {
        "key": "noir",
        "label": "Noir",
        "hex": "#161719",
        "swatch": "#161719",
        "variant": "dark",
        "front_blank": "tee_noir_front",
        "back_blank": "tee_noir_back",
    },
]

# Calibrated optical sidebearings (fraction of font_size) for Outfit-ExtraBold uppercase
# Measured against Outfit-ExtraBold.ttf pixel ink masks so T, B, L align optically flush.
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
}


# ---------------------------------------------------------------------------
# Precision Optical Typography & Asset Helpers
# ---------------------------------------------------------------------------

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


def _display_flush_left(
    ink_left: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = -0.02,
) -> tuple[str, dict[str, float]]:
    """Render Outfit-ExtraBold display text whose optical left ink edge sits on ink_left."""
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


def _display_centered(
    cx: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = -0.015,
) -> tuple[str, dict[str, float]]:
    """Render Outfit-ExtraBold display text optically centered on cx."""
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
    """Place official 24×24 Tao mark so its exact optical bounding center sits on (cx, cy)."""
    s = size / 24.0
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _tao_by_bounds(
    opt_right: float,
    opt_bottom: float,
    opt_width: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = WHITE,
) -> tuple[str, dict[str, float]]:
    """Place official Tao mark flush to opt_right & opt_bottom with exact optical width."""
    size = opt_width * (24.0 / 18.76)
    s = size / 24.0
    opt_h = 19.15 * s
    opt_left = opt_right - opt_width
    opt_top = opt_bottom - opt_h
    x = opt_left - 2.62 * s
    y = opt_top - 2.40 * s
    svg = tao_filled(x, y, size, body_fill, glasses_stroke)
    return svg, {
        "left": opt_left,
        "right": opt_right,
        "top": opt_top,
        "bottom": opt_bottom,
        "width": opt_width,
        "height": opt_h,
        "size": size,
    }


def _front_tao_boostao_bar(
    width_in: float = 3.6,
    glasses_col: str = CREAM,
) -> tuple[float, float, str, str]:
    """Crisp left-chest Tao + Boostao + single optically flush Tao Blue bar."""
    fw, fh = width_in, 1.15
    Wf, Hf = fw * 72.0, fh * 72.0
    target_w = round(Wf - 26.0, 2)
    tao_s, fs, gap = solve_lockup_scale_for_width(target_w)
    # First measure total height to center vertically inside Hf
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


def _front_tao_boostao_clean(
    width_in: float = 3.5,
    glasses_col: str = CREAM,
) -> tuple[float, float, str, str]:
    """Clean left-chest Tao + Boostao lockup without bar."""
    fw, fh = width_in, 0.95
    Wf, Hf = fw * 72.0, fh * 72.0
    target_w = round(Wf - 24.0, 2)
    tao_s, fs, gap = solve_lockup_scale_for_width(target_w)
    _, probe = boostao_lockup(
        x=0.0,
        y=0.0,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=glasses_col,
        bar_style="none",
        font_size=fs,
        gap=gap,
    )
    y0 = max(6.0, (Hf - probe["height"]) / 2.0)
    lock, _ = boostao_lockup(
        x=(Wf - target_w) / 2.0,
        y=y0,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=glasses_col,
        bar_style="none",
        font_size=fs,
        gap=gap,
    )
    return (fw, fh, "left_chest", svg_wrap(fw, fh, lock))


def _front_boostao_bar_only(width_in: float = 3.4) -> tuple[float, float, str, str]:
    """Clean left-chest Boostao wordmark + optically flush Tao Blue bar."""
    fw, fh = width_in, 1.05
    Wf, Hf = fw * 72.0, fh * 72.0
    target_w = round(Wf - 24.0, 2)
    m100 = measure_wordmark("Boostao", 100.0)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    _, probe = boostao_wordmark_bar(
        cx=Wf / 2.0,
        baseline_y=50.0,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=6.8,
        bar_gap=11.0,
    )
    total_h = probe["bottom"] - probe["top"]
    shift_y = (Hf - total_h) / 2.0 - probe["top"]
    svg, _ = boostao_wordmark_bar(
        cx=Wf / 2.0,
        baseline_y=50.0 + shift_y,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=6.8,
        bar_gap=11.0,
    )
    return (fw, fh, "left_chest", svg_wrap(fw, fh, svg))


def _front_tao_only(
    size_in: float = 1.65,
    glasses_col: str = CREAM,
) -> tuple[float, float, str, str]:
    """Standalone raw official Tao left-chest mark."""
    W = size_in * 72.0
    svg = svg_wrap(size_in, size_in, _tao_centered(W * 0.5, W * 0.5, W * 0.92, TAO_BLUE, glasses_col))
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
    """Arc-length-uniform circular dots along a cubic Bezier (zero SVG dash quirks)."""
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
        # Binary-like linear scan (samples=400 is trivial)
        idx = 0
        while idx < samples and cum[idx + 1] < target:
            idx += 1
        seg = max(1e-6, cum[idx + 1] - cum[idx])
        frac = (target - cum[idx]) / seg
        dx = pts[idx][0] + frac * (pts[idx + 1][0] - pts[idx][0])
        dy = pts[idx][1] + frac * (pts[idx + 1][1] - pts[idx][1])
        circles.append(f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="{radius:.2f}" fill="{fill}"/>')
    return "\n".join(circles)


# ---------------------------------------------------------------------------
# THE 6 NOIR THINK. BUILD. LAUNCH. OVERSIZED TEES (OPTIONS 46–51)
# ---------------------------------------------------------------------------

def art_46_noir_tbl_pure_type(variant: str) -> dict:
    """46 — Front: Tao + Boostao + flush bar (3.6"). Back: PURE monumental THINK. / BUILD. / LAUNCH. + datum bar."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.2, 9.2
    W, H = bw * 72.0, bh * 72.0  # 734.4 x 662.4 pt
    margin_x = 34.0
    target_w = W - 2.0 * margin_x  # 666.4 pt

    # Solve exact font size so LAUNCH. spans target_w optically
    m100 = _measure_display("LAUNCH.", 100.0, tracking_em=-0.02)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)

    line_step = round(fs * 1.03, 1)
    bar_gap = 42.0
    bar_h = 22.0
    block_h = cap_h + 2.0 * line_step + bar_gap + bar_h
    top_y = (H - block_h) / 2.0 - 8.0  # Slight optical lift on upper back
    y1 = top_y + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _display_flush_left(margin_x, y1, "THINK.", fs, CREAM, tracking_em=-0.02)
    s2, _ = _display_flush_left(margin_x, y2, "BUILD.", fs, CREAM, tracking_em=-0.02)
    s3, m3 = _display_flush_left(margin_x, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=-0.02)

    bar_y = y3 + bar_gap
    bar = (
        f'<rect x="{margin_x:.2f}" y="{bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([s1, s2, s3, bar]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_47_noir_tbl_tao_hero(variant: str) -> dict:
    """47 — Front: Boostao + flush bar (3.4"). Back: Stacked THINK. / BUILD. / LAUNCH. paired with raw Tao alongside LAUNCH."""
    front = _front_boostao_bar_only(width_in=3.4)

    bw, bh = 10.4, 9.6
    W, H = bw * 72.0, bh * 72.0  # 748.8 x 691.2 pt
    margin_x = 32.0
    span_w = W - 2.0 * margin_x  # 684.8 pt

    # Size stacked type so LAUNCH. (~495pt) leaves clean architectural room for crisp raw Tao right alongside
    fs = 117.0
    m_launch = _measure_display("LAUNCH.", fs, tracking_em=-0.02)
    cap_h = m_launch["cap_h"]
    line_step = 142.0
    bar_gap = 40.0
    bar_h = 16.0

    block_h = cap_h + 2.0 * line_step + bar_gap + bar_h
    top_y = (H - block_h) / 2.0 - 16.0
    y1 = top_y + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _display_flush_left(margin_x, y1, "THINK.", fs, CREAM, tracking_em=-0.02)
    s2, _ = _display_flush_left(margin_x, y2, "BUILD.", fs, CREAM, tracking_em=-0.02)
    s3, m3 = _display_flush_left(margin_x, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=-0.02)

    # Crisp raw Tao (TAO_BLUE + WHITE glasses) anchored neatly alongside LAUNCH., flush right & flush baseline
    tao_gap = 34.0
    tao_opt_w = (W - margin_x) - (m3["right"] + tao_gap)
    tao_svg, _ = _tao_by_bounds(
        opt_right=W - margin_x,
        opt_bottom=y3,
        opt_width=tao_opt_w,
        body_fill=TAO_BLUE,
        glasses_stroke=WHITE,
    )

    # Crisp flush Cream datum bar unifying LAUNCH. + Tao across exact [margin_x .. W - margin_x]
    bar_y = y3 + bar_gap
    bar = (
        f'<rect x="{margin_x:.2f}" y="{bar_y:.2f}" width="{span_w:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{CREAM}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([s1, s2, s3, tao_svg, bar]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_48_noir_tbl_glider_arc(variant: str) -> dict:
    """48 — Front: Tao + Boostao (3.5"). Back: Stacked THINK. / BUILD. / LAUNCH. + zero-bleed glider & sweeping dotted arc."""
    front = _front_tao_boostao_clean(width_in=3.5, glasses_col=CREAM)

    bw, bh = 10.6, 10.2
    W, H = bw * 72.0, bh * 72.0  # 763.2 x 734.4 pt
    margin_x = 34.0

    # Position stacked THINK. / BUILD. / LAUNCH. cleanly in mid/lower-left so upper-right sky opens for climb
    fs = 110.0
    line_step = 134.0
    y1 = 304.0
    y2 = y1 + line_step  # 438.0
    y3 = y2 + line_step  # 572.0

    s1, _ = _display_flush_left(margin_x, y1, "THINK.", fs, CREAM, tracking_em=-0.02)
    s2, _ = _display_flush_left(margin_x, y2, "BUILD.", fs, CREAM, tracking_em=-0.02)
    s3, m3 = _display_flush_left(margin_x, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=-0.02)

    # Flush datum bar beneath LAUNCH. grounding the takeoff
    bar_y = y3 + 38.0
    bar = (
        f'<rect x="{margin_x:.2f}" y="{bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="15.00" rx="7.50" fill="{CREAM}"/>'
    )

    # Zero-bleed origami paper plane soaring upward-right at -32 deg in upper-right sky
    plane_cx, plane_cy = 656.0, 152.0
    plane_scale = 4.2
    plane_angle = -32.0
    plane_svg = paper_plane_outline(
        cx=plane_cx,
        cy=plane_cy,
        scale=plane_scale,
        angle_deg=plane_angle,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.05,
    )

    # Exact world-space tail notch V=(-7.5, 1.5) of plane to align arc tangent seamlessly
    rad = math.radians(plane_angle)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    tail_x = plane_cx + (-7.5 * cos_a - 1.5 * sin_a) * plane_scale
    tail_y = plane_cy + (-7.5 * sin_a + 1.5 * cos_a) * plane_scale

    # End arc 34pt cleanly behind tail along reverse heading (-cos_a, -sin_a)
    p1 = (tail_x - 34.0 * cos_a, tail_y - 34.0 * sin_a)
    # Control point C2 sits strictly along reverse heading so arrival is 100% tangent to plane
    c2 = (p1[0] - 110.0 * cos_a, p1[1] - 110.0 * sin_a)
    # Start arc cleanly 28pt right of LAUNCH. at mid-cap height, sweeping smoothly upward-right
    p0 = (m3["right"] + 28.0, y3 - m3["cap_h"] * 0.42)
    c1 = (p0[0] + 44.0, p0[1] - 146.0)

    dots_svg = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=15, radius=5.6, fill=TAO_BLUE)

    back = svg_wrap(bw, bh, "\n".join([s1, s2, s3, bar, dots_svg, plane_svg]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_49_noir_tbl_horizontal_band(variant: str) -> dict:
    """49 — Front: Raw Tao (1.65"). Back: Sleek wide horizontal THINK · BUILD · LAUNCH editorial band + centered small Tao."""
    front = _front_tao_only(size_in=1.65, glasses_col=CREAM)

    bw, bh = 10.8, 5.4
    W, H = bw * 72.0, bh * 72.0  # 777.6 x 388.8 pt
    cx = W / 2.0
    margin_x = 24.0
    span_w = W - 2.0 * margin_x  # 729.6 pt

    # Solve exact font size so THINK · BUILD · LAUNCH fills 716pt cleanly inside the 729.6pt architectural rules
    tracking_em = 0.06
    dot_r = 7.2
    dot_gap = 22.0  # clear space on each side of separator dot
    sep_total = 2.0 * (2.0 * dot_gap + 2.0 * dot_r)  # two separators

    m_t100 = _measure_display("THINK", 100.0, tracking_em=tracking_em)
    m_b100 = _measure_display("BUILD", 100.0, tracking_em=tracking_em)
    m_l100 = _measure_display("LAUNCH", 100.0, tracking_em=tracking_em)
    words_w100 = m_t100["ink_w"] + m_b100["ink_w"] + m_l100["ink_w"]

    target_band_w = span_w - 14.0  # 715.6 pt
    fs = round(100.0 * ((target_band_w - sep_total) / words_w100), 2)

    m_t = _measure_display("THINK", fs, tracking_em=tracking_em)
    m_b = _measure_display("BUILD", fs, tracking_em=tracking_em)
    m_l = _measure_display("LAUNCH", fs, tracking_em=tracking_em)
    cap_h = m_t["cap_h"]

    actual_w = m_t["ink_w"] + m_b["ink_w"] + m_l["ink_w"] + sep_total
    start_x = cx - actual_w / 2.0

    # Framing rules symmetrically spaced above & below the uppercase headline
    rule_h = 5.6
    rule_pad = 36.0
    top_rule_y = 32.0
    cap_top_y = top_rule_y + rule_h + rule_pad
    baseline_y = cap_top_y + cap_h
    bot_rule_y = baseline_y + rule_pad
    mid_y = cap_top_y + cap_h * 0.50

    t_svg, t_m = _display_flush_left(start_x, baseline_y, "THINK", fs, CREAM, tracking_em=tracking_em)
    dot1_cx = t_m["right"] + dot_gap + dot_r
    b_start = dot1_cx + dot_r + dot_gap
    b_svg, b_m = _display_flush_left(b_start, baseline_y, "BUILD", fs, CREAM, tracking_em=tracking_em)
    dot2_cx = b_m["right"] + dot_gap + dot_r
    l_start = dot2_cx + dot_r + dot_gap
    l_svg, _ = _display_flush_left(l_start, baseline_y, "LAUNCH", fs, TAO_BLUE, tracking_em=tracking_em)

    top_rule = (
        f'<rect x="{margin_x:.2f}" y="{top_rule_y:.2f}" width="{span_w:.2f}" '
        f'height="{rule_h:.2f}" rx="{rule_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )
    bot_rule = (
        f'<rect x="{margin_x:.2f}" y="{bot_rule_y:.2f}" width="{span_w:.2f}" '
        f'height="{rule_h:.2f}" rx="{rule_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )
    dot1 = f'<circle cx="{dot1_cx:.2f}" cy="{mid_y:.2f}" r="{dot_r:.2f}" fill="{TAO_BLUE}"/>'
    dot2 = f'<circle cx="{dot2_cx:.2f}" cy="{mid_y:.2f}" r="{dot_r:.2f}" fill="{TAO_BLUE}"/>'

    # Centered small Tao (~1.4" = 100.8pt optical height -> size=124pt) balanced cleanly beneath bottom rule
    tao_size = 122.0
    tao_cy = bot_rule_y + rule_h + (H - (bot_rule_y + rule_h)) * 0.52
    tao_svg = _tao_centered(cx, tao_cy, tao_size, TAO_BLUE, CREAM)

    back = svg_wrap(bw, bh, "\n".join([top_rule, t_svg, dot1, b_svg, dot2, l_svg, bot_rule, tao_svg]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_50_noir_tbl_five_icons(variant: str) -> dict:
    """50 — 3-partner synthesis! Front: Tao + Boostao + bar. Back: 5 minimal room icons above bold THINK. / BUILD. / LAUNCH."""
    front = _front_tao_boostao_bar(width_in=3.5, glasses_col=CREAM)

    bw, bh = 10.6, 8.8
    W, H = bw * 72.0, bh * 72.0  # 763.2 x 633.6 pt
    cx = W / 2.0
    margin_x = 36.0
    span_w = W - 2.0 * margin_x  # 691.2 pt

    # Row of Bruno's 5 minimal Workshop room icons (zero room-name clutter)
    icon_size = 86.0
    edge_pad = icon_size * 0.52
    step = (span_w - 2.0 * edge_pad) / 4.0
    row_cy = 96.0
    rooms = ["study", "lounge", "connect", "validate", "launch"]

    parts: list[str] = []
    for idx, rname in enumerate(rooms):
        ix = margin_x + edge_pad + idx * step
        parts.append(room_icon(rname, ix, row_cy, icon_size, CREAM, TAO_BLUE, stroke_w=5.0))

    # Crisp full-width architectural divider rule separating icons from manifesto
    rule_y = 182.0
    rule_h = 6.0
    parts.append(
        f'<rect x="{margin_x:.2f}" y="{rule_y:.2f}" width="{span_w:.2f}" '
        f'height="{rule_h:.2f}" rx="{rule_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Bold centered stacked THINK. / BUILD. / LAUNCH. directly below divider rule (zero redundant Boostao)
    fs = 112.0
    line_step = 128.0
    y1 = 316.0
    y2 = y1 + line_step  # 444.0
    y3 = y2 + line_step  # 572.0

    s1, _ = _display_centered(cx, y1, "THINK.", fs, CREAM, tracking_em=-0.015)
    s2, _ = _display_centered(cx, y2, "BUILD.", fs, CREAM, tracking_em=-0.015)
    s3, _ = _display_centered(cx, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=-0.015)
    parts.extend([s1, s2, s3])

    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_51_noir_tbl_front_hero(variant: str) -> dict:
    """51 — Front-only hero (9.6" × 7.2"): Stacked THINK. / BUILD. / LAUNCH. beside raw Tao + flush Boostao baseline rule. Blank back."""
    fw, fh = 9.6, 7.2
    W, H = fw * 72.0, fh * 72.0  # 691.2 x 518.4 pt
    cx = W / 2.0
    margin_x = 26.0
    span_w = W - 2.0 * margin_x  # 639.2 pt

    # Left: stacked THINK. / BUILD. / LAUNCH. optically flush-left at margin_x
    fs = 90.0
    m_l = _measure_display("LAUNCH.", fs, tracking_em=-0.02)
    cap_h = m_l["cap_h"]
    line_step = 98.0
    y1 = 132.0
    y2 = y1 + line_step  # 230.0
    y3 = y2 + line_step  # 328.0
    stack_top = y1 - cap_h
    stack_mid_y = 0.5 * (stack_top + y3)

    s1, _ = _display_flush_left(margin_x, y1, "THINK.", fs, CREAM, tracking_em=-0.02)
    s2, _ = _display_flush_left(margin_x, y2, "BUILD.", fs, CREAM, tracking_em=-0.02)
    s3, m3 = _display_flush_left(margin_x, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=-0.02)

    # Right: crisp raw Tao (TAO_BLUE + CREAM glasses) optically centered alongside the 3-line stack, flush right
    tao_gap = 46.0
    tao_opt_w = (W - margin_x) - (m3["right"] + tao_gap)
    tao_size = tao_opt_w * (24.0 / 18.76)
    tao_cx = (W - margin_x) - tao_opt_w * 0.5
    tao_svg = _tao_centered(tao_cx, stack_mid_y, tao_size, TAO_BLUE, CREAM)

    # Flush Tao Blue architectural datum bar across full [margin_x .. W - margin_x]
    bar_y = y3 + 36.0
    bar_h = 10.0
    bar = (
        f'<rect x="{margin_x:.2f}" y="{bar_y:.2f}" width="{span_w:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Grounded cleanly beneath by centered Boostao seamlessly bridged by flush baseline rules
    wm_fs = 62.0
    wm_m = measure_wordmark("Boostao", wm_fs)
    wm_baseline = bar_y + bar_h + 76.0
    wm_ink_mid = 0.5 * (wm_m["ink_left_offset"] + wm_m["ink_right_offset"])
    wm_text_x = cx - wm_ink_mid
    wm_left = wm_text_x + wm_m["ink_left_offset"]
    wm_right = wm_text_x + wm_m["ink_right_offset"]
    wm_svg = boostao_wordmark(wm_text_x, wm_baseline, wm_fs, CREAM, wm_m["letter_spacing"], anchor="start")

    rule_h = 5.4
    rule_y = wm_baseline - wm_m["cap_h"] * 0.44 - rule_h / 2.0
    rule_gap = 24.0
    left_rule_w = max(8.0, (wm_left - rule_gap) - margin_x)
    right_rule_x = wm_right + rule_gap
    right_rule_w = max(8.0, (W - margin_x) - right_rule_x)
    left_rule = (
        f'<rect x="{margin_x:.2f}" y="{rule_y:.2f}" width="{left_rule_w:.2f}" '
        f'height="{rule_h:.2f}" rx="{rule_h / 2.0:.2f}" fill="{CREAM}"/>'
    )
    right_rule = (
        f'<rect x="{right_rule_x:.2f}" y="{rule_y:.2f}" width="{right_rule_w:.2f}" '
        f'height="{rule_h:.2f}" rx="{rule_h / 2.0:.2f}" fill="{CREAM}"/>'
    )

    front = (
        fw,
        fh,
        "center_chest",
        svg_wrap(fw, fh, "\n".join([s1, s2, s3, tao_svg, bar, left_rule, wm_svg, right_rule])),
    )
    return {"front": front, "back": None}


# ---------------------------------------------------------------------------
# Batch 4 Registry — Noir THINK. BUILD. LAUNCH. Tees (Options 46–51)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "46",
        "slug": "46-noir-tbl-pure-type",
        "name": "Noir TBL Pure Type",
        "sub": "Left-chest Tao + Boostao + bar · Pure monumental THINK. / BUILD. / LAUNCH. back",
        "batch": 4,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Pure",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Radical Swiss typographic confidence on stocked Noir: crisp Tao + Boostao + flush bar on "
            "the left chest, paired with a pure monumental THINK. / BUILD. / LAUNCH. back anchored by "
            "a single optically flush Tao Blue datum bar — zero redundant Boostao on the back."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 46 (Noir TBL Pure Type).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.20\" × 9.20\"): Typographie monumentale empilée THINK. / BUILD. / LAUNCH. + barre de base Bleu Tao.\n"
            "Fichiers PDF vectoriels: 46-noir-tbl-pure-type-front.pdf & 46-noir-tbl-pure-type-back.pdf."
        ),
        "builder": art_46_noir_tbl_pure_type,
    },
    {
        "num": "47",
        "slug": "47-noir-tbl-tao-hero",
        "name": "Noir TBL + Raw Tao",
        "sub": "Left-chest Boostao + bar · Stacked THINK. / BUILD. / LAUNCH. with raw Tao alongside",
        "batch": 4,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 3 Col",
        "setup_badge": "Noir 3-Ink Crisp",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE), ("Crisp White", WHITE)],
        "desc": (
            "Direct answer to Nic's suggestion: clean Boostao + flush bar on the left chest, then on "
            "the back pure stacked THINK. / BUILD. / LAUNCH. paired neatly with a raw electric Tao "
            "(crisp white glasses) anchored flush beside LAUNCH. — zero redundant back wordmark."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 47 (Noir TBL + Raw Tao).\n"
            "Décoration: Sérigraphie 3 couleurs (Crème #F2EFE9, Bleu Tao #11AEED, Blanc #FFFFFF).\n"
            "• Poitrine gauche (3.40\" × 1.05\"): Mot-symbole Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.40\" × 9.60\"): THINK. / BUILD. / LAUNCH. empilé + Tao brut (Bleu Tao + lunettes blanches) aligné à côté de LAUNCH.\n"
            "Fichiers PDF vectoriels: 47-noir-tbl-tao-hero-front.pdf & 47-noir-tbl-tao-hero-back.pdf."
        ),
        "builder": art_47_noir_tbl_tao_hero,
    },
    {
        "num": "48",
        "slug": "48-noir-tbl-glider-arc",
        "name": "Noir TBL Glider Arc",
        "sub": "Left-chest Tao + Boostao · Stacked THINK. / BUILD. / LAUNCH. + soaring glider takeoff",
        "batch": 4,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Dynamic",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Kinetic 2-ink manifesto on stocked Noir: clean Tao + Boostao on the left chest, with "
            "stacked THINK. / BUILD. / LAUNCH. on the back launching a single zero-bleed origami "
            "paper plane upward-right along a crisp arc-length-uniform dotted trajectory."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 48 (Noir TBL Glider Arc).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.50\" × 0.95\"): Lockup épuré Tao + Boostao.\n"
            "• Dos complet (10.60\" × 10.20\"): THINK. / BUILD. / LAUNCH. + trajectoire pointillée + avion en papier origami sans bavure.\n"
            "Fichiers PDF vectoriels: 48-noir-tbl-glider-arc-front.pdf & 48-noir-tbl-glider-arc-back.pdf."
        ),
        "builder": art_48_noir_tbl_glider_arc,
    },
    {
        "num": "49",
        "slug": "49-noir-tbl-horizontal-band",
        "name": "Noir TBL Shoulder Band",
        "sub": "Raw Tao left chest · Sleek horizontal THINK · BUILD · LAUNCH band + centered Tao back",
        "batch": 4,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Editorial",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Understated high-fashion shoulder-blade geometry on stocked Noir: standalone raw Tao on "
            "the left chest and a sleek wide horizontal THINK · BUILD · LAUNCH editorial band framed "
            "between razor-crisp Tao Blue rules above a centered 1.4\" Tao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 49 (Noir TBL Shoulder Band).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule (Bleu Tao + lunettes Crème).\n"
            "• Haut du dos (10.80\" × 5.40\"): Bande horizontale THINK · BUILD · LAUNCH encadrée de filets Bleu Tao + petit Tao centré.\n"
            "Fichiers PDF vectoriels: 49-noir-tbl-horizontal-band-front.pdf & 49-noir-tbl-horizontal-band-back.pdf."
        ),
        "builder": art_49_noir_tbl_horizontal_band,
    },
    {
        "num": "50",
        "slug": "50-noir-tbl-five-icons",
        "name": "Noir Five Icons × TBL",
        "sub": "3-partner synthesis · 5 minimal room icons above bold THINK. / BUILD. / LAUNCH.",
        "batch": 4,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "3-Partner Synthesis",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "The ultimate 3-partner synthesis on stocked Noir: left-chest Tao + Boostao up front, and "
            "on the back Bruno's favorite 5 minimal Workshop room icons (Study, Lounge, Connect, "
            "Validate, Launch) cleanly above François & Nic's bold THINK. / BUILD. / LAUNCH. manifesto."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 50 (Noir Five Icons × TBL).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.50\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.60\" × 8.80\"): Rangée des 5 icônes minimalistes + filet Bleu Tao + THINK. / BUILD. / LAUNCH.\n"
            "Fichiers PDF vectoriels: 50-noir-tbl-five-icons-front.pdf & 50-noir-tbl-five-icons-back.pdf."
        ),
        "builder": art_50_noir_tbl_five_icons,
    },
    {
        "num": "51",
        "slug": "51-noir-tbl-front-hero",
        "name": "Noir TBL Front Hero",
        "sub": "Front-only chest lockup: THINK. / BUILD. / LAUNCH. + raw Tao & Boostao rule",
        "batch": 4,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Front-Only 2-Ink",
        "setup_same": True,
        "hero_side": "front",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Crisp front-hero statement tee on stocked Noir with a 100% clean unprinted back: "
            "architectural center-chest lockup pairing stacked THINK. / BUILD. / LAUNCH. beside raw "
            "electric Tao, grounded cleanly by a flush Tao Blue datum bar and bridged Boostao rule."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 51 (Noir TBL Front Hero).\n"
            "Décoration: Sérigraphie 2 couleurs devant seulement (Crème #F2EFE9 + Bleu Tao #11AEED) — dos vierge.\n"
            "• Poitrine centrée (9.60\" × 7.20\"): THINK. / BUILD. / LAUNCH. empilé + Tao brut + barre Bleu Tao et filet Boostao aligné.\n"
            "Fichier PDF vectoriel: 51-noir-tbl-front-hero-front.pdf."
        ),
        "builder": art_51_noir_tbl_front_hero,
    },
]

#!/usr/bin/env python3
"""
Boostao Apparel Batch 7 — Track 3: Conference Option 94 & 64 Title Case Editions (Options 125–132).

8 high-contrast conference tees on C'est Beau's stocked Oversized 190 GSM Tee in Noir
(50× Noir, pure 2-ink Sunlit Cream #F2EFE9 + Tao Blue #11AEED), evolving Nic & Bruno's
consensus picks (Options 94/108 & 64/107) in crisp Title Case without duplicating 107/108:
  • Title Case "Think." / "Build." / "Launch." in Outfit-ExtraBold ("Launch." in Tao Blue).
  • ALWAYS capital B "Boostao" in Outfit-ExtraBold — ZERO lowercase "boostao".
  • Vertical "Boostao" (Option 128) reads TOP-TO-BOTTOM (+90°) with pixel-flush alignment.
  • EVERY paper plane uses show_keel=False (clean single Tao Blue fold line, zero 2nd keel).
  • Official unmodified 24×24 Tao mark, zero "MONTREAL", zero fake coordinates.

Options:
  • 125 — Conf 108 Double Frame          (Double-ruled Cream outer + Tao Blue inner trim + Title Case TBL + Tao + glider)
  • 126 — Conf 107 Tao Crown             (Centered Title Case TBL crowned by raw Tao + single-fold glider + flush bar)
  • 127 — Conf 94 Arch Frame · TBL       (65 arch silhouette + 94 Title Case TBL + Tao + glider)
  • 128 — Conf 94 · Vertical Boostao     (94 frame + Title Case TBL + right Tao Blue bar & +90° Boostao)
  • 129 — Conf 94 Open Brackets          (Open Cream architectural corner brackets + Title Case TBL + Tao + glider)
  • 130 — Conf 94 Alpine Split           (Two-pane frame: alpine skyline & winter sun above Title Case TBL + Tao)
  • 131 — Conf Pure Title Case           (Frameless left-aligned monumental Title Case TBL + flush bar + glider)
  • 132 — Framed Tao · Title Case TBL    (Centered raw Tao inside open Cream square above one-line Title Case TBL)
"""
from __future__ import annotations

import itertools
import math

from primitives import (
    CREAM,
    SWATCH_NOIR,
    TAO_BLUE,
    _line_intersect,
    _move_toward,
    _offset_line,
    boostao_lockup,
    boostao_wordmark_bar,
    paper_plane_outline,
    pil_font,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)

_CLIP_SEQ = itertools.count(900)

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
# rsvg-convert (Pango/Cairo) at 400pt for Outfit-ExtraBold Title Case & Boostao.
_OPTICAL_LSB = {
    "T": 0.0175,
    "B": 0.0625,
    "L": 0.0625,
}
_OPTICAL_RSB = {
    ".": 0.0512,
    "o": 0.0170,
}


# ---------------------------------------------------------------------------
# Precision Optical Typography & Brand Primitives (Title Case + Boostao)
# ---------------------------------------------------------------------------

def _measure_text(
    text: str,
    font_size: float,
    tracking_em: float = -0.025,
    font_file: str = "Outfit-ExtraBold.ttf",
) -> dict[str, float]:
    """Exact optical ink bounds for Outfit-ExtraBold Title Case & Boostao text."""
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
    tracking_em: float = -0.025,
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


def _text_centered(
    cx: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = -0.025,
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


def _vertical_boostao_down(
    ink_left_x: float,
    panel_top: float,
    panel_bottom: float,
    fill: str = CREAM,
    tracking_em: float = -0.035,
) -> tuple[str, dict[str, float]]:
    """Capital-B 'Boostao' rotated +90° (top-to-bottom), pixel-flush [panel_top .. panel_bottom].

    In SVG `translate(tx, ty) rotate(90)`:
      - Local +x maps to screen +y (downward: 'B' at panel_top, 'o' at panel_bottom).
      - Local -y (cap_h) maps to screen +x (to the right of baseline tx).
      - Slight round overshoot below baseline (ink_b ≈ 0.015 * fs) extends slightly left of tx;
        setting baseline_x = ink_left_x + 0.015 * fs ensures the exact visual left edge sits on ink_left_x!
    """
    target_h = panel_bottom - panel_top
    m100 = _measure_text("Boostao", 100.0, tracking_em=tracking_em)
    fs = round(100.0 * (target_h / m100["ink_w"]), 2)
    m = _measure_text("Boostao", fs, tracking_em=tracking_em)

    overshoot = 0.015 * fs
    tx = ink_left_x + overshoot
    ty = panel_top - m["ink_left_offset"]
    svg = (
        f'<g transform="translate({tx:.2f},{ty:.2f}) rotate(90)">'
        f'<text x="0" y="0" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">Boostao</text>'
        f"</g>"
    )
    width_x = m["cap_h"] + overshoot
    return svg, {
        "left": ink_left_x,
        "right": ink_left_x + width_x,
        "width": width_x,
        "top": panel_top,
        "bottom": panel_bottom,
        "font_size": fs,
    }


# ---------------------------------------------------------------------------
# Subtle Left-Chest Front Lockups (ALWAYS Capital B Boostao or Raw Tao)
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


def _front_boostao_bar_only(
    width_in: float = 3.4,
) -> tuple[float, float, str, str]:
    """Crisp left-chest Capital-B Boostao + optically flush Tao Blue bar."""
    fw, fh = width_in, 1.05
    Wf, Hf = fw * 72.0, fh * 72.0
    target_w = round(Wf - 24.0, 2)
    m100 = _measure_text("Boostao", 100.0, tracking_em=-0.035)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    m = _measure_text("Boostao", fs, tracking_em=-0.035)

    bar_h = 7.4
    bar_gap = 12.0
    total_h = m["cap_h"] + bar_gap + bar_h
    top_y = (Hf - total_h) / 2.0
    baseline_y = top_y + m["cap_h"]

    word_bar_svg, _ = boostao_wordmark_bar(
        cx=Wf * 0.5,
        baseline_y=baseline_y,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    return (fw, fh, "left_chest", svg_wrap(fw, fh, word_bar_svg))


def _front_tao_only(
    size_in: float = 1.65,
    glasses_col: str = CREAM,
) -> tuple[float, float, str, str]:
    """Standalone raw official Tao left-chest mark."""
    W = size_in * 72.0
    svg = svg_wrap(size_in, size_in, _tao_centered(W * 0.5, W * 0.5, W * 0.92, TAO_BLUE, glasses_col))
    return (size_in, size_in, "left_chest", svg)


# ---------------------------------------------------------------------------
# 125: CONF 108 DOUBLE FRAME (DOUBLE-RULED ARCHITECTURAL EVOLUTION OF 108)
# ---------------------------------------------------------------------------

def art_125_conf108_double_frame(variant: str) -> dict:
    """125 — Double-ruled Cream outer + Tao Blue inner architectural frame enclosing Title Case TBL, Tao & glider."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.2, 10.8
    W, H = bw * 72.0, bh * 72.0  # 734.4 x 777.6 pt

    # Bold Cream outer architectural frame + crisp inset Tao Blue inner trim (clean fabric moat between)
    fx, fy = 22.0, 22.0
    fw_box = W - 2.0 * fx  # 690.4 pt
    fh_box = H - 2.0 * fy  # 733.6 pt

    inset = 16.0
    ix, iy = fx + inset, fy + inset  # 38.0, 38.0
    iw_box = fw_box - 2.0 * inset  # 658.4 pt
    ih_box = fh_box - 2.0 * inset  # 701.6 pt

    double_frame = (
        f'<rect x="{fx:.2f}" y="{fy:.2f}" width="{fw_box:.2f}" height="{fh_box:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="6.5" stroke-linejoin="miter"/>'
        f'<rect x="{ix:.2f}" y="{iy:.2f}" width="{iw_box:.2f}" height="{ih_box:.2f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="3.6" stroke-linejoin="miter"/>'
    )

    pad_x = 42.0
    inner_left = ix + pad_x
    inner_right = ix + iw_box - pad_x
    inner_w = inner_right - inner_left  # 574.4 pt

    tr = -0.025
    m100 = _measure_text("Launch.", 100.0, tracking_em=tr)
    fs = round(100.0 * ((inner_w - 22.0) / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)
    line_step = round(fs * 0.92, 1)

    y1 = iy + 46.0 + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, m1 = _text_flush_left(inner_left, y1, "Think.", fs, CREAM, tracking_em=tr)
    s2, _ = _text_flush_left(inner_left, y2, "Build.", fs, CREAM, tracking_em=tr)
    s3, _ = _text_flush_left(inner_left, y3, "Launch.", fs, TAO_BLUE, tracking_em=tr)

    # Compact single-fold glider (show_keel=False) tucked cleanly in the top-right gallery pocket
    plane_cx = inner_right - 34.0
    plane_cy = iy + 84.0
    plane_scale = 2.00
    plane_angle = -26.0
    p1, rev = _glider_tail_point(plane_cx, plane_cy, plane_scale, plane_angle, backoff=18.0)
    p0 = (max(m1["right"] + 26.0, plane_cx - 72.0), plane_cy + 40.0)
    c1 = (p0[0] + 22.0, p0[1] - 6.0)
    c2 = (p1[0] + rev[0] * 24.0, p1[1] + rev[1] * 24.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=4, radius=3.5, fill=TAO_BLUE)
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

    # Crisp Cream horizontal architectural divider balancing the Tao Blue inner trim
    rule_y = y3 + 38.0
    rule_h = 7.5
    rule = (
        f'<rect x="{inner_left:.2f}" y="{rule_y:.2f}" width="{inner_w:.2f}" '
        f'height="{rule_h:.2f}" rx="{rule_h / 2.0:.2f}" fill="{CREAM}"/>'
    )

    # Raw Tao mark tucked cleanly in the bottom-right corner inside the double frame
    tao_opt_h = 104.0
    tao_bottom = iy + ih_box - 36.0
    tao_svg, _ = _tao_by_bottom_right(
        opt_right=inner_right,
        opt_bottom=tao_bottom,
        opt_height=tao_opt_h,
        body_fill=TAO_BLUE,
        glasses_stroke=CREAM,
    )

    # Balancing bottom-left Tao Blue architectural datum bar
    accent_bar_h = 13.0
    accent_bar_y = tao_bottom - accent_bar_h
    accent_bar_w = 132.0
    accent_bar = (
        f'<rect x="{inner_left:.2f}" y="{accent_bar_y:.2f}" width="{accent_bar_w:.2f}" '
        f'height="{accent_bar_h:.2f}" rx="{accent_bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([double_frame, s1, s2, s3, trail, glider, rule, accent_bar, tao_svg]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 126: CONF 107 TAO CROWN (CENTERED TITLE CASE CROWNED BY RAW TAO)
# ---------------------------------------------------------------------------

def art_126_conf107_tao_crown(variant: str) -> dict:
    """126 — Centered Title Case Think./Build./Launch. crowned by raw Tao + single-fold glider + flush bar."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.4, 10.6
    W, H = bw * 72.0, bh * 72.0  # 748.8 x 763.2 pt
    cx = W * 0.5

    # Bold raw electric Tao crowning the centered Title Case manifesto
    tao_opt_h = 148.0
    tao_size = tao_opt_h * (24.0 / 19.15)
    tao_top = 30.0
    tao_cy = tao_top + tao_opt_h * 0.5
    tao_bottom = tao_top + tao_opt_h  # 178.0 pt
    tao_svg = _tao_centered(cx, tao_cy, tao_size, TAO_BLUE, CREAM)

    target_w = 568.0
    tr = -0.025
    m100 = _measure_text("Launch.", 100.0, tracking_em=tr)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)
    line_step = round(fs * 0.92, 1)

    y1 = tao_bottom + 46.0 + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _text_centered(cx, y1, "Think.", fs, CREAM, tracking_em=tr)
    s2, _ = _text_centered(cx, y2, "Build.", fs, CREAM, tracking_em=tr)
    s3, m3 = _text_centered(cx, y3, "Launch.", fs, TAO_BLUE, tracking_em=tr)

    bar_gap = 34.0
    bar_h = 18.0
    bar_y = y3 + bar_gap
    bar = (
        f'<rect x="{m3["left"]:.2f}" y="{bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Compact single-fold glider (show_keel=False) launching cleanly in the right pocket
    plane_cx = m3["right"] + 28.0
    plane_cy = y2 - cap_h * 0.42
    plane_scale = 2.15
    plane_angle = -34.0

    p1, rev = _glider_tail_point(plane_cx, plane_cy, plane_scale, plane_angle, backoff=21.0)
    p0 = (m3["right"] + 15.0, y3 - cap_h * 0.16)
    c1 = (p0[0] + 24.0, p0[1] - 44.0)
    c2 = (p1[0] + rev[0] * 28.0, p1[1] + rev[1] * 28.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=6, radius=4.0, fill=TAO_BLUE)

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

    back = svg_wrap(bw, bh, "\n".join([tao_svg, s1, s2, s3, bar, trail, glider]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 127: CONF 94 ARCH FRAME (UNITES OPTION 65'S ARCH SILHOUETTE WITH 94)
# ---------------------------------------------------------------------------

def art_127_conf94_arch_frame(variant: str) -> dict:
    """127 — Tall rounded-arch Cream frame enclosing Title Case Think./Build./Launch., Tao & top-right glider."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 9.4, 11.2
    W, H = bw * 72.0, bh * 72.0  # 676.8 x 806.4 pt

    px, py = 28.0, 24.0
    pw = W - 2.0 * px  # 620.8 pt
    ph = H - 2.0 * py  # 758.4 pt
    pr = px + pw
    pb = py + ph
    cx = W * 0.5
    r_arch = pw * 0.5  # 310.4 pt

    arch_path = (
        f"M {px:.2f},{pb:.2f} "
        f"L {px:.2f},{py + r_arch:.2f} "
        f"A {r_arch:.2f},{r_arch:.2f} 0 0 1 {pr:.2f},{py + r_arch:.2f} "
        f"L {pr:.2f},{pb:.2f} Z"
    )
    arch_frame = (
        f'<path d="{arch_path}" fill="none" stroke="{CREAM}" '
        f'stroke-width="6.5" stroke-linejoin="round"/>'
    )

    pad_x = 48.0
    inner_left = px + pad_x
    inner_right = pr - pad_x
    inner_w = inner_right - inner_left  # 524.8 pt

    # Compact single-fold glider soaring inside the open upper-right arch crown
    plane_cx = cx + 82.0
    plane_cy = py + 118.0
    plane_scale = 2.15
    plane_angle = -24.0
    p1, rev = _glider_tail_point(plane_cx, plane_cy, plane_scale, plane_angle, backoff=20.0)
    p0 = (cx - 52.0, py + 168.0)
    c1 = (p0[0] + 46.0, p0[1] - 4.0)
    c2 = (p1[0] + rev[0] * 34.0, p1[1] + rev[1] * 34.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=5, radius=3.8, fill=TAO_BLUE)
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

    # Crisp Title Case Think. / Build. / Launch. cleanly inside the lower dome & straight arch walls
    tr = -0.025
    m100 = _measure_text("Launch.", 100.0, tracking_em=tr)
    fs = round(100.0 * ((inner_w - 46.0) / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)
    line_step = round(fs * 0.90, 1)

    y1 = py + 216.0 + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _text_flush_left(inner_left, y1, "Think.", fs, CREAM, tracking_em=tr)
    s2, _ = _text_flush_left(inner_left, y2, "Build.", fs, CREAM, tracking_em=tr)
    s3, _ = _text_flush_left(inner_left, y3, "Launch.", fs, TAO_BLUE, tracking_em=tr)

    # Architectural Tao Blue divider rule inside the arch (generous clearance above raw Tao ears!)
    rule_y = y3 + 30.0
    rule_h = 7.5
    rule = (
        f'<rect x="{inner_left:.2f}" y="{rule_y:.2f}" width="{inner_w:.2f}" '
        f'height="{rule_h:.2f}" rx="{rule_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Raw Tao tucked cleanly in bottom-right corner + balancing Cream datum bar bottom-left
    tao_opt_h = 84.0
    tao_bottom = pb - 30.0
    tao_svg, _ = _tao_by_bottom_right(
        opt_right=inner_right,
        opt_bottom=tao_bottom,
        opt_height=tao_opt_h,
        body_fill=TAO_BLUE,
        glasses_stroke=CREAM,
    )
    accent_bar_h = 12.0
    accent_bar_y = tao_bottom - accent_bar_h
    accent_bar = (
        f'<rect x="{inner_left:.2f}" y="{accent_bar_y:.2f}" width="118.00" '
        f'height="{accent_bar_h:.2f}" rx="{accent_bar_h / 2.0:.2f}" fill="{CREAM}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([arch_frame, trail, glider, s1, s2, s3, rule, accent_bar, tao_svg]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 128: CONF 94 VERTICAL BOOSTAO (94 FRAME + RIGHT BAR & TOP-TO-BOTTOM +90° BOOSTAO)
# ---------------------------------------------------------------------------

def art_128_conf94_vertical_boostao(variant: str) -> dict:
    """128 — Cream rectangular frame with Title Case TBL & glider, flanked by vertical bar & +90° Boostao."""
    front = _front_tao_only(size_in=1.65, glasses_col=CREAM)

    bw, bh = 10.6, 10.4
    W, H = bw * 72.0, bh * 72.0  # 763.2 x 748.8 pt

    fy = 26.0
    fh_box = H - 2.0 * fy  # 696.8 pt
    fb = fy + fh_box
    frame_sw = 6.5
    outer_top = fy - frame_sw * 0.5
    outer_bot = fb + frame_sw * 0.5
    outer_h = outer_bot - outer_top

    # Pre-measure exact vertical Boostao width at outer frame height so whole composition centers cleanly
    _, vb_probe = _vertical_boostao_down(0.0, outer_top, outer_bot, fill=CREAM)
    fw_box = 520.0
    gap = 22.0
    bar_w = 14.0
    total_w = fw_box + frame_sw * 0.5 + gap + bar_w + gap + vb_probe["width"]
    fx = (W - total_w) * 0.5
    fr = fx + fw_box

    frame = (
        f'<rect x="{fx:.2f}" y="{fy:.2f}" width="{fw_box:.2f}" height="{fh_box:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{frame_sw:.2f}" stroke-linejoin="miter"/>'
    )

    pad_x = 38.0
    inner_left = fx + pad_x
    inner_right = fr - pad_x
    inner_w = inner_right - inner_left  # 444.0 pt

    tr = -0.025
    m100 = _measure_text("Launch.", 100.0, tracking_em=tr)
    fs = round(100.0 * ((inner_w - 8.0) / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)
    line_step = round(fs * 0.98, 1)
    bar_gap_in = 36.0
    bar_h_in = 14.0
    stack_h = cap_h + 2.0 * line_step + bar_gap_in + bar_h_in

    # Center Title Case stack vertically inside the Cream frame with crisp top-right glider pocket
    top_y = fy + (fh_box - stack_h) * 0.5 + 18.0
    y1 = top_y + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _text_flush_left(inner_left, y1, "Think.", fs, CREAM, tracking_em=tr)
    s2, _ = _text_flush_left(inner_left, y2, "Build.", fs, CREAM, tracking_em=tr)
    s3, m3 = _text_flush_left(inner_left, y3, "Launch.", fs, TAO_BLUE, tracking_em=tr)

    # Flush interior Tao Blue anchor bar directly under Launch.
    in_bar_y = y3 + bar_gap_in
    in_bar = (
        f'<rect x="{m3["left"]:.2f}" y="{in_bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="{bar_h_in:.2f}" rx="{bar_h_in / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Compact single-fold glider (show_keel=False) in the upper-right gallery pocket of the frame
    plane_cx = inner_right - 34.0
    plane_cy = fy + 92.0
    plane_scale = 2.00
    plane_angle = -26.0
    p1, rev = _glider_tail_point(plane_cx, plane_cy, plane_scale, plane_angle, backoff=18.0)
    p0 = (plane_cx - 76.0, plane_cy + 40.0)
    c1 = (p0[0] + 24.0, p0[1] - 6.0)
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

    # Right flanking vertical Tao Blue spine bar flush with outer Cream frame stroke [outer_top .. outer_bot]
    bar_x = fr + frame_sw * 0.5 + gap
    vert_bar = (
        f'<rect x="{bar_x:.2f}" y="{outer_top:.2f}" width="{bar_w:.2f}" '
        f'height="{outer_h:.2f}" rx="{bar_w / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Top-to-bottom (+90°) Capital-B Boostao with exact symmetric gap from the vertical Tao Blue bar
    vert_boostao, _ = _vertical_boostao_down(
        ink_left_x=bar_x + bar_w + gap,
        panel_top=outer_top,
        panel_bottom=outer_bot,
        fill=CREAM,
    )

    back = svg_wrap(bw, bh, "\n".join([frame, s1, s2, s3, in_bar, trail, glider, vert_bar, vert_boostao]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 129: CONF 94 OPEN BRACKETS (AIRIER ARCHITECTURAL SPIN ON OPTION 94)
# ---------------------------------------------------------------------------

def _architectural_open_brackets(
    x: float,
    y: float,
    w: float,
    h: float,
    arm: float = 88.0,
    stroke_col: str = CREAM,
    stroke_w: float = 7.5,
) -> str:
    """Four crisp solid 2-ink architectural corner brackets (zero opacity, pure screenprint ink)."""
    x2, y2 = x + w, y + h
    return (
        f'<g fill="none" stroke="{stroke_col}" stroke-width="{stroke_w:.2f}" '
        f'stroke-linecap="square" stroke-linejoin="miter">'
        f'<polyline points="{x:.2f},{y + arm:.2f} {x:.2f},{y:.2f} {x + arm:.2f},{y:.2f}"/>'
        f'<polyline points="{x2 - arm:.2f},{y:.2f} {x2:.2f},{y:.2f} {x2:.2f},{y + arm:.2f}"/>'
        f'<polyline points="{x:.2f},{y2 - arm:.2f} {x:.2f},{y2:.2f} {x + arm:.2f},{y2:.2f}"/>'
        f'<polyline points="{x2 - arm:.2f},{y2:.2f} {x2:.2f},{y2:.2f} {x2:.2f},{y2 - arm:.2f}"/>'
        f"</g>"
    )


def art_129_conf94_open_brackets(variant: str) -> dict:
    """129 — Open Cream architectural corner brackets framing Title Case Think./Build./Launch., Tao & glider."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.2, 10.6
    W, H = bw * 72.0, bh * 72.0  # 734.4 x 763.2 pt

    fx, fy = 28.0, 28.0
    fw_box = W - 2.0 * fx  # 678.4 pt
    fh_box = H - 2.0 * fy  # 707.2 pt
    pad_x = 46.0
    inner_left = fx + pad_x
    inner_right = fx + fw_box - pad_x
    inner_w = inner_right - inner_left  # 586.4 pt

    brackets = _architectural_open_brackets(fx, fy, fw_box, fh_box, arm=88.0, stroke_col=CREAM, stroke_w=7.5)

    tr = -0.025
    m100 = _measure_text("Launch.", 100.0, tracking_em=tr)
    fs = round(100.0 * ((inner_w - 28.0) / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)
    line_step = round(fs * 0.92, 1)

    y1 = fy + 50.0 + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, m1 = _text_flush_left(inner_left, y1, "Think.", fs, CREAM, tracking_em=tr)
    s2, _ = _text_flush_left(inner_left, y2, "Build.", fs, CREAM, tracking_em=tr)
    s3, _ = _text_flush_left(inner_left, y3, "Launch.", fs, TAO_BLUE, tracking_em=tr)

    # Compact single-fold glider (show_keel=False) in the airy top-right bracket pocket
    plane_cx = inner_right - 34.0
    plane_cy = fy + 90.0
    plane_scale = 2.05
    plane_angle = -26.0
    p1, rev = _glider_tail_point(plane_cx, plane_cy, plane_scale, plane_angle, backoff=18.0)
    p0 = (max(m1["right"] + 26.0, plane_cx - 72.0), plane_cy + 40.0)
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

    # Crisp Tao Blue architectural rule below Launch.
    rule_y = y3 + 40.0
    rule_h = 8.0
    rule = (
        f'<rect x="{inner_left:.2f}" y="{rule_y:.2f}" width="{inner_w:.2f}" '
        f'height="{rule_h:.2f}" rx="{rule_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Raw Tao tucked cleanly in bottom-right bracket + balancing Cream datum bar bottom-left
    tao_opt_h = 110.0
    tao_bottom = fy + fh_box - 38.0
    tao_svg, _ = _tao_by_bottom_right(
        opt_right=inner_right,
        opt_bottom=tao_bottom,
        opt_height=tao_opt_h,
        body_fill=TAO_BLUE,
        glasses_stroke=CREAM,
    )
    accent_bar_h = 14.0
    accent_bar_y = tao_bottom - accent_bar_h
    accent_bar = (
        f'<rect x="{inner_left:.2f}" y="{accent_bar_y:.2f}" width="136.00" '
        f'height="{accent_bar_h:.2f}" rx="{accent_bar_h / 2.0:.2f}" fill="{CREAM}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([brackets, s1, s2, s3, trail, glider, rule, accent_bar, tao_svg]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 130: CONF 94 ALPINE SPLIT (TWO-PANE ARCHITECTURAL FRAME)
# ---------------------------------------------------------------------------

def _alpine_pane_skyline(
    x: float,
    y: float,
    width: float,
    height: float,
    stroke_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    stroke_w: float = 5.6,
) -> str:
    """Slim occluded 3-peak Québec alpine skyline + refined winter sun grounded cleanly at y + height."""
    sx = width / 600.0
    sy = height / 190.0

    def px(u: float) -> float:
        return x + u * sx

    def py(v: float) -> float:
        return y + v * sy

    base_y = y + height  # Grounded flush on the architectural divider bar

    M_L = (px(164.0), base_y)
    M_P = (px(306.0), py(32.0))
    M_R = (px(448.0), base_y)

    L_L = (px(24.0), base_y)
    L_P = (px(138.0), py(78.0))
    L_R_full = (px(250.0), base_y)

    R_L_full = (px(376.0), base_y)
    R_P = (px(476.0), py(86.0))
    R_R = (px(576.0), base_y)

    I_LM = _line_intersect(L_P, L_R_full, M_L, M_P)
    I_MR = _line_intersect(R_L_full, R_P, M_P, M_R)

    sw_main = stroke_w
    sw_sec = round(stroke_w * 0.88, 2)
    L_stop = _move_toward(I_LM, L_P, sw_sec * 0.30)
    R_start = _move_toward(I_MR, R_P, sw_sec * 0.30)

    # Exact uniform-inset Tao Blue snow facets (guaranteed zero touch with mountain strokes or divider!)
    pad = sw_main * 1.90
    base_facet_y = base_y - pad
    horiz_a = (px(0.0), base_facet_y)
    horiz_b = (px(600.0), base_facet_y)

    m_right_in = _offset_line(M_P, M_R, pad, side=1)
    m_left_in = _offset_line(M_L, M_P, pad, side=1)
    m_top_raw = _line_intersect(m_left_in[0], m_left_in[1], m_right_in[0], m_right_in[1])
    m_br = _line_intersect(m_right_in[0], m_right_in[1], horiz_a, horiz_b)
    m_apex = _move_toward(m_top_raw, m_br, pad * 0.50)
    m_bl = (px(338.0), base_facet_y)

    l_right_in = _offset_line(L_P, L_R_full, pad, side=1)
    l_left_in = _offset_line(L_L, L_P, pad, side=1)
    m_left_out = _offset_line(M_L, M_P, pad, side=-1)
    l_top_raw = _line_intersect(l_left_in[0], l_left_in[1], l_right_in[0], l_right_in[1])
    l_mid = _line_intersect(l_right_in[0], l_right_in[1], m_left_out[0], m_left_out[1])
    l_br = _line_intersect(m_left_out[0], m_left_out[1], horiz_a, horiz_b)
    l_apex = _move_toward(l_top_raw, l_mid, pad * 0.50)
    l_bl = (px(142.0), base_facet_y)

    # Refined compact winter sun sitting cleanly in open upper-right sky pocket
    sun_cx = px(442.0)
    sun_cy = py(48.0)
    sun_r = 22.0 * min(sx, sy)

    return "\n".join([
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
            f'stroke-linejoin="round" stroke-linecap="butt"/>'
        ),
    ])


def art_130_conf94_alpine_split(variant: str) -> dict:
    """130 — Two-pane architectural frame: slim alpine skyline + winter sun above Title Case TBL + raw Tao."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.2, 11.2
    W, H = bw * 72.0, bh * 72.0  # 734.4 x 806.4 pt

    fx, fy = 26.0, 26.0
    fw_box = W - 2.0 * fx  # 682.4 pt
    fh_box = H - 2.0 * fy  # 754.4 pt
    fb = fy + fh_box
    pane_h = 186.0
    split_y = fy + pane_h  # 212.0 pt

    cid = f"alpine-pane-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><rect x="{fx:.2f}" y="{fy:.2f}" width="{fw_box:.2f}" height="{pane_h:.2f}"/></clipPath>'

    skyline = (
        f'<g clip-path="url(#{cid})">'
        + _alpine_pane_skyline(fx, fy, fw_box, pane_h, stroke_col=CREAM, accent_col=TAO_BLUE, stroke_w=5.6)
        + "</g>"
    )

    frame = (
        f'<rect x="{fx:.2f}" y="{fy:.2f}" width="{fw_box:.2f}" height="{fh_box:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="6.5" stroke-linejoin="miter"/>'
        f'<line x1="{fx:.2f}" y1="{split_y:.2f}" x2="{fx + fw_box:.2f}" y2="{split_y:.2f}" '
        f'stroke="{CREAM}" stroke-width="6.5"/>'
    )

    pad_x = 46.0
    inner_left = fx + pad_x
    inner_right = fx + fw_box - pad_x
    inner_w = inner_right - inner_left  # 590.4 pt

    tr = -0.025
    fs = 132.0
    m_l = _measure_text("Launch.", fs, tracking_em=tr)
    cap_h = m_l["cap_h"]
    line_step = round(fs * 0.90, 1)

    y1 = split_y + 38.0 + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _text_flush_left(inner_left, y1, "Think.", fs, CREAM, tracking_em=tr)
    s2, _ = _text_flush_left(inner_left, y2, "Build.", fs, CREAM, tracking_em=tr)
    s3, _ = _text_flush_left(inner_left, y3, "Launch.", fs, TAO_BLUE, tracking_em=tr)

    # Full-inner-width Tao Blue divider rule in lower pane
    rule_y = y3 + 32.0
    rule_h = 8.0
    rule = (
        f'<rect x="{inner_left:.2f}" y="{rule_y:.2f}" width="{inner_w:.2f}" '
        f'height="{rule_h:.2f}" rx="{rule_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Raw Tao tucked cleanly in bottom-right corner + balancing Cream datum bar bottom-left
    tao_opt_h = 92.0
    tao_bottom = fb - 32.0
    tao_svg, _ = _tao_by_bottom_right(
        opt_right=inner_right,
        opt_bottom=tao_bottom,
        opt_height=tao_opt_h,
        body_fill=TAO_BLUE,
        glasses_stroke=CREAM,
    )
    accent_bar_h = 13.0
    accent_bar_y = tao_bottom - accent_bar_h
    accent_bar = (
        f'<rect x="{inner_left:.2f}" y="{accent_bar_y:.2f}" width="130.00" '
        f'height="{accent_bar_h:.2f}" rx="{accent_bar_h / 2.0:.2f}" fill="{CREAM}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([skyline, frame, s1, s2, s3, rule, accent_bar, tao_svg]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 131: CONF PURE TITLE CASE (FRAMELESS LEFT-ALIGNED MONUMENTAL STREETWEAR)
# ---------------------------------------------------------------------------

def art_131_conf_pure_titlecase(variant: str) -> dict:
    """131 — Frameless monumental left-aligned Title Case Think./Build./Launch. + flush bar + tiny glider."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.6, 9.2
    W, H = bw * 72.0, bh * 72.0  # 763.2 x 662.4 pt
    tr = -0.025
    target_w = 606.0

    m100 = _measure_text("Launch.", 100.0, tracking_em=tr)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)
    line_step = round(fs * 0.94, 1)

    bar_gap = 38.0
    bar_h = 20.0
    block_h = cap_h + 2.0 * line_step + bar_gap + bar_h
    top_y = (H - block_h) / 2.0 - 6.0
    y1 = top_y + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    # Optically balance the full lockup (left-aligned stack + tiny glider lifting off the period) on W
    left_x = 46.0
    s1, _ = _text_flush_left(left_x, y1, "Think.", fs, CREAM, tracking_em=tr)
    s2, _ = _text_flush_left(left_x, y2, "Build.", fs, CREAM, tracking_em=tr)
    s3, m3 = _text_flush_left(left_x, y3, "Launch.", fs, TAO_BLUE, tracking_em=tr)

    # ONE optically flush Tao Blue anchor bar directly beneath Launch.
    bar_y = y3 + bar_gap
    bar = (
        f'<rect x="{m3["left"]:.2f}" y="{bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Tiny crisp single-fold glider (show_keel=False) lifting cleanly off the period of Launch.
    plane_cx = m3["right"] + 34.0
    plane_cy = y2 - cap_h * 0.36
    plane_scale = 2.05
    plane_angle = -38.0

    p1, rev = _glider_tail_point(plane_cx, plane_cy, plane_scale, plane_angle, backoff=20.0)
    p0 = (m3["right"] + 15.0, y3 - cap_h * 0.14)
    c1 = (p0[0] + 24.0, p0[1] - 46.0)
    c2 = (p1[0] + rev[0] * 30.0, p1[1] + rev[1] * 30.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=5, radius=4.0, fill=TAO_BLUE)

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
# 132: FRAMED TAO · TITLE CASE TBL (EDITORIAL SQUARE FRAME + ONE-LINE TBL)
# ---------------------------------------------------------------------------

def art_132_conf_framed_tao_titlecase(variant: str) -> dict:
    """132 — Centered raw Tao inside crisp open Cream square frame above one-line Title Case Think. Build. Launch."""
    front = _front_boostao_bar_only(width_in=3.4)

    bw, bh = 10.2, 9.6
    W, H = bw * 72.0, bh * 72.0  # 734.4 x 691.2 pt
    cx = W * 0.5

    # Crisp open Cream square frame enclosing bold centered raw Tao
    box_s = 444.0
    bx = cx - box_s * 0.5
    by = 28.0
    box_b = by + box_s

    square_frame = (
        f'<rect x="{bx:.2f}" y="{by:.2f}" width="{box_s:.2f}" height="{box_s:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="6.5" stroke-linejoin="miter"/>'
    )

    tao_opt_h = 294.0
    tao_size = tao_opt_h * (24.0 / 19.15)
    tao_svg = _tao_centered(cx, by + box_s * 0.5, tao_size, TAO_BLUE, CREAM)

    # Crisp one-line Title Case Think. Build. Launch. (Launch. in Tao Blue) with symmetric word gaps
    tbl_tr = -0.020
    word_gap = 24.0
    target_line_w = 664.0
    m100_t = _measure_text("Think.", 100.0, tracking_em=tbl_tr)
    m100_b = _measure_text("Build.", 100.0, tracking_em=tbl_tr)
    m100_l = _measure_text("Launch.", 100.0, tracking_em=tbl_tr)
    words_100 = m100_t["ink_w"] + m100_b["ink_w"] + m100_l["ink_w"]
    tbl_fs = round(100.0 * ((target_line_w - 2.0 * word_gap) / words_100), 2)

    mt = _measure_text("Think.", tbl_fs, tracking_em=tbl_tr)
    mb = _measure_text("Build.", tbl_fs, tracking_em=tbl_tr)
    ml = _measure_text("Launch.", tbl_fs, tracking_em=tbl_tr)
    actual_w = mt["ink_w"] + mb["ink_w"] + ml["ink_w"] + 2.0 * word_gap
    start_x = cx - actual_w * 0.5

    tbl_baseline = box_b + 54.0 + mt["cap_h"]
    t_svg, tm = _text_flush_left(start_x, tbl_baseline, "Think.", tbl_fs, CREAM, tracking_em=tbl_tr)
    b_svg, bm = _text_flush_left(tm["right"] + word_gap, tbl_baseline, "Build.", tbl_fs, CREAM, tracking_em=tbl_tr)
    l_svg, lm = _text_flush_left(bm["right"] + word_gap, tbl_baseline, "Launch.", tbl_fs, TAO_BLUE, tracking_em=tbl_tr)

    # Optically flush Tao Blue datum bar grounding the one-line Title Case manifesto
    bar_y = tbl_baseline + 28.0
    bar_h = 12.0
    bar = (
        f'<rect x="{tm["left"]:.2f}" y="{bar_y:.2f}" width="{lm["right"] - tm["left"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([square_frame, tao_svg, t_svg, b_svg, l_svg, bar]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# BATCH 7 TRACK 3 REGISTRY — CONF 94 & 64 TITLE CASE EDITIONS (OPTIONS 125–132)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "125",
        "slug": "125-conf108-double-frame",
        "name": "Conf 108 Double Frame",
        "sub": "Double-ruled Cream & Tao Blue frame + Title Case TBL, Tao & glider",
        "batch": 7,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Double",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Double-ruled architectural evolution of Option 108 on stocked Noir: Tao + Boostao left-chest "
            "lockup paired with a bold Sunlit Cream outer frame and crisp inset Tao Blue inner trim enclosing "
            "Title Case Think. / Build. / Launch., a single-fold glider top-right, and raw Tao bottom-right."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 125 (Conf 108 Double Frame).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.20\" × 10.80\"): Double cadre architectural Crème + filet intérieur Bleu Tao, Think. / Build. / Launch. (Title Case), avion pli unique & Tao brut.\n"
            "Fichiers PDF vectoriels: 125-conf108-double-frame-front.pdf & 125-conf108-double-frame-back.pdf."
        ),
        "builder": art_125_conf108_double_frame,
    },
    {
        "num": "126",
        "slug": "126-conf107-tao-crown",
        "name": "Conf 107 Tao Crown",
        "sub": "Centered Title Case Think. / Build. / Launch. crowned by raw Tao & glider",
        "batch": 7,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Crown",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Centered Title Case evolution of Option 107 on stocked Noir: Tao + Boostao left-chest lockup "
            "paired with raw electric Tao crowning centered Outfit-ExtraBold Think. / Build. / Launch. "
            "(Tao Blue Launch.), a compact single-fold glider on the right, and an optically flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 126 (Conf 107 Tao Crown).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.40\" × 10.60\"): Tao brut couronnant Think. / Build. / Launch. centré en Title Case + avion pli unique + barre alignée Bleu Tao.\n"
            "Fichiers PDF vectoriels: 126-conf107-tao-crown-front.pdf & 126-conf107-tao-crown-back.pdf."
        ),
        "builder": art_126_conf107_tao_crown,
    },
    {
        "num": "127",
        "slug": "127-conf94-arch-frame",
        "name": "Conf 94 Arch Frame · TBL",
        "sub": "Rounded-arch Cream frame + Title Case Think. / Build. / Launch., Tao & glider",
        "batch": 7,
        "category": "tbl",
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
            "Unites Option 65's signature rounded-arch silhouette with Option 94's conference typography: "
            "Tao + Boostao left-chest lockup, and a tall Cream arch frame enclosing Title Case Think. / Build. / Launch., "
            "a tiny single-fold glider soaring inside the upper dome, and raw Tao tucked cleanly bottom-right."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 127 (Conf 94 Arch Frame · TBL).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (9.40\" × 11.20\"): Cadre arche arrondi Crème + Think. / Build. / Launch. (Title Case) + petit avion pli unique + Tao brut bas-droite.\n"
            "Fichiers PDF vectoriels: 127-conf94-arch-frame-front.pdf & 127-conf94-arch-frame-back.pdf."
        ),
        "builder": art_127_conf94_arch_frame,
    },
    {
        "num": "128",
        "slug": "128-conf94-vertical-boostao",
        "name": "Conf 94 · Vertical Boostao",
        "sub": "Title Case TBL frame flanked by vertical Tao Blue bar & +90° Boostao",
        "batch": 7,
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
            "Unites Option 94 and Option 65 on stocked Noir: raw Tao left-chest hit up front, paired "
            "with a Cream rectangular frame enclosing Title Case Think. / Build. / Launch. and a single-fold "
            "glider, flanked along the right by a vertical Tao Blue spine bar and top-to-bottom (+90°) Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 128 (Conf 94 · Vertical Boostao).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao brute Bleu Tao.\n"
            "• Dos complet (10.60\" × 10.40\"): Cadre rectangulaire Crème avec Think. / Build. / Launch. (Title Case) + avion pli unique + barre verticale Bleu Tao & Boostao vertical (+90°).\n"
            "Fichiers PDF vectoriels: 128-conf94-vertical-boostao-front.pdf & 128-conf94-vertical-boostao-back.pdf."
        ),
        "builder": art_128_conf94_vertical_boostao,
    },
    {
        "num": "129",
        "slug": "129-conf94-open-brackets",
        "name": "Conf 94 Open Brackets",
        "sub": "Open Cream corner brackets framing Title Case Think. / Build. / Launch. & Tao",
        "batch": 7,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Open",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Airier architectural spin on Option 94 on stocked Noir: Tao + Boostao left-chest lockup, "
            "and four crisp open Sunlit Cream corner brackets framing Title Case Think. / Build. / Launch., "
            "a compact single-fold glider top-right, and raw Tao tucked cleanly in the bottom-right corner."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 129 (Conf 94 Open Brackets).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.20\" × 10.60\"): Quatre coins architecturaux ouverts Crème + Think. / Build. / Launch. (Title Case) + avion pli unique haut-droite + Tao brut bas-droite.\n"
            "Fichiers PDF vectoriels: 129-conf94-open-brackets-front.pdf & 129-conf94-open-brackets-back.pdf."
        ),
        "builder": art_129_conf94_open_brackets,
    },
    {
        "num": "130",
        "slug": "130-conf94-alpine-split",
        "name": "Conf 94 Alpine Split",
        "sub": "Two-pane frame: alpine skyline & winter sun over Title Case TBL & Tao",
        "batch": 7,
        "category": "tbl",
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
            "Two-pane architectural poster on stocked Noir: Tao + Boostao left-chest lockup up front, "
            "then a slim occluded alpine skyline with Tao Blue snow facets and winter sun in the upper pane "
            "crowning bold Title Case Think. / Build. / Launch. and raw Tao in the main lower pane."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 130 (Conf 94 Alpine Split).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.20\" × 11.20\"): Cadre architectural 2 volets — panorama alpin & soleil d'hiver en haut, Think. / Build. / Launch. (Title Case) & Tao brut en bas.\n"
            "Fichiers PDF vectoriels: 130-conf94-alpine-split-front.pdf & 130-conf94-alpine-split-back.pdf."
        ),
        "builder": art_130_conf94_alpine_split,
    },
    {
        "num": "131",
        "slug": "131-conf-pure-titlecase",
        "name": "Conf Pure Title Case",
        "sub": "Frameless left-aligned Think. / Build. / Launch. + flush bar & tiny glider",
        "batch": 7,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Pure",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Frameless streetwear confidence on stocked Noir: Tao + Boostao left-chest lockup paired "
            "with monumental left-aligned Outfit-ExtraBold Think. / Build. / Launch. (Tao Blue Launch.), "
            "ONE optically flush Tao Blue anchor bar below, and a tiny single-fold glider lifting off the period."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 131 (Conf Pure Title Case).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Lockup Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.60\" × 9.20\"): Think. / Build. / Launch. monumental aligné à gauche (sans cadre) + une barre Bleu Tao alignée + petit avion pli unique.\n"
            "Fichiers PDF vectoriels: 131-conf-pure-titlecase-front.pdf & 131-conf-pure-titlecase-back.pdf."
        ),
        "builder": art_131_conf_pure_titlecase,
    },
    {
        "num": "132",
        "slug": "132-conf-framed-tao-titlecase",
        "name": "Framed Tao · Title Case TBL",
        "sub": "Centered raw Tao in open Cream square above one-line Think. Build. Launch.",
        "batch": 7,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Icon",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Clean editorial composition on stocked Noir: Capital-B Boostao + flush Tao Blue bar on the "
            "left chest, paired with a bold centered raw Tao inside an open Sunlit Cream square frame directly "
            "above crisp one-line Title Case Think. Build. Launch. (Tao Blue Launch.) and a flush datum bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 132 (Framed Tao · Title Case TBL).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.40\" × 1.05\"): Boostao Crème + barre Bleu Tao alignée.\n"
            "• Dos complet (10.20\" × 9.60\"): Tao brut centré dans un carré ouvert Crème au-dessus de Think. Build. Launch. (Title Case) sur une ligne + barre Bleu Tao.\n"
            "Fichiers PDF vectoriels: 132-conf-framed-tao-titlecase-front.pdf & 132-conf-framed-tao-titlecase-back.pdf."
        ),
        "builder": art_132_conf_framed_tao_titlecase,
    },
]

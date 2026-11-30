#!/usr/bin/env python3
"""
Boostao Apparel Batch 6 · Track 2 — Cropped Tao Windows (Options 75–82).

Eight high-contrast streetwear poster back evolutions of Batch 5 Option 66
(Noir Cropped Tao Window) on stocked 50× Noir Oversized 190 GSM Tees
(pure 2-ink Sunlit Cream #F2EFE9 + Tao Blue #11AEED, zero gradients, zero tiny details):
  • 75 — Tao Window Lowercase       (Option 66 evolution + bold tight-tracked lowercase `boostao` + flush bar)
  • 76 — Tao Window Titlecase       (Giant cropped Tao window + bold Title Case `Boostao` + flush bar)
  • 77 — Tao Window Vertical Lower  (Merrell vertical layout · tall Cream window + slim blue rule + vertical `boostao`)
  • 78 — Tao Arch Portal            (Tall rounded arch portal uniting 65 × 66 + flush `Boostao` + bar)
  • 79 — Tao Side-Peek Window       (Playful giant Tao peeking in from the right edge + bold flush `BOOSTAO`)
  • 80 — Tao Two-Pane Glider        (Two-pane window: giant Tao below + single-fold glider above + lowercase `boostao`)
  • 81 — Tao Circle Aperture        (Bold circular Cream aperture portal + flush `Boostao` + bar)
  • 82 — Tao Double-Frame Lower     (Gallery double-ruled Cream + Tao Blue window + bold lowercase `boostao`)
"""
from __future__ import annotations

import itertools
import math

from primitives import (
    CREAM,
    SWATCH_NOIR,
    TAO_BLUE,
    paper_plane_outline,
    pil_font,
    svg_wrap,
    tao_filled,
)

_CLIP_SEQ = itertools.count(6200)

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

# Calibrated optical metrics for Outfit-ExtraBold rendered via Pango / rsvg-convert (< 0.5pt error)
_WORD_CALIBRATION: dict[str, tuple[float, float, float, float]] = {
    # text: (lsb_em, rsb_em, top_em, bot_em)
    "boostao": (0.0500, 0.0150, 0.7300, 0.0200),
    "Boostao": (0.0600, 0.0120, 0.7100, 0.0200),
    "BOOSTAO": (0.0600, 0.0190, 0.7300, 0.0200),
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

    lsb_em, rsb_em, top_em, bot_em = _WORD_CALIBRATION.get(
        text, (0.0500, 0.0180, 0.7200, 0.0200)
    )
    ink_left = lsb_em * font_size
    ink_right = adv_w - rsb_em * font_size
    return {
        "advance_w": adv_w,
        "ink_left_offset": ink_left,
        "ink_right_offset": ink_right,
        "ink_w": max(1.0, ink_right - ink_left),
        "cap_h": top_em * font_size,
        "desc_h": bot_em * font_size,
        "letter_spacing": ls,
        "font_size": font_size,
    }


def _word_fit_span(
    text: str,
    left_x: float,
    right_x: float,
    top_y: float,
    fill: str,
    tracking_em: float,
) -> tuple[str, dict[str, float]]:
    """Render wordmark scaled so optical ink spans [left_x .. right_x] with top at top_y."""
    target_w = right_x - left_x
    m100 = _measure_word(text, 100.0, tracking_em=tracking_em)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    m = _measure_word(text, fs, tracking_em=tracking_em)

    ink_mid = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    cx = 0.5 * (left_x + right_x)
    text_x = cx - ink_mid
    baseline_y = top_y + m["cap_h"]
    ink_left = text_x + m["ink_left_offset"]
    ink_right = text_x + m["ink_right_offset"]

    svg = (
        f'<text x="{text_x:.2f}" y="{baseline_y:.2f}" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">{text}</text>'
    )
    return svg, {
        "left": ink_left,
        "right": ink_right,
        "width": ink_right - ink_left,
        "top": top_y,
        "baseline_y": baseline_y,
        "bottom": baseline_y + m["desc_h"],
        "cap_h": m["cap_h"],
        "font_size": fs,
    }


def _word_with_flush_bar(
    text: str,
    left_x: float,
    right_x: float,
    top_y: float,
    text_col: str = CREAM,
    bar_col: str = TAO_BLUE,
    tracking_em: float = -0.035,
    bar_gap: float = 20.0,
    bar_h: float = 17.5,
) -> tuple[str, dict[str, float]]:
    """Render wordmark flush to [left_x .. right_x] + optically flush rounded underline bar."""
    word_svg, wm = _word_fit_span(text, left_x, right_x, top_y, text_col, tracking_em)
    bar_y = wm["baseline_y"] + bar_gap
    bar_w = right_x - left_x
    bar_svg = (
        f'<rect x="{left_x:.2f}" y="{bar_y:.2f}" width="{bar_w:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{bar_col}"/>'
    )
    wm["bar_y"] = bar_y
    wm["bar_bottom"] = bar_y + bar_h
    return f"{word_svg}\n{bar_svg}", wm


def _vertical_word_span(
    text: str,
    left_x: float,
    panel_top: float,
    panel_bottom: float,
    fill: str = CREAM,
    tracking_em: float = -0.038,
) -> tuple[str, dict[str, float]]:
    """Bold vertical wordmark rotated -90 deg (reading bottom-to-top, flush panel_top..panel_bottom)."""
    target_h = panel_bottom - panel_top
    m100 = _measure_word(text, 100.0, tracking_em=tracking_em)
    fs = round(100.0 * (target_h / m100["ink_w"]), 2)
    m = _measure_word(text, fs, tracking_em=tracking_em)

    # Under translate(tx, ty) rotate(-90):
    #   local +x maps to screen -y (bottom -> top)
    #   local -y (ascenders) maps to screen -x (left edge == left_x)
    tx = left_x + m["cap_h"]
    ty = panel_bottom + m["ink_left_offset"]
    svg = (
        f'<g transform="translate({tx:.2f},{ty:.2f}) rotate(-90)">'
        f'<text x="0" y="0" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">{text}</text>'
        f"</g>"
    )
    return svg, {
        "left": left_x,
        "right": left_x + m["cap_h"] + m["desc_h"],
        "width": m["cap_h"] + m["desc_h"],
        "font_size": fs,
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


def _front_tao_only(
    size_in: float = 1.65,
    body_fill: str = TAO_BLUE,
    glasses_col: str | None = CREAM,
) -> tuple[float, float, str, str]:
    """Subtle left-chest raw official Tao Blue mascot."""
    W = size_in * 72.0
    svg = svg_wrap(
        size_in,
        size_in,
        _tao_centered(W * 0.5, W * 0.5, W * 0.92, body_fill, glasses_col),
    )
    return (size_in, size_in, "left_chest", svg)


def _front_mini_word_bar(
    text: str = "boostao",
    width_in: float = 2.95,
    height_in: float = 0.92,
    tracking_em: float = -0.04,
) -> tuple[float, float, str, str]:
    """Subtle left-chest mini lowercase/TitleCase wordmark + optically flush Tao Blue bar."""
    W, H = width_in * 72.0, height_in * 72.0
    pad_x = 12.0
    left_x = pad_x
    right_x = W - pad_x
    # Probe total height to center vertically
    m100 = _measure_word(text, 100.0, tracking_em=tracking_em)
    fs = round(100.0 * ((right_x - left_x) / m100["ink_w"]), 2)
    m = _measure_word(text, fs, tracking_em=tracking_em)
    bar_gap = max(6.0, round(fs * 0.14, 1))
    bar_h = max(5.5, round(fs * 0.115, 1))
    total_h = m["cap_h"] + bar_gap + bar_h
    top_y = max(4.0, (H - total_h) / 2.0)

    art, _ = _word_with_flush_bar(
        text=text,
        left_x=left_x,
        right_x=right_x,
        top_y=top_y,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        tracking_em=tracking_em,
        bar_gap=bar_gap,
        bar_h=bar_h,
    )
    return (width_in, height_in, "left_chest", svg_wrap(width_in, height_in, art))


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


# ---------------------------------------------------------------------------
# 75: TAO WINDOW LOWERCASE (OPTION 66 EVOLUTION + PUNCHY LOWERCASE `boostao`)
# ---------------------------------------------------------------------------

def art_75_tao_window_lowercase(variant: str) -> dict:
    """75 — Direct evolution of Option 66: giant cropped Tao window + bold lowercase `boostao` + flush Tao Blue bar."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.8, 10.9
    W, H = bw * 72.0, bh * 72.0  # 705.6 x 784.8 pt

    sw = 7.5
    wx, wy = 44.0, 28.0
    ww = W - 2.0 * wx  # 617.6 pt
    wh = 518.0
    wb = wy + wh
    outer_l = wx - sw * 0.5
    outer_r = wx + ww + sw * 0.5
    outer_b = wb + sw * 0.5

    cid = f"tao75-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}"/></clipPath>'

    # Iconic giant Tao peering over the sill (ears clear of top, glasses kissing bottom sill)
    tao_size = 762.0
    s = tao_size / 24.0
    tao_x = (wx + ww * 0.50) - 12.0 * s + 14.0
    tao_y = wy - 20.0
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    frame = (
        f'<rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>'
    )

    word_bar, _ = _word_with_flush_bar(
        text="boostao",
        left_x=outer_l,
        right_x=outer_r,
        top_y=outer_b + 24.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        tracking_em=-0.042,
        bar_gap=24.0,
        bar_h=18.0,
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, frame, word_bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 76: TAO WINDOW TITLECASE (SYMMETRIC TAO WINDOW + BOLD TITLE CASE `Boostao`)
# ---------------------------------------------------------------------------

def art_76_tao_window_titlecase(variant: str) -> dict:
    """76 — Giant symmetrically framed Tao window + bold Title Case `Boostao` + flush Tao Blue bar."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.8, 10.9
    W, H = bw * 72.0, bh * 72.0  # 705.6 x 784.8 pt

    sw = 7.5
    wx, wy = 44.0, 28.0
    ww = W - 2.0 * wx  # 617.6 pt
    wh = 522.0
    wb = wy + wh
    outer_l = wx - sw * 0.5
    outer_r = wx + ww + sw * 0.5
    outer_b = wb + sw * 0.5

    cid = f"tao76-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}"/></clipPath>'

    # Perfectly centered editorial symmetry inside the architectural frame
    tao_size = 768.0
    s = tao_size / 24.0
    tao_x = (wx + ww * 0.50) - 12.0 * s
    tao_y = wy - 18.0
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    frame = (
        f'<rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>'
    )

    word_bar, _ = _word_with_flush_bar(
        text="Boostao",
        left_x=outer_l,
        right_x=outer_r,
        top_y=outer_b + 24.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        tracking_em=-0.035,
        bar_gap=24.0,
        bar_h=18.0,
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, frame, word_bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 77: TAO WINDOW VERTICAL LOWER (MERRELL VERTICAL LAYOUT × OPTION 66)
# ---------------------------------------------------------------------------

def art_77_tao_window_vertical_lower(variant: str) -> dict:
    """77 — Merrell vertical layout × Option 66: tall narrow Cream window + giant cropped Tao + vertical lowercase `boostao`."""
    front = _front_mini_word_bar(text="boostao", width_in=2.95, height_in=0.92, tracking_em=-0.04)

    bw, bh = 9.2, 11.1
    W, H = bw * 72.0, bh * 72.0  # 662.4 x 799.2 pt

    sw = 7.0
    wx, wy = 26.0, 30.0
    ww = 412.0
    wh = 736.0
    wb = wy + wh
    wr = wx + ww
    outer_t = wy - sw * 0.5
    outer_b = wb + sw * 0.5
    outer_r = wr + sw * 0.5
    outer_h = outer_b - outer_t

    cid = f"tao77-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}"/></clipPath>'

    # Giant Tao emerging dramatically up from the bottom sill of the tall gallery window
    # Body optical width at tao_size=486: 18.76 * (486/24) = 379.9pt -> clean 16pt side gutter, zero tangents!
    tao_size = 486.0
    s = tao_size / 24.0
    tao_x = (wx + ww * 0.50) - 12.0 * s
    tao_y = wb - 17.5 * s  # bottom of pill glasses peers cleanly right over the bottom sill!
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    frame = (
        f'<rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>'
    )

    # Slim Tao Blue vertical rule flush with outer top & bottom of window
    rule_x = outer_r + 22.0
    rule_w = 12.0
    vert_rule = (
        f'<rect x="{rule_x:.2f}" y="{outer_t:.2f}" width="{rule_w:.2f}" '
        f'height="{outer_h:.2f}" rx="{rule_w / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    # Bold vertical lowercase `boostao` running bottom-to-top flush with outer window height
    vert_word, _ = _vertical_word_span(
        text="boostao",
        left_x=rule_x + rule_w + 20.0,
        panel_top=outer_t,
        panel_bottom=outer_b,
        fill=CREAM,
        tracking_em=-0.04,
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, frame, vert_rule, vert_word]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 78: TAO ARCH PORTAL (65 ARCH PORTAL × 66 ICONIC TAO STARE)
# ---------------------------------------------------------------------------

def art_78_tao_arch_portal(variant: str) -> dict:
    """78 — Giant cropped Tao framed inside a tall rounded arch portal over flush `Boostao` + Tao Blue bar."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.0, 11.4
    W, H = bw * 72.0, bh * 72.0  # 648.0 x 820.8 pt

    sw = 7.5
    wx = 52.0
    wy = 28.0
    ww = W - 2.0 * wx  # 544.0 pt
    wh = 568.0
    wb = wy + wh
    wr = wx + ww
    r_arch = ww * 0.5  # 272.0 pt
    outer_l = wx - sw * 0.5
    outer_r = wr + sw * 0.5
    outer_b = wb + sw * 0.5

    arch_path = (
        f"M {wx:.2f},{wb:.2f} "
        f"L {wx:.2f},{wy + r_arch:.2f} "
        f"A {r_arch:.2f},{r_arch:.2f} 0 0 1 {wr:.2f},{wy + r_arch:.2f} "
        f"L {wr:.2f},{wb:.2f} Z"
    )

    cid = f"tao78-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{arch_path}"/></clipPath>'

    # Ears nestle with a crisp ~23pt halo inside the semicircular arch; lower glasses crop cleanly at sill
    tao_size = 648.0
    s = tao_size / 24.0
    tao_x = (wx + ww * 0.50) - 12.0 * s
    tao_y = wy + 108.0
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    arch_frame = (
        f'<path d="{arch_path}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{sw:.2f}" stroke-linejoin="miter"/>'
    )

    word_bar, _ = _word_with_flush_bar(
        text="Boostao",
        left_x=outer_l,
        right_x=outer_r,
        top_y=outer_b + 26.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        tracking_em=-0.035,
        bar_gap=22.0,
        bar_h=17.0,
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, arch_frame, word_bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 79: TAO SIDE-PEEK WINDOW (PLAYFUL RIGHT-EDGE PEEK + BOLD FLUSH `BOOSTAO`)
# ---------------------------------------------------------------------------

def art_79_tao_side_peek_window(variant: str) -> dict:
    """79 — Playful streetwear composition: giant Tao peeking cleanly in from the right edge + flush `BOOSTAO`."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.8, 10.6
    W, H = bw * 72.0, bh * 72.0  # 705.6 x 763.2 pt

    sw = 7.5
    wx, wy = 44.0, 32.0
    ww = W - 2.0 * wx  # 617.6 pt
    wh = 520.0
    wb = wy + wh
    wr = wx + ww
    outer_l = wx - sw * 0.5
    outer_r = wr + sw * 0.5
    outer_b = wb + sw * 0.5

    cid = f"tao79-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}"/></clipPath>'

    # Playful -13 deg peek leaning in from the right inner frame wall!
    # Both pill glasses & left ear peer out boldly into the dark Noir left void; right cheek & ear crop cleanly!
    tao_size = 640.0
    s = tao_size / 24.0
    pivot_x = wr + 10.0
    pivot_y = wy + wh * 0.62
    tao_x = wr - 19.3 * s
    tao_y = wy + 44.0
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        f'<g transform="rotate(-13 {pivot_x:.2f} {pivot_y:.2f})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g></g>"
    )

    frame = (
        f'<rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>'
    )

    word_bar, _ = _word_with_flush_bar(
        text="BOOSTAO",
        left_x=outer_l,
        right_x=outer_r,
        top_y=outer_b + 26.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        tracking_em=0.012,
        bar_gap=22.0,
        bar_h=18.0,
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, frame, word_bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 80: TAO TWO-PANE GLIDER (LOWER TAO PANE + UPPER SKY GLIDER PANE + `boostao`)
# ---------------------------------------------------------------------------

def art_80_tao_two_pane_glider(variant: str) -> dict:
    """80 — Two-pane architectural window: giant cropped Tao below + single-fold glider in upper sky pane + lowercase `boostao`."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.6, 11.4
    W, H = bw * 72.0, bh * 72.0  # 691.2 x 820.8 pt

    sw = 7.0
    wx, wy = 44.0, 26.0
    ww = W - 2.0 * wx  # 603.2 pt
    sky_h = 132.0
    main_h = 432.0
    wh = sky_h + main_h  # 564.0 pt
    ym = wy + sky_h  # transom mullion y = 158.0
    wb = wy + wh
    wr = wx + ww
    outer_l = wx - sw * 0.5
    outer_r = wr + sw * 0.5
    outer_b = wb + sw * 0.5

    cid_sky = f"tao80-sky-{next(_CLIP_SEQ)}"
    cid_main = f"tao80-main-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid_sky}"><rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{sky_h:.2f}"/></clipPath>\n'
        f'<clipPath id="{cid_main}"><rect x="{wx:.2f}" y="{ym:.2f}" width="{ww:.2f}" height="{main_h:.2f}"/></clipPath>'
    )

    # Upper sky pane: sleek single-fold (show_keel=False) paper glider + crisp arc-length dotted flight trail
    plane_cx = wr - 118.0
    plane_cy = wy + sky_h * 0.45
    trail = _cubic_bezier_dots(
        p0=(wx + 50.0, ym - 24.0),
        c1=(wx + 190.0, ym - 20.0),
        c2=(wx + 314.0, wy + 58.0),
        p1=(plane_cx - 64.0, plane_cy + 14.0),
        n_dots=9,
        radius=4.8,
        fill=TAO_BLUE,
    )
    glider = paper_plane_outline(
        cx=plane_cx,
        cy=plane_cy,
        scale=2.65,
        angle_deg=-10.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.6,
        show_keel=False,
    )
    sky_pane = f'<g clip-path="url(#{cid_sky})">\n{trail}\n{glider}\n</g>'

    # Main lower pane: giant official Tao peering out beneath the architectural mullion
    tao_size = 648.0
    s = tao_size / 24.0
    tao_x = (wx + ww * 0.50) - 12.0 * s
    tao_y = ym - 24.0  # ears ~41pt below mullion; bottom of glasses crops cleanly at wb
    main_pane = (
        f'<g clip-path="url(#{cid_main})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    frame = (
        f'<rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>\n'
        f'<line x1="{wx:.2f}" y1="{ym:.2f}" x2="{wr:.2f}" y2="{ym:.2f}" '
        f'stroke="{CREAM}" stroke-width="{sw:.2f}"/>'
    )

    word_bar, _ = _word_with_flush_bar(
        text="boostao",
        left_x=outer_l,
        right_x=outer_r,
        top_y=outer_b + 24.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        tracking_em=-0.042,
        bar_gap=22.0,
        bar_h=17.5,
    )

    back = svg_wrap(bw, bh, "\n".join([sky_pane, main_pane, frame, word_bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 81: TAO CIRCLE APERTURE (CIRCULAR PORTAL + FLUSH `Boostao` + BAR)
# ---------------------------------------------------------------------------

def art_81_tao_circle_aperture(variant: str) -> dict:
    """81 — Giant cropped Tao clipped cleanly inside a bold Cream circular aperture portal over flush `Boostao` + bar."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.6, 11.2
    W, H = bw * 72.0, bh * 72.0  # 691.2 x 806.4 pt

    sw = 8.0
    cx = W * 0.50
    cy = 306.0
    r = 276.0
    outer_b = cy + r + sw * 0.5

    cid = f"tao81-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}"/></clipPath>'

    # Giant Tao framed cleanly inside the circular aperture:
    # Ears sit with ~24pt dark Noir halo inside upper arc; giant pill lenses dominate center-low
    tao_size = 620.0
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

    # Optically balanced wordmark width matching the circular portal's visual footprint
    span_half = r + sw * 0.5 - 6.0  # 274pt half-span -> 548pt wide
    word_bar, _ = _word_with_flush_bar(
        text="Boostao",
        left_x=cx - span_half,
        right_x=cx + span_half,
        top_y=outer_b + 26.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        tracking_em=-0.035,
        bar_gap=22.0,
        bar_h=17.5,
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, ring, word_bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 82: TAO DOUBLE-FRAME LOWER (GALLERY DOUBLE-RULED CREAM + TAO BLUE WINDOW)
# ---------------------------------------------------------------------------

def art_82_tao_double_frame_lower(variant: str) -> dict:
    """82 — Gallery-minimalist poster: giant raw Tao inside precision double-ruled Cream + Tao Blue window + lowercase `boostao`."""
    front = _front_mini_word_bar(text="boostao", width_in=2.95, height_in=0.92, tracking_em=-0.04)

    bw, bh = 9.8, 10.9
    W, H = bw * 72.0, bh * 72.0  # 705.6 x 784.8 pt

    sw_out = 6.5
    sw_in = 4.2
    matte = 16.0

    ox, oy = 44.0, 28.0
    ow = W - 2.0 * ox  # 617.6 pt
    oh = 524.0
    ob = oy + oh
    outer_l = ox - sw_out * 0.5
    outer_r = ox + ow + sw_out * 0.5
    outer_b = ob + sw_out * 0.5

    ix = ox + matte
    iy = oy + matte
    iw = ow - 2.0 * matte  # 585.6 pt
    ih = oh - 2.0 * matte  # 492.0 pt

    cid = f"tao82-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><rect x="{ix:.2f}" y="{iy:.2f}" width="{iw:.2f}" height="{ih:.2f}"/></clipPath>'

    # Giant raw Tao strictly clipped inside the inner Tao Blue rule so the dark Noir matte stays 100% pure
    tao_size = 724.0
    s = tao_size / 24.0
    tao_x = (ix + iw * 0.50) - 12.0 * s
    tao_y = iy - 22.0
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    inner_frame = (
        f'<rect x="{ix:.2f}" y="{iy:.2f}" width="{iw:.2f}" height="{ih:.2f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="{sw_in:.2f}" stroke-linejoin="miter"/>'
    )
    outer_frame = (
        f'<rect x="{ox:.2f}" y="{oy:.2f}" width="{ow:.2f}" height="{oh:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{sw_out:.2f}" stroke-linejoin="miter"/>'
    )

    word_bar, _ = _word_with_flush_bar(
        text="boostao",
        left_x=outer_l,
        right_x=outer_r,
        top_y=outer_b + 24.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        tracking_em=-0.042,
        bar_gap=22.0,
        bar_h=15.0,
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, inner_frame, outer_frame, word_bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# OPTIONS REGISTRY (BATCH 6 · TRACK 2 · CROPPED TAO WINDOWS: 75–82)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "75",
        "slug": "75-tao-window-lowercase",
        "name": "Tao Window Lowercase",
        "sub": "Option 66 evolution · Giant Tao window + bold lowercase boostao",
        "batch": 6,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Window",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Direct evolution of Option 66 on Noir: giant cropped official Tao peering out of a crisp "
            "Sunlit Cream window, anchored by heavy tight-tracked lowercase boostao and an optically flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 75 (Tao Window Lowercase).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (9.80\" × 10.90\"): Fenêtre recadrée Tao géant + boostao minuscule massif + barre Bleu Tao alignée.\n"
            "Fichiers PDF vectoriels: 75-tao-window-lowercase-front.pdf & 75-tao-window-lowercase-back.pdf."
        ),
        "builder": art_75_tao_window_lowercase,
    },
    {
        "num": "76",
        "slug": "76-tao-window-titlecase",
        "name": "Tao Window Titlecase",
        "sub": "Symmetric giant cropped Tao window + bold Title Case Boostao",
        "batch": 6,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Window",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Symmetrically framed giant official Tao peering out of a crisp Sunlit Cream poster window, "
            "grounded by bold Title Case Boostao and an optically flush Tao Blue underline bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 76 (Tao Window Titlecase).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (9.80\" × 10.90\"): Fenêtre recadrée Tao géant symétrique + Boostao massif + barre Bleu Tao alignée.\n"
            "Fichiers PDF vectoriels: 76-tao-window-titlecase-front.pdf & 76-tao-window-titlecase-back.pdf."
        ),
        "builder": art_76_tao_window_titlecase,
    },
    {
        "num": "77",
        "slug": "77-tao-window-vertical-lower",
        "name": "Tao Window Vertical Lower",
        "sub": "Merrell vertical layout · Tall Tao window + vertical boostao",
        "batch": 6,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Vertical",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Merrell-inspired vertical poster composition: a tall narrow Sunlit Cream window with giant Tao "
            "emerging cleanly from the bottom sill, paired with a slim Tao Blue vertical rule and bold vertical lowercase boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 77 (Tao Window Vertical Lower).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (2.95\" × 0.92\"): Mini boostao minuscule + barre Bleu Tao.\n"
            "• Dos complet (9.20\" × 11.10\"): Fenêtre verticale Tao géant + filet vertical Bleu Tao + boostao minuscule vertical.\n"
            "Fichiers PDF vectoriels: 77-tao-window-vertical-lower-front.pdf & 77-tao-window-vertical-lower-back.pdf."
        ),
        "builder": art_77_tao_window_vertical_lower,
    },
    {
        "num": "78",
        "slug": "78-tao-arch-portal",
        "name": "Tao Arch Portal",
        "sub": "Option 65 × 66 · Giant cropped Tao arch portal + flush Boostao",
        "batch": 6,
        "category": "minimal",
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
            "Unites Option 65's tall rounded arch silhouette with Option 66's iconic giant Tao stare: "
            "official Tao Blue Tao framed cleanly inside a crisp Cream arch portal over flush Boostao and a Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 78 (Tao Arch Portal).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (9.00\" × 11.40\"): Portail arche Crème avec Tao géant recadré + Boostao aligné + barre Bleu Tao.\n"
            "Fichiers PDF vectoriels: 78-tao-arch-portal-front.pdf & 78-tao-arch-portal-back.pdf."
        ),
        "builder": art_78_tao_arch_portal,
    },
    {
        "num": "79",
        "slug": "79-tao-side-peek-window",
        "name": "Tao Side-Peek Window",
        "sub": "Playful giant Tao peeking from right edge + bold flush BOOSTAO",
        "batch": 6,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Peek",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Playful asymmetric streetwear poster: giant official Tao leaning in from the right inner edge "
            "of a crisp Sunlit Cream window against dark Noir negative space, grounded by monumental flush BOOSTAO."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 79 (Tao Side-Peek Window).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (9.80\" × 10.60\"): Fenêtre Crème avec Tao géant épiant depuis le bord droit + BOOSTAO massif + barre Bleu Tao.\n"
            "Fichiers PDF vectoriels: 79-tao-side-peek-window-front.pdf & 79-tao-side-peek-window-back.pdf."
        ),
        "builder": art_79_tao_side_peek_window,
    },
    {
        "num": "80",
        "slug": "80-tao-two-pane-glider",
        "name": "Tao Two-Pane Glider",
        "sub": "Two-pane window · Glider sky pane + Tao pane + lowercase boostao",
        "batch": 6,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink 2-Pane",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Crisp two-pane architectural window on Noir: giant cropped Tao peering out of the main lower pane "
            "beneath a sleek single-fold paper glider soaring through a slim upper sky pane, anchored by bold lowercase boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 80 (Tao Two-Pane Glider).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (9.60\" × 11.40\"): Fenêtre à deux panneaux (avion en papier en haut, Tao géant en bas) + boostao minuscule + barre Bleu Tao.\n"
            "Fichiers PDF vectoriels: 80-tao-two-pane-glider-front.pdf & 80-tao-two-pane-glider-back.pdf."
        ),
        "builder": art_80_tao_two_pane_glider,
    },
    {
        "num": "81",
        "slug": "81-tao-circle-aperture",
        "name": "Tao Circle Aperture",
        "sub": "Giant cropped Tao inside bold Cream circle aperture + Boostao",
        "batch": 6,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Aperture",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Iconic porthole crop on Noir: giant official Tao Blue Tao clipped cleanly inside a bold Sunlit Cream "
            "circular aperture portal, balanced below by crisp Title Case Boostao and an optically flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 81 (Tao Circle Aperture).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (9.60\" × 11.20\"): Portail circulaire Crème avec Tao géant recadré + Boostao aligné + barre Bleu Tao.\n"
            "Fichiers PDF vectoriels: 81-tao-circle-aperture-front.pdf & 81-tao-circle-aperture-back.pdf."
        ),
        "builder": art_81_tao_circle_aperture,
    },
    {
        "num": "82",
        "slug": "82-tao-double-frame-lower",
        "name": "Tao Double-Frame Lower",
        "sub": "Gallery double-ruled Cream + Blue Tao window + lowercase boostao",
        "batch": 6,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Gallery",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Gallery-minimalist poster back on Noir: giant raw official Tao cropped tightly inside a precision "
            "double-ruled Sunlit Cream and Tao Blue window with a pure dark matte channel, above tight-tracked lowercase boostao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 82 (Tao Double-Frame Lower).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (2.95\" × 0.92\"): Mini boostao minuscule + barre Bleu Tao.\n"
            "• Dos complet (9.80\" × 10.90\"): Double cadre galerie Crème + Bleu Tao avec Tao géant + boostao minuscule aligné.\n"
            "Fichiers PDF vectoriels: 82-tao-double-frame-lower-front.pdf & 82-tao-double-frame-lower-back.pdf."
        ),
        "builder": art_82_tao_double_frame_lower,
    },
]

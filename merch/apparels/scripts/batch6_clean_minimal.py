#!/usr/bin/env python3
"""
Boostao Apparel Batch 6 — Clean Crewnecks & Minimal Everyday (Options 99–106).

Synthesizing Nic's exact Teams feedback:
  • Crewnecks: "le crewneck 22 est nice... ca ou le 13... je trouve c'st plus facile
    s'énerver sur un t-shirt qu'un crewneck" AND "le petit tao en haut dans le dos ,
    on dirait que rendu là je mettrais rien"
    -> ALL 6 Bleu Marin Heavyweight Crewnecks (99–104) have 100% CLEAN UNPRINTED BACKS
       (`back: None`) — pure, elevated, front-only embroidery!
  • Lowercase typography test: "try it lowercase just to see, avec la bonne police
    ca peut quand même puncher"
    -> Explored cleanly across Bleu Marin crewnecks (99, 100, 101) AND 2 ultra-minimal
       everyday Noir tees (105, 106).

The 8 Batch-6 Clean & Minimal Sets (Options 99–106):
  • 99  — Navy Crew Lower Center      (6.8" center-chest lowercase `boostao` + single flush bar, clean back)
  • 100 — Navy Crew Tao Lower Center  (8.2" center-chest `Tao + boostao` + single flush bar, clean back)
  • 101 — Navy Crew Lower Double Bar  (3.4" left-chest lowercase `boostao` + Tao Blue/Glow bars, clean back)
  • 102 — Navy Crew Raw Tao Only      (1.70" standalone left-chest Tao, zero text, clean back)
  • 103 — Navy Crew Arch Micro        (2.0" × 2.5" left-chest rounded arch + twin peaks + moon, clean back)
  • 104 — Navy Crew CAPS Center       (8.6" center-chest `Tao + BOOSTAO` + single flush bar, clean back)
  • 105 — Noir Tee Lower Monolith     (1.65" Tao left chest + 10.2" upper-back lowercase `boostao` + bar)
  • 106 — Noir Tee Vertical Spine     (1.65" Tao left chest + vertical lowercase `boostao` & parallel bar spine)
"""
from __future__ import annotations

import itertools
import math

from primitives import (
    CREAM,
    GLOW,
    SWATCH_NAVY,
    SWATCH_NOIR,
    TAO_BLUE,
    WHITE,
    measure_wordmark,
    svg_wrap,
    tao_filled,
    tao_visual_bounds,
)

_CLIP_SEQ = itertools.count(9900)

CREW_NAVY_BLANK_LABEL = "Heavyweight Crewneck (50 Bleu Marin · Stocked)"
NOIR_TEE_BLANK_LABEL = "Oversized 190 GSM Tee (50 Noir · Stocked)"

BLEU_MARIN_CREW_COLORS = [
    {
        "key": "marin",
        "label": "Bleu Marin",
        "hex": "#11223E",
        "swatch": SWATCH_NAVY,
        "variant": "dark",
        "front_blank": "crew_navy_front",
        "back_blank": "crew_navy_back",
    },
]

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


# ---------------------------------------------------------------------------
# Calibrated Optical Wordmark & Geometry Helpers (0.00 pt rsvg-convert match)
# ---------------------------------------------------------------------------

def _measure_calibrated(
    text: str,
    font_size: float,
    tracking_em: float = -0.032,
) -> dict[str, float]:
    """Measure Outfit-ExtraBold wordmark using measure_wordmark() + exact rsvg sidebearings.

    Calibrated directly against rsvg-convert (Pango/Cairo) pixel bounds:
      - lowercase 'boostao': lsb = 0.050 * fs, rsb = 0.022 * fs, top_h = 0.730 * fs
      - uppercase 'BOOSTAO': lsb = 0.060 * fs, rsb = 0.031 * fs, top_h = 0.725 * fs
      - titlecase 'Boostao': lsb = 0.060 * fs, rsb = 0.020 * fs, top_h = 0.710 * fs
    """
    ls = round(tracking_em * font_size, 2)
    m = measure_wordmark(text, font_size, ls)

    if text == "boostao":
        lsb = 0.050 * font_size
        rsb = 0.022 * font_size
        top_h = 0.730 * font_size
    elif text == "BOOSTAO":
        lsb = 0.060 * font_size
        rsb = 0.031 * font_size
        top_h = 0.725 * font_size
    else:
        lsb = m["ink_left_offset"]
        rsb = m["advance_w"] - m["ink_right_offset"]
        top_h = m["cap_h"]

    ink_left = lsb
    ink_right = m["advance_w"] - rsb
    ink_w = max(1.0, ink_right - ink_left)
    return {
        "advance_w": m["advance_w"],
        "ink_left_offset": ink_left,
        "ink_right_offset": ink_right,
        "ink_w": ink_w,
        "cap_h": top_h,
        "desc_h": m["desc_h"],
        "letter_spacing": ls,
        "font_size": font_size,
    }


def _solve_wordmark_fs(text: str, target_ink_w: float, tracking_em: float) -> float:
    """Solve exact Outfit-ExtraBold font_size so optical ink width equals target_ink_w."""
    m100 = _measure_calibrated(text, 100.0, tracking_em)
    return round(100.0 * (target_ink_w / m100["ink_w"]), 2)


def _wordmark_svg(
    x: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    letter_spacing: float,
) -> str:
    return (
        f'<text x="{x:.2f}" y="{baseline_y:.2f}" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{font_size:.2f}" '
        f'letter-spacing="{letter_spacing:.2f}" fill="{fill}">{text}</text>'
    )


def _centered_wordmark_bars(
    w_in: float,
    h_in: float,
    text: str,
    target_ink_w: float,
    tracking_em: float = -0.032,
    text_col: str = CREAM,
    bar_col: str = TAO_BLUE,
    bar_h: float = 14.5,
    bar_gap: float = 20.0,
    rule_col: str | None = None,
    rule_h: float = 2.8,
    pair_gap: float = 4.8,
) -> str:
    """Horizontally and vertically center `text` + optically flush underline bar(s)."""
    W, H = w_in * 72.0, h_in * 72.0
    cx = W * 0.5
    fs = _solve_wordmark_fs(text, target_ink_w, tracking_em)
    m = _measure_calibrated(text, fs, tracking_em)

    ink_mid = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_mid
    ink_left = text_x + m["ink_left_offset"]
    ink_w = m["ink_w"]

    # Total vertical height from top of ascender/caps down to bottom of bar(s)
    below_base = bar_gap + bar_h + ((pair_gap + rule_h) if rule_col is not None else 0.0)
    total_h = m["cap_h"] + below_base
    baseline_y = (H - total_h) * 0.5 + m["cap_h"]

    bar_y = baseline_y + bar_gap
    parts = [
        _wordmark_svg(text_x, baseline_y, text, fs, text_col, m["letter_spacing"]),
        (
            f'<rect x="{ink_left:.2f}" y="{bar_y:.2f}" width="{ink_w:.2f}" '
            f'height="{bar_h:.2f}" rx="{bar_h * 0.5:.2f}" fill="{bar_col}"/>'
        ),
    ]
    if rule_col is not None:
        ry = bar_y + bar_h + pair_gap
        parts.append(
            f'<rect x="{ink_left:.2f}" y="{ry:.2f}" width="{ink_w:.2f}" '
            f'height="{rule_h:.2f}" rx="{rule_h * 0.5:.2f}" fill="{rule_col}"/>'
        )
    return svg_wrap(w_in, h_in, "\n".join(parts))


def _centered_tao_wordmark_lockup(
    w_in: float,
    h_in: float,
    text: str,
    lock_w: float,
    tracking_em: float = -0.032,
    tao_ratio: float = 1.08,
    gap_ratio: float = 0.25,
    ink_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    glasses_col: str | None = WHITE,
    bar_h: float = 14.0,
    bar_gap: float = 19.5,
    lowercase_baseline_drop: float = 0.04,
) -> str:
    """Horizontally and vertically center `Tao + text` + ONE optically flush accent bar."""
    W, H = w_in * 72.0, h_in * 72.0

    # Solve exact scale so Tao optical width + gap + word optical width == lock_w
    m100 = _measure_calibrated(text, 100.0, tracking_em)
    tao_ink_w_100 = (18.76 / 24.0) * (100.0 * tao_ratio)
    gap_100 = 100.0 * gap_ratio
    total_100 = tao_ink_w_100 + gap_100 + m100["ink_w"]
    k = lock_w / total_100

    fs = round(100.0 * k, 2)
    tao_size = round(fs * tao_ratio, 2)
    gap = round(fs * gap_ratio, 2)
    m = _measure_calibrated(text, fs, tracking_em)

    s = tao_size / 24.0
    tao_vis_w = 18.76 * s
    tao_vis_h = 19.15 * s
    actual_lock_w = tao_vis_w + gap + m["ink_w"]

    # Vertical alignment between Tao and wordmark
    # Place Tao optical top at 0 in probe coords to compute exact bounding box
    tao_top_0 = 0.0
    tao_bottom_0 = tao_vis_h
    if text.islower():
        # Lowercase 'boostao' has lower x-height mass; anchor baseline just above Tao chin
        # so Tao's ears rise gently over 'b' and both sit evenly above the flush bar
        baseline_0 = tao_bottom_0 - lowercase_baseline_drop * fs
    else:
        # All-caps 'BOOSTAO': center cap-height vertically on Tao's optical midpoint
        tao_mid_0 = 0.5 * (tao_top_0 + tao_bottom_0)
        baseline_0 = tao_mid_0 + 0.50 * m["cap_h"] + 0.015 * m["cap_h"]

    top_0 = min(tao_top_0, baseline_0 - m["cap_h"])
    content_bot_0 = max(tao_bottom_0, baseline_0 + m["desc_h"])
    bar_y_0 = content_bot_0 + bar_gap
    total_h = (bar_y_0 + bar_h) - top_0

    y_shift = (H - total_h) * 0.5 - top_0
    x_left = (W - actual_lock_w) * 0.5

    tao_x = x_left - 2.62 * s
    tao_y = (tao_top_0 + y_shift) - 2.40 * s
    tao_left, _, tao_right, _ = tao_visual_bounds(tao_x, tao_y, tao_size)

    word_left = tao_right + gap
    text_x = word_left - m["ink_left_offset"]
    word_right = text_x + m["ink_right_offset"]
    bar_w = word_right - tao_left

    baseline_y = baseline_0 + y_shift
    bar_y = bar_y_0 + y_shift

    parts = [
        tao_filled(tao_x, tao_y, tao_size, accent_col, glasses_col),
        _wordmark_svg(text_x, baseline_y, text, fs, ink_col, m["letter_spacing"]),
        (
            f'<rect x="{tao_left:.2f}" y="{bar_y:.2f}" width="{bar_w:.2f}" '
            f'height="{bar_h:.2f}" rx="{bar_h * 0.5:.2f}" fill="{accent_col}"/>'
        ),
    ]
    return svg_wrap(w_in, h_in, "\n".join(parts))


def _tao_centered_filled(
    cx: float,
    cy: float,
    size: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = WHITE,
) -> str:
    """Place official 24×24 Tao mark so its optical bounding box is centered on (cx, cy)."""
    s = size / 24.0
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _front_raw_tao(
    size_in: float = 1.65,
    body_fill: str = TAO_BLUE,
    glasses_col: str | None = CREAM,
    fill_ratio: float = 0.94,
) -> tuple[float, float, str, str]:
    """Standalone raw official Tao mark centered inside a square left-chest artboard."""
    W = size_in * 72.0
    svg = svg_wrap(
        size_in,
        size_in,
        _tao_centered_filled(W * 0.5, W * 0.5, W * fill_ratio, body_fill, glasses_col),
    )
    return (size_in, size_in, "left_chest", svg)


def _line_intersect(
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


def _offset_line(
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


def _move_toward(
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


# ---------------------------------------------------------------------------
# OPTIONS 99–104: CLEAN FRONT-ONLY BLEU MARIN CREWNECKS (100% UNPRINTED BACK)
# ---------------------------------------------------------------------------

def art_99_navy_crew_lower_center(variant: str) -> dict:
    """99 — Front-only 6.8" centered lowercase `boostao` + single flush Tao Blue bar; clean back."""
    fw, fh = 6.80, 2.00
    front_svg = _centered_wordmark_bars(
        w_in=fw,
        h_in=fh,
        text="boostao",
        target_ink_w=462.0,
        tracking_em=-0.032,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=14.5,
        bar_gap=20.0,
        rule_col=None,
    )
    return {
        "front": (fw, fh, "center_chest", front_svg),
        "back": None,
    }


def art_100_navy_crew_tao_lower_center(variant: str) -> dict:
    """100 — Evolution of Option 22 in lowercase: 8.2" centered `Tao + boostao` + flush bar; clean back."""
    fw, fh = 8.20, 2.30
    front_svg = _centered_tao_wordmark_lockup(
        w_in=fw,
        h_in=fh,
        text="boostao",
        lock_w=560.0,
        tracking_em=-0.032,
        tao_ratio=1.08,
        gap_ratio=0.25,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_h=14.2,
        bar_gap=20.0,
        lowercase_baseline_drop=0.04,
    )
    return {
        "front": (fw, fh, "center_chest", front_svg),
        "back": None,
    }


def art_101_navy_crew_lower_doublebar(variant: str) -> dict:
    """101 — Evolution of Option 13 in lowercase: 3.4" left-chest `boostao` + Tao Blue & Glow bars; clean back."""
    fw, fh = 3.40, 1.15
    front_svg = _centered_wordmark_bars(
        w_in=fw,
        h_in=fh,
        text="boostao",
        target_ink_w=222.0,
        tracking_em=-0.032,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=7.4,
        bar_gap=10.5,
        rule_col=GLOW,
        rule_h=2.8,
        pair_gap=4.6,
    )
    return {
        "front": (fw, fh, "left_chest", front_svg),
        "back": None,
    }


def art_102_navy_crew_raw_tao_only(variant: str) -> dict:
    """102 — Ultimate quiet-luxury crewneck: standalone 1.70" left-chest Tao, zero text, clean back."""
    front = _front_raw_tao(size_in=1.70, body_fill=TAO_BLUE, glasses_col=WHITE, fill_ratio=0.96)
    return {
        "front": front,
        "back": None,
    }


def art_103_navy_crew_arch_micro(variant: str) -> dict:
    """103 — Quiet 2.0" × 2.5" embroidered left-chest rounded arch + twin peaks + small Tao Blue moon; clean back."""
    fw, fh = 2.00, 2.50
    # Canvas: 144.0 × 180.0 pt (bold satin-stitch friendly strokes, zero text, zero trees!)
    ax, ay = 12.0, 10.0
    aw, ah = 120.0, 160.0
    ar, ab = ax + aw, ay + ah
    r_arch = aw * 0.5  # 60.0 pt semicircular arch ceiling centered at (72.0, 70.0)
    sw_frame = 5.6
    sw_main = 5.0
    sw_sec = 4.6

    arch_path = (
        f"M {ax:.2f},{ab:.2f} "
        f"L {ax:.2f},{ay + r_arch:.2f} "
        f"A {r_arch:.2f},{r_arch:.2f} 0 0 1 {ar:.2f},{ay + r_arch:.2f} "
        f"L {ar:.2f},{ab:.2f} Z"
    )
    cid = f"micro-arch-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{arch_path}"/></clipPath>'

    # Refined small Tao Blue moon in upper-left arch sky with generous clearance from arch ceiling & peaks:
    # Arch inner radius = 60.0 - 2.8 = 57.2 around (72, 70).
    # Moon at (53.5, 57.0), r=15.5 -> distance from (72, 70) is 22.61 + 15.5 = 38.11 <= 57.2 (19.1 pt air!)
    moon = f'<circle cx="53.50" cy="57.00" r="15.50" fill="{TAO_BLUE}"/>'

    # Exact analytical twin Laurentian peaks (anchored cleanly into arch base ab=170.0, zero overlap!)
    base_y = ab
    # Foreground Hero Right Peak
    m_l = (34.0, base_y)
    m_p = (88.0, 94.0)
    m_r = (142.0, base_y)

    # Secondary Left Peak (occluded behind foreground hero peak)
    l_l = (4.0, base_y)
    l_p = (46.0, 118.0)
    l_r_full = (86.0, base_y)

    # Exact T-junction intersection of L_P->L_R_full with M_L->M_P, backed off cleanly inside M stroke
    saddle = _line_intersect(l_p, l_r_full, m_l, m_p)
    l_stop = _move_toward(saddle, l_p, sw_sec * 0.30)

    # Inset Tao Blue snow facet on Hero Peak right flank with uniform breathing gap from all Cream strokes
    pad = 8.4
    base_facet_y = ab - sw_frame * 0.5 - 5.0  # crisp clearance above bottom arch border
    horiz_a = (0.0, base_facet_y)
    horiz_b = (150.0, base_facet_y)
    m_right_in = _offset_line(m_p, m_r, pad, side=1)
    m_left_in = _offset_line(m_l, m_p, pad, side=1)
    m_facet_top = _line_intersect(m_left_in[0], m_left_in[1], m_right_in[0], m_right_in[1])
    m_facet_br = _line_intersect(m_right_in[0], m_right_in[1], horiz_a, horiz_b)
    # Clip right edge of blue facet strictly inside the arch right wall (ar - sw_frame*0.5 - 5.0)
    right_wall_x = ar - sw_frame * 0.5 - 5.0
    m_facet_wall = _line_intersect(
        m_right_in[0], m_right_in[1], (right_wall_x, 0.0), (right_wall_x, 200.0)
    )
    m_facet_apex = _move_toward(m_facet_top, m_facet_br, pad * 0.35)
    m_facet_bl = (96.0, base_facet_y)

    # Polygon stays strictly inside arch right wall & above bottom frame with clean uniform air
    if m_facet_br[0] > right_wall_x:
        facet_pts = (
            f"{m_facet_apex[0]:.2f},{m_facet_apex[1]:.2f} "
            f"{m_facet_wall[0]:.2f},{m_facet_wall[1]:.2f} "
            f"{right_wall_x:.2f},{base_facet_y:.2f} "
            f"{m_facet_bl[0]:.2f},{m_facet_bl[1]:.2f}"
        )
    else:
        facet_pts = (
            f"{m_facet_apex[0]:.2f},{m_facet_apex[1]:.2f} "
            f"{m_facet_br[0]:.2f},{m_facet_br[1]:.2f} "
            f"{m_facet_bl[0]:.2f},{m_facet_bl[1]:.2f}"
        )

    hero_facet = f'<polygon points="{facet_pts}" fill="{TAO_BLUE}"/>'

    sec_peak = (
        f'<path d="M {l_l[0]:.2f},{l_l[1]:.2f} L {l_p[0]:.2f},{l_p[1]:.2f} '
        f'L {l_stop[0]:.2f},{l_stop[1]:.2f}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )
    hero_peak = (
        f'<polyline points="{m_l[0]:.2f},{m_l[1]:.2f} {m_p[0]:.2f},{m_p[1]:.2f} '
        f'{m_r[0]:.2f},{m_r[1]:.2f}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    clipped_scene = (
        f'<g clip-path="url(#{cid})">'
        f"{moon}\n{hero_facet}\n{sec_peak}\n{hero_peak}"
        f"</g>"
    )
    arch_frame = (
        f'<path d="{arch_path}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{sw_frame:.2f}" stroke-linejoin="round"/>'
    )

    front_svg = svg_wrap(fw, fh, "\n".join([clipped_scene, arch_frame]), defs=defs)
    return {
        "front": (fw, fh, "left_chest", front_svg),
        "back": None,
    }


def art_104_navy_crew_caps_center(variant: str) -> dict:
    """104 — Architectural 8.6" center-chest `Tao + BOOSTAO` (ALL CAPS) + single flush bar; clean back."""
    fw, fh = 8.60, 2.25
    front_svg = _centered_tao_wordmark_lockup(
        w_in=fw,
        h_in=fh,
        text="BOOSTAO",
        lock_w=590.0,
        tracking_em=-0.022,
        tao_ratio=1.12,
        gap_ratio=0.25,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_h=13.8,
        bar_gap=19.0,
    )
    return {
        "front": (fw, fh, "center_chest", front_svg),
        "back": None,
    }


# ---------------------------------------------------------------------------
# OPTIONS 105–106: ULTRA-MINIMAL EVERYDAY NOIR TEES (LOWERCASE BOOSTAO)
# ---------------------------------------------------------------------------

def art_105_noir_tee_lower_monolith(variant: str) -> dict:
    """105 — Subtle left-chest raw Tao + bold 10.2" upper-back lowercase `boostao` + single flush Tao Blue bar."""
    front = _front_raw_tao(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM, fill_ratio=0.92)

    bw, bh = 10.20, 3.20
    back_svg = _centered_wordmark_bars(
        w_in=bw,
        h_in=bh,
        text="boostao",
        target_ink_w=688.0,
        tracking_em=-0.032,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=22.0,
        bar_gap=26.0,
        rule_col=None,
    )
    return {
        "front": front,
        "back": (bw, bh, "full_back", back_svg),
    }


def art_106_noir_tee_vertical_spine(variant: str) -> dict:
    """106 — Subtle left-chest raw Tao + vertical lowercase `boostao` running down center back spine alongside a parallel Tao Blue bar."""
    front = _front_raw_tao(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM, fill_ratio=0.92)

    bw, bh = 3.20, 10.40
    W, H = bw * 72.0, bh * 72.0  # 230.4 × 748.8 pt

    target_span = 692.0  # 9.61" crisp vertical spine span
    tracking_em = -0.025
    fs = _solve_wordmark_fs("boostao", target_span, tracking_em)
    m = _measure_calibrated("boostao", fs, tracking_em)

    bar_w = 18.0
    bar_gap = 20.0
    # After rotate(90) around origin:
    #   local x in [0, ink_w]              -> vertical Y in [0, ink_w] (reading top-to-bottom down spine)
    #   local y in [-cap_h, 0]             -> horizontal X in [0, +cap_h] (text on right of baseline)
    #   local y in [bar_gap, bar_gap+bar_w]-> horizontal X in [-(bar_gap+bar_w), -bar_gap] (bar parallel on left)
    unit_w = bar_w + bar_gap + m["cap_h"]
    origin_x = (W - unit_w) * 0.5 + bar_w + bar_gap
    origin_y = (H - m["ink_w"]) * 0.5

    local_text_x = -m["ink_left_offset"]
    bar_x = origin_x - bar_gap - bar_w

    spine_svg = (
        f'<rect x="{bar_x:.2f}" y="{origin_y:.2f}" width="{bar_w:.2f}" '
        f'height="{m["ink_w"]:.2f}" rx="{bar_w * 0.5:.2f}" fill="{TAO_BLUE}"/>\n'
        f'<g transform="translate({origin_x:.2f},{origin_y:.2f}) rotate(90)">'
        f'<text x="{local_text_x:.2f}" y="0" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{CREAM}">boostao</text>'
        f"</g>"
    )
    back_svg = svg_wrap(bw, bh, spine_svg)
    return {
        "front": front,
        "back": (bw, bh, "full_back", back_svg),
    }


# ---------------------------------------------------------------------------
# BATCH 6 CLEAN CREWNECKS & MINIMAL EVERYDAY REGISTRY (OPTIONS 99–106)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "99",
        "slug": "99-navy-crew-lower-center",
        "name": "Navy Crew Lower Center",
        "sub": "6.8\" center-chest lowercase boostao + flush Tao Blue bar · clean back",
        "batch": 6,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Pure front-only Bleu Marin embroidery exploring Nic's lowercase direction: crisp 6.8\" "
            "center-chest lowercase boostao in Sunlit Cream (Outfit ExtraBold) anchored by ONE "
            "optically flush Tao Blue bar, with a 100% clean unprinted back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 99 (Navy Crew Lower Center).\n"
            "Décoration: Broderie poitrine 2 fils seulement (Crème #F2EFE9, Bleu Tao #11AEED) — dos vierge.\n"
            "• Poitrine centre (6.80\" × 2.00\"): Mot-symbole minuscule boostao (Crème) + barre simple Bleu Tao alignée.\n"
            "Fichier PDF vectoriel (polices vectorisées): 99-navy-crew-lower-center-front.pdf."
        ),
        "builder": art_99_navy_crew_lower_center,
    },
    {
        "num": "100",
        "slug": "100-navy-crew-tao-lower-center",
        "name": "Navy Crew Tao Lower Center",
        "sub": "Option 22 in lowercase: 8.2\" Tao + boostao & flush bar · clean back",
        "batch": 6,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Direct evolution of Nic's favourite Option 22 refined for stocked Bleu Marin with a "
            "100% clean unprinted back: centered 8.2\" official Tao + lowercase boostao lockup in "
            "Sunlit Cream, Tao Blue & Crisp White over ONE optically flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 100 (Navy Crew Tao Lower Center).\n"
            "Décoration: Broderie poitrine 3 fils seulement (Crème #F2EFE9, Bleu Tao #11AEED, Blanc #FFFFFF) — dos vierge.\n"
            "• Poitrine centre (8.20\" × 2.30\"): Lockup Tao + boostao minuscule + barre simple Bleu Tao alignée.\n"
            "Fichier PDF vectoriel (polices vectorisées): 100-navy-crew-tao-lower-center-front.pdf."
        ),
        "builder": art_100_navy_crew_tao_lower_center,
    },
    {
        "num": "101",
        "slug": "101-navy-crew-lower-doublebar",
        "name": "Navy Crew Lower Double Bar",
        "sub": "Option 13 in lowercase: 3.4\" left-chest boostao + paired bars · clean back",
        "batch": 6,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Sky Glow", GLOW),
        ],
        "desc": (
            "Evolution of Nic's Option 13 on stocked Bleu Marin with zero back print: refined 3.4\" "
            "left-chest lowercase boostao in Sunlit Cream resting cleanly above mathematically flush "
            "paired Tao Blue and Sky Glow bars."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 101 (Navy Crew Lower Double Bar).\n"
            "Décoration: Broderie poitrine 3 fils seulement (Crème #F2EFE9, Bleu Tao #11AEED, Bleu Ciel #7CE3FF) — dos vierge.\n"
            "• Poitrine gauche (3.40\" × 1.15\"): boostao minuscule (Crème) + double barre alignée (Bleu Tao + Bleu Ciel).\n"
            "Fichier PDF vectoriel (polices vectorisées): 101-navy-crew-lower-doublebar-front.pdf."
        ),
        "builder": art_101_navy_crew_lower_doublebar,
    },
    {
        "num": "102",
        "slug": "102-navy-crew-raw-tao-only",
        "name": "Navy Crew Raw Tao Only",
        "sub": "Quiet luxury: standalone 1.70\" left-chest Tao · zero text · clean back",
        "batch": 6,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Ultimate quiet-luxury executive crewneck on stocked Bleu Marin: a single standalone "
            "1.70\" satin-embroidered official Tao mark (Tao Blue + Crisp White glasses) on the "
            "left chest — zero text, zero clutter, 100% clean unprinted back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 102 (Navy Crew Raw Tao Only).\n"
            "Décoration: Broderie poitrine 2 fils seulement (Bleu Tao #11AEED, Blanc #FFFFFF) — dos vierge.\n"
            "• Poitrine gauche (1.70\" × 1.70\"): Logo Tao seul brodé au point satin (aucun texte).\n"
            "Fichier PDF vectoriel (polices vectorisées): 102-navy-crew-raw-tao-only-front.pdf."
        ),
        "builder": art_102_navy_crew_raw_tao_only,
    },
    {
        "num": "103",
        "slug": "103-navy-crew-arch-micro",
        "name": "Navy Crew Arch Micro",
        "sub": "2.0\" × 2.5\" embroidered rounded arch + twin peaks & moon · clean back",
        "batch": 6,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Quiet outdoor micro-crest (2.0\" × 2.5\") distilled from Option 65 for front-only Bleu "
            "Marin embroidery: crisp Sunlit Cream rounded arch framing twin analytical alpine peaks "
            "with a Tao Blue snow facet and refined upper-sky moon — zero text, 100% clean back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 103 (Navy Crew Arch Micro).\n"
            "Décoration: Broderie poitrine 2 fils seulement (Crème #F2EFE9, Bleu Tao #11AEED) — dos vierge.\n"
            "• Poitrine gauche (2.00\" × 2.50\"): Micro-écusson arche arrondie, deux sommets alpins et lune Bleu Tao (sans texte).\n"
            "Fichier PDF vectoriel (polices vectorisées): 103-navy-crew-arch-micro-front.pdf."
        ),
        "builder": art_103_navy_crew_arch_micro,
    },
    {
        "num": "104",
        "slug": "104-navy-crew-caps-center",
        "name": "Navy Crew CAPS Center",
        "sub": "8.6\" architectural Tao + BOOSTAO (ALL CAPS) & flush bar · clean back",
        "batch": 6,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Architectural ALL-CAPS counterpart to Option 100 on stocked Bleu Marin: bold 8.6\" "
            "center-chest Tao + BOOSTAO lockup in Sunlit Cream, Tao Blue & Crisp White grounded by "
            "ONE optically flush Tao Blue bar, with a 100% clean unprinted back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 104 (Navy Crew CAPS Center).\n"
            "Décoration: Broderie poitrine 3 fils seulement (Crème #F2EFE9, Bleu Tao #11AEED, Blanc #FFFFFF) — dos vierge.\n"
            "• Poitrine centre (8.60\" × 2.25\"): Lockup Tao + BOOSTAO majuscule + barre simple Bleu Tao alignée.\n"
            "Fichier PDF vectoriel (polices vectorisées): 104-navy-crew-caps-center-front.pdf."
        ),
        "builder": art_104_navy_crew_caps_center,
    },
    {
        "num": "105",
        "slug": "105-noir-tee-lower-monolith",
        "name": "Noir Tee Lower Monolith",
        "sub": "Raw Tao left chest + 10.2\" upper-back lowercase boostao & flush bar",
        "batch": 6,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Ultra-minimal everyday Noir tee testing Nic's lowercase typography at full shoulder-blade "
            "scale: subtle 1.65\" raw Tao on the left chest, answered across the upper back by a bold "
            "10.2\" Sunlit Cream lowercase boostao anchored by ONE optically flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 105 (Noir Tee Lower Monolith).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule (Bleu Tao + lunettes Crème).\n"
            "• Haut du dos (10.20\" × 3.20\"): Grand boostao minuscule Crème + barre simple Bleu Tao alignée au pixel.\n"
            "Fichiers PDF vectoriels: 105-noir-tee-lower-monolith-front.pdf & 105-noir-tee-lower-monolith-back.pdf."
        ),
        "builder": art_105_noir_tee_lower_monolith,
    },
    {
        "num": "106",
        "slug": "106-noir-tee-vertical-spine",
        "name": "Noir Tee Vertical Spine",
        "sub": "Raw Tao left chest + vertical lowercase boostao & parallel Tao Blue spine bar",
        "batch": 6,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Modern streetwear spine composition on stocked Noir: subtle 1.65\" raw Tao at the left "
            "chest paired with a crisp vertical lowercase boostao running cleanly top-to-bottom down "
            "the center back spine alongside an optically flush parallel Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 106 (Noir Tee Vertical Spine).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule (Bleu Tao + lunettes Crème).\n"
            "• Colonne dos (3.20\" × 10.40\"): boostao minuscule vertical centré dans le dos + barre verticale Bleu Tao alignée.\n"
            "Fichiers PDF vectoriels: 106-noir-tee-vertical-spine-front.pdf & 106-noir-tee-vertical-spine-back.pdf."
        ),
        "builder": art_106_noir_tee_vertical_spine,
    },
]

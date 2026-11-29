#!/usr/bin/env python3
"""
Boostao Apparel Batch 2 — Architectural & Optical Graphic Series (Options 27–32).

Design philosophy: Radical clarity, generous negative space, crisp Swiss/Bauhaus
restraint, zero overlapping strokes, and strict brand-only text ("Boostao" only).

All 6 options use verified vector primitives from primitives.py:
  • 27 — Five Icons Minimal       (Oversized Tee · 25 Naturel + 25 Gris Charbon · Screenprint · 1-Ink Swap)
  • 28 — Tao Core Minimal         (Crewneck · 25 Bleu Marin + 25 Noir · Screenprint · 100% Identical)
  • 29 — Tao Optical Grid         (Oversized Tee · 25 Naturel + 25 Gris Charbon · Screenprint · 100% Identical)
  • 30 — Blueprint Compass        (Crewneck · 25 Bleu Marin + 25 Noir · Screenprint · 100% Identical)
  • 31 — Monogram Frame           (Oversized Tee · 25 Naturel + 25 Gris Charbon · Screenprint · 1-Ink Swap)
  • 32 — Bauhaus Signal           (Crewneck · 25 Bleu Marin + 25 Noir · Screenprint · 100% Identical)
"""
from __future__ import annotations

import math

from primitives import (
    CHARCOAL,
    CREAM,
    CREW_BLANK_LABEL,
    CREW_COLORS,
    GLOW_ICE,
    TAO_BLUE,
    TEE_BLANK_LABEL,
    TEE_COLORS,
    WHITE,
    boostao_lockup,
    boostao_wordmark,
    boostao_wordmark_bar,
    measure_wordmark,
    paper_plane_outline,
    room_icon,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
    tao_outline,
    tao_visual_bounds,
)


# ---------------------------------------------------------------------------
# Precision Optical Helpers (Local to Batch 2 Architectural Series)
# ---------------------------------------------------------------------------

def _tao_centered(cx: float, cy: float, size: float, body_fill: str, glasses_stroke: str | None = WHITE) -> str:
    """Place official Tao mark so its exact optical bounding-box center sits on (cx, cy)."""
    s = size / 24.0
    # Official visual bounds in 24x24 space: x=[2.62..21.38] (mid=12.00), y=[2.40..21.55] (mid=11.975)
    x = cx - 12.00 * s
    y = cy - 11.975 * s
    return tao_filled(x, y, size, body_fill, glasses_stroke)


def _tao_outline_centered(cx: float, cy: float, size: float, stroke_col: str, stroke_w: float = 1.65) -> str:
    """Place outline Tao mark so its exact optical bounding-box center sits on (cx, cy)."""
    s = size / 24.0
    x = cx - 12.00 * s
    y = cy - 11.975 * s
    return tao_outline(x, y, size, stroke_col, stroke_w)


def _solve_wordmark_size_for_width(target_ink_w: float) -> float:
    """Solve Outfit-ExtraBold font_size so 'Boostao' spans target_ink_w optically."""
    m100 = measure_wordmark("Boostao", 100.0)
    return round(100.0 * (target_ink_w / m100["ink_w"]), 2)


def _wordmark_centered(cx: float, baseline_y: float, font_size: float, fill: str) -> tuple[str, dict[str, float]]:
    """Return optically centered 'Boostao' SVG + exact optical ink bounds."""
    m = measure_wordmark("Boostao", font_size)
    ink_mid = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_mid
    left = text_x + m["ink_left_offset"]
    right = text_x + m["ink_right_offset"]
    svg = boostao_wordmark(text_x, baseline_y, font_size, fill, m["letter_spacing"], anchor="start")
    return svg, {
        "left": left,
        "right": right,
        "width": right - left,
        "top": baseline_y - m["cap_h"],
        "bottom": baseline_y + m["desc_h"],
        "cap_h": m["cap_h"],
    }


def _wordmark_flush_left(ink_left: float, baseline_y: float, font_size: float, fill: str) -> tuple[str, dict[str, float]]:
    """Return flush-left 'Boostao' SVG whose optical left ink edge sits exactly on ink_left."""
    m = measure_wordmark("Boostao", font_size)
    text_x = ink_left - m["ink_left_offset"]
    right = text_x + m["ink_right_offset"]
    svg = boostao_wordmark(text_x, baseline_y, font_size, fill, m["letter_spacing"], anchor="start")
    return svg, {
        "left": ink_left,
        "right": right,
        "width": right - ink_left,
        "top": baseline_y - m["cap_h"],
        "bottom": baseline_y + m["desc_h"],
        "cap_h": m["cap_h"],
    }


def _arc_path(cx: float, cy: float, r: float, deg_start: float, deg_end: float) -> str:
    """SVG circular arc from deg_start to deg_end (clockwise in SVG screen coords, 0° = 3 o'clock)."""
    a0 = math.radians(deg_start)
    a1 = math.radians(deg_end)
    x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    large = 1 if abs(deg_end - deg_start) > 180.0 else 0
    return f"M {x0:.2f} {y0:.2f} A {r:.2f} {r:.2f} 0 {large} 1 {x1:.2f} {y1:.2f}"


# ---------------------------------------------------------------------------
# THE 6 ARCHITECTURAL & OPTICAL GRAPHIC DESIGNS (OPTIONS 27–32)
# ---------------------------------------------------------------------------

def art_27_five_icons_minimal(variant: str) -> dict:
    """27 — Oversized Tee: Frameless 5-room architectural icon row, single crisp divider, flush Boostao."""
    ink = CHARCOAL if variant == "light" else CREAM
    accent = TAO_BLUE

    # Front Left Chest: 1.75" x 1.75" standalone official Tao
    fw, fh = 1.75, 1.75
    front = svg_wrap(fw, fh, _tao_centered(fw * 36.0, fh * 36.0, 106.0, TAO_BLUE, WHITE))

    # Back Upper Architectural Band: 9.8" x 4.6" (705.6 x 331.2 pt)
    # Ultra-calm frameless row of the 5 room icons + generous air + 1 crisp divider rule + centered Boostao
    bw, bh = 9.8, 4.6
    W = bw * 72.0
    cx = W / 2.0

    # Generous architectural spacing across x=[44 .. W-44] (span = 617.6 pt)
    margin_x = 44.0
    span_w = W - 2.0 * margin_x
    icon_size = 76.0
    # Centers of 5 frameless icons so their outer optical edges align neatly inside [margin_x .. W-margin_x]
    edge_pad = icon_size * 0.52
    step = (span_w - 2.0 * edge_pad) / 4.0  # ~134.6 pt center-to-center (~58pt clear air between icons!)
    row_cy = 76.0

    rooms = ["study", "lounge", "connect", "validate", "launch"]
    parts: list[str] = []
    for idx, rname in enumerate(rooms):
        ix = margin_x + edge_pad + idx * step
        parts.append(room_icon(rname, ix, row_cy, icon_size, ink, accent, stroke_w=4.6))

    # Single crisp architectural divider rule spanning exact icon row width
    rule_y = 156.0
    rule_h = 5.2
    parts.append(
        f'<rect x="{margin_x:.2f}" y="{rule_y:.2f}" width="{span_w:.2f}" height="{rule_h:.2f}" '
        f'rx="{rule_h / 2:.2f}" fill="{accent}"/>'
    )

    # Flush centered Boostao below divider with generous architectural air
    wm_fs = 104.0
    wm_svg, _ = _wordmark_centered(cx, baseline_y=278.0, font_size=wm_fs, fill=ink)
    parts.append(wm_svg)

    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_28_tao_core_minimal(variant: str) -> dict:
    """28 — Crewneck (Bleu Marin + Noir): Calm Tao core framed by 4 chamfered L-traces + hollow solder rings."""
    # 100% Identical 2-ink setup: TAO_BLUE + GLOW_ICE
    # Front Left Chest: 2.45" x 1.65" (176.4 x 118.8 pt) — clean Tao + single micro-trace pin
    fw, fh = 2.45, 1.65
    Wf, Hf = fw * 72.0, fh * 72.0
    cy_f = Hf / 2.0
    tao_s_f = 94.0
    tao_cx_f = 122.0
    tao_left_f = tao_cx_f - (9.38 / 24.0) * tao_s_f
    ring_cx_f = 24.0
    ring_r_f = 8.5
    front = svg_wrap(
        fw,
        fh,
        # Single clean horizontal micro-trace pin stopping cleanly at ring outer edge & clear of Tao
        f'<circle cx="{ring_cx_f:.2f}" cy="{cy_f:.2f}" r="{ring_r_f:.2f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="4.2"/>'
        f'<line x1="{ring_cx_f + ring_r_f + 2.0:.2f}" y1="{cy_f:.2f}" '
        f'x2="{tao_left_f - 12.0:.2f}" y2="{cy_f:.2f}" '
        f'stroke="{GLOW_ICE}" stroke-width="4.2" stroke-linecap="round"/>'
        + _tao_centered(tao_cx_f, cy_f, tao_s_f, TAO_BLUE, GLOW_ICE),
    )

    # Back Full Minimal Circuit: 9.2" x 8.4" (662.4 x 604.8 pt)
    bw, bh = 9.2, 8.4
    W = bw * 72.0
    cx = W / 2.0
    cy = 210.0

    # Central official Tao mark (156pt -> optical width 122pt, height 124pt)
    tao_size = 156.0
    parts: list[str] = [_tao_centered(cx, cy, tao_size, TAO_BLUE, GLOW_ICE)]

    # 4 symmetrical minimalist 45°-chamfered L-traces framing Tao with 2x breathing room!
    # Vertical rail sits at |dx| = 98 (37pt clear air around Tao!), bends 45° outward at |dy| = 74 -> (140, 116),
    # then runs horizontally to |dx| = 218 and terminates cleanly at a hollow solder ring at |dx| = 232!
    ring_r = 12.0
    trace_sw = 5.6
    ring_sw = 5.2

    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, y0 = cx + sx * 98.0, cy + sy * 34.0
            x1, y1 = cx + sx * 98.0, cy + sy * 74.0
            x2, y2 = cx + sx * 140.0, cy + sy * 116.0
            ring_cx = cx + sx * 232.0
            ring_cy = y2
            # Stop trace cleanly at the outer boundary of the hollow solder ring (zero stroke inside ring!)
            x3 = ring_cx - sx * (ring_r + ring_sw * 0.45)

            parts.append(
                f'<polyline points="{x0:.2f},{y0:.2f} {x1:.2f},{y1:.2f} {x2:.2f},{y2:.2f} {x3:.2f},{y2:.2f}" '
                f'fill="none" stroke="{GLOW_ICE}" stroke-width="{trace_sw:.2f}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
            )
            parts.append(
                f'<circle cx="{ring_cx:.2f}" cy="{ring_cy:.2f}" r="{ring_r:.2f}" '
                f'fill="none" stroke="{TAO_BLUE}" stroke-width="{ring_sw:.2f}"/>'
            )

    # Bold centered Boostao + single optically flush Tao Blue underline bar well below circuit frame
    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=508.0,
        font_size=110.0,
        text_col=GLOW_ICE,
        bar_col=TAO_BLUE,
        bar_h=12.0,
        bar_gap=22.0,
    )
    parts.append(wm_svg)

    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_29_tao_optical_grid(variant: str) -> dict:
    """29 — Oversized Tee: Crisp 3x3 optical Tao grid (7.4" x 7.4") + bold Boostao. 100% Identical Setup."""
    # Front Left Chest: 1.75" x 1.75" standalone official Tao
    fw, fh = 1.75, 1.75
    front = svg_wrap(fw, fh, _tao_centered(fw * 36.0, fh * 36.0, 106.0, TAO_BLUE, WHITE))

    # Back Graphic: 7.8" x 9.8" (561.6 x 705.6 pt)
    # Exact 7.4" x 7.4" (532.8 x 532.8 pt) square architectural 3x3 grid on top + bold Boostao beneath
    bw, bh = 7.8, 9.8
    W = bw * 72.0
    cx = W / 2.0

    grid_s = 7.4 * 72.0  # 532.8 pt exact 7.4" x 7.4"
    gx0 = (W - grid_s) / 2.0
    gy0 = 16.0

    # 3x3 grid centers with generous Swiss negative space between every Tao icon.
    # Compensate outline Tao size by 18.76 / (18.76 + stroke_w) so filled & outline icons have
    # IDENTICAL outer optical bounding boxes to the sub-pixel!
    icon_size = 132.0
    outline_sw = 1.72
    outline_size = round(icon_size * (18.76 / (18.76 + outline_sw)), 2)
    pad = 70.0
    pitch = (grid_s - 2.0 * pad) / 2.0

    parts: list[str] = []

    # 4 subtle architectural registration micro-crosses at interior grid intersections (nod to Optical Pattern mug)
    arm = 7.5
    for r_i in range(2):
        for c_i in range(2):
            mx = gx0 + pad + (c_i + 0.5) * pitch
            my = gy0 + pad + (r_i + 0.5) * pitch
            parts.append(
                f'<line x1="{mx - arm:.2f}" y1="{my:.2f}" x2="{mx + arm:.2f}" y2="{my:.2f}" '
                f'stroke="{TAO_BLUE}" stroke-width="3.2" stroke-linecap="round"/>'
                f'<line x1="{mx:.2f}" y1="{my - arm:.2f}" x2="{mx:.2f}" y2="{my + arm:.2f}" '
                f'stroke="{TAO_BLUE}" stroke-width="3.2" stroke-linecap="round"/>'
            )

    # Alternating 3x3 Tao matrix: center + 4 corners = filled, 4 edges = crisp blueprint outline
    for row in range(3):
        for col in range(3):
            icx = gx0 + pad + col * pitch
            icy = gy0 + pad + row * pitch
            if (row + col) % 2 == 0:
                parts.append(_tao_centered(icx, icy, icon_size, TAO_BLUE, WHITE))
            else:
                parts.append(_tao_outline_centered(icx, icy, outline_size, TAO_BLUE, stroke_w=outline_sw))

    # Bold centered Boostao anchored cleanly below the 3x3 optical grid with generous air
    wm_svg, _ = _wordmark_centered(cx, baseline_y=666.0, font_size=108.0, fill=TAO_BLUE)
    parts.append(wm_svg)

    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_30_blueprint_compass_crew(variant: str) -> dict:
    """30 — Crewneck (Bleu Marin + Noir): Minimalist Swiss drafting compass emblem housing Tao + glider."""
    # 100% Identical 2-ink setup: TAO_BLUE + CREAM
    # Front Left Chest: 3.45" x 1.10" (248.4 x 79.2 pt) — clean optically locked boostao_lockup
    fw, fh = 3.45, 1.10
    Wf = fw * 72.0
    lock_w_f = 216.0
    tao_s_f, fs_f, gap_f = solve_lockup_scale_for_width(lock_w_f)
    front_lockup, _ = boostao_lockup(
        x=(Wf - lock_w_f) / 2.0,
        y=12.0,
        tao_size=tao_s_f,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=CREAM,
        bar_style="single",
        font_size=fs_f,
        gap=gap_f,
        bar_h=6.2,
    )
    front = svg_wrap(fw, fh, front_lockup)

    # Back Minimalist Swiss Drafting Emblem: 9.0" x 9.6" (648.0 x 691.2 pt)
    bw, bh = 9.0, 9.6
    W = bw * 72.0
    cx = W / 2.0
    cy = 256.0
    R = 204.0

    parts: list[str] = []

    # Open architectural circle (4 clean quadrant arcs leaving 16° open apertures at N, E, S, W)
    ap = 8.0
    for q_start in (0.0, 90.0, 180.0, 270.0):
        parts.append(
            f'<path d="{_arc_path(cx, cy, R, q_start + ap, q_start + 90.0 - ap)}" '
            f'fill="none" stroke="{CREAM}" stroke-width="5.2" stroke-linecap="round"/>'
        )

    # 4 subtle cardinal registration ticks centered cleanly inside each open aperture
    tick_in, tick_out = R - 15.0, R + 15.0
    for deg in (0.0, 90.0, 180.0, 270.0):
        rad = math.radians(deg)
        c_d, s_d = math.cos(rad), math.sin(rad)
        parts.append(
            f'<line x1="{cx + tick_in * c_d:.2f}" y1="{cy + tick_in * s_d:.2f}" '
            f'x2="{cx + tick_out * c_d:.2f}" y2="{cy + tick_out * s_d:.2f}" '
            f'stroke="{TAO_BLUE}" stroke-width="5.2" stroke-linecap="round"/>'
        )

    # Interior composition: Official Tao (lower-left) + soaring paper plane (upper-right) with generous air!
    tao_cx, tao_cy = cx - 68.0, cy + 50.0
    parts.append(_tao_centered(tao_cx, tao_cy, 114.0, TAO_BLUE, CREAM))

    # Crisp 3-dash Tao Blue flight trail strictly in open air between Tao and the glider (zero overlap!)
    parts.append(
        f'<path d="M {cx - 6.0:.1f} {cy + 6.0:.1f} Q {cx + 16.0:.1f} {cy - 18.0:.1f} {cx + 38.0:.1f} {cy - 34.0:.1f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="4.2" stroke-dasharray="10,10" stroke-linecap="round"/>'
    )

    # Zero-bleed outline paper plane soaring cleanly in upper-right quadrant
    parts.append(
        paper_plane_outline(cx + 80.0, cy - 64.0, 2.70, -24.0, CREAM, TAO_BLUE, stroke_w=2.05)
    )

    # Flush centered Boostao + crisp Tao Blue underline bar anchored cleanly beneath the compass circle
    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=604.0,
        font_size=106.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=11.5,
        bar_gap=21.0,
    )
    parts.append(wm_svg)

    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_31_monogram_frame_tee(variant: str) -> dict:
    """31 — Oversized Tee: Gallery-minimalist rounded square frame + centered Tao + flush Boostao & bar."""
    ink = CHARCOAL if variant == "light" else CREAM
    accent = TAO_BLUE

    # Front Left Chest: 1.75" x 1.75" standalone official Tao
    fw, fh = 1.75, 1.75
    front = svg_wrap(fw, fh, _tao_centered(fw * 36.0, fh * 36.0, 106.0, TAO_BLUE, WHITE))

    # Back Gallery-Minimalist Poster: 8.6" x 9.6" (619.2 x 691.2 pt)
    bw, bh = 8.6, 9.6
    W = bw * 72.0
    cx = W / 2.0

    # Bold single-stroke rounded square frame with generous open whitespace surrounding centered Tao
    stroke_w = 6.6
    frame_s = 432.0
    fx = (W - frame_s) / 2.0
    fy = 32.0
    outer_visual_w = frame_s + stroke_w  # 438.6 pt exact outer visual span of the stroked square

    # Solve exact font size so 'Boostao' and its underline bar align 100% flush with the frame's outer edges!
    wm_fs = _solve_wordmark_size_for_width(outer_visual_w)
    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=594.0,
        font_size=wm_fs,
        text_col=ink,
        bar_col=accent,
        bar_h=13.5,
        bar_gap=23.0,
    )

    parts = [
        f'<rect x="{fx:.2f}" y="{fy:.2f}" width="{frame_s:.2f}" height="{frame_s:.2f}" '
        f'rx="28" fill="none" stroke="{ink}" stroke-width="{stroke_w:.2f}"/>',
        # Centered official Tao mark with ~120pt open gallery breathing room on every side
        _tao_centered(cx, fy + frame_s / 2.0, 190.0, accent, WHITE),
        # Optically flush Boostao + crisp Tao Blue underline bar locked directly to frame width
        wm_svg,
    ]

    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_32_bauhaus_signal_crew(variant: str) -> dict:
    """32 — Crewneck (Bleu Marin + Noir): Swiss/Bauhaus asymmetric vertical signal bar + datum rules + Tao + Boostao."""
    # 100% Identical 2-ink setup: TAO_BLUE + CREAM
    # Front Left Chest: 1.75" x 1.75" minimal standalone Tao icon
    fw, fh = 1.75, 1.75
    front = svg_wrap(fw, fh, _tao_centered(fw * 36.0, fh * 36.0, 106.0, TAO_BLUE, CREAM))

    # Back Swiss/Bauhaus Architectural Graphic: 9.4" x 7.6" (676.8 x 547.2 pt)
    bw, bh = 9.4, 7.6
    W = bw * 72.0

    # Strict Swiss typographic grid:
    #   Left vertical TAO_BLUE monolith: x=[44 .. 80] (w=36), y=[44 .. 502] (h=458)
    #   Open architectural gutter:       x=[80 .. 124] (w=44)
    #   Right datum column:              x=[124 .. 632.8] (w=508.8)
    top_y = 44.0
    bot_y = 502.0
    bar_x, bar_w = 44.0, 36.0
    col_x = 124.0
    col_r = W - 44.0  # 632.8
    col_w = col_r - col_x  # 508.8
    rule_h = 5.2
    mid_y = 266.0

    # Place official Tao asymmetrically in upper-right of the architectural field,
    # with its optical right edge flush with col_r and generous Bauhaus void on the left!
    tao_size = 162.0
    s = tao_size / 24.0
    tao_x = col_r - 21.38 * s
    tao_y = top_y + rule_h + 44.0 - 2.40 * s
    # Verify exact optical center vertically inside upper band [top_y+rule_h .. mid_y]
    _, t_top, _, t_bot = tao_visual_bounds(tao_x, tao_y, tao_size)
    band_mid = 0.5 * ((top_y + rule_h) + mid_y)
    tao_y += band_mid - 0.5 * (t_top + t_bot)

    # Solve exact font size so bold 'Boostao' spans the full right column [col_x .. col_r] optically!
    wm_fs = _solve_wordmark_size_for_width(col_w)
    m_wm = measure_wordmark("Boostao", wm_fs)
    # Center Boostao optically inside the lower band [mid_y+rule_h .. bot_y-rule_h]
    lower_mid = 0.5 * ((mid_y + rule_h) + (bot_y - rule_h))
    wm_baseline = lower_mid + 0.45 * m_wm["cap_h"]
    wm_svg, _ = _wordmark_flush_left(col_x, wm_baseline, wm_fs, CREAM)

    parts = [
        # Bold left vertical Tao Blue signal bar (exact Swiss spine from top datum to bottom datum)
        f'<rect x="{bar_x:.2f}" y="{top_y:.2f}" width="{bar_w:.2f}" height="{bot_y - top_y:.2f}" '
        f'rx="6" fill="{TAO_BLUE}"/>',

        # Top horizontal Cream datum rule (flush with top of vertical bar)
        f'<rect x="{col_x:.2f}" y="{top_y:.2f}" width="{col_w:.2f}" height="{rule_h:.2f}" '
        f'rx="{rule_h / 2:.2f}" fill="{CREAM}"/>',

        # Asymmetric upper-right official Tao mark (generous Bauhaus negative space on left)
        tao_filled(tao_x, tao_y, tao_size, TAO_BLUE, CREAM),

        # Middle horizontal Cream datum rule dividing mark field & wordmark field
        f'<rect x="{col_x:.2f}" y="{mid_y:.2f}" width="{col_w:.2f}" height="4.4" rx="2.2" fill="{CREAM}"/>',

        # Bold Boostao typography locked flush across the lower column
        wm_svg,

        # Bottom horizontal Cream datum rule (flush with bottom of vertical bar)
        f'<rect x="{col_x:.2f}" y="{bot_y - rule_h:.2f}" width="{col_w:.2f}" height="{rule_h:.2f}" '
        f'rx="{rule_h / 2:.2f}" fill="{CREAM}"/>',
    ]

    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


# ---------------------------------------------------------------------------
# Batch 2 Architectural & Optical Option Registry (Options 27–32)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "27",
        "slug": "27-five-icons-minimal",
        "name": "Five Icons Minimal",
        "sub": "Frameless 5-room icon row, single crisp divider & flush Boostao",
        "batch": 2,
        "category": "architectural",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Same Screens · 1-Ink Swap",
        "setup_same": False,
        "hero_side": "back",
        "colors": TEE_COLORS,
        "swatches": [("Tao Blue (Both)", TAO_BLUE), ("Charcoal (Naturel)", CHARCOAL), ("Sunlit Cream (Charbon)", CREAM)],
        "desc": (
            "Ultra-clean, wordless evolution of Five Rooms: all boxes and visual noise removed so Boostao's "
            "five geometric workshop icons (Study, Lounge, Connect, Validate, Launch) breathe freely across "
            "the upper back above a single crisp Tao Blue divider rule and flush centered Boostao. Paired with "
            "a quiet standalone Tao mark on the left chest."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 27 (Five Icons Minimal).\n"
            "Décoration: Sérigraphie 2 couleurs — mêmes écrans pour les 50 unités (1 changement d'encre: Charbon #121110 sur Naturel → Crème #F2EFE9 sur Gris Charbon; Bleu Tao #11AEED identique).\n"
            "• Poitrine gauche (1.75\" × 1.75\"): Logo Tao seul (Bleu Tao #11AEED + lunettes Blanc #FFFFFF).\n"
            "• Dos (9.80\" × 4.60\"): Rangée épurée de 5 icônes sans cadre + filet Bleu Tao + Boostao centré.\n"
            "Fichiers PDF vectoriels (polices vectorisées): 27-five-icons-minimal-{front,back}-{light,dark}.pdf."
        ),
        "builder": art_27_five_icons_minimal,
    },
    {
        "num": "28",
        "slug": "28-tao-core-minimal",
        "name": "Tao Core Minimal",
        "sub": "Calm Tao core with 4 chamfered L-traces & micro-trace chest pin",
        "batch": 2,
        "category": "architectural",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": CREW_COLORS,
        "swatches": [("Tao Blue Ink", TAO_BLUE), ("Glow Ice Ink", GLOW_ICE)],
        "desc": (
            "Calm, gallery-grade evolution of Connect Circuit with half the lines and double the breathing "
            "room. The official Tao mark floats inside generous negative space framed by four symmetrical "
            "45°-chamfered L-traces terminating in hollow Tao Blue solder rings above bold Boostao. Finished "
            "with a minimal Tao + single micro-trace pin on the left chest — 100% identical on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 28 (Tao Core Minimal).\n"
            "Décoration: Sérigraphie 2 couleurs 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Blanc Glacé #E8FAFF, aucun changement d'encre).\n"
            "• Poitrine gauche (2.45\" × 1.65\"): Logo Tao + micro-piste à anneau.\n"
            "• Dos complet (9.20\" × 8.40\"): Noyau Tao encadré de 4 pistes chanfreinées à 45° + Boostao.\n"
            "Fichiers PDF vectoriels (polices vectorisées): 28-tao-core-minimal-front.pdf & 28-tao-core-minimal-back.pdf."
        ),
        "builder": art_28_tao_core_minimal,
    },
    {
        "num": "29",
        "slug": "29-tao-optical-grid",
        "name": "Tao Optical Grid",
        "sub": "Swiss 3×3 alternating filled/outline Tao matrix — zero ink swap",
        "batch": 2,
        "category": "architectural",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": TEE_COLORS,
        "swatches": [("Tao Blue Ink", TAO_BLUE), ("Crisp White Ink", WHITE)],
        "desc": (
            "Inspired by the fan-favourite Optical Pattern mug: a crisp 7.4\" × 7.4\" Swiss 3×3 square grid "
            "on the back alternating filled Tao Blue marks (corners and center, white glasses) with clean "
            "blueprint outline Taos (edges) and subtle interior registration crosses, anchored above bold "
            "Boostao. Runs 100% identically on Naturel and Gris Charbon with zero ink swap."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 29 (Tao Optical Grid).\n"
            "Décoration: Sérigraphie 2 couleurs 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Blanc #FFFFFF, aucun changement d'encre).\n"
            "• Poitrine gauche (1.75\" × 1.75\"): Logo Tao seul.\n"
            "• Dos complet (7.80\" × 9.80\"): Grille optique 3×3 (7.4\" × 7.4\") Tao plein/contour + Boostao.\n"
            "Fichiers PDF vectoriels (polices vectorisées): 29-tao-optical-grid-front.pdf & 29-tao-optical-grid-back.pdf."
        ),
        "builder": art_29_tao_optical_grid,
    },
    {
        "num": "30",
        "slug": "30-blueprint-compass-crew",
        "name": "Blueprint Compass",
        "sub": "Open Swiss drafting circle housing Tao & soaring glider + chest lockup",
        "batch": 2,
        "category": "architectural",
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
            "Minimalist Swiss drafting emblem on the back: a crisp open architectural circle broken at the "
            "four cardinal axes by Tao Blue registration ticks, cleanly framing the official Tao mark and a "
            "soaring origami glider with generous open separation and zero overlap, anchored by flush Boostao "
            "beneath. Paired with a crisp left-chest Boostao lockup — 100% identical on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 30 (Blueprint Compass).\n"
            "Décoration: Sérigraphie 2 couleurs 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Crème #F2EFE9, aucun changement d'encre).\n"
            "• Poitrine gauche (3.45\" × 1.10\"): Lockup Tao + Boostao + barre alignée.\n"
            "• Dos complet (9.00\" × 9.60\"): Cercle de compas suisse ouvert (Tao + avion en papier) + Boostao.\n"
            "Fichiers PDF vectoriels (polices vectorisées): 30-blueprint-compass-crew-front.pdf & 30-blueprint-compass-crew-back.pdf."
        ),
        "builder": art_30_blueprint_compass_crew,
    },
    {
        "num": "31",
        "slug": "31-monogram-frame-tee",
        "name": "Monogram Frame",
        "sub": "Gallery rounded square frame + centered Tao & width-locked Boostao",
        "batch": 2,
        "category": "architectural",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Same Screens · 1-Ink Swap",
        "setup_same": False,
        "hero_side": "back",
        "colors": TEE_COLORS,
        "swatches": [("Tao Blue (Both)", TAO_BLUE), ("Charcoal (Naturel)", CHARCOAL), ("Sunlit Cream (Charbon)", CREAM)],
        "desc": (
            "Gallery-minimalist poster tee: a bold single-stroke rounded square frame filled with generous "
            "open whitespace surrounding a centered Tao Blue mark, seated directly above an optically width-locked "
            "Boostao wordmark and crisp Tao Blue underline bar. Standalone Tao left chest; same screens across "
            "both colours with one clean Charcoal-to-Cream ink swap."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 31 (Monogram Frame).\n"
            "Décoration: Sérigraphie 2 couleurs — mêmes écrans pour les 50 unités (1 changement d'encre: Charbon #121110 sur Naturel → Crème #F2EFE9 sur Gris Charbon; Bleu Tao #11AEED identique).\n"
            "• Poitrine gauche (1.75\" × 1.75\"): Logo Tao seul.\n"
            "• Dos complet (8.60\" × 9.60\"): Cadre carré galerie + Tao centré + Boostao et barre alignés.\n"
            "Fichiers PDF vectoriels (polices vectorisées): 31-monogram-frame-tee-{front,back}-{light,dark}.pdf."
        ),
        "builder": art_31_monogram_frame_tee,
    },
    {
        "num": "32",
        "slug": "32-bauhaus-signal-crew",
        "name": "Bauhaus Signal",
        "sub": "Asymmetric vertical Tao Blue monolith, Cream datum rules & bold Boostao",
        "batch": 2,
        "category": "architectural",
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
            "Swiss/Bauhaus typographic discipline on heavyweight fleece: a bold vertical Tao Blue signal "
            "monolith anchors the left spine, balanced asymmetrically against three crisp Sunlit Cream "
            "horizontal datum rules, an upper-right official Tao mark framed by generous negative space, and "
            "full-column bold Boostao typography. Minimal Tao icon on the left chest — 100% identical setup."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 32 (Bauhaus Signal).\n"
            "Décoration: Sérigraphie 2 couleurs 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Crème #F2EFE9, aucun changement d'encre).\n"
            "• Poitrine gauche (1.75\" × 1.75\"): Logo Tao seul.\n"
            "• Dos complet (9.40\" × 7.60\"): Barre signal verticale Bleu Tao + filets horizontaux Crème + Tao + Boostao.\n"
            "Fichiers PDF vectoriels (polices vectorisées): 32-bauhaus-signal-crew-front.pdf & 32-bauhaus-signal-crew-back.pdf."
        ),
        "builder": art_32_bauhaus_signal_crew,
    },
]

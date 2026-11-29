#!/usr/bin/env python3
"""
Boostao Apparel Batch 1 (Options 01–08) — Defect-Free, Brand-Only Production Editions.

Fixes every visual defect identified in Batch 1 review:
  • Zero paper-plane fold bleed or nose poke-through (outline & solid).
  • Zero alpine mountain slope crossings or pine-tree collisions (exact analytical junctions).
  • Zero colliding circular arcs in Option 06 (Midnight Alpine Emblem).
  • Optically locked Boostao underline bars measured from real Outfit-ExtraBold font metrics.
  • Strict brand-only text rule: ZERO text other than "Boostao" across all 8 concepts.
"""
from __future__ import annotations

from primitives import (
    BLUEPRINT,
    CHARCOAL,
    CREAM,
    CREW_BLANK_LABEL,
    CREW_COLORS,
    GLOW,
    GLOW_ICE,
    TAO_BLUE,
    TEE_BLANK_LABEL,
    TEE_COLORS,
    WHITE,
    alpine_scene,
    boostao_lockup,
    boostao_wordmark,
    boostao_wordmark_bar,
    corner_brackets,
    measure_wordmark,
    paper_plane_outline,
    paper_plane_solid,
    room_icon,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)


# ---------------------------------------------------------------------------
# THE 8 FIXED BATCH-1 APPAREL DESIGNS
# Each returns: {"front": (w_in, h_in, zone, svg), "back": (w_in, h_in, zone, svg)}
# ---------------------------------------------------------------------------

def art_01_tao_pocket_crest(variant: str) -> dict:
    """01 — Oversized Tee: Quiet luxury embroidery. 100% IDENTICAL threads on Naturel & Charbon."""
    # Front left chest: 1.75" x 1.75" crisp Tao emblem (Tao Blue + White glasses)
    fw, fh = 1.75, 1.75
    front = svg_wrap(fw, fh, tao_filled(10, 10, 106, TAO_BLUE, WHITE))

    # Back neck yoke: 2.9" x 0.72" clean Boostao + optically flush thick Tao Blue bar
    bw, bh = 2.9, 0.72
    back_svg, _ = boostao_wordmark_bar(
        cx=bw * 36.0,
        baseline_y=30.0,
        font_size=31.0,
        text_col=TAO_BLUE,
        bar_col=TAO_BLUE,
        bar_h=5.0,
        bar_gap=8.5,
    )
    back = svg_wrap(bw, bh, back_svg)
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_02_laurentian_workshop(variant: str) -> dict:
    """02 — Oversized Tee: Framed Alpine, Paper Plane & Moose back + optically locked chest."""
    ink = BLUEPRINT if variant == "light" else CREAM
    accent = TAO_BLUE

    # Front Left Chest: 3.30" x 1.15" (237.6 x 82.8 pt) — centered optical lockup, zero overhang
    fw, fh = 3.30, 1.15
    W_f = fw * 72.0
    tao_s_f, fs_f, gap_f = solve_lockup_scale_for_width(210.0)
    front_lockup, _ = boostao_lockup(
        x=(W_f - 210.0) / 2.0,
        y=12.0,
        tao_size=tao_s_f,
        ink_col=ink,
        accent_col=accent,
        glasses_col=WHITE,
        bar_style="flush_pair",
        rule_col=ink,
        font_size=fs_f,
        gap=gap_f,
        bar_h=6.2,
        rule_h=2.4,
    )
    front = svg_wrap(fw, fh, front_lockup)

    # Back Full Editorial Print: 10.0" x 10.5" (720.0 x 756.0 pt) — Brand-only text!
    bw, bh = 10.0, 10.5
    W = bw * 72.0
    fx, fy, fw_b, fh_b = 36.0, 28.0, W - 72.0, 444.0  # 648 x 444 clean architectural frame

    scene_svg, scene_m = alpine_scene(
        x=fx + 26.0,
        y=fy + 26.0,
        width=fw_b - 52.0,
        height=fh_b - 50.0,
        stroke_col=ink,
        accent_col=accent,
        show_sun=True,
        show_plane=True,
        show_moose=True,
        show_trees=True,
        show_baseline=True,
        stroke_w=5.8,
    )

    # Bold Tao + Boostao lockup sized so its optical span matches the exact inner alpine width (596pt)!
    lock_w = scene_m["width"]
    tao_s_b, fs_b, gap_b = solve_lockup_scale_for_width(lock_w, tao_ratio=1.14, gap_ratio=0.26)
    lock_svg, _ = boostao_lockup(
        x=scene_m["left"],
        y=fy + fh_b + 42.0,
        tao_size=tao_s_b,
        ink_col=ink,
        accent_col=accent,
        glasses_col=WHITE,
        bar_style="flush_pair",
        rule_col=ink,
        font_size=fs_b,
        gap=gap_b,
        bar_h=15.0,
        rule_h=5.2,
    )

    parts = [
        # Clean rounded architectural frame (zero extraneous header text!)
        f'<rect x="{fx:.1f}" y="{fy:.1f}" width="{fw_b:.1f}" height="{fh_b:.1f}" '
        f'rx="14" fill="none" stroke="{ink}" stroke-width="5.5"/>',
        scene_svg,
        lock_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_03_five_rooms_blueprint(variant: str) -> dict:
    """03 — Oversized Tee: Clean minimal 5-icon architectural row + Boostao (ZERO extra text!)."""
    ink = CHARCOAL if variant == "light" else CREAM
    accent = TAO_BLUE

    # Front Left Chest: 3.30" x 1.05" — crisp Tao + Boostao + single flush Tao Blue bar
    fw, fh = 3.30, 1.05
    W_f = fw * 72.0
    tao_s_f, fs_f, gap_f = solve_lockup_scale_for_width(208.0)
    front_lockup, _ = boostao_lockup(
        x=(W_f - 208.0) / 2.0,
        y=14.0,
        tao_size=tao_s_f,
        ink_col=ink,
        accent_col=accent,
        glasses_col=WHITE,
        bar_style="single",
        font_size=fs_f,
        gap=gap_f,
        bar_h=6.0,
    )
    front = svg_wrap(fw, fh, front_lockup)

    # Back Architectural 5-Icon Band: 10.0" x 5.4" (720.0 x 388.8 pt) — clean, airy, wearable!
    bw, bh = 10.0, 5.4
    W = bw * 72.0
    mx = 36.0
    grid_w = W - 2.0 * mx  # 648.0
    gap = 18.0
    box_s = (grid_w - 4.0 * gap) / 5.0  # 115.2 x 115.2 square architectural tiles
    row_y = 32.0

    rooms = ["study", "lounge", "connect", "validate", "launch"]
    parts: list[str] = []
    for idx, rname in enumerate(rooms):
        bx = mx + idx * (box_s + gap)
        parts.append(
            f'<rect x="{bx:.1f}" y="{row_y:.1f}" width="{box_s:.1f}" height="{box_s:.1f}" '
            f'rx="12" fill="none" stroke="{ink}" stroke-width="4.4"/>'
        )
        # Subtle top-left architectural index dot (pure geometric rhythm, zero text!)
        parts.append(
            f'<circle cx="{bx + 15.0:.1f}" cy="{row_y + 15.0:.1f}" r="3.2" fill="{accent}"/>'
        )
        parts.append(room_icon(rname, bx + box_s / 2.0, row_y + box_s / 2.0 + 3.0, 62.0, ink, accent, stroke_w=4.0))

    # Full-width optically locked Tao + Boostao + dual bar directly aligned to the 5-icon band!
    tao_s_b, fs_b, gap_b = solve_lockup_scale_for_width(grid_w, tao_ratio=1.12, gap_ratio=0.26)
    lock_svg, _ = boostao_lockup(
        x=mx,
        y=row_y + box_s + 38.0,
        tao_size=tao_s_b,
        ink_col=ink,
        accent_col=accent,
        glasses_col=WHITE,
        bar_style="flush_pair",
        rule_col=ink,
        font_size=fs_b,
        gap=gap_b,
        bar_h=14.0,
        rule_h=5.0,
    )
    parts.append(lock_svg)

    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_04_signal_monolith(variant: str) -> dict:
    """04 — Oversized Tee: Brand-only Signal Monolith. 100% IDENTICAL 2-col setup (Tao Blue + White)."""
    # Front Center-Chest Hero: 8.8" x 2.85" (633.6 x 205.2 pt)
    fw, fh = 8.8, 2.85
    W = fw * 72.0
    frame_s = 114.0
    font_s = 108.0
    m = measure_wordmark("Boostao", font_s)
    gap = 24.0
    total_w = frame_s + gap + m["ink_w"]
    x0 = (W - total_w) / 2.0
    y0 = 18.0

    # Align Boostao vertically to framed Tao
    baseline_y = y0 + frame_s * 0.5 + m["cap_h"] * 0.50
    word_left = x0 + frame_s + gap
    text_x = word_left - m["ink_left_offset"]
    word_right = text_x + m["ink_right_offset"]

    # Monolith bar + soaring zero-bleed solid plane aligned flush with [x0 .. word_right]!
    bar_y = y0 + frame_s + 24.0
    bar_h = 22.0
    plane_scale = 2.0
    # Solid plane nose is at +20 * scale from center -> center = word_right - 20 * plane_scale
    plane_cx = word_right - 20.0 * plane_scale
    plane_cy = bar_y + bar_h * 0.45
    bar_w = (plane_cx - 16.0 * plane_scale) - x0 - 18.0

    front = svg_wrap(
        fw, fh,
        f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{frame_s:.1f}" height="{frame_s:.1f}" rx="22" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="5.5"/>'
        + tao_filled(x0 + 11.0, y0 + 11.0, frame_s - 22.0, TAO_BLUE, WHITE)
        + boostao_wordmark(text_x, baseline_y, font_s, TAO_BLUE, m["letter_spacing"])
        + f'<rect x="{x0:.2f}" y="{bar_y:.2f}" width="{bar_w:.2f}" height="{bar_h:.1f}" rx="{bar_h / 2:.1f}" fill="{TAO_BLUE}"/>'
        + f'<rect x="{x0 + 20:.2f}" y="{bar_y + 8.5:.2f}" width="44" height="5" rx="2.5" fill="{WHITE}"/>'
        + f'<rect x="{x0 + 74:.2f}" y="{bar_y + 8.5:.2f}" width="16" height="5" rx="2.5" fill="{WHITE}"/>'
        + f'<rect x="{x0 + 100:.2f}" y="{bar_y + 8.5:.2f}" width="8" height="5" rx="2.5" fill="{WHITE}"/>'
        + paper_plane_solid(plane_cx, plane_cy, plane_scale, -10.0, TAO_BLUE, WHITE),
    )

    # Back Upper Yoke: 2.8" x 0.85" (201.6 x 61.2 pt) — unified monolith signal bar + inline solid glider
    bw, bh = 2.8, 0.85
    W_b, H_b = bw * 72.0, bh * 72.0
    cy_b = H_b / 2.0
    p_sc = 1.35
    # Centered composition spanning x=18.8 .. 182.8 (width=164pt)
    bx0 = 18.8
    p_cx = 155.8
    b_bar_h = 11.2
    b_bar_y = cy_b - b_bar_h / 2.0
    b_bar_w = (p_cx - 16.0 * p_sc) - bx0 - 11.0
    back = svg_wrap(
        bw, bh,
        f'<rect x="{bx0:.2f}" y="{b_bar_y:.2f}" width="{b_bar_w:.2f}" height="{b_bar_h:.2f}" rx="{b_bar_h / 2:.2f}" fill="{TAO_BLUE}"/>'
        f'<rect x="{bx0 + 10:.2f}" y="{cy_b - 1.4:.2f}" width="22" height="2.8" rx="1.4" fill="{WHITE}"/>'
        f'<rect x="{bx0 + 37:.2f}" y="{cy_b - 1.4:.2f}" width="9" height="2.8" rx="1.4" fill="{WHITE}"/>'
        f'<rect x="{bx0 + 51:.2f}" y="{cy_b - 1.4:.2f}" width="4.5" height="2.8" rx="1.4" fill="{WHITE}"/>'
        + paper_plane_solid(p_cx, cy_b - 1.0, p_sc, -10.0, TAO_BLUE, WHITE),
    )
    return {
        "front": (fw, fh, "center_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_05_workshop_crest(variant: str) -> dict:
    """05 — Crewneck (Bleu Marin + Noir): Flagship 3-thread Embroidery. 100% IDENTICAL setup!"""
    # Front Left Chest: 3.55" x 1.20" (255.6 x 86.4 pt) — Optically locked Tao + Boostao + flush bars
    fw, fh = 3.55, 1.20
    W_f = fw * 72.0
    tao_s_f, fs_f, gap_f = solve_lockup_scale_for_width(224.0)
    front_lockup, _ = boostao_lockup(
        x=(W_f - 224.0) / 2.0,
        y=12.0,
        tao_size=tao_s_f,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="flush_pair",
        rule_col=GLOW,
        font_size=fs_f,
        gap=gap_f,
        bar_h=6.8,
        rule_h=2.6,
    )
    front = svg_wrap(fw, fh, front_lockup)

    # Back Neck Yoke: 1.9" x 0.9" — crisp zero-bleed embroidered paper plane + 3-dash Sky Glow trail
    bw, bh = 1.9, 0.9
    back = svg_wrap(
        bw, bh,
        f'<path d="M 18 46 Q 48 44 74 34" fill="none" stroke="{GLOW}" stroke-width="3.0" '
        f'stroke-dasharray="7,6" stroke-linecap="round"/>'
        + paper_plane_outline(102, 27, 1.42, -14.0, CREAM, TAO_BLUE, stroke_w=2.1),
    )
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_06_midnight_alpine_emblem(variant: str) -> dict:
    """06 — Crewneck (Bleu Marin + Noir): Minimal Tao chest + Museum-Grade Midnight Alpine back."""
    # Front Left Chest: 1.8" x 1.8" standalone Tao mark (Tao Blue + White glasses)
    fw, fh = 1.8, 1.8
    front = svg_wrap(fw, fh, tao_filled(10, 10, 110, TAO_BLUE, WHITE))

    # Back Upper-Mid Emblem: 10.0" x 8.4" (720.0 x 604.8 pt) — ZERO colliding zenith arc!
    bw, bh = 10.0, 8.4
    W = bw * 72.0
    cx = W / 2.0

    # Spotless frameless alpine scene (ONE intentional flight arc, exact peak junctions, clear trees)
    scene_svg, sm = alpine_scene(
        x=48.0,
        y=22.0,
        width=624.0,
        height=366.0,
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        show_sun=True,
        show_plane=True,
        show_moose=True,
        show_trees=True,
        show_baseline=False,
        stroke_w=6.2,
    )

    # Full-scene-width flush horizon bars directly under the peaks (zero awkward stubby bar!)
    base_y = sm["base_y"]
    bar_x = sm["left"]
    bar_w = sm["width"]

    # Bold centered Boostao wordmark optically aligned beneath the horizon bars
    wm_fs = 114.0
    m = measure_wordmark("Boostao", wm_fs)
    ink_center_offset = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    wm_x = cx - ink_center_offset

    parts = [
        scene_svg,
        f'<rect x="{bar_x:.2f}" y="{base_y + 14.0:.2f}" width="{bar_w:.2f}" height="15.0" rx="7.5" fill="{TAO_BLUE}"/>',
        f'<rect x="{bar_x:.2f}" y="{base_y + 40.0:.2f}" width="{bar_w:.2f}" height="4.8" rx="2.4" fill="{CREAM}"/>',
        boostao_wordmark(wm_x, base_y + 150.0, wm_fs, CREAM, m["letter_spacing"]),
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_07_connect_circuit_blueprint(variant: str) -> dict:
    """07 — Crewneck (Bleu Marin + Noir): Cleaner, airier Tao AI Signal Circuit Blueprint."""
    # Front Left Chest: 3.60" x 1.10" (259.2 x 79.2 pt) — schematic lead-in + optical lockup
    fw, fh = 3.60, 1.10
    tao_s_f, fs_f, gap_f = solve_lockup_scale_for_width(206.0)
    front_lockup, fm = boostao_lockup(
        x=36.0,
        y=13.0,
        tao_size=tao_s_f,
        ink_col=GLOW_ICE,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="single",
        font_size=fs_f,
        gap=gap_f,
        bar_h=4.6,
    )
    mid_y = 0.5 * (fm["top"] + fm["tao_bottom"])
    front = svg_wrap(
        fw, fh,
        f'<line x1="12" y1="{mid_y:.1f}" x2="{fm["tao_left"] - 4:.1f}" y2="{mid_y:.1f}" stroke="{GLOW_ICE}" stroke-width="2.6"/>'
        f'<circle cx="10" cy="{mid_y:.1f}" r="3.8" fill="{TAO_BLUE}"/>'
        + front_lockup,
    )

    # Back Full Blueprint Circuit: 9.6" x 9.0" (691.2 x 648.0 pt) — bold, airy, generous breathing room!
    bw, bh = 9.6, 9.0
    W = bw * 72.0
    cx, cy = W / 2.0, 248.0

    # Clean octagonal core geometry
    o1, c1 = 112.0, 84.0
    o2, c2 = 96.0, 72.0

    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=572.0,
        font_size=104.0,
        text_col=GLOW_ICE,
        bar_col=TAO_BLUE,
        bar_h=12.0,
        bar_gap=22.0,
    )

    parts = [
        # Architectural crop corner brackets framing the circuit field
        corner_brackets(48.0, 34.0, W - 96.0, 424.0, 34.0, GLOW_ICE, stroke_w=3.4, opacity=0.72),

        # Clean chamfered octagonal processor frame
        f'<polygon points="{cx - c1},{cy - o1} {cx + c1},{cy - o1} {cx + o1},{cy - c1} {cx + o1},{cy + c1} '
        f'{cx + c1},{cy + o1} {cx - c1},{cy + o1} {cx - o1},{cy + c1} {cx - o1},{cy - c1}" '
        f'fill="none" stroke="{GLOW_ICE}" stroke-width="5.2" stroke-linejoin="round"/>',
        f'<polygon points="{cx - c2},{cy - o2} {cx + c2},{cy - o2} {cx + o2},{cy - c2} {cx + o2},{cy + c2} '
        f'{cx + c2},{cy + o2} {cx - c2},{cy + o2} {cx - o2},{cy + c2} {cx - o2},{cy - c2}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="2.6" stroke-linejoin="round"/>',

        # Central Hero Tao Core
        tao_filled(cx - 66.0, cy - 66.0, 132.0, TAO_BLUE, WHITE),

        # Clean symmetrical 45-degree bus traces — LEFT (only 2 bold traces + 1 center bus = airy!)
        f'<polyline points="{cx - o1},{cy - 44} {cx - 178},{cy - 44} {cx - 210},{cy - 76} {cx - 252},{cy - 76}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="5.4" stroke-linejoin="round"/>',
        f'<circle cx="{cx - 262}" cy="{cy - 76}" r="9.5" fill="none" stroke="{TAO_BLUE}" stroke-width="4.4"/>',

        f'<line x1="{cx - o1}" y1="{cy}" x2="{cx - 240}" y2="{cy}" stroke="{GLOW_ICE}" stroke-width="4.8"/>',
        f'<circle cx="{cx - 252}" cy="{cy}" r="10.0" fill="{TAO_BLUE}"/>',

        f'<polyline points="{cx - o1},{cy + 44} {cx - 178},{cy + 44} {cx - 210},{cy + 76} {cx - 252},{cy + 76}" '
        f'fill="none" stroke="{GLOW_ICE}" stroke-width="4.6" stroke-linejoin="round"/>',
        f'<circle cx="{cx - 262}" cy="{cy + 76}" r="9.5" fill="none" stroke="{GLOW_ICE}" stroke-width="4.2"/>',

        # Clean symmetrical 45-degree bus traces — RIGHT
        f'<polyline points="{cx + o1},{cy - 44} {cx + 178},{cy - 44} {cx + 210},{cy - 76} {cx + 252},{cy - 76}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="5.4" stroke-linejoin="round"/>',
        f'<circle cx="{cx + 262}" cy="{cy - 76}" r="9.5" fill="none" stroke="{TAO_BLUE}" stroke-width="4.4"/>',

        f'<line x1="{cx + o1}" y1="{cy}" x2="{cx + 240}" y2="{cy}" stroke="{GLOW_ICE}" stroke-width="4.8"/>',
        f'<circle cx="{cx + 252}" cy="{cy}" r="10.0" fill="{TAO_BLUE}"/>',

        f'<polyline points="{cx + o1},{cy + 44} {cx + 178},{cy + 44} {cx + 210},{cy + 76} {cx + 252},{cy + 76}" '
        f'fill="none" stroke="{GLOW_ICE}" stroke-width="4.6" stroke-linejoin="round"/>',
        f'<circle cx="{cx + 262}" cy="{cy + 76}" r="9.5" fill="none" stroke="{GLOW_ICE}" stroke-width="4.2"/>',

        # Single crisp vertical signal trunk top & bottom (no triple-line clutter!)
        f'<line x1="{cx}" y1="{cy - o1}" x2="{cx}" y2="{cy - 186}" stroke="{TAO_BLUE}" stroke-width="5.6"/>',
        f'<circle cx="{cx}" cy="{cy - 196}" r="9.5" fill="none" stroke="{GLOW_ICE}" stroke-width="4.4"/>',
        f'<line x1="{cx}" y1="{cy + o1}" x2="{cx}" y2="{cy + 186}" stroke="{TAO_BLUE}" stroke-width="6.0"/>',
        f'<circle cx="{cx}" cy="{cy + 196}" r="9.5" fill="{TAO_BLUE}"/>',

        # Optically centered Boostao wordmark + flush Tao Blue datum bar
        wm_svg,
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_08_daylight_studio_bold(variant: str) -> dict:
    """08 — Crewneck (Bleu Marin + Noir): Contemporary Montreal Studio Center-Chest Hero + Micro Tao Neck."""
    # Front Center Chest: 9.0" x 3.25" (648.0 x 234.0 pt)
    fw, fh = 9.0, 3.25
    W = fw * 72.0
    lock_w = 556.0
    tao_s, fs, gap = solve_lockup_scale_for_width(lock_w, tao_ratio=1.14, gap_ratio=0.25)
    lock_x = (W - lock_w) / 2.0
    lock_svg, lm = boostao_lockup(
        x=lock_x,
        y=56.0,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="flush_pair",
        rule_col=CREAM,
        font_size=fs,
        gap=gap,
        bar_h=15.0,
        rule_h=4.6,
    )

    # Soaring zero-bleed outline paper plane gliding gracefully above the right half of Boostao,
    # with its nose aligned cleanly inside the lockup right optical edge!
    plane_scale = 1.85
    plane_cx = lm["right"] - 20.0 * plane_scale
    plane_cy = 34.0
    arc_x0 = lm["word_left"] + lm["word_w"] * 0.42
    arc_x1 = plane_cx - 24.0 * plane_scale

    front = svg_wrap(
        fw, fh,
        f'<path d="M {arc_x0:.1f} 38 Q {(arc_x0 + arc_x1) / 2:.1f} 12 {arc_x1:.1f} 30" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="3.5" stroke-dasharray="8,7" stroke-linecap="round"/>'
        + paper_plane_outline(plane_cx, plane_cy, plane_scale, -8.0, CREAM, TAO_BLUE, stroke_w=2.1)
        + lock_svg,
    )

    # Back Neck Yoke: 2.6" x 0.72" — Pure brand-only micro Tao emblem flanked by Tao Blue datum ticks!
    bw, bh = 2.6, 0.72
    W_b, H_b = bw * 72.0, bh * 72.0
    cx_b, cy_b = W_b / 2.0, H_b / 2.0
    back = svg_wrap(
        bw, bh,
        f'<rect x="{cx_b - 70:.1f}" y="{cy_b - 2.2:.1f}" width="38" height="4.4" rx="2.2" fill="{TAO_BLUE}"/>'
        + tao_filled(cx_b - 20.0, cy_b - 20.0, 40.0, TAO_BLUE, WHITE)
        + f'<rect x="{cx_b + 32:.1f}" y="{cy_b - 2.2:.1f}" width="38" height="4.4" rx="2.2" fill="{TAO_BLUE}"/>',
    )
    return {
        "front": (fw, fh, "center_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


# ---------------------------------------------------------------------------
# Batch 1 Option Registry (Metadata + Builders)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "01",
        "slug": "01-tao-pocket-crest",
        "name": "Tao Pocket Crest",
        "sub": "Quiet luxury Tao embroidery + clean back-neck Boostao bar",
        "batch": 1,
        "category": "minimal",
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
            "Pure '5 à 9' quiet luxury — the tee you reach for on weekends. A crisp 1.75\" satin-stitched "
            "Tao icon in electric Tao Blue + white glasses on the left chest, balanced by an optically "
            "locked Boostao + thick bar below the back collar. Runs with the exact same 2 threads on both "
            "Naturel and Gris Charbon."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 01 (Tao Pocket Crest).\n"
            "Décoration: Broderie identique sur les 2 couleurs (aucun changement de fil).\n"
            "• Poitrine gauche (1.75\" × 1.75\"): Logo Tao (Bleu Tao #11AEED + lunettes Blanc #FFFFFF).\n"
            "• Nuque dos (2.90\" × 0.72\", 1.4\" sous le col): Boostao + barre épaisse (Bleu Tao #11AEED).\n"
            "Fichiers vectoriels PDF (polices vectorisées): 01-tao-pocket-crest-front.pdf & 01-tao-pocket-crest-back.pdf."
        ),
        "builder": art_01_tao_pocket_crest,
    },
    {
        "num": "02",
        "slug": "02-laurentian-workshop",
        "name": "Laurentian Workshop",
        "sub": "Framed Alpine peaks, paper plane & moose back + optically locked chest",
        "batch": 1,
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
            "Brings the fan-favourite Laurentian mountain story (mathematically occluded alpine peaks, "
            "winter sun, soaring paper plane, and the subtle Québec moose in the sunlit valley) onto a "
            "heavyweight boxy tee — pure brand-only typography with optically locked dual bars. Same screens "
            "across both colours; just swap Blueprint Navy (Naturel) for Sunlit Cream (Gris Charbon)."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 02 (Laurentian Workshop).\n"
            "Décoration: Sérigraphie 2 couleurs — mêmes écrans pour les 50 unités (1 changement d'encre: Bleu Marin #092338 sur Naturel → Crème #F2EFE9 sur Gris Charbon; Bleu Tao #11AEED identique).\n"
            "• Poitrine gauche (3.30\" × 1.15\"): Lockup Tao + Boostao + double barre alignée.\n"
            "• Dos complet (10.00\" × 10.50\"): Cadre alpin épuré (sommets, avion en papier, orignal, Boostao).\n"
            "Fichiers PDF vectoriels: 02-laurentian-workshop-{front,back}-{light,dark}.pdf."
        ),
        "builder": art_02_laurentian_workshop,
    },
    {
        "num": "03",
        "slug": "03-five-rooms-blueprint",
        "name": "Five Rooms Blueprint",
        "sub": "Minimal 5-icon architectural row + Boostao back & clean chest lockup",
        "batch": 1,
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
            "Distills Boostao's five workshop rooms into a clean, text-free Swiss row of five geometric "
            "icons (set-square, studio mug, AI signal hub, inspection lens, paper glider) anchored by a "
            "flush full-width Tao + Boostao lockup. Crisp, airy, and unmistakably studio-grade."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 03 (Five Rooms Blueprint).\n"
            "Décoration: Sérigraphie 2 couleurs — mêmes écrans pour les 50 unités (1 changement d'encre: Charbon #121110 sur Naturel → Crème #F2EFE9 sur Gris Charbon; Bleu Tao #11AEED identique).\n"
            "• Poitrine gauche (3.30\" × 1.05\"): Tao + Boostao + barre alignée.\n"
            "• Dos (10.00\" × 5.40\"): Rangée architecturale de 5 icônes + Boostao.\n"
            "Fichiers PDF vectoriels: 03-five-rooms-blueprint-{front,back}-{light,dark}.pdf."
        ),
        "builder": art_03_five_rooms_blueprint,
    },
    {
        "num": "04",
        "slug": "04-signal-monolith",
        "name": "Signal Monolith",
        "sub": "Brand-only chest monolith & solid paper plane — zero ink swap",
        "batch": 1,
        "category": "glider",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TEE_COLORS,
        "swatches": [("Tao Blue Ink", TAO_BLUE), ("Crisp White Ink", WHITE)],
        "desc": (
            "Zero extra copy — pure Boostao typography, architectural framed Tao mark, thick signal bar "
            "with white speed-ticks, and a razor-sharp solid origami paper plane flush with the wordmark. "
            "Engineered so the exact same 2 inks (Tao Blue + Crisp White) pop cleanly on BOTH Naturel and "
            "Gris Charbon with zero ink swap."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 04 (Signal Monolith).\n"
            "Décoration: Sérigraphie 2 couleurs — 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Blanc #FFFFFF, aucun changement d'encre).\n"
            "• Poitrine centre (8.80\" × 2.85\"): Cadre Tao + Boostao + barre signal + avion en papier.\n"
            "• Nuque dos (2.80\" × 0.85\"): Barre signal + avion en papier.\n"
            "Fichiers PDF vectoriels: 04-signal-monolith-front.pdf & 04-signal-monolith-back.pdf."
        ),
        "builder": art_04_signal_monolith,
    },
    {
        "num": "05",
        "slug": "05-workshop-crest",
        "name": "Workshop Crest",
        "sub": "Flagship left-chest embroidered lockup + subtle back-neck paper plane",
        "batch": 1,
        "category": "minimal",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": CREW_COLORS,
        "swatches": [("Tao Blue Thread", TAO_BLUE), ("Sunlit Cream Thread", CREAM), ("Sky Glow Thread", GLOW)],
        "desc": (
            "The flagship client-meeting & 5-à-9 crewneck. Optically locked left-chest satin embroidery "
            "(Tao + Boostao + flush Tao Blue bar + flush Sky Glow hairline), finished with a crisp "
            "embroidered paper plane gliding below the back collar. 100% identical 3-thread setup on "
            "Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 05 (Workshop Crest).\n"
            "Décoration: Broderie 3 fils 100% identique sur les 2 couleurs (Bleu Tao #11AEED, Crème #F2EFE9, Bleu Ciel #7CE3FF).\n"
            "• Poitrine gauche (3.55\" × 1.20\"): Tao + Boostao + double barre alignée.\n"
            "• Nuque dos (1.90\" × 0.90\"): Petit avion en papier + traînée pointillée.\n"
            "Fichiers PDF vectoriels: 05-workshop-crest-front.pdf & 05-workshop-crest-back.pdf."
        ),
        "builder": art_05_workshop_crest,
    },
    {
        "num": "06",
        "slug": "06-midnight-alpine-emblem",
        "name": "Midnight Alpine Emblem",
        "sub": "Minimal Tao chest + spotless frameless Alpine, glider & moose back",
        "batch": 1,
        "category": "alpine",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie / Sérigraphie",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": CREW_COLORS,
        "swatches": [("Tao Blue", TAO_BLUE), ("Sunlit Cream", CREAM)],
        "desc": (
            "Minimalist standalone Tao chest mark up front; museum-grade frameless Midnight Alpine emblem "
            "on the back with ONE clean flight arc, mathematically occluded peaks, separated spruce trees, "
            "subtle Québec moose in the valley clearing, full-width horizon bars, and bold brand-only "
            "Boostao typography. 100% identical on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 06 (Midnight Alpine Emblem).\n"
            "Décoration: Broderie (ou Sérigraphie) 2 couleurs 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Crème #F2EFE9).\n"
            "• Poitrine gauche (1.80\" × 1.80\"): Logo Tao seul.\n"
            "• Dos (10.00\" × 8.40\"): Emblème alpin sans cadre (montagnes, avion en papier, orignal, horizon, Boostao).\n"
            "Fichiers PDF vectoriels: 06-midnight-alpine-emblem-front.pdf & 06-midnight-alpine-emblem-back.pdf."
        ),
        "builder": art_06_midnight_alpine_emblem,
    },
    {
        "num": "07",
        "slug": "07-connect-circuit-blueprint",
        "name": "Connect Circuit Blueprint",
        "sub": "Schematic Tao chest + airy symmetrical AI signal circuit back",
        "batch": 1,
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
            "Streamlined Blueprint + Midnight AI engineering presence. Schematic Tao pin-node lockup on "
            "the left chest and a bold, generously spaced octagonal processor core radiating crisp 45° "
            "signal traces on the back in electric Tao Blue and Glow Ice. Zero copy beyond Boostao; "
            "100% identical 2-colour setup on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 07 (Connect Circuit Blueprint).\n"
            "Décoration: Sérigraphie 2 couleurs 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Blanc Glacé #E8FAFF).\n"
            "• Poitrine gauche (3.60\" × 1.10\"): Tao schématique + Boostao.\n"
            "• Dos complet (9.60\" × 9.00\"): Circuit processeur Tao symétrique + Boostao.\n"
            "Fichiers PDF vectoriels: 07-connect-circuit-blueprint-front.pdf & 07-connect-circuit-blueprint-back.pdf."
        ),
        "builder": art_07_connect_circuit_blueprint,
    },
    {
        "num": "08",
        "slug": "08-daylight-studio-bold",
        "name": "Daylight Studio Bold",
        "sub": "Contemporary center-chest Boostao + soaring glider & micro Tao neck",
        "batch": 1,
        "category": "glider",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie / Sérigraphie",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": CREW_COLORS,
        "swatches": [("Tao Blue", TAO_BLUE), ("Sunlit Cream", CREAM)],
        "desc": (
            "Clean contemporary Montreal studio crewneck: confident center-chest Tao + Boostao hero "
            "lockup with optically locked dual bars and a soaring paper plane arcing cleanly above the "
            "wordmark — crisp on video calls and under an open coat. Finished with a subtle brand-only "
            "micro Tao emblem below the back collar."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 08 (Daylight Studio Bold).\n"
            "Décoration: Broderie (ou Sérigraphie) 2 couleurs 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Crème #F2EFE9).\n"
            "• Poitrine centre (9.00\" × 3.25\"): Tao + Boostao + avion en papier + double barre alignée.\n"
            "• Nuque dos (2.60\" × 0.72\"): Mini logo Tao encadré de deux barres Bleu Tao.\n"
            "Fichiers PDF vectoriels: 08-daylight-studio-bold-front.pdf & 08-daylight-studio-bold-back.pdf."
        ),
        "builder": art_08_daylight_studio_bold,
    },
]

#!/usr/bin/env python3
"""
Boostao Apparel Batch 2 — Glider & Studio Lockup Collection (Options 21–26).

Cohesive, restrained, Montreal studio-grade compositions celebrating Boostao's
zero-bleed origami glider motif and optically locked brand typography:
  • Strict brand-only rule: ZERO text other than "Boostao" (or pure zero-text emblems).
  • Official Tao mark NEVER uses cream/white body (always Tao Blue).
  • Every underline bar is mathematically aligned via real Outfit-ExtraBold metrics.
  • Every paper plane uses verified zero-bleed geometry from primitives.py.
"""
from __future__ import annotations

from primitives import (
    BLUEPRINT,
    CREAM,
    CREW_BLANK_LABEL,
    CREW_COLORS,
    GLOW,
    TAO_BLUE,
    TEE_BLANK_LABEL,
    TEE_COLORS,
    WHITE,
    boostao_lockup,
    boostao_wordmark,
    boostao_wordmark_bar,
    measure_wordmark,
    paper_plane_outline,
    paper_plane_solid,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)


# ---------------------------------------------------------------------------
# THE 6 BATCH-2 GLIDER & STUDIO LOCKUP DESIGNS (OPTIONS 21–26)
# Each returns: {"front": (w_in, h_in, zone, svg), "back": (w_in, h_in, zone, svg)}
# ---------------------------------------------------------------------------

def art_21_glider_flight_loop(variant: str) -> dict:
    """21 — Oversized Tee: Minimal glider chest + sweeping single-loop glider & Boostao lockup back."""
    ink = BLUEPRINT if variant == "light" else CREAM
    accent = TAO_BLUE

    # Front Left Chest: 1.75" x 1.30" (126.0 x 93.6 pt) — minimal zero-bleed origami glider
    fw, fh = 1.75, 1.30
    front = svg_wrap(
        fw, fh,
        paper_plane_outline(58.0, 47.0, 2.50, -15.0, ink, accent, stroke_w=2.15),
    )

    # Back Full Graphic: 10.0" x 7.20" (720.0 x 518.4 pt)
    # Sweeping C1-continuous single-loop dashed flight path ending in crisp zero-bleed glider,
    # anchored directly above a full-span optically locked Tao + Boostao lockup.
    bw, bh = 10.0, 7.20
    W = bw * 72.0
    lock_w = 596.0
    lock_x = (W - lock_w) / 2.0  # 62.0 .. 658.0

    # Smooth C1-continuous single-loop aerobatic trajectory (counter-clockwise loop climbing up-right)
    # Control point pairs are collinear at every join (P1, P2, P3, P4) for silky aerodynamic flow:
    #   P0=(70, 246)
    #   P1=(308, 180)  tangent (+28, -46) -> C2=(280, 226), C3=(336, 134)
    #   P2=(256, 82)   tangent (-46,  +2) -> C4=(302,  80), C5=(210,  84)
    #   P3=(212, 168)  tangent (+10, +48) -> C6=(202, 120), C7=(222, 216)
    #   P4=(346, 218)  tangent (+68, -16) -> C8=(278, 234), C9=(414, 202)
    #   P5=(524, 130)  end tangent (+54, -21) -> -21.2 deg matching glider bank angle!
    loop_d = (
        "M 70 246 "
        "C 182 256, 280 226, 308 180 "
        "C 336 134, 302 80, 256 82 "
        "C 210 84, 202 120, 212 168 "
        "C 222 216, 278 234, 346 218 "
        "C 414 202, 470 151, 524 130"
    )

    plane_svg = paper_plane_outline(592.0, 102.0, 3.15, -21.0, ink, accent, stroke_w=2.05)

    tao_s, fs, gap = solve_lockup_scale_for_width(lock_w, tao_ratio=1.14, gap_ratio=0.26)
    lock_svg, _ = boostao_lockup(
        x=lock_x,
        y=334.0,
        tao_size=tao_s,
        ink_col=ink,
        accent_col=accent,
        glasses_col=WHITE,
        bar_style="flush_pair",
        rule_col=ink,
        font_size=fs,
        gap=gap,
        bar_h=14.0,
        rule_h=4.8,
    )

    back = svg_wrap(
        bw, bh,
        f'<path d="{loop_d}" fill="none" stroke="{accent}" stroke-width="5.6" '
        f'stroke-dasharray="14,11" stroke-linecap="round"/>\n'
        f"{plane_svg}\n"
        f"{lock_svg}",
    )
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_22_studio_center_clean(variant: str) -> dict:
    """22 — Crewneck (Bleu Marin + Noir): Ultra-refined center-chest Tao + Boostao over ONE flush bar."""
    # Front Center Chest: 8.60" x 2.35" (619.2 x 169.2 pt)
    # 100% identical 2-thread embroidery: TAO_BLUE + CREAM
    fw, fh = 8.60, 2.35
    W = fw * 72.0
    lock_w = 576.0
    tao_s, fs, gap = solve_lockup_scale_for_width(lock_w, tao_ratio=1.14, gap_ratio=0.25)
    lock_x = (W - lock_w) / 2.0
    front_lockup, _ = boostao_lockup(
        x=lock_x,
        y=19.0,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=CREAM,
        bar_style="single",
        font_size=fs,
        gap=gap,
        bar_h=15.5,
    )
    front = svg_wrap(fw, fh, front_lockup)

    # Back Neck Yoke: 1.70" x 1.15" (122.4 x 82.8 pt) — small crisp embroidered paper plane
    bw, bh = 1.70, 1.15
    back = svg_wrap(
        bw, bh,
        paper_plane_outline(57.5, 42.0, 2.30, -13.0, CREAM, TAO_BLUE, stroke_w=2.25),
    )
    return {
        "front": (fw, fh, "center_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_23_tao_signal_stack(variant: str) -> dict:
    """23 — Oversized Tee: Pure vertical brand-only Tao + Boostao + single flush bar (100% identical setup)."""
    # Front Center Chest: 6.20" x 4.00" (446.4 x 288.0 pt) — TAO_BLUE + WHITE (zero floating white on Naturel)
    fw, fh = 6.20, 4.00
    W = fw * 72.0
    cx = W / 2.0

    # Official Tao (2.1" nominal = 151.2 pt, TAO_BLUE + WHITE glasses)
    tao_size = 151.2
    tao_x = cx - tao_size / 2.0
    tao_y = 6.0

    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=233.5,
        font_size=96.0,
        text_col=TAO_BLUE,
        bar_col=TAO_BLUE,
        bar_h=13.5,
        bar_gap=18.0,
    )
    front = svg_wrap(
        fw, fh,
        tao_filled(tao_x, tao_y, tao_size, TAO_BLUE, WHITE) + "\n" + wm_svg,
    )

    # Back Neck Yoke: 1.65" x 1.05" (118.8 x 75.6 pt) — small crisp solid paper plane
    bw, bh = 1.65, 1.05
    back = svg_wrap(
        bw, bh,
        paper_plane_solid(55.5, 38.0, 2.15, -13.0, TAO_BLUE, WHITE),
    )
    return {
        "front": (fw, fh, "center_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_24_origami_hero_back(variant: str) -> dict:
    """24 — Crewneck (Bleu Marin + Noir): Minimalist Montreal streetwear sculptural origami glider back."""
    # Front Left Chest: 3.45" x 1.05" (248.4 x 75.6 pt) — clean optically locked Tao + Boostao + single bar
    fw, fh = 3.45, 1.05
    W_f = fw * 72.0
    tao_s_f, fs_f, gap_f = solve_lockup_scale_for_width(216.0)
    front_lockup, _ = boostao_lockup(
        x=(W_f - 216.0) / 2.0,
        y=13.5,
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

    # Back Full Graphic: 9.60" x 8.80" (691.2 x 633.6 pt)
    # Large sculptural geometric origami glider banking upward-right at large scale,
    # fed by ONE crisp sweeping aerodynamic flight arc, anchored by bold centered Boostao below.
    bw, bh = 9.60, 8.80
    W = bw * 72.0
    cx = W / 2.0

    # Sweeping cubic Bezier flight arc exiting cleanly at -24.4 deg matching the glider's climb axis,
    # terminating with generous clearance behind the tail valley.
    arc_d = "M 66 376 C 148 398, 226 334, 294 302"

    # Sculptural large-scale outline origami glider (effective outer stroke ~9.6 pt)
    hero_plane = paper_plane_outline(418.0, 224.0, 10.4, -24.0, CREAM, TAO_BLUE, stroke_w=0.92)

    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=552.0,
        font_size=118.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=15.0,
        bar_gap=24.0,
    )

    back = svg_wrap(
        bw, bh,
        f'<path d="{arc_d}" fill="none" stroke="{TAO_BLUE}" stroke-width="7.2" '
        f'stroke-dasharray="20,14" stroke-linecap="round"/>\n'
        f"{hero_plane}\n"
        f"{wm_svg}",
    )
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


def art_25_horizon_glider_chest(variant: str) -> dict:
    """25 — Oversized Tee: Clean Boostao + flush bar launching tiny solid glider + back-neck Tao."""
    # Front Left Chest: 3.60" x 1.15" (259.2 x 82.8 pt) — 100% identical TAO_BLUE + WHITE embroidery
    fw, fh = 3.60, 1.15
    W_f = fw * 72.0

    fs = 48.0
    m = measure_wordmark("Boostao", fs)
    # Plane extends ~44 pt to the right of Boostao's right ink edge; center full optical span
    launch_ext = 44.0
    total_w = m["ink_w"] + launch_ext
    word_left = (W_f - total_w) / 2.0
    text_x = word_left - m["ink_left_offset"]
    word_right = word_left + m["ink_w"]

    baseline_y = 51.0
    bar_w_stroke = 5.8
    bar_mid_y = baseline_y + 14.5  # 65.5

    # Single seamless continuous stroke: starts optically flush with 'B' (word_left),
    # runs flat under Boostao, and curves smoothly upward-right to launch the solid glider!
    bar_start_x = word_left + bar_w_stroke / 2.0
    curve_start_x = word_right - 6.0
    curve_ctrl_x = word_right + 10.0
    curve_end_x = word_right + 17.5
    curve_end_y = bar_mid_y - 11.5

    plane_cx = word_right + 30.5
    plane_cy = bar_mid_y - 24.5

    front = svg_wrap(
        fw, fh,
        boostao_wordmark(text_x, baseline_y, fs, TAO_BLUE, m["letter_spacing"], anchor="start")
        + f'\n<path d="M {bar_start_x:.2f} {bar_mid_y:.2f} '
        f'L {curve_start_x:.2f} {bar_mid_y:.2f} '
        f'Q {curve_ctrl_x:.2f} {bar_mid_y:.2f} {curve_end_x:.2f} {curve_end_y:.2f}" '
        f'fill="none" stroke="{TAO_BLUE}" stroke-width="{bar_w_stroke:.2f}" stroke-linecap="round"/>'
        + "\n"
        + paper_plane_solid(plane_cx, plane_cy, 0.96, -32.0, TAO_BLUE, WHITE),
    )

    # Back Neck Yoke: 1.45" x 1.45" (104.4 x 104.4 pt) — standalone official Tao (TAO_BLUE + WHITE)
    bw, bh = 1.45, 1.45
    back = svg_wrap(bw, bh, tao_filled(8.2, 8.2, 88.0, TAO_BLUE, WHITE))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_26_stealth_glider_crew(variant: str) -> dict:
    """26 — Crewneck (Bleu Marin + Noir): Zero-text Tao + glider chest & upper-back Boostao paired bars."""
    # Front Left Chest: 2.75" x 1.50" (198.0 x 108.0 pt) — ZERO text!
    # Subtle pairing of official Tao (1.45" scale) + small soaring paper plane
    fw, fh = 2.75, 1.50
    tao_size = 104.4  # 1.45"
    front = svg_wrap(
        fw, fh,
        tao_filled(2.2, 2.0, tao_size, TAO_BLUE, CREAM)
        + f'\n<path d="M 104.2 56 Q 117.2 52 129.2 44" fill="none" stroke="{GLOW}" stroke-width="2.8" '
        f'stroke-dasharray="5.5,5.0" stroke-linecap="round"/>'
        + "\n"
        + paper_plane_outline(158.2, 34.0, 1.38, -19.0, CREAM, TAO_BLUE, stroke_w=2.2),
    )

    # Back Upper-Back Centered Wordmark: 7.80" x 2.35" (561.6 x 169.2 pt)
    # Clean centered Boostao (CREAM) with optically flush paired TAO_BLUE + GLOW underline bars
    bw, bh = 7.80, 2.35
    W_b = bw * 72.0
    back_svg, _ = boostao_wordmark_bar(
        cx=W_b / 2.0,
        baseline_y=104.0,
        font_size=122.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=15.0,
        bar_gap=21.0,
        rule_col=GLOW,
        rule_h=5.2,
    )
    back = svg_wrap(bw, bh, back_svg)
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "full_back", back),
    }


# ---------------------------------------------------------------------------
# Batch 2 Glider & Studio Lockup Registry (Options 21–26)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "21",
        "slug": "21-glider-flight-loop",
        "name": "Glider Flight Loop",
        "sub": "Minimal glider chest + sweeping single-loop trajectory & Boostao back",
        "batch": 2,
        "category": "glider",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Same Screens · 1-Ink Swap",
        "setup_same": False,
        "hero_side": "back",
        "colors": TEE_COLORS,
        "swatches": [("Tao Blue (Both)", TAO_BLUE), ("Blueprint (Naturel)", BLUEPRINT), ("Cream (Charbon)", CREAM)],
        "desc": (
            "Inspired by Nic's favourite paper plane motif. A restrained 1.75\" zero-bleed origami glider "
            "sits cleanly on the left chest, opening up on the back to a silky C1-continuous single-loop "
            "dashed flight curve climbing into a crisp glider above an optically locked Tao + Boostao "
            "lockup. Same screens across both colours; just swap Blueprint Navy for Sunlit Cream."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 21 (Glider Flight Loop).\n"
            "Décoration: Sérigraphie 2 couleurs — mêmes écrans pour les 50 unités (1 changement d'encre: Bleu Marin #092338 sur Naturel → Crème #F2EFE9 sur Gris Charbon; Bleu Tao #11AEED identique).\n"
            "• Poitrine gauche (1.75\" × 1.30\"): Avion en papier minimaliste (traits nets sans débordement).\n"
            "• Dos (10.00\" × 7.20\"): Trajectoire en boucle pointillée + avion en papier + lockup Tao + Boostao aligné.\n"
            "Fichiers PDF vectoriels: 21-glider-flight-loop-{front,back}-{light,dark}.pdf."
        ),
        "builder": art_21_glider_flight_loop,
    },
    {
        "num": "22",
        "slug": "22-studio-center-clean",
        "name": "Studio Center Clean",
        "sub": "Refined center-chest Tao + Boostao over ONE flush bar + neck glider",
        "batch": 2,
        "category": "glider",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": CREW_COLORS,
        "swatches": [("Tao Blue Thread", TAO_BLUE), ("Sunlit Cream Thread", CREAM)],
        "desc": (
            "The ultra-refined studio evolution of Daylight Studio. Perfectly proportioned 8.6\" center-chest "
            "satin embroidery pairing the official Tao mark and bold Boostao wordmark over ONE optically "
            "flush Tao Blue underline bar — zero extra lines or visual noise — finished with a crisp 1.7\" "
            "origami glider below the back collar. 100% identical 2-thread setup on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 22 (Studio Center Clean).\n"
            "Décoration: Broderie 2 fils 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Crème #F2EFE9).\n"
            "• Poitrine centre (8.60\" × 2.35\"): Lockup Tao + Boostao sur une seule barre Bleu Tao parfaitement alignée.\n"
            "• Nuque dos (1.70\" × 1.15\"): Petit avion en papier brodé.\n"
            "Fichiers PDF vectoriels: 22-studio-center-clean-front.pdf & 22-studio-center-clean-back.pdf."
        ),
        "builder": art_22_studio_center_clean,
    },
    {
        "num": "23",
        "slug": "23-tao-signal-stack",
        "name": "Tao Signal Stack",
        "sub": "Pure vertical brand-only Tao + Boostao stack + solid neck glider",
        "batch": 2,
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
            "Architectural vertical clarity with zero ink swap. A confident 2.1\" official Tao mark in "
            "electric Tao Blue + crisp white glasses sits centered directly above bold Tao Blue Boostao "
            "typography and a single optically flush underline bar, balanced by a razor-sharp solid "
            "origami glider at the back neck. Identical 2-ink setup pops cleanly on Naturel and Gris Charbon."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 23 (Tao Signal Stack).\n"
            "Décoration: Sérigraphie 2 couleurs 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Blanc #FFFFFF, aucun changement d'encre).\n"
            "• Poitrine centre (6.20\" × 4.00\"): Empilement vertical Tao (2.1\") + Boostao + barre alignée.\n"
            "• Nuque dos (1.65\" × 1.05\"): Petit avion en papier plein.\n"
            "Fichiers PDF vectoriels: 23-tao-signal-stack-front.pdf & 23-tao-signal-stack-back.pdf."
        ),
        "builder": art_23_tao_signal_stack,
    },
    {
        "num": "24",
        "slug": "24-origami-hero-back",
        "name": "Origami Hero Back",
        "sub": "Sculptural large-scale origami glider back + clean chest lockup",
        "batch": 2,
        "category": "glider",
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
            "Minimalist Montreal streetwear statement. A clean left-chest Tao + Boostao single-bar lockup "
            "sets up a bold 9.6\" × 8.8\" gallery-scale back graphic featuring a sculptural geometric "
            "origami glider banking upward-right from one sweeping Tao Blue flight arc above bold centered "
            "Boostao typography. 100% identical 2-colour print on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 24 (Origami Hero Back).\n"
            "Décoration: Sérigraphie 2 couleurs 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Crème #F2EFE9).\n"
            "• Poitrine gauche (3.45\" × 1.05\"): Lockup Tao + Boostao + barre simple alignée.\n"
            "• Dos complet (9.60\" × 8.80\"): Grand avion en papier géométrique sculptural + arc de vol + Boostao.\n"
            "Fichiers PDF vectoriels: 24-origami-hero-back-front.pdf & 24-origami-hero-back-back.pdf."
        ),
        "builder": art_24_origami_hero_back,
    },
    {
        "num": "25",
        "slug": "25-horizon-glider-chest",
        "name": "Horizon Glider Chest",
        "sub": "Flush Boostao bar launching a crisp solid glider + back-neck Tao",
        "batch": 2,
        "category": "glider",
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
            "A clever, ultra-wearable left-chest signature: clean Tao Blue Boostao embroidery underscored "
            "by an optically flush bar whose right tip sweeps upward to launch a crisp solid origami glider. "
            "Completed by a 1.45\" standalone official Tao mark below the back collar. Runs with the exact "
            "same 2 threads on both Naturel and Gris Charbon."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 25 (Horizon Glider Chest).\n"
            "Décoration: Broderie 2 fils 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Blanc #FFFFFF).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Boostao + barre alignée qui lance un petit avion en papier plein.\n"
            "• Nuque dos (1.45\" × 1.45\"): Logo Tao seul (Bleu Tao + lunettes blanches).\n"
            "Fichiers PDF vectoriels: 25-horizon-glider-chest-front.pdf & 25-horizon-glider-chest-back.pdf."
        ),
        "builder": art_25_horizon_glider_chest,
    },
    {
        "num": "26",
        "slug": "26-stealth-glider-crew",
        "name": "Stealth Glider Crew",
        "sub": "Zero-text Tao + glider chest pairing & upper-back Boostao dual bars",
        "batch": 2,
        "category": "glider",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": CREW_COLORS,
        "swatches": [("Tao Blue", TAO_BLUE), ("Sunlit Cream", CREAM), ("Sky Glow", GLOW)],
        "desc": (
            "Quiet luxury up front, unmistakable studio identity across the shoulders. The left chest pairs "
            "a 1.45\" official Tao mark with a tiny soaring paper plane and zero text; the upper back "
            "anchors bold Sunlit Cream Boostao embroidery over optically flush paired Tao Blue + Sky Glow "
            "underline bars. 100% identical 3-thread setup on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 26 (Stealth Glider Crew).\n"
            "Décoration: Broderie 3 fils 100% identique sur les 2 couleurs (Bleu Tao #11AEED, Crème #F2EFE9, Bleu Ciel #7CE3FF).\n"
            "• Poitrine gauche (2.75\" × 1.50\"): Duo silencieux sans texte — Logo Tao (1.45\") + petit avion en papier.\n"
            "• Haut du dos (7.80\" × 2.35\"): Boostao centré (Crème) + double barre alignée (Bleu Tao + Bleu Ciel).\n"
            "Fichiers PDF vectoriels: 26-stealth-glider-crew-front.pdf & 26-stealth-glider-crew-back.pdf."
        ),
        "builder": art_26_stealth_glider_crew,
    },
]

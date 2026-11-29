#!/usr/bin/env python3
"""
Boostao Apparel Batch 2 — Minimal & Pocket Crest Collection (Options 09–14).

Six quiet-luxury embroidery editions inspired by Option 01 ("Tao Pocket Crest"):
  • 09 — Tao Pocket Crew        (Crewneck: standalone Tao chest + Boostao Cream/Blue back neck)
  • 10 — Stacked Micro Crest    (Oversized Tee: mini Tao over Boostao chest + solid glider back neck)
  • 11 — Glider Pocket Crest    (Crewneck: zero-text outline glider chest + standalone Tao back neck)
  • 12 — Tao Line Stitch        (Oversized Tee: single-thread Tao Blue outline + clean Boostao back neck)
  • 13 — Flush Bar Pocket       (Crewneck: Boostao Cream + flush Tao Blue/Glow bars + Tao back neck)
  • 14 — Center Collar Tao      (Oversized Tee: zero-text center-chest Tao + tiny solid glider back neck)

Strict brand rules enforced:
  • ZERO text other than "Boostao" (options 11 and 14 are 100% zero-text).
  • Official Tao mark is NEVER cream/white body (always TAO_BLUE).
  • All vector marks use verified zero-bleed & optically measured primitives from primitives.py.
  • 100% Identical Setup across both garment colours on all 6 options (zero thread swaps).
"""
from __future__ import annotations

import math

from primitives import (
    CREAM,
    CREW_BLANK_LABEL,
    CREW_COLORS,
    GLOW,
    TAO_BLUE,
    TEE_BLANK_LABEL,
    TEE_COLORS,
    WHITE,
    boostao_wordmark,
    boostao_wordmark_bar,
    measure_wordmark,
    paper_plane_outline,
    paper_plane_solid,
    svg_wrap,
    tao_filled,
    tao_outline,
)

# Exact local polygon vertices of primitives.paper_plane_{outline,solid}
_PLANE_VERTS = ((-16.0, -9.5), (20.0, 0.0), (-11.5, 10.5), (-7.5, 1.5))


def _centered_plane_origin(
    box_w: float,
    box_h: float,
    scale: float,
    angle_deg: float,
) -> tuple[float, float]:
    """Compute exact (cx, cy) so a rotated paper plane's visual bbox is centered in (box_w, box_h)."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    xs: list[float] = []
    ys: list[float] = []
    for vx, vy in _PLANE_VERTS:
        rx = (vx * ca - vy * sa) * scale
        ry = (vx * sa + vy * ca) * scale
        xs.append(rx)
        ys.append(ry)
    mid_x = 0.5 * (min(xs) + max(xs))
    mid_y = 0.5 * (min(ys) + max(ys))
    return (box_w * 0.5 - mid_x, box_h * 0.5 - mid_y)


# ---------------------------------------------------------------------------
# THE 6 BATCH-2 MINIMAL & POCKET CREST DESIGNS (Options 09–14)
# Each returns: {"front": (w_in, h_in, zone, svg), "back": (w_in, h_in, zone, svg)}
# ---------------------------------------------------------------------------

def art_09_tao_pocket_crew(variant: str) -> dict:
    """09 — Crewneck (Bleu Marin + Noir): Crewneck edition of Tao Pocket Crest."""
    # Front Left Chest: 1.75" x 1.75" (126 x 126 pt) standalone Tao (Tao Blue + White glasses)
    fw, fh = 1.75, 1.75
    front = svg_wrap(fw, fh, tao_filled(10.0, 10.0, 106.0, TAO_BLUE, WHITE))

    # Back Neck Yoke: 2.90" x 0.72" (208.8 x 51.84 pt) Boostao (Cream) + flush Tao Blue bar
    bw, bh = 2.90, 0.72
    back_svg, _ = boostao_wordmark_bar(
        cx=bw * 36.0,
        baseline_y=30.0,
        font_size=31.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=5.0,
        bar_gap=8.5,
    )
    back = svg_wrap(bw, bh, back_svg)
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_10_stacked_micro_crest(variant: str) -> dict:
    """10 — Oversized Tee (Naturel + Gris Charbon): Compact vertical Tao-over-Boostao pocket stack."""
    # Front Left Chest: 2.25" x 1.85" (162.0 x 133.2 pt)
    # Mini Tao (1.15" = 82.8 pt grid) centered cleanly above bold Boostao (Tao Blue)
    fw, fh = 2.25, 1.85
    W_f, H_f = fw * 72.0, fh * 72.0
    cx_f = W_f * 0.5

    tao_size = 82.8  # 1.15" official grid -> 64.7 x 66.1 pt optical icon
    font_size = 36.0
    m = measure_wordmark("Boostao", font_size)
    stack_gap = 12.0

    # Exact vertical optical centering of [Tao visual height + gap + Boostao cap height]
    tao_vis_h = (19.15 / 24.0) * tao_size
    total_h = tao_vis_h + stack_gap + m["cap_h"]
    top_y = (H_f - total_h) * 0.5

    s = tao_size / 24.0
    tao_x = cx_f - 12.0 * s
    tao_y = top_y - 2.40 * s
    baseline_y = top_y + tao_vis_h + stack_gap + m["cap_h"]

    ink_center_offset = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx_f - ink_center_offset

    front = svg_wrap(
        fw,
        fh,
        tao_filled(tao_x, tao_y, tao_size, TAO_BLUE, WHITE)
        + "\n"
        + boostao_wordmark(text_x, baseline_y, font_size, TAO_BLUE, m["letter_spacing"], anchor="start"),
    )

    # Back Neck Yoke: 1.35" x 0.80" (97.2 x 57.6 pt) crisp solid paper plane (Tao Blue + White fold)
    bw, bh = 1.35, 0.80
    W_b, H_b = bw * 72.0, bh * 72.0
    p_scale = 2.15
    p_angle = -12.0
    pcx, pcy = _centered_plane_origin(W_b, H_b, p_scale, p_angle)
    back = svg_wrap(
        bw,
        bh,
        paper_plane_solid(pcx, pcy, p_scale, p_angle, TAO_BLUE, WHITE),
    )
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_11_glider_pocket_crest(variant: str) -> dict:
    """11 — Crewneck (Bleu Marin + Noir): Zero-text quiet luxury outline glider chest + Tao back neck."""
    # Front Left Chest: 1.85" x 1.15" (133.2 x 82.8 pt) outline paper plane (Cream + Tao Blue fold)
    fw, fh = 1.85, 1.15
    W_f, H_f = fw * 72.0, fh * 72.0
    p_scale = 2.85
    p_angle = -12.0
    pcx, pcy = _centered_plane_origin(W_f, H_f, p_scale, p_angle)
    front = svg_wrap(
        fw,
        fh,
        paper_plane_outline(pcx, pcy, p_scale, p_angle, CREAM, TAO_BLUE, stroke_w=2.05, show_keel=True),
    )

    # Back Neck Yoke: 1.40" x 1.40" (100.8 x 100.8 pt) standalone Tao (Tao Blue + White glasses)
    bw, bh = 1.40, 1.40
    tao_size = 84.0
    pad = (bw * 72.0 - tao_size) * 0.5
    back = svg_wrap(bw, bh, tao_filled(pad, pad, tao_size, TAO_BLUE, WHITE))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_12_tao_line_stitch(variant: str) -> dict:
    """12 — Oversized Tee (Naturel + Gris Charbon): Single-thread monochrome Tao Blue architectural stitch."""
    # Front Left Chest: 1.85" x 1.85" (133.2 x 133.2 pt) single-thread Tao Blue outline
    fw, fh = 1.85, 1.85
    tao_size = 108.0
    pad = (fw * 72.0 - tao_size) * 0.5
    front = svg_wrap(fw, fh, tao_outline(pad, pad, tao_size, TAO_BLUE, stroke_w=1.80))

    # Back Neck Yoke: 2.85" x 0.55" (205.2 x 39.6 pt) crisp single-line Boostao (Tao Blue only)
    bw, bh = 2.85, 0.55
    W_b, H_b = bw * 72.0, bh * 72.0
    font_size = 33.0
    m = measure_wordmark("Boostao", font_size)
    ink_center_offset = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = W_b * 0.5 - ink_center_offset
    baseline_y = (H_b + m["cap_h"]) * 0.5
    back = svg_wrap(
        bw,
        bh,
        boostao_wordmark(text_x, baseline_y, font_size, TAO_BLUE, m["letter_spacing"], anchor="start"),
    )
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_13_flush_bar_pocket(variant: str) -> dict:
    """13 — Crewneck (Bleu Marin + Noir): Refined typographic chest with paired flush bars + Tao back neck."""
    # Front Left Chest: 3.15" x 1.05" (226.8 x 75.6 pt)
    # Boostao (Cream) over optically flush paired Tao Blue + Sky Glow bars (no icon on front)
    fw, fh = 3.15, 1.05
    W_f, H_f = fw * 72.0, fh * 72.0
    font_size = 46.0
    m = measure_wordmark("Boostao", font_size)
    bar_h = 6.8
    bar_gap = 9.5
    rule_h = 2.6
    rgap = max(3.5, round(bar_h * 0.62, 2))
    total_h = m["cap_h"] + bar_gap + bar_h + rgap + rule_h
    baseline_y = (H_f - total_h) * 0.5 + m["cap_h"]

    front_svg, _ = boostao_wordmark_bar(
        cx=W_f * 0.5,
        baseline_y=baseline_y,
        font_size=font_size,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
        rule_col=GLOW,
        rule_h=rule_h,
    )
    front = svg_wrap(fw, fh, front_svg)

    # Back Neck Yoke: 1.45" x 1.45" (104.4 x 104.4 pt) standalone Tao (Tao Blue + White glasses)
    bw, bh = 1.45, 1.45
    tao_size = 88.0
    pad = (bw * 72.0 - tao_size) * 0.5
    back = svg_wrap(bw, bh, tao_filled(pad, pad, tao_size, TAO_BLUE, WHITE))
    return {
        "front": (fw, fh, "left_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


def art_14_center_collar_tao(variant: str) -> dict:
    """14 — Oversized Tee (Naturel + Gris Charbon): Zero-text streetwear center-chest Tao + micro glider."""
    # Front Center Chest: 1.50" x 1.50" (108.0 x 108.0 pt) standalone Tao (Tao Blue + White glasses)
    fw, fh = 1.50, 1.50
    tao_size = 90.0
    pad = (fw * 72.0 - tao_size) * 0.5
    front = svg_wrap(fw, fh, tao_filled(pad, pad, tao_size, TAO_BLUE, WHITE))

    # Back Neck Yoke: 1.30" x 0.78" (93.6 x 56.16 pt) tiny solid paper plane (Tao Blue + White fold)
    bw, bh = 1.30, 0.78
    W_b, H_b = bw * 72.0, bh * 72.0
    p_scale = 2.05
    p_angle = -12.0
    pcx, pcy = _centered_plane_origin(W_b, H_b, p_scale, p_angle)
    back = svg_wrap(
        bw,
        bh,
        paper_plane_solid(pcx, pcy, p_scale, p_angle, TAO_BLUE, WHITE),
    )
    return {
        "front": (fw, fh, "center_chest", front),
        "back": (bw, bh, "back_neck", back),
    }


# ---------------------------------------------------------------------------
# Batch 2 Minimal & Pocket Crest Option Registry (Metadata + Builders)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "09",
        "slug": "09-tao-pocket-crew",
        "name": "Tao Pocket Crew",
        "sub": "Crewneck edition of Pocket Crest — Tao left chest + Cream Boostao back neck",
        "batch": 2,
        "category": "minimal",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": CREW_COLORS,
        "swatches": [
            ("Tao Blue Thread", TAO_BLUE),
            ("Sunlit Cream Thread", CREAM),
            ("Crisp White Thread", WHITE),
        ],
        "desc": (
            "The heavyweight crewneck companion to the fan-favourite Tao Pocket Crest. A crisp 1.75\" "
            "satin-stitched Tao icon (Tao Blue + Crisp White glasses) anchors the left chest, answered "
            "on the back yoke by an optically flush Sunlit Cream Boostao wordmark over a thick Tao Blue "
            "datum bar. Zero thread swap across Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 09 (Tao Pocket Crew).\n"
            "Décoration: Broderie 3 fils 100% identique sur les 2 couleurs (Bleu Tao #11AEED, Crème #F2EFE9, Blanc #FFFFFF — aucun changement de fil).\n"
            "• Poitrine gauche (1.75\" × 1.75\"): Logo Tao (Bleu Tao #11AEED + lunettes Blanc #FFFFFF).\n"
            "• Nuque dos (2.90\" × 0.72\", 1.4\" sous le col): Boostao (Crème #F2EFE9) + barre alignée (Bleu Tao #11AEED).\n"
            "Fichiers vectoriels PDF (polices vectorisées): 09-tao-pocket-crew-front.pdf & 09-tao-pocket-crew-back.pdf."
        ),
        "builder": art_09_tao_pocket_crew,
    },
    {
        "num": "10",
        "slug": "10-stacked-micro-crest",
        "name": "Stacked Micro Crest",
        "sub": "Compact Tao-over-Boostao chest stack + solid paper glider on back neck",
        "batch": 2,
        "category": "minimal",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TEE_COLORS,
        "swatches": [
            ("Tao Blue Thread", TAO_BLUE),
            ("Crisp White Thread", WHITE),
        ],
        "desc": (
            "A tight, tailored vertical pocket crest: a mini 1.15\" Tao mark centered optically above a "
            "bold Tao Blue Boostao wordmark on the left chest, paired with a razor-sharp solid origami "
            "paper plane tucked under the back collar. Same 2-thread embroidery program on both Naturel "
            "and Gris Charbon."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 10 (Stacked Micro Crest).\n"
            "Décoration: Broderie 2 fils 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Blanc #FFFFFF — aucun changement de fil).\n"
            "• Poitrine gauche (2.25\" × 1.85\"): Empilement vertical centré — mini Tao (1.15\") au-dessus de Boostao.\n"
            "• Nuque dos (1.35\" × 0.80\", 1.4\" sous le col): Avion en papier plein (Bleu Tao #11AEED + pli Blanc #FFFFFF).\n"
            "Fichiers vectoriels PDF (polices vectorisées): 10-stacked-micro-crest-front.pdf & 10-stacked-micro-crest-back.pdf."
        ),
        "builder": art_10_stacked_micro_crest,
    },
    {
        "num": "11",
        "slug": "11-glider-pocket-crest",
        "name": "Glider Pocket Crest",
        "sub": "Zero-text quiet luxury — outline origami glider chest + Tao back neck",
        "batch": 2,
        "category": "minimal",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": CREW_COLORS,
        "swatches": [
            ("Sunlit Cream Thread", CREAM),
            ("Tao Blue Thread", TAO_BLUE),
            ("Crisp White Thread", WHITE),
        ],
        "desc": (
            "100% text-free quiet luxury for team members who love subtle, if-you-know-you-know studio "
            "apparel. A crisp 1.85\" embroidered origami glider in Sunlit Cream outline with Tao Blue "
            "interior fold lines sits on the left chest, signed off by a standalone 1.40\" Tao emblem "
            "below the back collar. Identical 3-thread setup on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 11 (Glider Pocket Crest).\n"
            "Décoration: Broderie 3 fils 100% identique sur les 2 couleurs (Crème #F2EFE9, Bleu Tao #11AEED, Blanc #FFFFFF — aucun texte, aucun changement de fil).\n"
            "• Poitrine gauche (1.85\" × 1.15\"): Avion en papier contour (Crème #F2EFE9 + plis Bleu Tao #11AEED).\n"
            "• Nuque dos (1.40\" × 1.40\", 1.4\" sous le col): Logo Tao seul (Bleu Tao #11AEED + lunettes Blanc #FFFFFF).\n"
            "Fichiers vectoriels PDF (polices vectorisées): 11-glider-pocket-crest-front.pdf & 11-glider-pocket-crest-back.pdf."
        ),
        "builder": art_11_glider_pocket_crest,
    },
    {
        "num": "12",
        "slug": "12-tao-line-stitch",
        "name": "Tao Line Stitch",
        "sub": "Single-thread monochrome Tao Blue outline chest + pure Boostao back neck",
        "batch": 2,
        "category": "minimal",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 1 Thread",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TEE_COLORS,
        "swatches": [
            ("Tao Blue Thread", TAO_BLUE),
        ],
        "desc": (
            "Architectural minimalism at its sharpest: a single electric Tao Blue thread traces the "
            "official 1.85\" outline Tao mark on the left chest so the organic cotton jersey breathes "
            "straight through, paired with a clean single-line Boostao wordmark below the back collar. "
            "Fastest, cleanest 1-thread run across both Naturel and Gris Charbon."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 12 (Tao Line Stitch).\n"
            "Décoration: Broderie monochrome 1 fil 100% identique sur les 2 couleurs (Bleu Tao #11AEED uniquement — aucun changement de fil).\n"
            "• Poitrine gauche (1.85\" × 1.85\"): Logo Tao contour architectural (Bleu Tao #11AEED).\n"
            "• Nuque dos (2.85\" × 0.55\", 1.4\" sous le col): Mot-symbole Boostao seul (Bleu Tao #11AEED).\n"
            "Fichiers vectoriels PDF (polices vectorisées): 12-tao-line-stitch-front.pdf & 12-tao-line-stitch-back.pdf."
        ),
        "builder": art_12_tao_line_stitch,
    },
    {
        "num": "13",
        "slug": "13-flush-bar-pocket",
        "name": "Flush Bar Pocket",
        "sub": "Typographic Boostao chest with paired Tao Blue & Glow bars + Tao neck",
        "batch": 2,
        "category": "minimal",
        "track": "crew",
        "blank_label": CREW_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 4 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": CREW_COLORS,
        "swatches": [
            ("Sunlit Cream Thread", CREAM),
            ("Tao Blue (+ White Eyes)", TAO_BLUE),
            ("Sky Glow Thread", GLOW),
        ],
        "desc": (
            "Refined executive crewneck that separates typography and mascot with gallery-grade restraint: "
            "Sunlit Cream Boostao underscored by mathematically flush paired Tao Blue and Sky Glow bars "
            "on the left chest (no front icon), balanced by a standalone 1.45\" Tao emblem on the back "
            "yoke. Runs identically on Bleu Marin and Noir."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir) · Option 13 (Flush Bar Pocket).\n"
            "Décoration: Broderie 4 fils 100% identique sur les 2 couleurs (Crème #F2EFE9, Bleu Tao #11AEED, Bleu Ciel #7CE3FF, Blanc #FFFFFF — aucun changement de fil).\n"
            "• Poitrine gauche (3.15\" × 1.05\"): Boostao (Crème) + double barre alignée (Bleu Tao + Bleu Ciel).\n"
            "• Nuque dos (1.45\" × 1.45\", 1.4\" sous le col): Logo Tao seul (Bleu Tao #11AEED + lunettes Blanc #FFFFFF).\n"
            "Fichiers vectoriels PDF (polices vectorisées): 13-flush-bar-pocket-front.pdf & 13-flush-bar-pocket-back.pdf."
        ),
        "builder": art_13_flush_bar_pocket,
    },
    {
        "num": "14",
        "slug": "14-center-collar-tao",
        "name": "Center Collar Tao",
        "sub": "Zero-text streetwear — center-chest Tao mark + micro solid glider neck",
        "batch": 2,
        "category": "minimal",
        "track": "tee",
        "blank_label": TEE_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TEE_COLORS,
        "swatches": [
            ("Tao Blue Thread", TAO_BLUE),
            ("Crisp White Thread", WHITE),
        ],
        "desc": (
            "Zero-text modern Montreal streetwear cut: a poised 1.50\" Tao emblem sits cleanly on the "
            "upper center chest below the ribbed collar, answered by a tiny 1.30\" solid origami paper "
            "plane on the back yoke. Effortless under an overshirt or jacket, running the exact same "
            "2-thread program on Naturel and Gris Charbon."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (25 Naturel + 25 Gris Charbon) · Option 14 (Center Collar Tao).\n"
            "Décoration: Broderie 2 fils 100% identique sur les 2 couleurs (Bleu Tao #11AEED + Blanc #FFFFFF — aucun texte, aucun changement de fil).\n"
            "• Poitrine centre (1.50\" × 1.50\"): Logo Tao seul (Bleu Tao #11AEED + lunettes Blanc #FFFFFF).\n"
            "• Nuque dos (1.30\" × 0.78\", 1.4\" sous le col): Petit avion en papier plein (Bleu Tao #11AEED + pli Blanc #FFFFFF).\n"
            "Fichiers vectoriels PDF (polices vectorisées): 14-center-collar-tao-front.pdf & 14-center-collar-tao-back.pdf."
        ),
        "builder": art_14_center_collar_tao,
    },
]

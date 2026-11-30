#!/usr/bin/env python3
"""
Boostao Apparel Batch 8 — Approved Production Crewneck (Option 152).

Synthesizes the team's locked production crewneck specification on stocked
C'est Beau Heavyweight Crewneck / Ouaté (25 Bleu Marin + 25 Noir, 50 Qty,
100% identical 3-thread satin embroidery setup):
  • Front Left Chest (EXACT Option 142):
      1.35" × 1.35" micro raw official Tao mark (Tao Blue #11AEED + Crisp White
      #FFFFFF glasses), optically centered on the left chest.
  • Back Neck Yoke (EXACT Option 09):
      2.90" × 0.72" (1.4" below collar) capital-B Boostao in Sunlit Cream
      (#F2EFE9, Outfit-ExtraBold) over an optically flush Tao Blue (#11AEED)
      datum bar via boostao_wordmark_bar().
"""
from __future__ import annotations

from primitives import (
    CREAM,
    CREW_COLORS,
    TAO_BLUE,
    WHITE,
    boostao_wordmark_bar,
    svg_wrap,
    tao_filled,
)

CREW_PROD_BLANK_LABEL = "Heavyweight Crewneck (25 Bleu Marin + 25 Noir · Stocked)"


def _tao_centered_filled(
    cx: float,
    cy: float,
    size: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = WHITE,
) -> str:
    """Place official 24×24 Tao mark so its exact optical bounding box is centered on (cx, cy)."""
    s = size / 24.0
    # Visual bounds inside 24×24: x=[2.62..21.38] (mid 12.00), y=[2.40..21.55] (mid 11.975)
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def art_152_micro_tao_pocket_crew(variant: str) -> dict:
    """152 — Production Crewneck: EXACT Option 142 micro Tao chest + EXACT Option 09 Boostao back neck."""
    # Front Left Chest (EXACT Option 142): 1.35" × 1.35" micro raw official Tao (Tao Blue + White glasses)
    fw, fh = 1.35, 1.35
    W_f = fw * 72.0
    front = svg_wrap(
        fw,
        fh,
        _tao_centered_filled(W_f * 0.5, W_f * 0.5, W_f * 0.96, TAO_BLUE, WHITE),
    )

    # Back Neck Yoke (EXACT Option 09): 2.90" × 0.72" (208.8 × 51.84 pt) Boostao (Cream) + flush Tao Blue bar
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


OPTIONS = [
    {
        "num": "152",
        "slug": "152-micro-tao-pocket-crew",
        "name": "Micro Tao Pocket Crew",
        "sub": "1.35\" micro Tao left chest + Cream Boostao back neck",
        "batch": 8,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "approved": True,
        "approved_label": "APPROVED · PRODUCTION",
        "blank_label": CREW_PROD_BLANK_LABEL,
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
            "Approved production crewneck combining the Lacoste/Polo-scale 1.35\" satin-embroidered "
            "micro Tao left-chest crest (Option 142, Tao Blue + Crisp White glasses) with Option 09's "
            "signature back-neck yoke mark — capital-B Boostao in Sunlit Cream (Outfit ExtraBold) "
            "resting over an optically flush Tao Blue datum bar. Runs with zero thread swap across "
            "25 Bleu Marin and 25 Noir stocked C'est Beau Heavyweight Crewnecks."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (25 Bleu Marin + 25 Noir, en stock) · Option 152 (Micro Tao Pocket Crew · APPROUVÉ PRODUCTION).\n"
            "Décoration: Broderie 3 fils 100% identique sur les 2 couleurs (Bleu Tao #11AEED, Crème #F2EFE9, Blanc #FFFFFF — aucun changement de fil).\n"
            "• Poitrine gauche (1.35\" × 1.35\"): Micro-logo Tao brodé au point satin format discret (Bleu Tao #11AEED + lunettes Blanc #FFFFFF).\n"
            "• Nuque dos (2.90\" × 0.72\", 1.4\" sous le col): Mot-symbole Boostao (Crème #F2EFE9, Outfit ExtraBold) + barre alignée (Bleu Tao #11AEED).\n"
            "Fichiers vectoriels PDF (polices vectorisées): 152-micro-tao-pocket-crew-front.pdf & 152-micro-tao-pocket-crew-back.pdf."
        ),
        "builder": art_152_micro_tao_pocket_crew,
    },
]

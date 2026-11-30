#!/usr/bin/env python3
"""
Boostao Headwears — Batch 2 · Track D: Offset #03 / #08 / #10 Clean Evolutions (Options 46–50).

Five clean, glider-free evolutions driven by team feedback on C'est Beau Corpo 2026
ribbed cuffed tuques (25 Noir #161719 + 25 Charbon #42464B · Stocked · 100% Identical Setup):
  • 46 — Offset Tao Front (#03) + Boostao Back (#10)  (1.20" offset Tao front + 2.65" Boostao/bar back · direct embroidery)
  • 47 — Offset Tao Micro Patch + Back Boostao Label  (1.38" matte Noir patch front + 2.65" Noir label back · 100% étiquette)
  • 48 — Offset Tao + Boostao Lockup (#08 × #03)      (3.00" × 0.86" offset horizontal lockup · direct embroidery)
  • 49 — Lockup #08 Slim Woven Label (Center)         (3.20" × 1.02" matte Noir slim label + Tao Blue border · woven patch)
  • 50 — Offset Signal Dark Tao Mini Badge            (1.32" × 1.32" Signal Blue patch + Dark Tao w/ #11AEED blue eyes · offset)

Strict brand & production invariants:
  • Pure brand marks ONLY — ZERO slogans, ZERO taglines, ZERO gliders, ZERO gradients.
  • Capital-B "Boostao" in official Outfit ExtraBold (font-family="Outfit", font-weight="800") ONLY.
  • Unmodified official 24×24 Tao mark (tao_filled from merch/apparels/scripts/primitives.py).
  • Dark Tao (Option 50) strictly uses Dark Charcoal #121110 body + Tao Blue #11AEED eyes (NEVER white).
"""
from __future__ import annotations

import sys
from pathlib import Path

_APPARELS_SCRIPTS = Path(__file__).resolve().parents[2] / "apparels" / "scripts"
if str(_APPARELS_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_APPARELS_SCRIPTS))

from primitives import (  # noqa: E402
    CHARCOAL,
    CREAM,
    TAO_BLUE,
    TAO_DEEP,
    WHITE,
    boostao_lockup,
    boostao_wordmark_bar,
    measure_wordmark,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)

# ---------------------------------------------------------------------------
# Headwears Blank & Colourway Constants (C'est Beau Corpo 2026 Ribbed Tuques)
# ---------------------------------------------------------------------------

STITCH_NOIR = "#2C2B2A"

TUQUE_BLANK_LABEL = "Ribbed Cuffed Tuque (25 Noir + 25 Charbon · Stocked)"

SWATCH_TUQUE_NOIR = "#161719"
SWATCH_TUQUE_CHARBON = "#42464B"

TUQUE_COLORS = [
    {
        "key": "noir",
        "label": "Noir",
        "hex": SWATCH_TUQUE_NOIR,
        "swatch": SWATCH_TUQUE_NOIR,
        "variant": "dark",
        "front_blank": "tuque_noir_front",
        "back_blank": "tuque_noir_back",
    },
    {
        "key": "charbon",
        "label": "Charbon",
        "hex": SWATCH_TUQUE_CHARBON,
        "swatch": SWATCH_TUQUE_CHARBON,
        "variant": "dark",
        "front_blank": "tuque_charbon_front",
        "back_blank": "tuque_charbon_back",
    },
]


# ---------------------------------------------------------------------------
# Optically Calibrated Geometry, Typography & Woven Patch Helpers
# ---------------------------------------------------------------------------

def _tao_centered_filled(
    cx: float,
    cy: float,
    size: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = WHITE,
) -> str:
    """Place official 24×24 Tao mark so its exact optical bbox is centered on (cx, cy)."""
    s = size / 24.0
    # Official TAO_BODY visual bounds: x=[2.62..21.38] (mid 12.00), y=[2.40..21.55] (mid 11.975)
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _raw_tao_cuff(
    size_in: float,
    zone: str = "cuff_left",
    fill_ratio: float = 1.14,
) -> tuple[float, float, str, str]:
    """Standalone raw official Tao (TAO_BLUE body + WHITE glasses) optically centered on cuff."""
    W = size_in * 72.0
    svg = svg_wrap(
        size_in,
        size_in,
        _tao_centered_filled(W * 0.5, W * 0.5, W * fill_ratio, TAO_BLUE, WHITE),
    )
    return (size_in, size_in, zone, svg)


def _solve_wordmark_fs(target_ink_w: float) -> float:
    """Solve exact Outfit-ExtraBold font_size so 'Boostao' optical ink width equals target_ink_w."""
    m100 = measure_wordmark("Boostao", 100.0)
    return round(100.0 * (target_ink_w / m100["ink_w"]), 2)


def _centered_wordmark_bar_inner(
    W: float,
    H: float,
    target_ink_w: float,
    text_col: str = CREAM,
    bar_col: str = TAO_BLUE,
    bar_h: float = 5.2,
    bar_gap: float = 6.8,
) -> str:
    """Horizontally and vertically center capital-B 'Boostao' + optically flush bar inside (W, H)."""
    fs = _solve_wordmark_fs(target_ink_w)
    _, probe = boostao_wordmark_bar(
        cx=W * 0.5,
        baseline_y=0.0,
        font_size=fs,
        text_col=text_col,
        bar_col=bar_col,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    total_h = probe["bottom"] - probe["top"]
    baseline_y = (H - total_h) * 0.5 - probe["top"]
    inner, _ = boostao_wordmark_bar(
        cx=W * 0.5,
        baseline_y=baseline_y,
        font_size=fs,
        text_col=text_col,
        bar_col=bar_col,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    return inner


def _centered_lockup_inner(
    W: float,
    H: float,
    lock_w: float,
    ink_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    glasses_col: str | None = WHITE,
    bar_style: str = "none",
    tao_ratio: float = 1.16,
    gap_ratio: float = 0.26,
) -> str:
    """Horizontally and vertically center official horizontal 'Tao + Boostao' lockup inside (W, H)."""
    tao_s, fs, gap = solve_lockup_scale_for_width(lock_w, tao_ratio=tao_ratio, gap_ratio=gap_ratio)
    _, probe = boostao_lockup(
        x=0.0,
        y=0.0,
        tao_size=tao_s,
        ink_col=ink_col,
        accent_col=accent_col,
        glasses_col=glasses_col,
        bar_style=bar_style,
        font_size=fs,
        gap=gap,
        tao_col=accent_col,
    )
    x0 = (W - probe["width"]) * 0.5
    y0 = (H - probe["height"]) * 0.5
    inner, _ = boostao_lockup(
        x=x0,
        y=y0,
        tao_size=tao_s,
        ink_col=ink_col,
        accent_col=accent_col,
        glasses_col=glasses_col,
        bar_style=bar_style,
        font_size=fs,
        gap=gap,
        tao_col=accent_col,
    )
    return inner


def _merrow_rect_shell(
    W: float,
    H: float,
    bg_fill: str,
    merrow_col: str,
    rx: float = 7.5,
    merrow_w: float = 4.2,
    inner_stitch_col: str | None = None,
    inner_stitch_w: float = 0.90,
    inner_stitch_dash: str = "2.5,2.0",
) -> tuple[str, str]:
    """Return (bg_layer, border_layer) for a rounded-rect woven patch with merrow / stitched edge."""
    pad = merrow_w * 0.5 + 1.6
    x, y = pad, pad
    w, h = W - 2.0 * pad, H - 2.0 * pad

    bg = f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" fill="{bg_fill}"/>'

    borders: list[str] = []
    if inner_stitch_col is not None:
        ins = merrow_w * 0.5 + 2.2
        borders.append(
            f'<rect x="{x + ins:.2f}" y="{y + ins:.2f}" '
            f'width="{w - 2.0 * ins:.2f}" height="{h - 2.0 * ins:.2f}" '
            f'rx="{max(2.0, rx - ins * 0.65):.2f}" fill="none" stroke="{inner_stitch_col}" '
            f'stroke-width="{inner_stitch_w:.2f}" stroke-dasharray="{inner_stitch_dash}"/>'
        )

    borders.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'rx="{rx:.2f}" fill="none" stroke="{merrow_col}" '
        f'stroke-width="{merrow_w:.2f}" stroke-linejoin="round"/>'
    )
    return bg, "\n".join(borders)


# ---------------------------------------------------------------------------
# THE 5 BATCH-2 TRACK-D BUILDERS (OPTIONS 46–50)
# Each returns: {"front": (w_in, h_in, zone, svg), "back": None | (w_in, h_in, zone, svg)}
# ---------------------------------------------------------------------------

def art_46_offset_tao_front_boostao_back(variant: str) -> dict:
    """46 — Offset Tao Front (#03) + Boostao Back (#10): exact direct-embroidery merge Nic asked for."""
    front = _raw_tao_cuff(size_in=1.20, zone="cuff_left")

    bw, bh = 2.65, 0.75
    bW, bH = bw * 72.0, bh * 72.0  # 190.8 × 54.0 pt
    back_inner = _centered_wordmark_bar_inner(
        W=bW,
        H=bH,
        target_ink_w=168.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=5.2,
        bar_gap=6.8,
    )
    back_svg = svg_wrap(bw, bh, back_inner)
    return {
        "front": front,
        "back": (bw, bh, "cuff_back_center", back_svg),
    }


def art_47_offset_tao_patch_boostao_back(variant: str) -> dict:
    """47 — Offset Tao Micro Patch + Back Boostao Label: Bruno's 100% étiquette edition of #46."""
    # Front: compact 1.38" × 1.38" matte #121110 merrow-edge square woven patch (cuff_left)
    fw, fh = 1.38, 1.38
    fW, fH = fw * 72.0, fh * 72.0  # 99.36 × 99.36 pt
    f_bg, f_border = _merrow_rect_shell(
        fW,
        fH,
        bg_fill=CHARCOAL,
        merrow_col=CREAM,
        rx=7.5,
        merrow_w=4.2,
        inner_stitch_col=STITCH_NOIR,
    )
    f_tao = _tao_centered_filled(
        fW * 0.5,
        fH * 0.5,
        size=62.0,
        body_fill=TAO_BLUE,
        glasses_stroke=WHITE,
    )
    front_svg = svg_wrap(fw, fh, "\n".join([f_bg, f_tao, f_border]))

    # Back: 2.65" × 0.90" matte Noir woven label with Cream Boostao + flush Tao Blue bar
    bw, bh = 2.65, 0.90
    bW, bH = bw * 72.0, bh * 72.0  # 190.8 × 64.8 pt
    b_bg, b_border = _merrow_rect_shell(
        bW,
        bH,
        bg_fill=CHARCOAL,
        merrow_col=CREAM,
        rx=6.0,
        merrow_w=4.0,
        inner_stitch_col=STITCH_NOIR,
    )
    b_word_bar = _centered_wordmark_bar_inner(
        W=bW,
        H=bH,
        target_ink_w=136.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=4.6,
        bar_gap=5.6,
    )
    back_svg = svg_wrap(bw, bh, "\n".join([b_bg, b_word_bar, b_border]))

    return {
        "front": (fw, fh, "cuff_left", front_svg),
        "back": (bw, bh, "cuff_back_center", back_svg),
    }


def art_48_offset_tao_boostao_lockup(variant: str) -> dict:
    """48 — Offset Tao + Boostao Lockup (#08 × #03): 3.00" × 0.86" direct-embroidery lockup on cuff_left."""
    fw, fh = 3.00, 0.86
    W, H = fw * 72.0, fh * 72.0  # 216.0 × 61.92 pt (240px wide at 80 px/in -> x=525..765 well inside 178..846)
    inner = _centered_lockup_inner(
        W=W,
        H=H,
        lock_w=204.0,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="none",
        tao_ratio=1.16,
        gap_ratio=0.26,
    )
    svg = svg_wrap(fw, fh, inner)
    return {
        "front": (fw, fh, "cuff_left", svg),
        "back": None,
    }


def art_49_lockup08_slim_noir_label(variant: str) -> dict:
    """49 — Lockup #08 Slim Woven Label (Center): 3.20" × 1.02" matte #121110 label + fine TAO_BLUE border."""
    fw, fh = 3.20, 1.02
    W, H = fw * 72.0, fh * 72.0  # 230.4 × 73.44 pt
    bg, border = _merrow_rect_shell(
        W,
        H,
        bg_fill=CHARCOAL,
        merrow_col=TAO_BLUE,
        rx=6.5,
        merrow_w=3.2,
        inner_stitch_col=STITCH_NOIR,
        inner_stitch_w=0.85,
        inner_stitch_dash="2.6,2.0",
    )
    lockup = _centered_lockup_inner(
        W=W,
        H=H,
        lock_w=178.0,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="none",
        tao_ratio=1.18,
        gap_ratio=0.26,
    )
    svg = svg_wrap(fw, fh, "\n".join([bg, lockup, border]))
    return {
        "front": (fw, fh, "cuff_center", svg),
        "back": None,
    }


def art_50_offset_signal_dark_tao_patch(variant: str) -> dict:
    """50 — Offset Signal Dark Tao Mini Badge: 1.32" × 1.32" Signal Blue patch + Dark Tao (#121110 + #11AEED eyes)."""
    fw, fh = 1.32, 1.32
    W, H = fw * 72.0, fh * 72.0  # 95.04 × 95.04 pt
    bg, border = _merrow_rect_shell(
        W,
        H,
        bg_fill=TAO_BLUE,
        merrow_col=CHARCOAL,
        rx=7.5,
        merrow_w=4.4,
        inner_stitch_col=TAO_DEEP,
        inner_stitch_w=0.90,
        inner_stitch_dash="2.4,2.0",
    )
    # Dark Charcoal #121110 Tao body with electric Tao Blue #11AEED glasses (NEVER white!)
    tao = _tao_centered_filled(
        W * 0.5,
        H * 0.5,
        size=60.0,
        body_fill=CHARCOAL,
        glasses_stroke=TAO_BLUE,
    )
    svg = svg_wrap(fw, fh, "\n".join([bg, tao, border]))
    return {
        "front": (fw, fh, "cuff_left", svg),
        "back": None,
    }


# ---------------------------------------------------------------------------
# BATCH 2 · TRACK D REGISTRY — OFFSET #03 / #08 / #10 CLEAN EVOLUTIONS (46–50)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "46",
        "slug": "46-offset-tao-front-boostao-back",
        "name": "Offset Tao Front (#03) + Boostao Back (#10)",
        "sub": "1.20\" offset raw Tao on wearer's left cuff + 2.65\" Cream Boostao/bar back embroidery",
        "batch": 2,
        "subtrack": "offset_clean",
        "category": "embroidery",
        "category_label": "Direct Embroidery",
        "method": "embroidery",
        "back_method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
            ("Sunlit Cream", CREAM),
        ],
        "desc": (
            "Exact direct-embroidery merge requested by Nic combining Options #03 and #10: "
            "subtle 1.20\" × 1.20\" raw official Tao (Tao Blue + Crisp White glasses) offset cleanly "
            "to the wearer's left front cuff, paired with a crisp 2.65\" × 0.75\" Sunlit Cream Boostao "
            "wordmark over an optically flush Tao Blue bar centered on the back cuff."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 46 (Offset Tao Front #03 + Boostao Back #10).\n"
            "Décoration: Double broderie directe avant latérale + arrière centrée, 3 fils (Bleu Tao #11AEED, Blanc #FFFFFF, Crème #F2EFE9) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers avant côté gauche porteur (1.20\" × 1.20\"): Micro-logo Tao officiel brodé au point satin en placement asymétrique.\n"
            "• Revers arrière centré (2.65\" × 0.75\"): Mot-symbole Boostao (Outfit ExtraBold, Crème) + barre de référence alignée (Bleu Tao).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 46-offset-tao-front-boostao-back-front.pdf et 46-offset-tao-front-boostao-back-back.pdf."
        ),
        "builder": art_46_offset_tao_front_boostao_back,
    },
    {
        "num": "47",
        "slug": "47-offset-tao-patch-boostao-back",
        "name": "Offset Tao Micro Patch + Back Boostao Label",
        "sub": "100% étiquette edition of #46: 1.38\" Noir Tao patch (left) + 2.65\" Noir Boostao label (back)",
        "batch": 2,
        "subtrack": "offset_clean",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "back_method": "patch",
        "method_label": "Woven Patch · Dual Label",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Matte Noir Twill", CHARCOAL),
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Bruno's 100% sewn-étiquette counterpart to #46 engineered to sit razor-flat atop the chunky "
            "ribbed knit without puckering: a compact 1.38\" × 1.38\" matte #121110 merrow-edge square woven "
            "patch carrying the official Tao Blue Tao on the wearer's left front cuff, matched by a sleek "
            "2.65\" × 0.90\" matte Noir woven label with Sunlit Cream Boostao and flush Tao Blue bar at back."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 47 (Offset Tao Micro Patch + Back Boostao Label).\n"
            "Décoration: Double écusson tissé cousu avec bordure merrow Crème #F2EFE9 (100 % étiquette, zéro déformation du tricot côtelé — montage identique sur Noir et Charbon).\n"
            "• Revers avant côté gauche porteur (1.38\" × 1.38\"): Micro-écusson carré fond mat #121110 avec mascotte Tao officielle Bleu Tao #11AEED (lunettes blanches).\n"
            "• Revers arrière centré (2.65\" × 0.90\"): Étiquette tissée rectangulaire fond mat #121110 avec Boostao (Outfit ExtraBold, Crème) + barre alignée Bleu Tao.\n"
            "Fichiers PDF vectoriels (polices vectorisées): 47-offset-tao-patch-boostao-back-front.pdf et 47-offset-tao-patch-boostao-back-back.pdf."
        ),
        "builder": art_47_offset_tao_patch_boostao_back,
    },
    {
        "num": "48",
        "slug": "48-offset-tao-boostao-lockup",
        "name": "Offset Tao + Boostao Lockup (#08 × #03)",
        "sub": "3.00\" × 0.86\" official horizontal Tao + Boostao lockup offset on wearer's left · clean back",
        "batch": 2,
        "subtrack": "offset_clean",
        "category": "embroidery",
        "category_label": "Direct Embroidery",
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
            ("Sunlit Cream", CREAM),
        ],
        "desc": (
            "Direct-embroidery fusion of Nic's liked Options #08 and #03: a crisply scaled 3.00\" × 0.86\" "
            "official horizontal Tao + Boostao lockup (Tao Blue mascot, Crisp White glasses, Sunlit Cream "
            "Outfit ExtraBold wordmark, bar-free finish) embroidered asymmetrically on the wearer's left cuff "
            "with generous cuff-edge clearance and a clean ribbed back."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 48 (Offset Tao + Boostao Lockup #08 × #03).\n"
            "Décoration: Broderie directe sur revers avant latéral, 3 fils (Bleu Tao #11AEED, Blanc #FFFFFF, Crème #F2EFE9) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers avant côté gauche porteur (3.00\" × 0.86\"): Signature horizontale officielle Tao + Boostao (Outfit ExtraBold) sans barre, placement décentré propre.\n"
            "Fichier PDF vectoriel (polices vectorisées): 48-offset-tao-boostao-lockup-front.pdf."
        ),
        "builder": art_48_offset_tao_boostao_lockup,
    },
    {
        "num": "49",
        "slug": "49-lockup08-slim-noir-label",
        "name": "Lockup #08 Slim Woven Label (Center)",
        "sub": "3.20\" × 1.02\" ultra-sleek matte #121110 label · fine Tao Blue stitched border + #08 lockup",
        "batch": 2,
        "subtrack": "offset_clean",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Slim Label",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Matte Noir Twill", CHARCOAL),
            ("Tao Blue", TAO_BLUE),
            ("Sunlit Cream", CREAM),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Bruno's crisp étiquette edition of Nic's liked Option #08: an ultra-sleek 3.20\" × 1.02\" "
            "matte #121110 rectangular woven label framed by a fine electric Tao Blue stitched border and "
            "centered with the official horizontal Tao + Boostao lockup — keeps every letter razor-crisp "
            "over heavy ribbing with a clean back."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 49 (Lockup #08 Slim Woven Label · Center).\n"
            "Décoration: Étiquette tissée rectangulaire fine cousue avec bordure surjetée Bleu Tao #11AEED (montage 100 % identique sur Noir et Charbon).\n"
            "• Revers avant centré (3.20\" × 1.02\"): Fond tissé mat #121110, filet surjeté Bleu Tao, signature horizontale officielle Tao + Boostao Crème #F2EFE9.\n"
            "Fichier PDF vectoriel (polices vectorisées): 49-lockup08-slim-noir-label-front.pdf."
        ),
        "builder": art_49_lockup08_slim_noir_label,
    },
    {
        "num": "50",
        "slug": "50-offset-signal-dark-tao-patch",
        "name": "Offset Signal Dark Tao Mini Badge",
        "sub": "1.32\" × 1.32\" electric Signal Blue square patch · Charcoal merrow + Dark Tao w/ blue eyes",
        "batch": 2,
        "subtrack": "offset_clean",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Signal Tao Blue", TAO_BLUE),
            ("Dark Charcoal", CHARCOAL),
        ],
        "desc": (
            "Clean solo front sewn-patch cousin to #29 positioned off-center on the wearer's left cuff: "
            "compact 1.32\" × 1.32\" electric Signal Blue (#11AEED) square woven badge finished with a crisp "
            "matte #121110 merrow border and Dark Charcoal (#121110) Tao sporting signature electric Tao Blue "
            "(#11AEED) glasses — zero text, clean ribbed back."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 50 (Offset Signal Dark Tao Mini Badge).\n"
            "Décoration: Micro-écusson tissé carré cousu avec bordure merrow Charbon mat #121110 (montage 100 % identique sur Noir et Charbon).\n"
            "• Revers avant côté gauche porteur (1.32\" × 1.32\"): Fond tissé Bleu Tao #11AEED, mascotte Dark Tao Charbon #121110 avec lunettes Bleu Tao #11AEED (sans texte).\n"
            "Fichier PDF vectoriel (polices vectorisées): 50-offset-signal-dark-tao-patch-front.pdf."
        ),
        "builder": art_50_offset_signal_dark_tao_patch,
    },
]

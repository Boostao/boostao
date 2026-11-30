#!/usr/bin/env python3
"""
Boostao Headwears — Track 1: Direct Cuff Embroidery (Options 01–10).

C'est Beau Corpo 2026 ribbed cuffed tuques (25 Noir #161719 + 25 Charbon #42464B · Stocked),
100% Identical Setup across both colourways (zero thread swaps).

Strict brand & production rules enforced:
  • Pure brand marks ONLY — zero slogans, zero taglines, zero "Think. Build. Launch.".
  • Capital-B "Boostao" in official Outfit ExtraBold (font-family="Outfit", font-weight="800"),
    NEVER lowercase "boostao".
  • Official unmodified 24×24 Tao mark (tao_filled / tao_outline from primitives.py);
    Tao body is ALWAYS TAO_BLUE (#11AEED) with WHITE glasses (or 1-thread TAO_BLUE outline).
  • Origami paper planes strictly use show_keel=False (clean 1-fold interior stroke).
  • Zero gradients; flat spot embroidery thread colours only (TAO_BLUE, CREAM, WHITE, GLOW).

The 10 Track-1 Direct Embroidery Designs:
  • 01 — Micro Tao Center Cuff            (1.15" × 1.15" raw Tao · cuff_center · 2 threads)
  • 02 — Bold Tao Center Cuff             (1.55" × 1.55" raw Tao · cuff_center · 2 threads)
  • 03 — Offset Tao Side Cuff             (1.20" × 1.20" raw Tao · cuff_left · 2 threads)
  • 04 — Outline Tao Line Stitch          (1.45" × 1.45" 1-thread Tao outline · cuff_center · 1 thread)
  • 05 — Boostao Wordmark Cuff            (3.20" × 0.85" Cream Boostao · cuff_center · 1 thread)
  • 06 — Boostao Flush Bar Cuff           (3.20" × 1.05" Cream Boostao + Tao Blue bar · cuff_center · 2 threads)
  • 07 — Boostao Double Bar Cuff          (3.20" × 1.15" Cream Boostao + Blue/Glow bars · cuff_center · 3 threads)
  • 08 — Tao + Boostao Lockup Cuff        (3.60" × 1.00" horizontal Tao + Boostao · cuff_center · 3 threads)
  • 09 — Origami Glider Center Cuff       (1.80" × 1.15" 1-fold outline glider · cuff_center · 2 threads)
  • 10 — Micro Tao Front + Boostao Back   (1.20" Tao front + 2.65" Boostao/bar back · 3 threads)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

_APPARELS_SCRIPTS = Path(__file__).resolve().parents[2] / "apparels" / "scripts"
if str(_APPARELS_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_APPARELS_SCRIPTS))

from primitives import (  # noqa: E402
    CREAM,
    GLOW,
    TAO_BLUE,
    WHITE,
    boostao_lockup,
    boostao_wordmark,
    boostao_wordmark_bar,
    measure_wordmark,
    paper_plane_outline,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
    tao_outline,
)

# ---------------------------------------------------------------------------
# Headwears Blank & Colourway Constants (C'est Beau Corpo 2026 Ribbed Tuques)
# ---------------------------------------------------------------------------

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

# Exact local polygon vertices of primitives.paper_plane_outline
_PLANE_VERTS = ((-16.0, -9.5), (20.0, 0.0), (-11.5, 10.5), (-7.5, 1.5))


# ---------------------------------------------------------------------------
# Optically Calibrated Geometry & Typography Helpers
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
    # Visual bounds inside 24×24: x=[2.62..21.38] (mid 12.00), y=[2.40..21.55] (mid 11.975)
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _tao_centered_outline(
    cx: float,
    cy: float,
    size: float,
    stroke_col: str = TAO_BLUE,
    stroke_w: float = 1.85,
) -> str:
    """Place official 24×24 outline Tao mark so its exact optical bbox is centered on (cx, cy)."""
    s = size / 24.0
    return tao_outline(cx - 12.00 * s, cy - 11.975 * s, size, stroke_col, stroke_w)


def _raw_tao_cuff(
    size_in: float,
    zone: str = "cuff_center",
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


def _centered_wordmark_only_svg(
    w_in: float,
    h_in: float,
    target_ink_w: float,
    text_col: str = CREAM,
) -> str:
    """Horizontally and vertically center pure capital-B 'Boostao' in Outfit-ExtraBold."""
    W, H = w_in * 72.0, h_in * 72.0
    fs = _solve_wordmark_fs(target_ink_w)
    m = measure_wordmark("Boostao", fs)
    ink_center_offset = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = W * 0.5 - ink_center_offset
    baseline_y = (H + m["cap_h"]) * 0.5
    inner = boostao_wordmark(text_x, baseline_y, fs, text_col, m["letter_spacing"], anchor="start")
    return svg_wrap(w_in, h_in, inner)


def _centered_wordmark_bars_svg(
    w_in: float,
    h_in: float,
    target_ink_w: float,
    text_col: str = CREAM,
    bar_col: str = TAO_BLUE,
    bar_h: float = 7.2,
    bar_gap: float = 9.0,
    rule_col: str | None = None,
    rule_h: float | None = None,
) -> str:
    """Horizontally and vertically center capital-B 'Boostao' + optically flush underline bar(s)."""
    W, H = w_in * 72.0, h_in * 72.0
    fs = _solve_wordmark_fs(target_ink_w)
    _, probe = boostao_wordmark_bar(
        cx=W * 0.5,
        baseline_y=0.0,
        font_size=fs,
        text_col=text_col,
        bar_col=bar_col,
        bar_h=bar_h,
        bar_gap=bar_gap,
        rule_col=rule_col,
        rule_h=rule_h,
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
        rule_col=rule_col,
        rule_h=rule_h,
    )
    return svg_wrap(w_in, h_in, inner)


def _centered_lockup_svg(
    w_in: float,
    h_in: float,
    lock_w: float,
    ink_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    glasses_col: str | None = WHITE,
    bar_style: str = "none",
    tao_ratio: float = 1.16,
    gap_ratio: float = 0.26,
) -> str:
    """Horizontally and vertically center official horizontal 'Tao + Boostao' lockup."""
    W, H = w_in * 72.0, h_in * 72.0
    tao_s, fs, gap = solve_lockup_scale_for_width(lock_w, tao_ratio=tao_ratio, gap_ratio=gap_ratio)
    x = (W - lock_w) * 0.5
    _, probe = boostao_lockup(
        x=x,
        y=0.0,
        tao_size=tao_s,
        ink_col=ink_col,
        accent_col=accent_col,
        glasses_col=glasses_col,
        bar_style=bar_style,
        font_size=fs,
        gap=gap,
    )
    y = (H - probe["height"]) * 0.5
    inner, _ = boostao_lockup(
        x=x,
        y=y,
        tao_size=tao_s,
        ink_col=ink_col,
        accent_col=accent_col,
        glasses_col=glasses_col,
        bar_style=bar_style,
        font_size=fs,
        gap=gap,
    )
    return svg_wrap(w_in, h_in, inner)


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
# THE 10 TRACK-1 DIRECT CUFF EMBROIDERY BUILDERS (Options 01–10)
# Each returns: {"front": (w_in, h_in, zone, svg), "back": None | (w_in, h_in, zone, svg)}
# ---------------------------------------------------------------------------

def art_01_micro_tao_center_cuff(variant: str) -> dict:
    """01 — Micro Tao Center Cuff: 1.15" × 1.15" raw Tao centered on front cuff (2 threads)."""
    return {
        "front": _raw_tao_cuff(size_in=1.15, zone="cuff_center"),
        "back": None,
    }


def art_02_bold_tao_center_cuff(variant: str) -> dict:
    """02 — Bold Tao Center Cuff: 1.55" × 1.55" confident raw Tao centered on front cuff (2 threads)."""
    return {
        "front": _raw_tao_cuff(size_in=1.55, zone="cuff_center"),
        "back": None,
    }


def art_03_offset_tao_side_cuff(variant: str) -> dict:
    """03 — Offset Tao Side Cuff: 1.20" × 1.20" raw Tao placed asymmetrically on wearer's left cuff."""
    return {
        "front": _raw_tao_cuff(size_in=1.20, zone="cuff_left"),
        "back": None,
    }


def art_04_outline_tao_line_stitch(variant: str) -> dict:
    """04 — Outline Tao Line Stitch: 1.45" × 1.45" 1-thread electric TAO_BLUE outline centered on cuff."""
    fw, fh = 1.45, 1.45
    W = fw * 72.0
    svg = svg_wrap(
        fw,
        fh,
        _tao_centered_outline(W * 0.5, W * 0.5, W * 1.06, stroke_col=TAO_BLUE, stroke_w=1.85),
    )
    return {
        "front": (fw, fh, "cuff_center", svg),
        "back": None,
    }


def art_05_boostao_wordmark_cuff(variant: str) -> dict:
    """05 — Boostao Wordmark Cuff: 3.20" × 0.85" pure capital-B Boostao in CREAM Outfit-ExtraBold."""
    fw, fh = 3.20, 0.85
    svg = _centered_wordmark_only_svg(
        w_in=fw,
        h_in=fh,
        target_ink_w=212.0,
        text_col=CREAM,
    )
    return {
        "front": (fw, fh, "cuff_center", svg),
        "back": None,
    }


def art_06_boostao_flush_bar_cuff(variant: str) -> dict:
    """06 — Boostao Flush Bar Cuff: 3.20" × 1.05" Cream Boostao over optically flush TAO_BLUE bar."""
    fw, fh = 3.20, 1.05
    svg = _centered_wordmark_bars_svg(
        w_in=fw,
        h_in=fh,
        target_ink_w=212.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=7.4,
        bar_gap=9.2,
        rule_col=None,
    )
    return {
        "front": (fw, fh, "cuff_center", svg),
        "back": None,
    }


def art_07_boostao_double_bar_cuff(variant: str) -> dict:
    """07 — Boostao Double Bar Cuff: 3.20" × 1.15" Cream Boostao over flush paired TAO_BLUE + GLOW bars."""
    fw, fh = 3.20, 1.15
    svg = _centered_wordmark_bars_svg(
        w_in=fw,
        h_in=fh,
        target_ink_w=212.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=7.0,
        bar_gap=9.0,
        rule_col=GLOW,
        rule_h=2.8,
    )
    return {
        "front": (fw, fh, "cuff_center", svg),
        "back": None,
    }


def art_08_tao_boostao_lockup_cuff(variant: str) -> dict:
    """08 — Tao + Boostao Lockup Cuff: 3.60" × 1.00" horizontal Tao + Cream Boostao (bar_style='none')."""
    fw, fh = 3.60, 1.00
    svg = _centered_lockup_svg(
        w_in=fw,
        h_in=fh,
        lock_w=244.0,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="none",
        tao_ratio=1.16,
        gap_ratio=0.26,
    )
    return {
        "front": (fw, fh, "cuff_center", svg),
        "back": None,
    }


def art_09_origami_glider_cuff(variant: str) -> dict:
    """09 — Origami Glider Center Cuff: 1.80" × 1.15" crisp 1-fold outline glider (show_keel=False), zero text."""
    fw, fh = 1.80, 1.15
    W, H = fw * 72.0, fh * 72.0
    p_scale = 2.90
    p_angle = -12.0
    pcx, pcy = _centered_plane_origin(W, H, p_scale, p_angle)
    svg = svg_wrap(
        fw,
        fh,
        paper_plane_outline(
            pcx,
            pcy,
            p_scale,
            p_angle,
            main_col=CREAM,
            accent_col=TAO_BLUE,
            stroke_w=2.10,
            show_keel=False,
        ),
    )
    return {
        "front": (fw, fh, "cuff_center", svg),
        "back": None,
    }


def art_10_tao_front_boostao_back_cuff(variant: str) -> dict:
    """10 — Micro Tao Front + Boostao Back Cuff: winter sibling to Crewneck #152 (dual cuff embroidery)."""
    front = _raw_tao_cuff(size_in=1.20, zone="cuff_center")

    bw, bh = 2.65, 0.75
    back_svg = _centered_wordmark_bars_svg(
        w_in=bw,
        h_in=bh,
        target_ink_w=168.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=5.2,
        bar_gap=6.8,
        rule_col=None,
    )
    return {
        "front": front,
        "back": (bw, bh, "cuff_back_center", back_svg),
    }


# ---------------------------------------------------------------------------
# TRACK 1 REGISTRY — DIRECT CUFF EMBROIDERY (OPTIONS 01–10)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "01",
        "slug": "01-micro-tao-center-cuff",
        "name": "Micro Tao Center Cuff",
        "sub": "1.15\" × 1.15\" quiet-luxury raw Tao centered on front cuff · zero text",
        "category": "embroidery",
        "category_label": "Direct Embroidery",
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Ultra-restrained quiet-luxury winter signature: tight 1.15\" × 1.15\" satin-embroidered "
            "raw official Tao mark (Tao Blue body + Crisp White glasses) centered directly on the "
            "ribbed front cuff — zero text, identical 2-thread setup across Noir and Charbon."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau à revers côtelé (25 Noir + 25 Charbon, en stock) · Option 01 (Micro Tao Center Cuff).\n"
            "Décoration: Broderie directe sur revers avant, 2 fils (Bleu Tao #11AEED, Blanc #FFFFFF) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers avant centré (1.15\" × 1.15\"): Micro-logo Tao brodé au point satin (sans texte).\n"
            "Fichier PDF vectoriel (polices vectorisées): 01-micro-tao-center-cuff-front.pdf."
        ),
        "builder": art_01_micro_tao_center_cuff,
    },
    {
        "num": "02",
        "slug": "02-bold-tao-center-cuff",
        "name": "Bold Tao Center Cuff",
        "sub": "1.55\" × 1.55\" confident raw Tao centered on front cuff · zero text",
        "category": "embroidery",
        "category_label": "Direct Embroidery",
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Confident, unmistakable mascot presence built for winter commutes and ski slopes: "
            "1.55\" × 1.55\" satin-embroidered raw official Tao mark centered on the ribbed front "
            "cuff in electric Tao Blue and Crisp White — crisp silhouette, zero text."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau à revers côtelé (25 Noir + 25 Charbon, en stock) · Option 02 (Bold Tao Center Cuff).\n"
            "Décoration: Broderie directe sur revers avant, 2 fils (Bleu Tao #11AEED, Blanc #FFFFFF) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers avant centré (1.55\" × 1.55\"): Logo Tao format affirmé brodé au point satin (sans texte).\n"
            "Fichier PDF vectoriel (polices vectorisées): 02-bold-tao-center-cuff-front.pdf."
        ),
        "builder": art_02_bold_tao_center_cuff,
    },
    {
        "num": "03",
        "slug": "03-offset-tao-side-cuff",
        "name": "Offset Tao Side Cuff",
        "sub": "1.20\" × 1.20\" asymmetric raw Tao on wearer's left cuff · editorial stance",
        "category": "embroidery",
        "category_label": "Direct Embroidery",
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Modern outdoor-atelier placement inspired by technical alpine knitwear: 1.20\" × 1.20\" "
            "raw official Tao mark offset cleanly to the wearer's left cuff for an understated, "
            "asymmetric architectural balance across both Noir and Charbon."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau à revers côtelé (25 Noir + 25 Charbon, en stock) · Option 03 (Offset Tao Side Cuff).\n"
            "Décoration: Broderie directe sur revers latéral, 2 fils (Bleu Tao #11AEED, Blanc #FFFFFF) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers côté gauche porteur (1.20\" × 1.20\"): Logo Tao brodé au point satin en placement asymétrique (sans texte).\n"
            "Fichier PDF vectoriel (polices vectorisées): 03-offset-tao-side-cuff-front.pdf."
        ),
        "builder": art_03_offset_tao_side_cuff,
    },
    {
        "num": "04",
        "slug": "04-outline-tao-line-stitch",
        "name": "Outline Tao Line Stitch",
        "sub": "1.45\" × 1.45\" single-thread electric Tao Blue architectural line stitch",
        "category": "embroidery",
        "category_label": "Direct Embroidery",
        "method": "embroidery",
        "method_label": "Broderie · 1 Thread",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Single-thread blueprint minimalism: 1.45\" × 1.45\" crisp electric Tao Blue satin-line "
            "outline of the official Tao mark centered on the cuff. Lets the dark ribbed knit "
            "breathe cleanly through the mascot for an ultra-lightweight, technical feel."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau à revers côtelé (25 Noir + 25 Charbon, en stock) · Option 04 (Outline Tao Line Stitch).\n"
            "Décoration: Broderie directe sur revers avant, 1 seul fil (Bleu Tao #11AEED) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers avant centré (1.45\" × 1.45\"): Contour architectural Tao en point satin monotone (sans texte).\n"
            "Fichier PDF vectoriel (polices vectorisées): 04-outline-tao-line-stitch-front.pdf."
        ),
        "builder": art_04_outline_tao_line_stitch,
    },
    {
        "num": "05",
        "slug": "05-boostao-wordmark-cuff",
        "name": "Boostao Wordmark Cuff",
        "sub": "3.20\" × 0.85\" pure capital-B Boostao in Sunlit Cream · 1-thread typographic",
        "category": "embroidery",
        "category_label": "Direct Embroidery",
        "method": "embroidery",
        "method_label": "Broderie · 1 Thread",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
        ],
        "desc": (
            "Pure Swiss typographic confidence: 3.20\" × 0.85\" capital-B Boostao wordmark set in "
            "official Outfit ExtraBold and satin-embroidered in warm Sunlit Cream directly across "
            "the center front cuff — single thread, zero clutter."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau à revers côtelé (25 Noir + 25 Charbon, en stock) · Option 05 (Boostao Wordmark Cuff).\n"
            "Décoration: Broderie directe sur revers avant, 1 seul fil (Crème #F2EFE9) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers avant centré (3.20\" × 0.85\"): Mot-symbole Boostao (Outfit ExtraBold, B majuscule) brodé au point satin.\n"
            "Fichier PDF vectoriel (polices vectorisées): 05-boostao-wordmark-cuff-front.pdf."
        ),
        "builder": art_05_boostao_wordmark_cuff,
    },
    {
        "num": "06",
        "slug": "06-boostao-flush-bar-cuff",
        "name": "Boostao Flush Bar Cuff",
        "sub": "3.20\" × 1.05\" Sunlit Cream Boostao over optically flush Tao Blue datum bar",
        "category": "embroidery",
        "category_label": "Direct Embroidery",
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Iconic Boostao architectural signature adapted for the ribbed cuff: 3.20\" × 1.05\" "
            "capital-B Boostao in Sunlit Cream (Outfit ExtraBold) anchored by a mathematically "
            "flush Tao Blue satin datum bar aligned pixel-for-pixel from 'B' stem to 'o' edge."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau à revers côtelé (25 Noir + 25 Charbon, en stock) · Option 06 (Boostao Flush Bar Cuff).\n"
            "Décoration: Broderie directe sur revers avant, 2 fils (Crème #F2EFE9, Bleu Tao #11AEED) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers avant centré (3.20\" × 1.05\"): Mot-symbole Boostao (Crème) sur barre de référence alignée (Bleu Tao).\n"
            "Fichier PDF vectoriel (polices vectorisées): 06-boostao-flush-bar-cuff-front.pdf."
        ),
        "builder": art_06_boostao_flush_bar_cuff,
    },
    {
        "num": "07",
        "slug": "07-boostao-double-bar-cuff",
        "name": "Boostao Double Bar Cuff",
        "sub": "3.20\" × 1.15\" Sunlit Cream Boostao over paired Tao Blue + Sky Glow bars",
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
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Sky Glow", GLOW),
        ],
        "desc": (
            "Direct headwear sibling to Boostao's executive double-bar crest: 3.20\" × 1.15\" "
            "capital-B Boostao in Sunlit Cream over optically flush paired Tao Blue and Sky Glow "
            "satin rules — crisp three-thread contrast on both Noir and Charbon."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau à revers côtelé (25 Noir + 25 Charbon, en stock) · Option 07 (Boostao Double Bar Cuff).\n"
            "Décoration: Broderie directe sur revers avant, 3 fils (Crème #F2EFE9, Bleu Tao #11AEED, Bleu Ciel #7CE3FF) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers avant centré (3.20\" × 1.15\"): Mot-symbole Boostao (Crème) sur double barre alignée (Bleu Tao + Bleu Ciel).\n"
            "Fichier PDF vectoriel (polices vectorisées): 07-boostao-double-bar-cuff-front.pdf."
        ),
        "builder": art_07_boostao_double_bar_cuff,
    },
    {
        "num": "08",
        "slug": "08-tao-boostao-lockup-cuff",
        "name": "Tao + Boostao Lockup Cuff",
        "sub": "3.60\" × 1.00\" official horizontal Tao + Boostao lockup · clean no-bar finish",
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
            "Complete primary brand identity centered cleanly across the front cuff: 3.60\" × 1.00\" "
            "official horizontal Tao + Boostao lockup (Tao Blue mascot, Crisp White glasses, Sunlit "
            "Cream Outfit ExtraBold wordmark) with a pure, bar-free gallery finish."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau à revers côtelé (25 Noir + 25 Charbon, en stock) · Option 08 (Tao + Boostao Lockup Cuff).\n"
            "Décoration: Broderie directe sur revers avant, 3 fils (Bleu Tao #11AEED, Blanc #FFFFFF, Crème #F2EFE9) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers avant centré (3.60\" × 1.00\"): Logo horizontal complet Tao + Boostao sans barre.\n"
            "Fichier PDF vectoriel (polices vectorisées): 08-tao-boostao-lockup-cuff-front.pdf."
        ),
        "builder": art_08_tao_boostao_lockup_cuff,
    },
    {
        "num": "09",
        "slug": "09-origami-glider-cuff",
        "name": "Origami Glider Center Cuff",
        "sub": "1.80\" × 1.15\" crisp 1-fold outline paper glider · zero text",
        "category": "embroidery",
        "category_label": "Direct Embroidery",
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Stealth launch-room symbol for knitwear purists: 1.80\" × 1.15\" geometric outline "
            "origami glider embroidered in Sunlit Cream with a single clean Tao Blue interior fold "
            "stroke — zero text, effortless upward motion across Noir and Charbon."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau à revers côtelé (25 Noir + 25 Charbon, en stock) · Option 09 (Origami Glider Center Cuff).\n"
            "Décoration: Broderie directe sur revers avant, 2 fils (Crème #F2EFE9, Bleu Tao #11AEED) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers avant centré (1.80\" × 1.15\"): Avion en papier origami contour (Crème) avec pli intérieur unique (Bleu Tao), sans texte.\n"
            "Fichier PDF vectoriel (polices vectorisées): 09-origami-glider-cuff-front.pdf."
        ),
        "builder": art_09_origami_glider_cuff,
    },
    {
        "num": "10",
        "slug": "10-tao-front-boostao-back-cuff",
        "name": "Micro Tao Front + Boostao Back Cuff",
        "sub": "Winter sibling to Crewneck #152: 1.20\" Tao front + 2.65\" Boostao/bar back",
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
            "Exact winter companion to Approved Production Crewneck #152: subtle 1.20\" × 1.20\" raw "
            "Tao embroidered on the front center cuff paired with a crisp 2.65\" × 0.75\" Sunlit "
            "Cream Boostao wordmark over an optically flush Tao Blue bar on the back center cuff."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau à revers côtelé (25 Noir + 25 Charbon, en stock) · Option 10 (Micro Tao Front + Boostao Back Cuff).\n"
            "Décoration: Double broderie directe avant + arrière, 3 fils au total (Bleu Tao #11AEED, Blanc #FFFFFF, Crème #F2EFE9) — montage 100 % identique sur les deux couleurs.\n"
            "• Revers avant centré (1.20\" × 1.20\"): Micro-logo Tao brodé au point satin (Bleu Tao + lunettes blanches).\n"
            "• Revers arrière centré (2.65\" × 0.75\"): Mot-symbole Boostao (Crème) + barre alignée (Bleu Tao).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 10-tao-front-boostao-back-cuff-front.pdf et 10-tao-front-boostao-back-cuff-back.pdf."
        ),
        "builder": art_10_tao_front_boostao_back_cuff,
    },
]

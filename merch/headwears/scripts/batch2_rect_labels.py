#!/usr/bin/env python3
"""
Boostao Headwears — Batch 2 · Track B: Rectangular & Square Woven Labels WITH Tao (Options 34–39).

Six C'est Beau Corpo 2026 ribbed cuffed tuque woven label / patch concepts evolving
Option #14 (Rectangular Bar Patch) + Option #03 (Wearer's Left Offset) + Dark Tao
(Dark Charcoal #121110 body + Tao Blue #11AEED eyes — NEVER white eyes on Dark Tao):

  • 34 — Rect 14 + Tao Lockup Label (Center)        (2.95" × 1.15" matte #121110, cuff_center)
  • 35 — Rect 14 + Tao Lockup Label (Offset Side)   (2.65" × 1.05" matte #121110, cuff_left)
  • 36 — Rect 14 Dark Tao Signal Split (Center)     (2.95" × 1.12" two-panel Signal Blue + Noir, cuff_center)
  • 37 — Rect 14 Dark Tao Split (Offset Side)       (2.55" × 0.98" two-panel Signal Blue + Noir, cuff_left)
  • 38 — Rect 14 Cream Ground + Dark Tao            (2.85" × 1.10" Sunlit Cream twill + #121110 stitch, cuff_center)
  • 39 — Signal Dark Tao Square Patch + Back Label  (1.48" × 1.48" cuff_left + 2.65" × 0.92" cuff_back_center)

25 Noir (#161719) + 25 Charbon (#42464B) · 100% Identical Setup.
Pure Boostao brand marks ONLY — capital-B Outfit-ExtraBold 'Boostao', zero slogans, zero gradients.
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

APPARELS_SCRIPTS = Path(__file__).resolve().parents[2] / "apparels" / "scripts"
if str(APPARELS_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(APPARELS_SCRIPTS))

from primitives import (  # noqa: E402
    CHARCOAL,
    CREAM,
    TAO_BLUE,
    TAO_DEEP,
    WHITE,
    boostao_wordmark,
    boostao_wordmark_bar,
    measure_wordmark,
    svg_wrap,
    tao_filled,
)

# ---------------------------------------------------------------------------
# Palette & Shared Tuque Blank Contract (1:1 parity with track2_patches.py)
# ---------------------------------------------------------------------------

STITCH_NOIR = "#2C2B2A"
CREAM_EDGE_TRIM = "#DDD7CC"

SWATCH_TUQUE_NOIR = "#161719"
SWATCH_TUQUE_CHARBON = "#42464B"

TUQUE_BLANK_LABEL = "Ribbed Cuffed Tuque (25 Noir + 25 Charbon · Stocked)"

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

_CLIP_SEQ = itertools.count(3400)


# ---------------------------------------------------------------------------
# Shared Woven Label & Optical Lockup Geometry Helpers
# ---------------------------------------------------------------------------

def _tao_centered(
    cx: float,
    cy: float,
    size: float,
    body_fill: str,
    glasses_stroke: str,
) -> str:
    """Optically center unmodified official Tao silhouette on (cx, cy)."""
    s = size / 24.0
    # Official TAO_BODY optical bounds: x=[2.62..21.38] (mid 12.00), y=[2.40..21.55] (mid 11.975)
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _merrow_rect_shell(
    W: float,
    H: float,
    bg_fill: str,
    merrow_col: str,
    rx: float = 7.0,
    merrow_w: float = 4.6,
    inner_stitch_col: str | None = None,
) -> tuple[str, str]:
    """Return (bg_layer, border_layer) for a rounded-rect woven patch with merrow edge."""
    pad = merrow_w * 0.5 + 1.8
    x, y = pad, pad
    w, h = W - 2.0 * pad, H - 2.0 * pad

    bg = f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" fill="{bg_fill}"/>'

    borders: list[str] = []
    if inner_stitch_col is not None:
        ins = merrow_w * 0.5 + 2.4
        borders.append(
            f'<rect x="{x + ins:.2f}" y="{y + ins:.2f}" '
            f'width="{w - 2.0 * ins:.2f}" height="{h - 2.0 * ins:.2f}" '
            f'rx="{max(2.0, rx - ins * 0.65):.2f}" fill="none" stroke="{inner_stitch_col}" '
            f'stroke-width="0.90" stroke-dasharray="2.6,2.1"/>'
        )

    borders.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'rx="{rx:.2f}" fill="none" stroke="{merrow_col}" '
        f'stroke-width="{merrow_w:.2f}" stroke-linejoin="round"/>'
    )
    return bg, "\n".join(borders)


def _solve_wordmark_fs(target_ink_w: float) -> float:
    """Solve exact Outfit-ExtraBold font_size so 'Boostao' spans target_ink_w optically."""
    m100 = measure_wordmark("Boostao", 100.0)
    return round(100.0 * (target_ink_w / m100["ink_w"]), 2)


def _tao_plus_wordmark_bar_lockup(
    W: float,
    H: float,
    target_total_w: float,
    tao_body_col: str,
    tao_eyes_col: str,
    text_col: str,
    bar_col: str = TAO_BLUE,
    tao_ratio: float = 1.48,
    gap_ratio: float = 0.29,
    bar_h_ratio: float = 0.145,
    bar_gap_ratio: float = 0.175,
) -> str:
    """Optically centered horizontal lockup: Tao (left) + Boostao over flush underline bar (right).

    Both Tao's optical midpoint and the (Boostao + underline bar) stack midpoint are locked
    to H * 0.5 so the bar sits flush under 'Boostao' with zero overhang or vertical drift.
    """
    m100 = measure_wordmark("Boostao", 100.0)
    tao_w_100 = (18.76 / 24.0) * (100.0 * tao_ratio)
    gap_100 = 100.0 * gap_ratio
    total_100 = tao_w_100 + gap_100 + m100["ink_w"]

    k = target_total_w / total_100
    fs = round(100.0 * k, 2)
    tao_size = round(fs * tao_ratio, 2)
    gap = round(fs * gap_ratio, 2)

    m = measure_wordmark("Boostao", fs)
    bar_h = round(max(3.4, fs * bar_h_ratio), 2)
    bar_gap = round(max(4.0, fs * bar_gap_ratio), 2)

    tao_opt_w = (18.76 / 24.0) * tao_size
    total_w = tao_opt_w + gap + m["ink_w"]
    left_x = (W - total_w) * 0.5

    # Tao optical center on (left_x + tao_opt_w / 2, H / 2)
    tao_cx = left_x + tao_opt_w * 0.5
    tao_cy = H * 0.5
    tao_svg = _tao_centered(tao_cx, tao_cy, tao_size, tao_body_col, tao_eyes_col)

    # Right stack (Boostao + flush bar) centered vertically on H / 2
    word_left = left_x + tao_opt_w + gap
    text_x = word_left - m["ink_left_offset"]
    # Stack spans [baseline_y - cap_h .. baseline_y + bar_gap + bar_h]
    # Midpoint == H * 0.5  =>  baseline_y = H * 0.5 + 0.5 * (cap_h - bar_gap - bar_h)
    baseline_y = H * 0.5 + 0.5 * (m["cap_h"] - bar_gap - bar_h)
    bar_y = baseline_y + bar_gap

    word_svg = boostao_wordmark(text_x, baseline_y, fs, text_col, m["letter_spacing"], anchor="start")
    bar_svg = (
        f'<rect x="{word_left:.2f}" y="{bar_y:.2f}" width="{m["ink_w"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h * 0.5:.2f}" fill="{bar_col}"/>'
    )
    return "\n".join([tao_svg, word_svg, bar_svg])


def _split_signal_dark_tao_label(
    w_in: float,
    h_in: float,
    zone: str,
    rx: float,
    border_w: float,
    tao_scale_frac: float = 0.67,
    word_fill_frac: float = 0.78,
) -> dict:
    """Two-panel woven étiquette: left Signal Blue square (Dark Tao + Blue Eyes) + right Noir Boostao."""
    W, H = w_in * 72.0, h_in * 72.0
    pad = border_w * 0.5 + 1.8
    x, y = pad, pad
    w, h = W - 2.0 * pad, H - 2.0 * pad

    # Left panel is a crisp square matching the interior label height
    panel_w = h
    split_x = x + panel_w
    right_w = w - panel_w

    cid = f"b2-split-{next(_CLIP_SEQ)}"
    defs = (
        f'<clipPath id="{cid}">'
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}"/>'
        f"</clipPath>"
    )

    # Clipped two-panel woven ground (zero corner bleed on rounded perimeter)
    panels = (
        f'<g clip-path="url(#{cid})">\n'
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{panel_w + 0.6:.2f}" height="{h:.2f}" fill="{TAO_BLUE}"/>\n'
        f'<rect x="{split_x:.2f}" y="{y:.2f}" width="{right_w + 0.6:.2f}" height="{h:.2f}" fill="{CHARCOAL}"/>\n'
        f"</g>"
    )

    # Dark Charcoal #121110 Tao + Tao Blue #11AEED eyes centered in left Signal Blue square
    tao_size = round(panel_w * tao_scale_frac, 2)
    tao_cx = x + panel_w * 0.5
    tao_cy = y + h * 0.5
    tao_svg = _tao_centered(tao_cx, tao_cy, tao_size, body_fill=CHARCOAL, glasses_stroke=TAO_BLUE)

    # Crisp Cream Outfit-ExtraBold 'Boostao' optically centered inside the right Noir panel
    target_word_w = right_w * word_fill_frac
    fs = _solve_wordmark_fs(target_word_w)
    m = measure_wordmark("Boostao", fs)
    right_cx = split_x + right_w * 0.5
    ink_center_offset = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = right_cx - ink_center_offset
    baseline_y = y + (h + m["cap_h"]) * 0.5
    word_svg = boostao_wordmark(text_x, baseline_y, fs, CREAM, m["letter_spacing"], anchor="start")

    # Subtle crisp Cream outer woven border + fine inner running stitch on the right panel side
    border = (
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'rx="{rx:.2f}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{border_w:.2f}" stroke-linejoin="round"/>'
    )

    svg = svg_wrap(w_in, h_in, "\n".join([panels, tao_svg, word_svg, border]), defs=defs)
    return {"front": (w_in, h_in, zone, svg), "back": None}


# ---------------------------------------------------------------------------
# 34: RECT 14 + TAO LOCKUP LABEL (CENTER) (2.95" × 1.15")
# ---------------------------------------------------------------------------

def art_34_rect14_tao_lockup_center(variant: str) -> dict:
    w_in, h_in = 2.95, 1.15
    W, H = w_in * 72.0, h_in * 72.0  # 212.4 × 82.8 pt
    bg, border = _merrow_rect_shell(
        W, H,
        bg_fill=CHARCOAL,
        merrow_col=CREAM,
        rx=7.0,
        merrow_w=4.6,
        inner_stitch_col=STITCH_NOIR,
    )
    lockup = _tao_plus_wordmark_bar_lockup(
        W, H,
        target_total_w=166.0,
        tao_body_col=TAO_BLUE,
        tao_eyes_col=WHITE,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        tao_ratio=1.50,
        gap_ratio=0.30,
        bar_h_ratio=0.145,
        bar_gap_ratio=0.18,
    )
    svg = svg_wrap(w_in, h_in, "\n".join([bg, lockup, border]))
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 35: RECT 14 + TAO LOCKUP LABEL (OFFSET SIDE) (2.65" × 1.05")
# ---------------------------------------------------------------------------

def art_35_rect14_tao_lockup_offset(variant: str) -> dict:
    w_in, h_in = 2.65, 1.05
    W, H = w_in * 72.0, h_in * 72.0  # 190.8 × 75.6 pt
    bg, border = _merrow_rect_shell(
        W, H,
        bg_fill=CHARCOAL,
        merrow_col=CREAM,
        rx=6.5,
        merrow_w=4.4,
        inner_stitch_col=STITCH_NOIR,
    )
    lockup = _tao_plus_wordmark_bar_lockup(
        W, H,
        target_total_w=148.0,
        tao_body_col=TAO_BLUE,
        tao_eyes_col=WHITE,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        tao_ratio=1.50,
        gap_ratio=0.30,
        bar_h_ratio=0.145,
        bar_gap_ratio=0.18,
    )
    svg = svg_wrap(w_in, h_in, "\n".join([bg, lockup, border]))
    return {"front": (w_in, h_in, "cuff_left", svg), "back": None}


# ---------------------------------------------------------------------------
# 36: RECT 14 DARK TAO SIGNAL SPLIT (CENTER) (2.95" × 1.12")
# ---------------------------------------------------------------------------

def art_36_rect14_dark_tao_split_center(variant: str) -> dict:
    return _split_signal_dark_tao_label(
        w_in=2.95,
        h_in=1.12,
        zone="cuff_center",
        rx=6.5,
        border_w=3.2,
        tao_scale_frac=0.68,
        word_fill_frac=0.77,
    )


# ---------------------------------------------------------------------------
# 37: RECT 14 DARK TAO SPLIT (OFFSET SIDE) (2.55" × 0.98")
# ---------------------------------------------------------------------------

def art_37_rect14_dark_tao_split_offset(variant: str) -> dict:
    return _split_signal_dark_tao_label(
        w_in=2.55,
        h_in=0.98,
        zone="cuff_left",
        rx=6.0,
        border_w=3.0,
        tao_scale_frac=0.68,
        word_fill_frac=0.77,
    )


# ---------------------------------------------------------------------------
# 38: RECT 14 CREAM GROUND + DARK TAO (2.85" × 1.10")
# ---------------------------------------------------------------------------

def art_38_rect14_cream_dark_tao_label(variant: str) -> dict:
    w_in, h_in = 2.85, 1.10
    W, H = w_in * 72.0, h_in * 72.0  # 205.2 × 79.2 pt

    # Scandinavian woven twill étiquette: crisp Sunlit Cream #F2EFE9 outer body + inset #121110 stitched frame
    pad = 2.4
    x, y = pad, pad
    w, h = W - 2.0 * pad, H - 2.0 * pad
    rx = 6.5

    bg = (
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'rx="{rx:.2f}" fill="{CREAM}"/>'
    )

    # Crisp outer woven twill trim + authentic #121110 perimeter top-stitch border
    stitch_ins = 4.6
    border = "\n".join([
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'rx="{rx:.2f}" fill="none" stroke="{CREAM_EDGE_TRIM}" stroke-width="1.00"/>',
        f'<rect x="{x + stitch_ins:.2f}" y="{y + stitch_ins:.2f}" '
        f'width="{w - 2.0 * stitch_ins:.2f}" height="{h - 2.0 * stitch_ins:.2f}" '
        f'rx="{max(2.5, rx - stitch_ins * 0.55):.2f}" fill="none" stroke="{CHARCOAL}" '
        f'stroke-width="1.65" stroke-dasharray="3.8,2.4" stroke-linejoin="round"/>',
    ])

    # Dark Charcoal #121110 Tao + Tao Blue #11AEED eyes beside #121110 Boostao + flush TAO_BLUE bar
    lockup = _tao_plus_wordmark_bar_lockup(
        W, H,
        target_total_w=160.0,
        tao_body_col=CHARCOAL,
        tao_eyes_col=TAO_BLUE,
        text_col=CHARCOAL,
        bar_col=TAO_BLUE,
        tao_ratio=1.50,
        gap_ratio=0.30,
        bar_h_ratio=0.145,
        bar_gap_ratio=0.18,
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, lockup, border]))
    return {"front": (w_in, h_in, "cuff_center", svg), "back": None}


# ---------------------------------------------------------------------------
# 39: SIGNAL DARK TAO SQUARE PATCH + BACK LABEL (1.48" × 1.48" + 2.65" × 0.92")
# ---------------------------------------------------------------------------

def art_39_signal_dark_tao_patch_back_label(variant: str) -> dict:
    # FRONT (cuff_left, offset side like #03): 1.48" × 1.48" Signal Blue square + matte Noir merrow + Dark Tao
    fw_in, fh_in = 1.48, 1.48
    FW, FH = fw_in * 72.0, fh_in * 72.0  # 106.56 × 106.56 pt
    f_bg, f_border = _merrow_rect_shell(
        FW, FH,
        bg_fill=TAO_BLUE,
        merrow_col=CHARCOAL,
        rx=8.0,
        merrow_w=4.4,
        inner_stitch_col=TAO_DEEP,
    )
    f_tao = _tao_centered(
        FW * 0.5, FH * 0.5,
        size=66.0,
        body_fill=CHARCOAL,
        glasses_stroke=TAO_BLUE,
    )
    front_svg = svg_wrap(fw_in, fh_in, "\n".join([f_bg, f_tao, f_border]))

    # BACK (cuff_back_center, patch): 2.65" × 0.92" matte #121110 woven label + Cream Boostao + flush TAO_BLUE bar
    bw_in, bh_in = 2.65, 0.92
    BW, BH = bw_in * 72.0, bh_in * 72.0  # 190.8 × 66.24 pt
    b_bg, b_border = _merrow_rect_shell(
        BW, BH,
        bg_fill=CHARCOAL,
        merrow_col=CREAM,
        rx=6.5,
        merrow_w=4.2,
        inner_stitch_col=STITCH_NOIR,
    )
    target_w = 136.0
    fs = _solve_wordmark_fs(target_w)
    bar_h = 4.6
    bar_gap = 5.6
    _, probe = boostao_wordmark_bar(
        cx=BW * 0.5,
        baseline_y=0.0,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    block_mid = 0.5 * (probe["top"] + probe["bottom"])
    baseline_y = (BH * 0.5) - block_mid
    word_bar, _ = boostao_wordmark_bar(
        cx=BW * 0.5,
        baseline_y=baseline_y,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    back_svg = svg_wrap(bw_in, bh_in, "\n".join([b_bg, word_bar, b_border]))

    return {
        "front": (fw_in, fh_in, "cuff_left", front_svg),
        "back": (bw_in, bh_in, "cuff_back_center", back_svg),
    }


# ---------------------------------------------------------------------------
# OPTIONS REGISTRY — BATCH 2 · TRACK B: RECTANGULAR & SQUARE WOVEN LABELS (34–39)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "34",
        "slug": "34-rect14-tao-lockup-center",
        "name": "Rect 14 + Tao Lockup Label (Center)",
        "sub": "2.95\" × 1.15\" matte #121110 woven label · Cream merrow, Tao Blue Tao + Boostao & flush bar",
        "batch": 2,
        "subtrack": "rect_labels",
        "category": "patch",
        "category_label": "Sewn Woven Label",
        "method": "patch",
        "method_label": "Woven Label · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Matte Noir", CHARCOAL),
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("White", WHITE),
        ],
        "desc": (
            "Direct evolution of Option #14 per team feedback: a crisp 2.95\" × 1.15\" matte charcoal woven "
            "cuff label framed by a Sunlit Cream merrow border, uniting the official Tao Blue Tao mark "
            "(white glasses) beside Outfit-ExtraBold Boostao and an optically flush Tao Blue underline bar."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 34 (Rect 14 + Tao Lockup Label · Center).\n"
            "Décoration: Étiquette tissée rectangulaire cousue avec bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (2.95\" × 1.15\"): Fond mat #121110, Tao officiel Bleu Tao #11AEED (lunettes blanches) + mot-symbole Boostao (Outfit ExtraBold) Crème sur barre alignée Bleu Tao.\n"
            "Fichier PDF vectoriel: 34-rect14-tao-lockup-center-front.pdf."
        ),
        "builder": art_34_rect14_tao_lockup_center,
    },
    {
        "num": "35",
        "slug": "35-rect14-tao-lockup-offset",
        "name": "Rect 14 + Tao Lockup Label (Offset Side)",
        "sub": "2.65\" × 1.05\" matte #121110 woven label on wearer's left · merges #14 + #08 + #03",
        "batch": 2,
        "subtrack": "rect_labels",
        "category": "patch",
        "category_label": "Sewn Woven Label",
        "method": "patch",
        "method_label": "Woven Label · Merrow Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Matte Noir", CHARCOAL),
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("White", WHITE),
        ],
        "desc": (
            "Compact 2.65\" × 1.05\" matte charcoal woven label positioned asymmetrically on the wearer's "
            "left cuff (matching #03's relaxed placement): Sunlit Cream merrow border framing official "
            "Tao Blue Tao beside Cream Boostao over an optically flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 35 (Rect 14 + Tao Lockup Label · Offset Side).\n"
            "Décoration: Étiquette tissée rectangulaire cousue décalée côté gauche du porteur, bordure merrow Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant décalé gauche (2.65\" × 1.05\"): Fond mat #121110, Tao officiel Bleu Tao #11AEED (lunettes blanches) + Boostao Crème sur barre alignée Bleu Tao.\n"
            "Fichier PDF vectoriel: 35-rect14-tao-lockup-offset-front.pdf."
        ),
        "builder": art_35_rect14_tao_lockup_offset,
    },
    {
        "num": "36",
        "slug": "36-rect14-dark-tao-split-center",
        "name": "Rect 14 Dark Tao Signal Split (Center)",
        "sub": "2.95\" × 1.12\" two-panel woven étiquette · Signal Blue Dark Tao (#11AEED eyes) + Noir Boostao",
        "batch": 2,
        "subtrack": "rect_labels",
        "category": "patch",
        "category_label": "Sewn Woven Label",
        "method": "patch",
        "method_label": "Woven Label · Split Panel",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Signal Blue", TAO_BLUE),
            ("Matte Noir", CHARCOAL),
            ("Sunlit Cream", CREAM),
        ],
        "desc": (
            "Bold architectural two-panel 2.95\" × 1.12\" centered woven étiquette framed by a crisp Sunlit "
            "Cream border: electric Signal Blue left square housing Dark Charcoal (#121110) Tao with "
            "Tao Blue (#11AEED) eyes, paired with a matte Noir right panel carrying Cream Outfit-ExtraBold Boostao."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 36 (Rect 14 Dark Tao Signal Split · Center).\n"
            "Décoration: Étiquette tissée deux panneaux cousue avec bordure fine Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (2.95\" × 1.12\"): Panneau gauche carré Bleu Tao #11AEED avec Dark Tao #121110 (yeux Bleu Tao #11AEED) + panneau droit mat #121110 avec Boostao Crème.\n"
            "Fichier PDF vectoriel: 36-rect14-dark-tao-split-center-front.pdf."
        ),
        "builder": art_36_rect14_dark_tao_split_center,
    },
    {
        "num": "37",
        "slug": "37-rect14-dark-tao-split-offset",
        "name": "Rect 14 Dark Tao Split (Offset Side)",
        "sub": "2.55\" × 0.98\" compact Signal Blue Dark Tao (#11AEED eyes) + Noir Boostao · wearer's left",
        "batch": 2,
        "subtrack": "rect_labels",
        "category": "patch",
        "category_label": "Sewn Woven Label",
        "method": "patch",
        "method_label": "Woven Label · Split Panel",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Signal Blue", TAO_BLUE),
            ("Matte Noir", CHARCOAL),
            ("Sunlit Cream", CREAM),
        ],
        "desc": (
            "Compact 2.55\" × 0.98\" two-panel Signal Split woven étiquette shifted onto the wearer's left "
            "cuff like #03: electric Signal Blue left square with Dark Charcoal (#121110) Tao and Tao Blue "
            "(#11AEED) eyes alongside matte Noir Boostao inside a clean Sunlit Cream border."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 37 (Rect 14 Dark Tao Split · Offset Side).\n"
            "Décoration: Étiquette tissée deux panneaux cousue décalée côté gauche du porteur, bordure fine Crème #F2EFE9 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant décalé gauche (2.55\" × 0.98\"): Panneau carré Bleu Tao #11AEED avec Dark Tao #121110 (yeux Bleu Tao #11AEED) + panneau mat #121110 avec Boostao Crème.\n"
            "Fichier PDF vectoriel: 37-rect14-dark-tao-split-offset-front.pdf."
        ),
        "builder": art_37_rect14_dark_tao_split_offset,
    },
    {
        "num": "38",
        "slug": "38-rect14-cream-dark-tao-label",
        "name": "Rect 14 Cream Ground + Dark Tao",
        "sub": "2.85\" × 1.10\" Scandinavian Sunlit Cream twill · #121110 stitch, Dark Tao (#11AEED eyes) + bar",
        "batch": 2,
        "subtrack": "rect_labels",
        "category": "patch",
        "category_label": "Sewn Woven Label",
        "method": "patch",
        "method_label": "Woven Label · Cream Twill",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Dark Charcoal", CHARCOAL),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "High-contrast Scandinavian 2.85\" × 1.10\" woven twill étiquette on warm Sunlit Cream (#F2EFE9) "
            "with a perimeter Dark Charcoal (#121110) top-stitch border, featuring Dark Charcoal Tao with "
            "electric Tao Blue (#11AEED) eyes beside Charcoal Boostao and an optically flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 38 (Rect 14 Cream Ground + Dark Tao).\n"
            "Décoration: Étiquette tissée sergé Crème #F2EFE9 avec couture périmétrique Charbon #121110 (100% même montage sur Noir et Charbon).\n"
            "• Revers avant centré (2.85\" × 1.10\"): Sergé Crème #F2EFE9, Dark Tao #121110 (yeux Bleu Tao #11AEED) + Boostao #121110 sur barre alignée Bleu Tao #11AEED.\n"
            "Fichier PDF vectoriel: 38-rect14-cream-dark-tao-label-front.pdf."
        ),
        "builder": art_38_rect14_cream_dark_tao_label,
    },
    {
        "num": "39",
        "slug": "39-signal-dark-tao-patch-back-label",
        "name": "Signal Dark Tao Square Patch + Back Label",
        "sub": "1.48\" Signal Blue Dark Tao square (offset front) + 2.65\" × 0.92\" Noir Boostao label (back)",
        "batch": 2,
        "subtrack": "rect_labels",
        "category": "patch",
        "category_label": "Sewn Woven Patch",
        "method": "patch",
        "method_label": "Woven Patch + Back Label",
        "back_method": "patch",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Signal Blue", TAO_BLUE),
            ("Dark Charcoal", CHARCOAL),
            ("Sunlit Cream", CREAM),
        ],
        "desc": (
            "Dual-sided woven setup protecting the ribbed knit front and back: an electric 1.48\" × 1.48\" "
            "Signal Blue square patch with matte Noir merrow edge and Dark Charcoal Tao (Tao Blue #11AEED eyes) "
            "placed offset on the wearer's left cuff, paired with a centered 2.65\" × 0.92\" matte Noir woven "
            "back label carrying Cream Boostao over a flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques côtelées C'est Beau (25 Noir + 25 Charbon, en stock) · Option 39 (Signal Dark Tao Square Patch + Back Label).\n"
            "Décoration: Double étiquette/écusson tissé cousu avant + arrière (100% même montage sur Noir et Charbon).\n"
            "• Revers avant décalé gauche (1.48\" × 1.48\"): Écusson carré Bleu Tao #11AEED, bordure merrow #121110, Dark Tao #121110 (yeux Bleu Tao #11AEED).\n"
            "• Revers arrière centré (2.65\" × 0.92\"): Étiquette tissée mat #121110, bordure merrow Crème #F2EFE9, Boostao Crème + barre alignée Bleu Tao #11AEED.\n"
            "Fichiers PDF vectoriels: 39-signal-dark-tao-patch-back-label-front.pdf et 39-signal-dark-tao-patch-back-label-back.pdf."
        ),
        "builder": art_39_signal_dark_tao_patch_back_label,
    },
]

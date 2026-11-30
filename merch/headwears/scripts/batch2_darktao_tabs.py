#!/usr/bin/env python3
"""
Boostao Headwears — Batch 2 Track A: Dark Tao Clip Tabs + Back Boostao Combos (Options 26–33).

Eight high-craft woven fold-over clip tab concepts engineered directly from Boostao
team feedback for C'est Beau Corpo 2026 ribbed cuffed tuques (25 Noir #161719 +
25 Charbon #42464B duo, 100% identical setup):
  • 26 — Signal Dark Tao Tab + Back Boostao Bar   (Nic's #1 vote: #22 fixed + #10 back embroidery)
  • 27 — Signal Dark Tao Tab + Back Woven Label   (100% étiquette Bruno + Nic hybrid)
  • 28 — Navy Dark Tao Tab + Back Edge Tab        (100% clamped edge labels front & back)
  • 29 — Signal Dark Tao Tab (Blue Eyes · Solo)   (Pure fixed #22 with clean back)
  • 30 — Bold Dark Tao Tab + Clean Back Boostao   (1.22" bold Signal tab + clean back wordmark)
  • 31 — Cream Dark Tao Tab + Back Boostao Bar    (Sunlit Cream tab + Dark Tao blue eyes + back bar)
  • 32 — Noir Tao Clip Tab (#20) + Back Label     (Evolution of #20 Noir tab + back woven label)
  • 33 — Framed Signal Dark Tao + Back Noir Tab   (Noir-framed Signal tab + back Noir edge tab)

Strict brand & production invariants:
  - Dark Tao ALWAYS uses Dark Charcoal (#121110) or Blueprint Navy (#092338) head silhouette
    with electric Tao Blue (#11AEED) glasses/eyes — NEVER white glasses on Dark Tao.
  - Pure brand marks ONLY — ZERO slogans, ZERO taglines, ZERO gradients.
  - Brand wordmark ALWAYS capital-B `Boostao` in official `Outfit` (`font-weight="800"`).
  - Official unmodified 24×24 `tao_filled` from `merch/apparels/scripts/primitives.py`.
  - Every option includes `"batch": 2`, `"subtrack": "darktao_tabs"`, and explicit
    `"back_method"` whenever the back decoration differs from or pairs with the front.
"""
from __future__ import annotations

import sys
from pathlib import Path

_APPARELS_SCRIPTS = Path(__file__).resolve().parents[2] / "apparels" / "scripts"
if str(_APPARELS_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_APPARELS_SCRIPTS))

from primitives import (  # noqa: E402
    BLUEPRINT,
    CHARCOAL,
    CREAM,
    TAO_BLUE,
    TAO_DEEP,
    TAO_PALE,
    WHITE,
    boostao_wordmark,
    boostao_wordmark_bar,
    measure_wordmark,
    svg_wrap,
    tao_filled,
)

# ---------------------------------------------------------------------------
# Headwear Blank Metadata (C'est Beau Corpo 2026 Ribbed Cuffed Tuque Duo)
# ---------------------------------------------------------------------------

TUQUE_BLANK_LABEL = "Ribbed Cuffed Tuque (25 Noir + 25 Charbon · Stocked)"

SWATCH_TUQUE_NOIR = "#161719"
SWATCH_TUQUE_CHARBON = "#42464B"

STITCH_NOIR = "#2C2B2A"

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
# Woven Fold-Over Clip Tab, Woven Label & Embroidery Geometry Helpers
# ---------------------------------------------------------------------------


def _tab_outline_path(
    x: float,
    y: float,
    w: float,
    h: float,
    r_top: float = 2.6,
    r_bot: float = 1.4,
) -> str:
    """Rounded woven label silhouette: soft top tuck corners, crisp folded bottom crease."""
    x2 = x + w
    y2 = y + h
    return (
        f"M {x + r_top:.2f},{y:.2f} "
        f"L {x2 - r_top:.2f},{y:.2f} "
        f"Q {x2:.2f},{y:.2f} {x2:.2f},{y + r_top:.2f} "
        f"L {x2:.2f},{y2 - r_bot:.2f} "
        f"Q {x2:.2f},{y2:.2f} {x2 - r_bot:.2f},{y2:.2f} "
        f"L {x + r_bot:.2f},{y2:.2f} "
        f"Q {x:.2f},{y2:.2f} {x:.2f},{y2 - r_bot:.2f} "
        f"L {x:.2f},{y + r_top:.2f} "
        f"Q {x:.2f},{y:.2f} {x + r_top:.2f},{y:.2f} Z"
    )


def _woven_tab_shell(
    clip_id: str,
    W: float,
    H: float,
    bg_col: str,
    border_col: str,
    weft_col: str,
    weft_opacity: float,
    selvedge_col: str,
    selvedge_opacity: float,
    stitch_col: str,
    stitch_y: float = 5.2,
    stitch_w: float = 1.15,
    stitch_dash: str = "2.8 2.0",
    stitch_opacity: float = 0.80,
    fold_highlight_col: str = WHITE,
    fold_highlight_opacity: float = 0.16,
    border_w: float = 1.15,
    extra_clipped_bg: str = "",
) -> tuple[str, str]:
    """Construct tactile woven damask ground, micro selvedge, bottom fold crease, and top stitch.

    Returns (defs_svg, base_layers_svg).
    """
    pad = max(0.65, border_w * 0.5 + 0.15)
    tw = W - 2.0 * pad
    th = H - 2.0 * pad
    outer_d = _tab_outline_path(pad, pad, tw, th, r_top=2.6, r_bot=1.4)

    defs = f'<clipPath id="{clip_id}"><path d="{outer_d}"/></clipPath>'

    # High-density woven damask horizontal weft micro-ribs
    weft_lines: list[str] = []
    y_cur = 1.4
    step_y = 1.65
    while y_cur < H - 1.0:
        weft_lines.append(
            f'<line x1="0" y1="{y_cur:.2f}" x2="{W:.2f}" y2="{y_cur:.2f}" '
            f'stroke="{weft_col}" stroke-width="0.45" opacity="{weft_opacity:.3f}"/>'
        )
        y_cur += step_y

    # Subtle woven side selvedge lock-edges
    selv_inset = pad + max(1.85, border_w * 0.65 + 1.1)
    selvedge_sides = (
        f'<line x1="{selv_inset:.2f}" y1="{pad + 2.4:.2f}" '
        f'x2="{selv_inset:.2f}" y2="{H - pad - 2.4:.2f}" '
        f'stroke="{selvedge_col}" stroke-width="0.70" opacity="{selvedge_opacity:.3f}"/>'
        f'<line x1="{W - selv_inset:.2f}" y1="{pad + 2.4:.2f}" '
        f'x2="{W - selv_inset:.2f}" y2="{H - pad - 2.4:.2f}" '
        f'stroke="{selvedge_col}" stroke-width="0.70" opacity="{selvedge_opacity:.3f}"/>'
    )

    # Bottom fold-over crease highlight/shadow where the woven tab wraps the ribbed cuff edge
    fold_band = (
        f'<rect x="0" y="{H - 3.2:.2f}" width="{W:.2f}" height="1.25" '
        f'fill="{fold_highlight_col}" opacity="{fold_highlight_opacity:.3f}"/>'
        f'<rect x="0" y="{H - 1.95:.2f}" width="{W:.2f}" height="1.95" '
        f'fill="#000000" opacity="0.22"/>'
    )

    # Crisp top stitched hem line anchoring the fold-over label onto the ribbed knit cuff
    stitch_margin = max(4.6, pad + border_w + 2.6)
    top_stitch = (
        f'<line x1="{stitch_margin:.2f}" y1="{stitch_y:.2f}" '
        f'x2="{W - stitch_margin:.2f}" y2="{stitch_y:.2f}" '
        f'stroke="{stitch_col}" stroke-width="{stitch_w:.2f}" '
        f'stroke-dasharray="{stitch_dash}" stroke-linecap="round" '
        f'opacity="{stitch_opacity:.3f}"/>'
    )

    layers = "\n".join(
        [
            f'<path d="{outer_d}" fill="{bg_col}"/>',
            f'<g clip-path="url(#{clip_id})">',
            *weft_lines,
            extra_clipped_bg,
            fold_band,
            "</g>",
            selvedge_sides,
            top_stitch,
            f'<path d="{outer_d}" fill="none" stroke="{border_col}" stroke-width="{border_w:.2f}" stroke-linejoin="round"/>',
        ]
    )
    return defs, layers


def _tao_centered(
    cx: float,
    cy: float,
    size: float,
    body_fill: str = CHARCOAL,
    glasses_stroke: str | None = TAO_BLUE,
) -> str:
    """Place official unmodified 24×24 Tao mark so its exact optical bbox centers on (cx, cy)."""
    s = size / 24.0
    # Official visual bounds inside 24×24: x=[2.62..21.38] (mid 12.00), y=[2.40..21.55] (mid 11.975)
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _solve_wordmark_fs(target_ink_w: float) -> float:
    """Solve exact Outfit-ExtraBold font_size so capital-B 'Boostao' optical ink width == target_ink_w."""
    m100 = measure_wordmark("Boostao", 100.0)
    return round(100.0 * (target_ink_w / m100["ink_w"]), 2)


# ---------------------------------------------------------------------------
# Reusable Front Tab & Back Decoration Builders
# ---------------------------------------------------------------------------


def _signal_dark_tao_tab_svg(
    clip_id: str,
    w_in: float = 1.05,
    h_in: float = 1.05,
    body_fill: str = CHARCOAL,
    tao_size: float = 49.5,
) -> str:
    """Signal Blue (#11AEED) fold-over clip tab carrying Dark Tao + electric Tao Blue (#11AEED) eyes."""
    W, H = w_in * 72.0, h_in * 72.0
    stitch_and_selv = body_fill
    defs, base = _woven_tab_shell(
        clip_id=clip_id,
        W=W,
        H=H,
        bg_col=TAO_BLUE,
        border_col=TAO_DEEP,
        weft_col=TAO_PALE,
        weft_opacity=0.16,
        selvedge_col=stitch_and_selv,
        selvedge_opacity=0.28,
        stitch_col=stitch_and_selv,
        stitch_y=5.4 if w_in >= 1.15 else 5.2,
        stitch_w=1.20 if w_in >= 1.15 else 1.15,
        stitch_dash="3.0 2.0" if w_in >= 1.15 else "2.8 2.0",
        stitch_opacity=0.78,
        fold_highlight_col=WHITE,
        fold_highlight_opacity=0.22,
    )
    top_clear = 8.6 if w_in >= 1.15 else 8.2
    tao_cy = 0.5 * (top_clear + (H - 4.4))
    tao = _tao_centered(W * 0.5, tao_cy, size=tao_size, body_fill=body_fill, glasses_stroke=TAO_BLUE)
    return svg_wrap(w_in, h_in, f"{base}\n{tao}", defs=defs)


def _back_embroidery_boostao_bar(
    w_in: float = 2.65,
    h_in: float = 0.75,
    target_ink_w: float = 168.0,
) -> tuple[float, float, str, str]:
    """Option-10 style back cuff direct embroidery: Sunlit Cream Boostao + flush Tao Blue bar."""
    W, H = w_in * 72.0, h_in * 72.0
    fs = _solve_wordmark_fs(target_ink_w)
    bar_h = 5.2
    bar_gap = 6.8
    _, probe = boostao_wordmark_bar(
        cx=W * 0.5,
        baseline_y=0.0,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    total_h = probe["bottom"] - probe["top"]
    baseline_y = (H - total_h) * 0.5 - probe["top"]
    inner, _ = boostao_wordmark_bar(
        cx=W * 0.5,
        baseline_y=baseline_y,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    return (w_in, h_in, "cuff_back_center", svg_wrap(w_in, h_in, inner))


def _back_embroidery_boostao_clean(
    w_in: float = 2.55,
    h_in: float = 0.65,
    target_ink_w: float = 162.0,
) -> tuple[float, float, str, str]:
    """Pure back cuff direct embroidery: Sunlit Cream capital-B Boostao wordmark (no bar)."""
    W, H = w_in * 72.0, h_in * 72.0
    fs = _solve_wordmark_fs(target_ink_w)
    m = measure_wordmark("Boostao", fs)
    ink_center_offset = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = W * 0.5 - ink_center_offset
    baseline_y = (H + m["cap_h"]) * 0.5
    inner = boostao_wordmark(text_x, baseline_y, fs, CREAM, m["letter_spacing"], anchor="start")
    return (w_in, h_in, "cuff_back_center", svg_wrap(w_in, h_in, inner))


def _back_woven_label_noir(
    clip_id: str,
    w_in: float = 2.65,
    h_in: float = 0.92,
) -> tuple[float, float, str, str]:
    """2.65" × 0.92" matte #121110 rectangular woven back label: subtle Cream merrow + Boostao + blue bar."""
    W, H = w_in * 72.0, h_in * 72.0  # 190.8 × 66.24 pt
    merrow_w = 3.8
    pad = merrow_w * 0.5 + 1.6  # 3.5 pt
    x, y = pad, pad
    bw, bh = W - 2.0 * pad, H - 2.0 * pad
    rx = 5.6

    defs = (
        f'<clipPath id="{clip_id}">'
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="{rx:.2f}"/>'
        f"</clipPath>"
    )

    bg = f'<rect x="{x:.2f}" y="{y:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="{rx:.2f}" fill="{CHARCOAL}"/>'

    # Subtle woven damask horizontal micro-ribs inside matte charcoal label
    weft_lines: list[str] = []
    y_cur = y + 2.0
    while y_cur < y + bh - 1.5:
        weft_lines.append(
            f'<line x1="{x:.2f}" y1="{y_cur:.2f}" x2="{x + bw:.2f}" y2="{y_cur:.2f}" '
            f'stroke="{WHITE}" stroke-width="0.40" opacity="0.045"/>'
        )
        y_cur += 1.85
    weft_group = f'<g clip-path="url(#{clip_id})">\n' + "\n".join(weft_lines) + "\n</g>"

    # Fine inner tack-stitch line + crisp Cream merrow perimeter
    ins = merrow_w * 0.5 + 2.2
    inner_stitch = (
        f'<rect x="{x + ins:.2f}" y="{y + ins:.2f}" '
        f'width="{bw - 2.0 * ins:.2f}" height="{bh - 2.0 * ins:.2f}" '
        f'rx="{max(2.0, rx - ins * 0.6):.2f}" fill="none" stroke="{STITCH_NOIR}" '
        f'stroke-width="0.85" stroke-dasharray="2.4,2.0"/>'
    )
    merrow = (
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{bw:.2f}" height="{bh:.2f}" '
        f'rx="{rx:.2f}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{merrow_w:.2f}" stroke-linejoin="round"/>'
    )

    # Optically centered capital-B Boostao + flush Tao Blue bar
    fs = _solve_wordmark_fs(132.0)
    bar_h = 4.5
    bar_gap = 6.0
    _, probe = boostao_wordmark_bar(
        cx=W * 0.5,
        baseline_y=0.0,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    block_mid = 0.5 * (probe["top"] + probe["bottom"])
    baseline_y = (H * 0.5) - block_mid
    word_bar, _ = boostao_wordmark_bar(
        cx=W * 0.5,
        baseline_y=baseline_y,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )

    svg = svg_wrap(w_in, h_in, "\n".join([bg, weft_group, word_bar, inner_stitch, merrow]), defs=defs)
    return (w_in, h_in, "cuff_back_center", svg)


# ---------------------------------------------------------------------------
# Option Builders (26–33)
# ---------------------------------------------------------------------------


def art_26_signal_dark_tao_tab_back_bar(variant: str = "dark") -> dict:
    """Option 26 — Signal Dark Tao Tab + Back Boostao Bar (Nic's #1 vote)."""
    front_svg = _signal_dark_tao_tab_svg(
        clip_id="tab-26-front-clip",
        w_in=1.05,
        h_in=1.05,
        body_fill=CHARCOAL,
        tao_size=49.5,
    )
    return {
        "front": (1.05, 1.05, "cuff_edge_left", front_svg),
        "back": _back_embroidery_boostao_bar(2.65, 0.75, target_ink_w=168.0),
    }


def art_27_signal_dark_tao_tab_back_label(variant: str = "dark") -> dict:
    """Option 27 — Signal Dark Tao Tab + Back Woven Label (100% étiquette Bruno + Nic hybrid)."""
    front_svg = _signal_dark_tao_tab_svg(
        clip_id="tab-27-front-clip",
        w_in=1.05,
        h_in=1.05,
        body_fill=CHARCOAL,
        tao_size=49.5,
    )
    return {
        "front": (1.05, 1.05, "cuff_edge_left", front_svg),
        "back": _back_woven_label_noir(clip_id="lbl-27-back-clip", w_in=2.65, h_in=0.92),
    }


def art_28_navy_dark_tao_tab_back_tab(variant: str = "dark") -> dict:
    """Option 28 — Navy Dark Tao Tab + Back Edge Tab (100% clamped edge labels front & back)."""
    front_svg = _signal_dark_tao_tab_svg(
        clip_id="tab-28-front-clip",
        w_in=1.05,
        h_in=1.05,
        body_fill=BLUEPRINT,
        tao_size=49.5,
    )

    bw, bh = 1.95, 0.74
    W, H = bw * 72.0, bh * 72.0  # 140.4 × 53.28 pt
    stripe_h = 5.6
    bottom_stripe = (
        f'<rect x="0" y="{H - stripe_h:.2f}" width="{W:.2f}" height="{stripe_h:.2f}" fill="{TAO_BLUE}"/>'
    )
    defs, base = _woven_tab_shell(
        clip_id="tab-28-back-clip",
        W=W,
        H=H,
        bg_col=BLUEPRINT,
        border_col="#1D4160",
        weft_col=WHITE,
        weft_opacity=0.055,
        selvedge_col="#4E789B",
        selvedge_opacity=0.35,
        stitch_col="#7FA4C2",
        stitch_y=4.6,
        stitch_w=1.10,
        stitch_dash="3.0 2.1",
        stitch_opacity=0.78,
        fold_highlight_col=WHITE,
        fold_highlight_opacity=0.16,
        extra_clipped_bg=bottom_stripe,
    )

    fs = _solve_wordmark_fs(W - 28.0)
    m = measure_wordmark("Boostao", fs)
    ink_mid_x = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = W * 0.5 - ink_mid_x
    content_top = 8.0
    content_bot = H - stripe_h - 1.2
    baseline_y = 0.5 * (content_top + content_bot) + 0.43 * m["cap_h"]
    word = boostao_wordmark(text_x, baseline_y, fs, CREAM, m["letter_spacing"], anchor="start")
    back_svg = svg_wrap(bw, bh, f"{base}\n{word}", defs=defs)

    return {
        "front": (1.05, 1.05, "cuff_edge_left", front_svg),
        "back": (bw, bh, "cuff_edge_center", back_svg),
    }


def art_29_signal_dark_tao_tab_solo(variant: str = "dark") -> dict:
    """Option 29 — Signal Dark Tao Tab (Blue Eyes · Solo): pure fixed #22 with clean back."""
    front_svg = _signal_dark_tao_tab_svg(
        clip_id="tab-29-front-clip",
        w_in=1.05,
        h_in=1.05,
        body_fill=CHARCOAL,
        tao_size=49.5,
    )
    return {
        "front": (1.05, 1.05, "cuff_edge_left", front_svg),
        "back": None,
    }


def art_30_signal_dark_tao_bold_back_clean(variant: str = "dark") -> dict:
    """Option 30 — Bold Dark Tao Tab + Clean Back Boostao: 1.22" bold tab + clean back wordmark."""
    front_svg = _signal_dark_tao_tab_svg(
        clip_id="tab-30-front-clip",
        w_in=1.22,
        h_in=1.22,
        body_fill=CHARCOAL,
        tao_size=58.5,
    )
    return {
        "front": (1.22, 1.22, "cuff_edge_left", front_svg),
        "back": _back_embroidery_boostao_clean(2.55, 0.65, target_ink_w=162.0),
    }


def art_31_cream_dark_tao_tab_back_bar(variant: str = "dark") -> dict:
    """Option 31 — Cream Dark Tao Tab + Back Boostao Bar: high-contrast Cream tab + Dark Tao blue eyes."""
    w_in, h_in = 1.05, 1.05
    W, H = w_in * 72.0, h_in * 72.0
    defs, base = _woven_tab_shell(
        clip_id="tab-31-front-clip",
        W=W,
        H=H,
        bg_col=CREAM,
        border_col="#262E38",
        weft_col="#9A9182",
        weft_opacity=0.11,
        selvedge_col=CHARCOAL,
        selvedge_opacity=0.28,
        stitch_col=CHARCOAL,
        stitch_y=5.2,
        stitch_w=1.15,
        stitch_dash="2.8 2.0",
        stitch_opacity=0.72,
        fold_highlight_col=WHITE,
        fold_highlight_opacity=0.45,
    )
    tao_cy = 0.5 * (8.2 + (H - 4.4))
    tao = _tao_centered(W * 0.5, tao_cy, size=49.5, body_fill=CHARCOAL, glasses_stroke=TAO_BLUE)
    front_svg = svg_wrap(w_in, h_in, f"{base}\n{tao}", defs=defs)

    return {
        "front": (w_in, h_in, "cuff_edge_left", front_svg),
        "back": _back_embroidery_boostao_bar(2.65, 0.75, target_ink_w=168.0),
    }


def art_32_noir_tao_tab_back_label(variant: str = "dark") -> dict:
    """Option 32 — Noir Tao Clip Tab (#20) + Back Label: matte Noir tab (Tao Blue Tao) + back woven label."""
    w_in, h_in = 1.05, 1.05
    W, H = w_in * 72.0, h_in * 72.0
    trim_h = 2.5
    trim_svg = (
        f'<rect x="0" y="7.60" width="{W:.2f}" height="{trim_h:.2f}" fill="{TAO_BLUE}"/>'
        f'<rect x="0" y="{H - 6.80:.2f}" width="{W:.2f}" height="{trim_h:.2f}" fill="{TAO_BLUE}"/>'
    )
    defs, base = _woven_tab_shell(
        clip_id="tab-32-front-clip",
        W=W,
        H=H,
        bg_col=CHARCOAL,
        border_col="#2D3138",
        weft_col=WHITE,
        weft_opacity=0.055,
        selvedge_col="#4E5661",
        selvedge_opacity=0.35,
        stitch_col="#6D7682",
        stitch_y=4.4,
        stitch_w=1.10,
        stitch_dash="2.8 2.0",
        stitch_opacity=0.80,
        fold_highlight_col=WHITE,
        fold_highlight_opacity=0.12,
        extra_clipped_bg=trim_svg,
    )
    tao_cy = 0.5 * (10.1 + (H - 6.8))
    tao = _tao_centered(W * 0.5, tao_cy, size=46.5, body_fill=TAO_BLUE, glasses_stroke=WHITE)
    front_svg = svg_wrap(w_in, h_in, f"{base}\n{tao}", defs=defs)

    return {
        "front": (w_in, h_in, "cuff_edge_left", front_svg),
        "back": _back_woven_label_noir(clip_id="lbl-32-back-clip", w_in=2.65, h_in=0.92),
    }


def art_33_framed_signal_dark_tao_dual_tabs(variant: str = "dark") -> dict:
    """Option 33 — Framed Signal Dark Tao + Back Noir Tab: Noir-bordered Signal tab + back Noir edge tab."""
    fw, fh = 1.10, 1.12
    FW, FH = fw * 72.0, fh * 72.0  # 79.2 × 80.64 pt
    defs_f, base_f = _woven_tab_shell(
        clip_id="tab-33-front-clip",
        W=FW,
        H=FH,
        bg_col=TAO_BLUE,
        border_col=CHARCOAL,
        weft_col=TAO_PALE,
        weft_opacity=0.16,
        selvedge_col=CHARCOAL,
        selvedge_opacity=0.35,
        stitch_col=CHARCOAL,
        stitch_y=6.8,
        stitch_w=1.15,
        stitch_dash="2.8 2.0",
        stitch_opacity=0.82,
        fold_highlight_col=WHITE,
        fold_highlight_opacity=0.18,
        border_w=3.2,
    )
    tao_cy = 0.5 * (10.2 + (FH - 6.0))
    tao = _tao_centered(FW * 0.5, tao_cy, size=49.0, body_fill=CHARCOAL, glasses_stroke=TAO_BLUE)
    front_svg = svg_wrap(fw, fh, f"{base_f}\n{tao}", defs=defs_f)

    bw, bh = 1.85, 0.70
    BW, BH = bw * 72.0, bh * 72.0  # 133.2 × 50.4 pt
    defs_b, base_b = _woven_tab_shell(
        clip_id="tab-33-back-clip",
        W=BW,
        H=BH,
        bg_col=CHARCOAL,
        border_col="#2D3138",
        weft_col=WHITE,
        weft_opacity=0.055,
        selvedge_col="#4E5661",
        selvedge_opacity=0.35,
        stitch_col=TAO_BLUE,
        stitch_y=4.8,
        stitch_w=1.35,
        stitch_dash="3.2 2.1",
        stitch_opacity=0.95,
        fold_highlight_col=WHITE,
        fold_highlight_opacity=0.12,
    )
    fs = _solve_wordmark_fs(BW - 26.0)
    m = measure_wordmark("Boostao", fs)
    ink_mid_x = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = BW * 0.5 - ink_mid_x
    content_top = 8.4
    content_bot = BH - 4.0
    baseline_y = 0.5 * (content_top + content_bot) + 0.43 * m["cap_h"]
    word = boostao_wordmark(text_x, baseline_y, fs, CREAM, m["letter_spacing"], anchor="start")
    back_svg = svg_wrap(bw, bh, f"{base_b}\n{word}", defs=defs_b)

    return {
        "front": (fw, fh, "cuff_edge_left", front_svg),
        "back": (bw, bh, "cuff_edge_center", back_svg),
    }


# ---------------------------------------------------------------------------
# Batch 2 Track A Manifest Contract (Options 26–33)
# ---------------------------------------------------------------------------

OPTIONS: list[dict] = [
    {
        "num": "26",
        "slug": "26-signal-dark-tao-tab-back-bar",
        "name": "Signal Dark Tao Tab + Back Boostao Bar",
        "sub": "Nic's #1 vote · 1.05\" Signal Blue tab (Dark Tao · blue eyes) + back Boostao bar embroidery",
        "batch": 2,
        "subtrack": "darktao_tabs",
        "category": "clip_tab",
        "category_label": "Dark Tao Clip Tab",
        "method": "clip_tab",
        "back_method": "embroidery",
        "method_label": "Clip Tab + Back Embroidery",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Signal Tao Blue", TAO_BLUE),
            ("Dark Charcoal Tao", CHARCOAL),
            ("Sunlit Cream Thread", CREAM),
        ],
        "desc": (
            "Nic's exact #1 team vote combining fixed Option 22 and Option 10: a razor-sharp "
            "1.05\" × 1.05\" Signal Blue woven fold-over clip tab clamped on the left cuff edge "
            "carrying Dark Charcoal Tao with electric Tao Blue glasses, paired with a 2.65\" × 0.75\" "
            "Sunlit Cream Boostao wordmark + optically flush Tao Blue bar embroidered on the back cuff."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 26 (Signal Dark Tao Tab + Back Boostao Bar).\n"
            "Décoration: Étiquette tissée repliée (clip tab) à l'avant + broderie directe à l'arrière — montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.05\" × 1.05\"): Étiquette tissée fond Bleu Tao (#11AEED), logo Dark Tao Charbon mat (#121110) avec lunettes Bleu Tao (#11AEED).\n"
            "• Revers arrière centré (2.65\" × 0.75\"): Broderie directe mot-symbole Boostao (Outfit ExtraBold, Crème #F2EFE9) + barre alignée Bleu Tao (#11AEED).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 26-signal-dark-tao-tab-back-bar-front.pdf et 26-signal-dark-tao-tab-back-bar-back.pdf."
        ),
        "builder": art_26_signal_dark_tao_tab_back_bar,
    },
    {
        "num": "27",
        "slug": "27-signal-dark-tao-tab-back-label",
        "name": "Signal Dark Tao Tab + Back Woven Label",
        "sub": "100% étiquette hybrid · Signal Blue Dark Tao front tab + matte Noir woven back label",
        "batch": 2,
        "subtrack": "darktao_tabs",
        "category": "clip_tab",
        "category_label": "Dark Tao Clip Tab",
        "method": "clip_tab",
        "back_method": "patch",
        "method_label": "Clip Tab + Back Woven Label",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Signal Tao Blue", TAO_BLUE),
            ("Matte Charcoal", CHARCOAL),
            ("Sunlit Cream", CREAM),
        ],
        "desc": (
            "The zero-distortion 100% woven-label hybrid blending Bruno's étiquette preference with "
            "Nic's Dark Tao vote: 1.05\" × 1.05\" Signal Blue fold-over edge clip tab (Dark Charcoal "
            "Tao with Tao Blue eyes) on the front cuff paired with a sewn 2.65\" × 0.92\" matte Noir "
            "woven rectangular back label featuring subtle Cream merrow edging, Cream Boostao, and a flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 27 (Signal Dark Tao Tab + Back Woven Label).\n"
            "Décoration: 100% étiquettes tissées (clip tab avant + étiquette tissée cousue arrière, aucune broderie directe sur tricot) — montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.05\" × 1.05\"): Étiquette tissée repliée Bleu Tao (#11AEED), Dark Tao Charbon mat (#121110) + lunettes Bleu Tao (#11AEED).\n"
            "• Revers arrière centré (2.65\" × 0.92\"): Étiquette tissée rectangulaire Charbon mat (#121110), fine bordure surjetée Crème (#F2EFE9), Boostao Crème + barre Bleu Tao (#11AEED).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 27-signal-dark-tao-tab-back-label-front.pdf et 27-signal-dark-tao-tab-back-label-back.pdf."
        ),
        "builder": art_27_signal_dark_tao_tab_back_label,
    },
    {
        "num": "28",
        "slug": "28-navy-dark-tao-tab-back-tab",
        "name": "Navy Dark Tao Tab + Back Edge Tab",
        "sub": "100% clamped cuff edge · Blueprint Navy Dark Tao front tab + Navy Boostao back edge tab",
        "batch": 2,
        "subtrack": "darktao_tabs",
        "category": "clip_tab",
        "category_label": "Dark Tao Clip Tab",
        "method": "clip_tab",
        "back_method": "clip_tab",
        "method_label": "Dual Edge Clip Tabs",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Signal Tao Blue", TAO_BLUE),
            ("Blueprint Navy", BLUEPRINT),
            ("Sunlit Cream", CREAM),
        ],
        "desc": (
            "100% clamped woven edge hardware front and back so the chunky ribbed knit stays untouched: "
            "1.05\" × 1.05\" Signal Blue front clip tab carrying Blueprint Navy Dark Tao with electric "
            "Tao Blue eyes, matched on the back cuff rim by a 1.95\" × 0.74\" Blueprint Navy horizontal "
            "fold-over edge tab with Cream Boostao and a crisp Tao Blue bottom trim."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 28 (Navy Dark Tao Tab + Back Edge Tab).\n"
            "Décoration: Double étiquette tissée repliée (clip tabs avant et arrière cousues sur le bord inférieur du revers) — montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.05\" × 1.05\"): Étiquette tissée Bleu Tao (#11AEED), Dark Tao Bleu Nuit (#092338) + lunettes Bleu Tao (#11AEED).\n"
            "• Bord inférieur revers arrière centré (1.95\" × 0.74\"): Étiquette tissée horizontale Bleu Nuit (#092338), Boostao Crème (#F2EFE9) + bande inférieure Bleu Tao (#11AEED).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 28-navy-dark-tao-tab-back-tab-front.pdf et 28-navy-dark-tao-tab-back-tab-back.pdf."
        ),
        "builder": art_28_navy_dark_tao_tab_back_tab,
    },
    {
        "num": "29",
        "slug": "29-signal-dark-tao-tab-solo",
        "name": "Signal Dark Tao Tab (Blue Eyes · Solo)",
        "sub": "Pure fixed #22 · 1.05\" Signal Blue fold-over tab with Dark Tao blue eyes, clean back",
        "batch": 2,
        "subtrack": "darktao_tabs",
        "category": "clip_tab",
        "category_label": "Dark Tao Clip Tab",
        "method": "clip_tab",
        "method_label": "Woven Clip Tab · Cuff Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Signal Tao Blue", TAO_BLUE),
            ("Dark Charcoal Tao", CHARCOAL),
        ],
        "desc": (
            "The pure single-placement fix to Option 22 requested by the team: a single 1.05\" × 1.05\" "
            "Signal Blue woven fold-over clip tab clamped cleanly onto the left cuff edge carrying "
            "Dark Charcoal Tao with electric Tao Blue eyes, keeping the back cuff completely clean."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 29 (Signal Dark Tao Tab — Blue Eyes Solo).\n"
            "Décoration: Étiquette tissée repliée unique (clip tab) cousue sur le bord inférieur du revers avant (dos vierge) — montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.05\" × 1.05\"): Fond tissé Bleu Tao (#11AEED), logo Dark Tao Charbon mat (#121110) avec lunettes Bleu Tao (#11AEED).\n"
            "Fichier PDF vectoriel (polices vectorisées): 29-signal-dark-tao-tab-solo-front.pdf."
        ),
        "builder": art_29_signal_dark_tao_tab_solo,
    },
    {
        "num": "30",
        "slug": "30-signal-dark-tao-bold-back-clean",
        "name": "Bold Dark Tao Tab + Clean Back Boostao",
        "sub": "1.22\" bold Signal Blue Dark Tao front tab + clean 2.55\" Cream Boostao back embroidery",
        "batch": 2,
        "subtrack": "darktao_tabs",
        "category": "clip_tab",
        "category_label": "Dark Tao Clip Tab",
        "method": "clip_tab",
        "back_method": "embroidery",
        "method_label": "Bold Clip Tab + Back Embroidery",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Signal Tao Blue", TAO_BLUE),
            ("Dark Charcoal Tao", CHARCOAL),
            ("Sunlit Cream Thread", CREAM),
        ],
        "desc": (
            "Upsized presence with minimal typographic restraint: a slightly bolder 1.22\" × 1.22\" "
            "Signal Blue woven fold-over tab displaying Dark Charcoal Tao with electric Tao Blue eyes "
            "on the front edge, balanced on the back cuff by a pure single-thread 2.55\" × 0.65\" "
            "Sunlit Cream Boostao wordmark (no bar)."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 30 (Bold Dark Tao Tab + Clean Back Boostao).\n"
            "Décoration: Étiquette tissée repliée grand format à l'avant + broderie directe 1 fil à l'arrière — montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.22\" × 1.22\"): Étiquette tissée Bleu Tao (#11AEED), Dark Tao Charbon mat (#121110) + lunettes Bleu Tao (#11AEED).\n"
            "• Revers arrière centré (2.55\" × 0.65\"): Broderie directe pure Boostao (Outfit ExtraBold, Crème #F2EFE9, sans barre).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 30-signal-dark-tao-bold-back-clean-front.pdf et 30-signal-dark-tao-bold-back-clean-back.pdf."
        ),
        "builder": art_30_signal_dark_tao_bold_back_clean,
    },
    {
        "num": "31",
        "slug": "31-cream-dark-tao-tab-back-bar",
        "name": "Cream Dark Tao Tab + Back Boostao Bar",
        "sub": "1.05\" Sunlit Cream tab (Dark Tao · electric blue eyes) + back Boostao bar embroidery",
        "batch": 2,
        "subtrack": "darktao_tabs",
        "category": "clip_tab",
        "category_label": "Dark Tao Clip Tab",
        "method": "clip_tab",
        "back_method": "embroidery",
        "method_label": "Cream Clip Tab + Back Embroidery",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Sunlit Cream Ground", CREAM),
            ("Dark Charcoal Tao", CHARCOAL),
            ("Tao Blue Eyes & Bar", TAO_BLUE),
        ],
        "desc": (
            "Editorial high-contrast take on C'est Beau's pale clip tab: a 1.05\" × 1.05\" Sunlit Cream "
            "woven fold-over edge tag carrying Dark Charcoal Tao with electric Tao Blue eyes that pop "
            "vividly against warm cream, paired with a 2.65\" × 0.75\" Cream Boostao + Tao Blue bar "
            "embroidered on the back center cuff."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 31 (Cream Dark Tao Tab + Back Boostao Bar).\n"
            "Décoration: Étiquette tissée repliée Crème à l'avant + broderie directe à l'arrière — montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.05\" × 1.05\"): Étiquette tissée Crème (#F2EFE9), Dark Tao Charbon mat (#121110) + lunettes Bleu Tao (#11AEED).\n"
            "• Revers arrière centré (2.65\" × 0.75\"): Broderie directe Boostao Crème (#F2EFE9) + barre alignée Bleu Tao (#11AEED).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 31-cream-dark-tao-tab-back-bar-front.pdf et 31-cream-dark-tao-tab-back-bar-back.pdf."
        ),
        "builder": art_31_cream_dark_tao_tab_back_bar,
    },
    {
        "num": "32",
        "slug": "32-noir-tao-tab-back-label",
        "name": "Noir Tao Clip Tab (#20) + Back Label",
        "sub": "Evolution of #20 · 1.05\" matte Noir tab (Tao Blue Tao) + matching matte Noir back woven label",
        "batch": 2,
        "subtrack": "darktao_tabs",
        "category": "clip_tab",
        "category_label": "Dark Tao Clip Tab",
        "method": "clip_tab",
        "back_method": "patch",
        "method_label": "Noir Clip Tab + Back Woven Label",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Matte Charcoal Ground", CHARCOAL),
            ("Tao Blue", TAO_BLUE),
            ("Sunlit Cream", CREAM),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Direct dual-sided evolution of Nic's liked Option 20: the stealth 1.05\" × 1.05\" matte "
            "Noir woven fold-over clip tab with electric Tao Blue mascot (White glasses) and subtle "
            "Tao Blue jacquard edge trim, completed on the back cuff by a matching 2.65\" × 0.92\" "
            "matte Noir woven label with Cream Boostao and a flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 32 (Noir Tao Clip Tab #20 + Back Label).\n"
            "Décoration: 100% étiquettes tissées Noir mat (clip tab avant + étiquette tissée cousue arrière) — montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.05\" × 1.05\"): Étiquette tissée Charbon mat (#121110), bandes Bleu Tao (#11AEED), logo Tao Bleu Tao + lunettes Blanc (#FFFFFF).\n"
            "• Revers arrière centré (2.65\" × 0.92\"): Étiquette tissée rectangulaire Charbon mat (#121110), bordure Crème (#F2EFE9), Boostao Crème + barre Bleu Tao (#11AEED).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 32-noir-tao-tab-back-label-front.pdf et 32-noir-tao-tab-back-label-back.pdf."
        ),
        "builder": art_32_noir_tao_tab_back_label,
    },
    {
        "num": "33",
        "slug": "33-framed-signal-dark-tao-dual-tabs",
        "name": "Framed Signal Dark Tao + Back Noir Tab",
        "sub": "1.10\" × 1.12\" Noir-framed Signal Blue Dark Tao tab + 1.85\" matte Noir back edge tab",
        "batch": 2,
        "subtrack": "darktao_tabs",
        "category": "clip_tab",
        "category_label": "Dark Tao Clip Tab",
        "method": "clip_tab",
        "back_method": "clip_tab",
        "method_label": "Framed Clip Tab + Back Noir Tab",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Signal Tao Blue", TAO_BLUE),
            ("Matte Charcoal Frame", CHARCOAL),
            ("Sunlit Cream", CREAM),
        ],
        "desc": (
            "Architectural dual-tab hardware with extra crisp edge definition: a 1.10\" × 1.12\" Signal "
            "Blue clip tab framed by a matte Noir woven border carrying Dark Charcoal Tao with electric "
            "Tao Blue eyes, paired on the back cuff edge with a sleek 1.85\" × 0.70\" matte Noir "
            "horizontal fold-over tab featuring Cream Boostao and a signature Tao Blue top stitch."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 33 (Framed Signal Dark Tao + Back Noir Tab).\n"
            "Décoration: Double étiquette tissée repliée (clip tabs avant et arrière cousues sur le bord inférieur du revers) — montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.10\" × 1.12\"): Étiquette tissée Bleu Tao (#11AEED) encadrée Charbon mat (#121110), Dark Tao Charbon mat + lunettes Bleu Tao (#11AEED).\n"
            "• Bord inférieur revers arrière centré (1.85\" × 0.70\"): Étiquette tissée horizontale Charbon mat (#121110), Boostao Crème (#F2EFE9) + couture supérieure Bleu Tao (#11AEED).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 33-framed-signal-dark-tao-dual-tabs-front.pdf et 33-framed-signal-dark-tao-dual-tabs-back.pdf."
        ),
        "builder": art_33_framed_signal_dark_tao_dual_tabs,
    },
]

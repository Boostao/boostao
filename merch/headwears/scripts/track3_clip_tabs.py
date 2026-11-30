#!/usr/bin/env python3
"""
Boostao Headwears — Track 3: Fold-Over Woven Clip Tabs (Options 20–25).

Six tactile woven fold-over clip tab designs clamped onto the bottom cuff edge
of stocked C'est Beau Corpo 2026 ribbed cuffed tuques (25 Noir #161719 +
25 Charbon #42464B duo, 100% identical setup), directly inspired by C'est Beau
Catalog p. 22's vertical edge tab and square woven clip tab:
  • 20 — Tao Square Clip Tab (Noir)     (1.05" × 1.05", Matte Charcoal + Tao Blue trim + Tao)
  • 21 — Tao Square Clip Tab (Cream)    (1.05" × 1.05", Sunlit Cream + dark trim + Tao)
  • 22 — Tao Signal Blue Clip Tab       (1.05" × 1.05", Electric Tao Blue + Blueprint Navy Tao)
  • 23 — Boostao Vertical Edge Tab      (0.78" × 1.65", Matte Charcoal + +90° Boostao + Tao Blue bar)
  • 24 — Boostao Horizontal Cuff Tab    (1.95" × 0.78", Blueprint Navy + Boostao + Tao Blue stripe)
  • 25 — Glider Micro Clip Tab          (1.10" × 1.00", Matte Charcoal + 1-fold Glider + blue stitch)

Strict brand & production invariants:
  - Pure brand marks ONLY — ZERO slogans, ZERO taglines, ZERO "Think. Build. Launch.".
  - Brand wordmark ALWAYS capital-B `Boostao` in official `Outfit` (`Outfit-ExtraBold`).
  - Vertical `Boostao` (Option 23) reads TOP-TO-BOTTOM (`rotate(90)`), never `-90°`.
  - Official unmodified 24×24 `tao_filled` from `merch/apparels/scripts/primitives.py`.
  - Paper planes strictly use `show_keel=False` (clean 1-fold interior stroke).
  - Every clip tab includes crisp woven damask fabric ground, stitched top hem line,
    and micro woven selvedge/fold edge detail so it reads unmistakably as a clamped
    woven fold-over cuff label.
"""
from __future__ import annotations

import math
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
    measure_wordmark,
    paper_plane_outline,
    svg_wrap,
    tao_filled,
)

# ---------------------------------------------------------------------------
# Headwear Blank Metadata (C'est Beau Corpo 2026 Ribbed Cuffed Tuque Duo)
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

# ---------------------------------------------------------------------------
# Woven Fold-Over Clip Tab & Optical Geometry Helpers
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
    stitch_y: float = 5.4,
    stitch_w: float = 1.15,
    stitch_dash: str = "3.0 2.0",
    stitch_opacity: float = 0.85,
    fold_highlight_col: str = WHITE,
    fold_highlight_opacity: float = 0.14,
    extra_clipped_bg: str = "",
) -> tuple[str, str]:
    """Construct tactile woven damask ground, micro selvedge edge, bottom fold crease, and top stitch.

    Returns (defs_svg, base_layers_svg).
    """
    pad = 0.65
    tw = W - 2 * pad
    th = H - 2 * pad
    outer_d = _tab_outline_path(pad, pad, tw, th, r_top=2.6, r_bot=1.4)

    defs = f'<clipPath id="{clip_id}"><path d="{outer_d}"/></clipPath>'

    # High-density woven damask horizontal weft micro-ribs (reads as woven satin/twill ribbon, not grid)
    weft_lines: list[str] = []
    y_cur = 1.4
    step_y = 1.65
    while y_cur < H - 1.0:
        weft_lines.append(
            f'<line x1="0" y1="{y_cur:.2f}" x2="{W:.2f}" y2="{y_cur:.2f}" '
            f'stroke="{weft_col}" stroke-width="0.45" opacity="{weft_opacity:.3f}"/>'
        )
        y_cur += step_y

    # Subtle woven side selvedge bands (left & right woven lock-edges)
    selvedge_sides = (
        f'<line x1="{pad + 1.85:.2f}" y1="{pad + 2.2:.2f}" '
        f'x2="{pad + 1.85:.2f}" y2="{H - pad - 2.2:.2f}" '
        f'stroke="{selvedge_col}" stroke-width="0.70" opacity="{selvedge_opacity:.3f}"/>'
        f'<line x1="{W - pad - 1.85:.2f}" y1="{pad + 2.2:.2f}" '
        f'x2="{W - pad - 1.85:.2f}" y2="{H - pad - 2.2:.2f}" '
        f'stroke="{selvedge_col}" stroke-width="0.70" opacity="{selvedge_opacity:.3f}"/>'
    )

    # Crisp bottom fold-over crease highlight/shadow band where the woven label wraps the cuff edge
    fold_band = (
        f'<rect x="0" y="{H - 3.2:.2f}" width="{W:.2f}" height="1.25" '
        f'fill="{fold_highlight_col}" opacity="{fold_highlight_opacity:.3f}"/>'
        f'<rect x="0" y="{H - 1.95:.2f}" width="{W:.2f}" height="1.95" '
        f'fill="#000000" opacity="0.22"/>'
    )

    # Single crisp top stitched hem line anchoring the fold-over label onto the ribbed knit cuff
    stitch_margin = 4.6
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
            f'<path d="{outer_d}" fill="none" stroke="{border_col}" stroke-width="1.15"/>',
        ]
    )
    return defs, layers


def _tao_centered(
    cx: float,
    cy: float,
    size: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = WHITE,
) -> str:
    """Place official unmodified 24×24 Tao mark so its exact optical bbox centers on (cx, cy)."""
    s = size / 24.0
    # Official visual bounds inside 24×24: x=[2.62..21.38] (mid 12.00), y=[2.40..21.55] (mid 11.975)
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _solve_wordmark_fs(target_ink_w: float) -> float:
    """Solve exact Outfit-ExtraBold font_size so capital-B 'Boostao' optical ink width == target_ink_w."""
    m100 = measure_wordmark("Boostao", 100.0)
    return round(100.0 * (target_ink_w / m100["ink_w"]), 2)


def _centered_glider_outline(
    cx: float,
    cy: float,
    scale: float,
    angle_deg: float,
    main_col: str,
    accent_col: str,
    stroke_w: float = 1.95,
) -> str:
    """Place 1-fold origami paper glider (show_keel=False) with its rotated visual bbox centered at (cx, cy)."""
    pts = [(-16.0, -9.5), (20.0, 0.0), (-11.5, 10.5), (-7.5, 1.5)]
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    rot_pts = [
        ((px * ca - py * sa) * scale, (px * sa + py * ca) * scale)
        for px, py in pts
    ]
    xs = [p[0] for p in rot_pts]
    ys = [p[1] for p in rot_pts]
    mid_x = 0.5 * (min(xs) + max(xs))
    mid_y = 0.5 * (min(ys) + max(ys))
    return paper_plane_outline(
        cx=cx - mid_x,
        cy=cy - mid_y,
        scale=scale,
        angle_deg=angle_deg,
        main_col=main_col,
        accent_col=accent_col,
        stroke_w=stroke_w,
        show_keel=False,
    )


# ---------------------------------------------------------------------------
# Option Builders (20–25)
# ---------------------------------------------------------------------------


def art_20_tao_clip_tab_dark(variant: str = "dark") -> dict:
    """Option 20 — Tao Square Clip Tab (Noir): 1.05" × 1.05" matte charcoal woven fold-over tag."""
    w_in, h_in = 1.05, 1.05
    W, H = w_in * 72.0, h_in * 72.0

    # Subtle Tao Blue top & bottom woven trim stripes clipped cleanly to the woven tab edge
    trim_h = 2.5
    trim_svg = (
        f'<rect x="0" y="7.60" width="{W:.2f}" height="{trim_h:.2f}" fill="{TAO_BLUE}"/>'
        f'<rect x="0" y="{H - 6.80:.2f}" width="{W:.2f}" height="{trim_h:.2f}" fill="{TAO_BLUE}"/>'
    )

    defs, base = _woven_tab_shell(
        clip_id="tab-20-clip",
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

    # Clear band between top blue trim (y=10.1) and bottom blue trim (y=68.8) -> mid = 39.45
    tao_cy = 0.5 * (10.1 + (H - 6.8))
    tao = _tao_centered(W * 0.5, tao_cy, size=46.5, body_fill=TAO_BLUE, glasses_stroke=WHITE)
    svg = svg_wrap(w_in, h_in, f"{base}\n{tao}", defs=defs)
    return {"front": (w_in, h_in, "cuff_edge_left", svg), "back": None}


def art_21_tao_clip_tab_cream(variant: str = "dark") -> dict:
    """Option 21 — Tao Square Clip Tab (Cream): 1.05" × 1.05" Sunlit Cream woven fold-over tag."""
    w_in, h_in = 1.05, 1.05
    W, H = w_in * 72.0, h_in * 72.0

    # Subtle dark woven inset trim frame along left/right/bottom for crisp C'est Beau p.22 woven polish
    defs, base = _woven_tab_shell(
        clip_id="tab-21-clip",
        W=W,
        H=H,
        bg_col=CREAM,
        border_col="#262E38",
        weft_col="#9A9182",
        weft_opacity=0.11,
        selvedge_col=BLUEPRINT,
        selvedge_opacity=0.32,
        stitch_col=BLUEPRINT,
        stitch_y=5.2,
        stitch_w=1.15,
        stitch_dash="2.8 2.0",
        stitch_opacity=0.72,
        fold_highlight_col=WHITE,
        fold_highlight_opacity=0.45,
    )

    # Clear band below top stitch (y=8.2) to bottom selvedge (y=71.2) -> mid = 39.7
    tao_cy = 0.5 * (8.2 + (H - 4.4))
    tao = _tao_centered(W * 0.5, tao_cy, size=49.5, body_fill=TAO_BLUE, glasses_stroke=WHITE)
    svg = svg_wrap(w_in, h_in, f"{base}\n{tao}", defs=defs)
    return {"front": (w_in, h_in, "cuff_edge_left", svg), "back": None}


def art_22_tao_clip_tab_signal(variant: str = "dark") -> dict:
    """Option 22 — Tao Signal Blue Clip Tab: 1.05" × 1.05" electric Tao Blue tab + Blueprint Navy Tao."""
    w_in, h_in = 1.05, 1.05
    W, H = w_in * 72.0, h_in * 72.0

    defs, base = _woven_tab_shell(
        clip_id="tab-22-clip",
        W=W,
        H=H,
        bg_col=TAO_BLUE,
        border_col=TAO_DEEP,
        weft_col=TAO_PALE,
        weft_opacity=0.16,
        selvedge_col=BLUEPRINT,
        selvedge_opacity=0.30,
        stitch_col=BLUEPRINT,
        stitch_y=5.2,
        stitch_w=1.15,
        stitch_dash="2.8 2.0",
        stitch_opacity=0.78,
        fold_highlight_col=WHITE,
        fold_highlight_opacity=0.22,
    )

    # Official Tao in Blueprint Navy (#092338) + White glasses for razor-sharp contrast on #11AEED
    tao_cy = 0.5 * (8.2 + (H - 4.4))
    tao = _tao_centered(W * 0.5, tao_cy, size=49.5, body_fill=BLUEPRINT, glasses_stroke=WHITE)
    svg = svg_wrap(w_in, h_in, f"{base}\n{tao}", defs=defs)
    return {"front": (w_in, h_in, "cuff_edge_left", svg), "back": None}


def art_23_boostao_vertical_edge_tab(variant: str = "dark") -> dict:
    """Option 23 — Boostao Vertical Edge Tab: 0.78" × 1.65" slim matte charcoal vertical fold-over tab."""
    w_in, h_in = 0.78, 1.65
    W, H = w_in * 72.0, h_in * 72.0

    defs, base = _woven_tab_shell(
        clip_id="tab-23-clip",
        W=W,
        H=H,
        bg_col=CHARCOAL,
        border_col="#2D3138",
        weft_col=WHITE,
        weft_opacity=0.055,
        selvedge_col="#4E5661",
        selvedge_opacity=0.35,
        stitch_col="#6D7682",
        stitch_y=5.2,
        stitch_w=1.10,
        stitch_dash="2.6 1.9",
        stitch_opacity=0.82,
        fold_highlight_col=WHITE,
        fold_highlight_opacity=0.12,
    )

    # Vertical span below top stitched hem (y=14.6) to bottom woven margin (y=109.4)
    y_top = 14.6
    y_bot = H - 9.4
    target_h = y_bot - y_top  # ~94.8pt
    fs = _solve_wordmark_fs(target_h)
    m = measure_wordmark("Boostao", fs)

    # Under translate(tx, ty) rotate(90):
    #   - Baseline runs vertically along x = tx (left side of letters).
    #   - Cap tops extend rightward to x = tx + cap_h (x-height ~0.72*cap_h for visual optical centering).
    #   - Reads TOP-TO-BOTTOM ('B' at y_top, 'o' at y_bot).
    # Pair with a crisp parallel Tao Blue vertical edge bar to the left of the baseline.
    bar_w = 4.2
    bar_gap = 5.4
    optical_text_w = m["cap_h"] * 0.88
    total_w = bar_w + bar_gap + optical_text_w
    bar_x = (W - total_w) * 0.5
    baseline_x = bar_x + bar_w + bar_gap
    ty = y_top - m["ink_left_offset"]

    blue_bar = (
        f'<rect x="{bar_x:.2f}" y="{y_top:.2f}" width="{bar_w:.2f}" '
        f'height="{m["ink_w"]:.2f}" rx="{bar_w / 2:.2f}" fill="{TAO_BLUE}"/>'
    )
    vert_word = (
        f'<g transform="translate({baseline_x:.2f},{ty:.2f}) rotate(90)">'
        f'<text x="0" y="0" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{CREAM}">Boostao</text>'
        f"</g>"
    )

    svg = svg_wrap(w_in, h_in, f"{base}\n{blue_bar}\n{vert_word}", defs=defs)
    return {"front": (w_in, h_in, "cuff_edge_left", svg), "back": None}


def art_24_boostao_horizontal_edge_tab(variant: str = "dark") -> dict:
    """Option 24 — Boostao Horizontal Cuff Tab: 1.95" × 0.78" Blueprint Navy horizontal fold-over tab."""
    w_in, h_in = 1.95, 0.78
    W, H = w_in * 72.0, h_in * 72.0

    # Crisp Tao Blue woven bottom edge stripe flush along the folded bottom rim
    stripe_h = 6.2
    bottom_stripe = (
        f'<rect x="0" y="{H - stripe_h:.2f}" width="{W:.2f}" height="{stripe_h:.2f}" fill="{TAO_BLUE}"/>'
    )

    defs, base = _woven_tab_shell(
        clip_id="tab-24-clip",
        W=W,
        H=H,
        bg_col=BLUEPRINT,
        border_col="#1D4160",
        weft_col=WHITE,
        weft_opacity=0.055,
        selvedge_col="#4E789B",
        selvedge_opacity=0.35,
        stitch_col="#7FA4C2",
        stitch_y=4.8,
        stitch_w=1.10,
        stitch_dash="3.0 2.1",
        stitch_opacity=0.78,
        fold_highlight_col=WHITE,
        fold_highlight_opacity=0.16,
        extra_clipped_bg=bottom_stripe,
    )

    # Optically center capital-B Boostao horizontally & vertically between top stitch (y=8.5) and blue stripe (y=H-6.2)
    target_w = W - 28.0  # ~112.4pt optical width
    fs = _solve_wordmark_fs(target_w)
    m = measure_wordmark("Boostao", fs)
    ink_mid_x = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = W * 0.5 - ink_mid_x

    content_top = 8.4
    content_bot = H - stripe_h - 1.2
    content_mid_y = 0.5 * (content_top + content_bot)
    # Weight slightly upward for lowercase x-height optical balance between top stitch & blue edge stripe
    baseline_y = content_mid_y + 0.43 * m["cap_h"]

    word = boostao_wordmark(text_x, baseline_y, fs, CREAM, m["letter_spacing"], anchor="start")
    svg = svg_wrap(w_in, h_in, f"{base}\n{word}", defs=defs)
    return {"front": (w_in, h_in, "cuff_edge_left", svg), "back": None}


def art_25_glider_micro_clip_tab(variant: str = "dark") -> dict:
    """Option 25 — Glider Micro Clip Tab: 1.10" × 1.00" ultra-stealth matte charcoal woven tag."""
    w_in, h_in = 1.10, 1.00
    W, H = w_in * 72.0, h_in * 72.0

    defs, base = _woven_tab_shell(
        clip_id="tab-25-clip",
        W=W,
        H=H,
        bg_col=CHARCOAL,
        border_col="#2D3138",
        weft_col=WHITE,
        weft_opacity=0.055,
        selvedge_col="#4E5661",
        selvedge_opacity=0.35,
        stitch_col=TAO_BLUE,
        stitch_y=5.2,
        stitch_w=1.35,
        stitch_dash="3.2 2.1",
        stitch_opacity=0.95,
        fold_highlight_col=WHITE,
        fold_highlight_opacity=0.12,
    )

    # Centered 1-fold origami paper glider (show_keel=False), zero text
    glider_cy = 0.5 * (9.2 + (H - 4.6))
    glider = _centered_glider_outline(
        cx=W * 0.5,
        cy=glider_cy,
        scale=1.28,
        angle_deg=-22.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.05,
    )
    svg = svg_wrap(w_in, h_in, f"{base}\n{glider}", defs=defs)
    return {"front": (w_in, h_in, "cuff_edge_left", svg), "back": None}


# ---------------------------------------------------------------------------
# Track 3 Manifest Contract (Options 20–25)
# ---------------------------------------------------------------------------

OPTIONS: list[dict] = [
    {
        "num": "20",
        "slug": "20-tao-clip-tab-dark",
        "name": "Tao Square Clip Tab (Noir)",
        "sub": "1.05\" × 1.05\" matte charcoal woven fold-over edge tag · Tao Blue trim + raw Tao",
        "category": "clip_tab",
        "category_label": "Fold-Over Clip Tab",
        "method": "clip_tab",
        "method_label": "Woven Clip Tab · Cuff Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Matte Charcoal Ground", CHARCOAL),
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Stealth streetwear cuff hardware clamped directly onto the bottom ribbed edge: "
            "a 1.05\" × 1.05\" matte charcoal woven fold-over clip tab framed by top and bottom "
            "Tao Blue jacquard trim stripes and a crisp centered Tao mark — identical woven label "
            "setup across both Noir and Charbon tuques."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 20 (Tao Square Clip Tab — Noir).\n"
            "Décoration: Étiquette tissée repliée (clip tab) cousue sur le bord inférieur du revers (côté gauche du porteur), "
            "montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.05\" × 1.05\"): Fond tissé Charbon mat (#121110), bordures tissées Bleu Tao (#11AEED) "
            "haut/bas, logo Tao centré (Bleu Tao + lunettes Blanc #FFFFFF).\n"
            "Fichier PDF vectoriel (polices vectorisées): 20-tao-clip-tab-dark-front.pdf."
        ),
        "builder": art_20_tao_clip_tab_dark,
    },
    {
        "num": "21",
        "slug": "21-tao-clip-tab-cream",
        "name": "Tao Square Clip Tab (Cream)",
        "sub": "1.05\" × 1.05\" Sunlit Cream woven fold-over edge tag · C'est Beau p.22 inspired",
        "category": "clip_tab",
        "category_label": "Fold-Over Clip Tab",
        "method": "clip_tab",
        "method_label": "Woven Clip Tab · Cuff Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Sunlit Cream Ground", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
            ("Blueprint Navy Stitch", BLUEPRINT),
        ],
        "desc": (
            "Directly echoing C'est Beau Catalog p. 22's crisp pale square cuff clip tab: "
            "a 1.05\" × 1.05\" Sunlit Cream woven fold-over label with fine dark selvedge edging, "
            "navy top tack stitch, and centered official Tao in electric Tao Blue with crisp white "
            "glasses — effortless contrast against both Noir and Charbon ribs."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 21 (Tao Square Clip Tab — Cream).\n"
            "Décoration: Étiquette tissée repliée (clip tab) cousue sur le bord inférieur du revers (côté gauche du porteur), "
            "montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.05\" × 1.05\"): Fond tissé Crème (#F2EFE9), fine bordure et couture supérieure "
            "Bleu Nuit (#092338), logo Tao centré en Bleu Tao (#11AEED) + lunettes Blanc (#FFFFFF).\n"
            "Fichier PDF vectoriel (polices vectorisées): 21-tao-clip-tab-cream-front.pdf."
        ),
        "builder": art_21_tao_clip_tab_cream,
    },
    {
        "num": "22",
        "slug": "22-tao-clip-tab-signal",
        "name": "Tao Signal Blue Clip Tab",
        "sub": "1.05\" × 1.05\" electric Tao Blue woven edge tag · Blueprint Navy Tao + White glasses",
        "category": "clip_tab",
        "category_label": "Fold-Over Clip Tab",
        "method": "clip_tab",
        "method_label": "Woven Clip Tab · Cuff Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Tao Blue Ground", TAO_BLUE),
            ("Blueprint Navy", BLUEPRINT),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Scandinavian micro pop of pure Boostao blue on dark winter knit: a 1.05\" × 1.05\" "
            "electric Tao Blue woven fold-over clip tab clamped on the left cuff edge, carrying "
            "a high-contrast Blueprint Navy Tao silhouette with crisp white glasses."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 22 (Tao Signal Blue Clip Tab).\n"
            "Décoration: Étiquette tissée repliée (clip tab) cousue sur le bord inférieur du revers (côté gauche du porteur), "
            "montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.05\" × 1.05\"): Fond tissé Bleu Tao (#11AEED), couture supérieure Bleu Nuit (#092338), "
            "logo Tao centré en Bleu Nuit (#092338) + lunettes Blanc (#FFFFFF).\n"
            "Fichier PDF vectoriel (polices vectorisées): 22-tao-clip-tab-signal-front.pdf."
        ),
        "builder": art_22_tao_clip_tab_signal,
    },
    {
        "num": "23",
        "slug": "23-boostao-vertical-edge-tab",
        "name": "Boostao Vertical Edge Tab",
        "sub": "0.78\" × 1.65\" slim matte charcoal vertical fold-over tab · top-to-bottom Boostao + blue bar",
        "category": "clip_tab",
        "category_label": "Fold-Over Clip Tab",
        "method": "clip_tab",
        "method_label": "Woven Clip Tab · Cuff Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Matte Charcoal Ground", CHARCOAL),
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Exact tall slim proportion of C'est Beau Catalog p. 22's signature vertical cuff tab: "
            "a 0.78\" × 1.65\" matte charcoal woven fold-over label running top-to-bottom (+90°) "
            "capital-B Boostao in Sunlit Cream Outfit ExtraBold paired flush beside a vertical "
            "Tao Blue architectural bar."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 23 (Boostao Vertical Edge Tab).\n"
            "Décoration: Étiquette tissée verticale repliée (clip tab) cousue sur le bord inférieur du revers (côté gauche du porteur), "
            "montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (0.78\" × 1.65\"): Fond tissé Charbon mat (#121110), mot-symbole vertical Boostao "
            "(sens haut-vers-bas +90°, Outfit ExtraBold, Crème #F2EFE9) + barre verticale Bleu Tao (#11AEED).\n"
            "Fichier PDF vectoriel (polices vectorisées): 23-boostao-vertical-edge-tab-front.pdf."
        ),
        "builder": art_23_boostao_vertical_edge_tab,
    },
    {
        "num": "24",
        "slug": "24-boostao-horizontal-edge-tab",
        "name": "Boostao Horizontal Cuff Tab",
        "sub": "1.95\" × 0.78\" Blueprint Navy horizontal woven fold-over label · Boostao + Tao Blue edge stripe",
        "category": "clip_tab",
        "category_label": "Fold-Over Clip Tab",
        "method": "clip_tab",
        "method_label": "Woven Clip Tab · Cuff Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Blueprint Navy Ground", BLUEPRINT),
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Executive architectural cuff hardware: a sleek 1.95\" × 0.78\" Blueprint Navy woven "
            "fold-over edge label clamping smoothly onto the bottom cuff hem with centered "
            "capital-B Boostao in Sunlit Cream Outfit ExtraBold and a razor-sharp Tao Blue "
            "woven bottom rim stripe."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 24 (Boostao Horizontal Cuff Tab).\n"
            "Décoration: Étiquette tissée horizontale repliée (clip tab) cousue sur le bord inférieur du revers (côté gauche du porteur), "
            "montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.95\" × 0.78\"): Fond tissé Bleu Nuit (#092338), mot-symbole centré Boostao "
            "(Outfit ExtraBold, Crème #F2EFE9) + bande tissée inférieure Bleu Tao (#11AEED).\n"
            "Fichier PDF vectoriel (polices vectorisées): 24-boostao-horizontal-edge-tab-front.pdf."
        ),
        "builder": art_24_boostao_horizontal_edge_tab,
    },
    {
        "num": "25",
        "slug": "25-glider-micro-clip-tab",
        "name": "Glider Micro Clip Tab",
        "sub": "1.10\" × 1.00\" ultra-stealth matte charcoal woven tag · 1-fold origami glider + Tao Blue stitch",
        "category": "clip_tab",
        "category_label": "Fold-Over Clip Tab",
        "method": "clip_tab",
        "method_label": "Woven Clip Tab · Cuff Edge",
        "blank_label": TUQUE_BLANK_LABEL,
        "setup_badge": "100% Identical Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": TUQUE_COLORS,
        "swatches": [
            ("Matte Charcoal Ground", CHARCOAL),
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Pure text-free stealth craft: a 1.10\" × 1.00\" matte charcoal woven fold-over tag "
            "anchored by a thin electric Tao Blue top fold stitch and centered crisp Sunlit Cream "
            "and Tao Blue single-fold origami glider — understated hardware for everyday winter wear."
        ),
        "quote": (
            "Projet Boostao — 50× Tuques C'est Beau côtelées à revers (25 Noir #161719 + 25 Charbon #42464B, en stock) · "
            "Option 25 (Glider Micro Clip Tab).\n"
            "Décoration: Étiquette tissée repliée (clip tab) cousue sur le bord inférieur du revers (côté gauche du porteur), "
            "montage 100% identique sur les 2 coloris.\n"
            "• Bord inférieur revers gauche (1.10\" × 1.00\"): Fond tissé Charbon mat (#121110), couture supérieure Bleu Tao (#11AEED), "
            "avion en papier origami 1 pli centré (Crème #F2EFE9 + pli intérieur Bleu Tao #11AEED), sans texte.\n"
            "Fichier PDF vectoriel (polices vectorisées): 25-glider-micro-clip-tab-front.pdf."
        ),
        "builder": art_25_glider_micro_clip_tab,
    },
]

#!/usr/bin/env python3
"""
Boostao Apparel Batch 3 — Nic's Finalized Capsule (Options 33–39).

7 focused, high-contrast streetwear & executive-casual propositions tailored to
C'est Beau Corpo 2026 blanks (zero beige/Naturel, zero Charbon, zero sunbursts):

  Back-Hero Tees:
    • 33 — Laurentian Editorial          (50× Noir · Stocked · 3-col screenprint)
    • 34 — Cream Stacked Monument        (50× Noir · Stocked · 2-col screenprint)
    • 35 — Signal Giant Black Tao        (50× Bleu Signal · Confirm Dye · 1-col black screenprint)

  Front-Hero Tees (Clean Unprinted Back):
    • 36 — Cream Offset Boostao Front    (50× Noir · Stocked · 2-col screenprint)
    • 37 — Cream Sun & Spruces Front     (50× Noir · Stocked · 2-col soft-hand knockout)
    • 38 — Blanc Midnight Window Front   (50× Blanc · Stocked · 2-col screenprint)

  Clean Crewneck (Front-Only Embroidery, Clean Unprinted Back):
    • 39 — Blueprint Clean Crewneck      (50× Bleu Marin · Stocked · 3-col embroidery)

Hard Technical & Brand-Asset Invariants strictly enforced:
  • Official 24×24 Tao geometry imported from primitives.py (never redrawn; never Cream/White body).
  • 100% flat spot inks only (zero gradients).
  • Zero-bleed paper planes, exact analytical alpine junctions, optically calibrated Outfit bars.
  • 0 embedded fonts across all supplier PDFs (Ghostscript -dNoOutputFonts).
"""
from __future__ import annotations

import itertools

from primitives import (
    CHARCOAL,
    CREAM,
    GLOW,
    SKY,
    SWATCH_NOIR,
    TAO_BLUE,
    WHITE,
    alpine_scene,
    boostao_lockup,
    boostao_wordmark,
    measure_wordmark,
    paper_plane_outline,
    paper_plane_solid,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)

_CLIP_SEQ = itertools.count(1)

NOIR_ONLY_TEE_COLORS = [
    {
        "key": "noir",
        "label": "Noir",
        "swatch": SWATCH_NOIR,
        "variant": "dark",
        "front_blank": "tee_noir_front",
        "back_blank": "tee_noir_back",
    },
]

BLANC_ONLY_TEE_COLORS = [
    {
        "key": "blanc",
        "label": "Blanc",
        "swatch": "#F5F6F8",
        "variant": "light",
        "front_blank": "tee_blanc_front",
        "back_blank": "tee_blanc_back",
    },
]

SIGNAL_ONLY_TEE_COLORS = [
    {
        "key": "signal",
        "label": "Bleu Signal",
        "swatch": TAO_BLUE,
        "variant": "signal",
        "front_blank": "tee_signal_front",
        "back_blank": "tee_signal_back",
    },
]

BLUEPRINT_CREW_ONLY_COLORS = [
    {
        "key": "marin",
        "label": "Bleu Marin",
        "swatch": "#11223E",
        "variant": "dark",
        "front_blank": "crew_navy_front",
        "back_blank": "crew_navy_back",
    },
]


# ---------------------------------------------------------------------------
# Shared Primitives & Helpers
# ---------------------------------------------------------------------------

def _tao_centered(
    cx: float,
    cy: float,
    size: float,
    body_fill: str,
    glasses_stroke: str | None = CREAM,
) -> str:
    s = size / 24.0
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _front_tao_only(
    body_col: str = TAO_BLUE,
    glasses_col: str | None = CREAM,
) -> tuple[float, float, str, str]:
    """Subtle pro-casual Tao-only left-chest mascot icon (1.65" × 1.65")."""
    fw, fh = 1.65, 1.65
    W = fw * 72.0
    svg = svg_wrap(fw, fh, _tao_centered(W * 0.5, W * 0.5, W * 0.92, body_col, glasses_col))
    return (fw, fh, "left_chest", svg)


def _front_opt05_lockup(
    ink_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    rule_col: str = GLOW,
    glasses_col: str | None = CREAM,
    tao_col: str | None = None,
) -> tuple[float, float, str, str]:
    """Option 05 pro-casual left-chest lockup (3.55" × 1.20")."""
    fw, fh = 3.55, 1.20
    Wf = fw * 72.0
    tao_s, fs, gap = solve_lockup_scale_for_width(224.0)
    lock, _ = boostao_lockup(
        x=(Wf - 224.0) / 2.0,
        y=12.0,
        tao_size=tao_s,
        ink_col=ink_col,
        accent_col=accent_col,
        glasses_col=glasses_col,
        bar_style="flush_pair",
        rule_col=rule_col,
        font_size=fs,
        gap=gap,
        tao_col=tao_col if tao_col is not None else accent_col,
        bar_h=6.8,
        rule_h=2.6,
    )
    return (fw, fh, "left_chest", svg_wrap(fw, fh, lock))


def _mono(
    x: float,
    y: float,
    text: str,
    font_size: float,
    fill: str,
    anchor: str = "middle",
    tracking_em: float = 0.11,
    weight: str = "500",
) -> str:
    ls = round(font_size * tracking_em, 2)
    safe = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (
        f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" '
        f'font-family="DM Mono" font-weight="{weight}" font-size="{font_size:.2f}" '
        f'letter-spacing="{ls:.2f}" fill="{fill}">{safe}</text>'
    )


def _display_header(
    cx: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = 0.14,
) -> str:
    ls = round(font_size * tracking_em, 2)
    safe = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (
        f'<text x="{cx:.2f}" y="{baseline_y:.2f}" text-anchor="middle" '
        f'font-family="Outfit" font-weight="800" font-size="{font_size:.2f}" '
        f'letter-spacing="{ls:.2f}" fill="{fill}">{safe}</text>'
    )


def _star4(cx: float, cy: float, r: float, fill: str) -> str:
    ir = r * 0.28
    pts = [
        (cx, cy - r), (cx + ir, cy - ir),
        (cx + r, cy), (cx + ir, cy + ir),
        (cx, cy + r), (cx - ir, cy + ir),
        (cx - r, cy), (cx - ir, cy - ir),
    ]
    pstr = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    return f'<polygon points="{pstr}" fill="{fill}"/>'


def _slender_spruce(cx: float, base_y: float, h: float, fill: str) -> str:
    """Crisp 3-tier slender Laurentian spruce silhouette with sharp branch definition."""
    w = h * 0.28
    top_y = base_y - h
    t1_b = base_y - h * 0.62
    t2_t = base_y - h * 0.74
    t2_b = base_y - h * 0.36
    t3_t = base_y - h * 0.48
    t3_b = base_y - h * 0.12
    tw = max(3.0, h * 0.075)
    return (
        f'<polygon points="{cx:.1f},{top_y:.1f} {cx - w * 0.56:.1f},{t1_b:.1f} {cx + w * 0.56:.1f},{t1_b:.1f}" fill="{fill}"/>'
        f'<polygon points="{cx:.1f},{t2_t:.1f} {cx - w * 0.80:.1f},{t2_b:.1f} {cx + w * 0.80:.1f},{t2_b:.1f}" fill="{fill}"/>'
        f'<polygon points="{cx:.1f},{t3_t:.1f} {cx - w:.1f},{t3_b:.1f} {cx + w:.1f},{t3_b:.1f}" fill="{fill}"/>'
        f'<rect x="{cx - tw / 2:.1f}" y="{t3_b - 1:.1f}" width="{tw:.1f}" height="{base_y - t3_b + 1:.1f}" fill="{fill}"/>'
    )


# ---------------------------------------------------------------------------
# NIC'S 7 FINALIZED CAPSULE DESIGNS (OPTIONS 33–39)
# ---------------------------------------------------------------------------

def art_33_laurentian_editorial_tee(variant: str) -> dict:
    """33 — Oversized Tee (50 Noir): Subtle Tao-only left-chest front + wild Daylight-on-Noir Laurentian editorial back."""
    front = _front_tao_only(TAO_BLUE, CREAM)

    bw, bh = 11.2, 13.0
    W = bw * 72.0
    cx = W / 2.0  # 403.2

    scene_svg, sm = alpine_scene(
        x=44.0,
        y=302.0,
        width=718.4,
        height=406.0,
        stroke_col=CREAM,
        accent_col=TAO_BLUE,
        show_sun=False,
        show_plane=False,
        show_moose=True,
        show_trees=True,
        show_baseline=False,
        stroke_w=6.8,
    )
    base_y = sm["base_y"]

    sky_layer = [
        f'<circle cx="196.0" cy="276.0" r="76.0" fill="{SKY}"/>',
        f'<circle cx="196.0" cy="276.0" r="46.0" fill="{TAO_BLUE}"/>',
        f'<rect x="444.0" y="256.0" width="164.0" height="24.0" rx="12.0" fill="{SKY}"/>',
        f'<rect x="526.0" y="292.0" width="142.0" height="18.0" rx="9.0" fill="{SKY}"/>',
        f'<rect x="64.0" y="370.0" width="124.0" height="20.0" rx="10.0" fill="{SKY}"/>',
    ]

    loop_d = (
        "M 254 328 "
        "C 334 310, 392 268, 406 232 "
        "C 420 196, 388 164, 354 176 "
        "C 320 188, 320 232, 358 254 "
        "C 408 282, 496 258, 594 218"
    )
    bar_x, bar_w = sm["left"], sm["width"]

    parts = [
        _mono(cx, 44.0, "TAO'S WORKSHOP  ·  QUÉBEC  ·  45.5°N", 16.5, SKY, tracking_em=0.14),
        _display_header(cx, 152.0, "BOOSTAO", 112.0, CREAM, tracking_em=0.12),
        f'<rect x="{bar_x:.1f}" y="176.0" width="{bar_w:.1f}" height="4.0" rx="2.0" fill="{TAO_BLUE}"/>',

        "\n".join(sky_layer),
        f'<path d="{loop_d}" fill="none" stroke="{TAO_BLUE}" stroke-width="4.6" stroke-dasharray="13,10" stroke-linecap="round"/>',
        paper_plane_outline(662.0, 204.0, 2.95, -18.0, CREAM, TAO_BLUE, stroke_w=2.05),

        scene_svg,
        f'<rect x="{bar_x:.1f}" y="{base_y + 14.0:.1f}" width="{bar_w:.1f}" height="15.0" rx="7.5" fill="{TAO_BLUE}"/>',
        f'<rect x="{bar_x:.1f}" y="{base_y + 39.0:.1f}" width="{bar_w:.1f}" height="4.8" rx="2.4" fill="{SKY}"/>',

        f'<line x1="{bar_x:.1f}" y1="824.0" x2="{cx - 58.0:.1f}" y2="824.0" stroke="{CREAM}" stroke-width="2.4"/>',
        _tao_centered(cx, 824.0, 74.0, TAO_BLUE, SKY),
        f'<line x1="{cx + 58.0:.1f}" y1="824.0" x2="{bar_x + bar_w:.1f}" y2="824.0" stroke="{CREAM}" stroke-width="2.4"/>',
        _mono(cx, 898.0, "MONTRÉAL  ·  BUILT FOR BUILDERS", 16.0, CREAM, tracking_em=0.16),
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_34_cream_stacked_monument_tee(variant: str) -> dict:
    """34 — Oversized Tee (50 Noir): Option 05 front + 2-ink solid Cream BOOSTAO / THINK.BUILD.LAUNCH, glider & raw Tao back."""
    front = _front_opt05_lockup(CREAM, TAO_BLUE, CREAM, CREAM)

    bw, bh = 11.2, 13.0
    W = bw * 72.0
    cx = W / 2.0  # 403.2

    parts: list[str] = [
        _mono(56.0, 40.0, "TAO'S WORKSHOP", 17.0, TAO_BLUE, anchor="start", tracking_em=0.14),
        _mono(W - 56.0, 40.0, "45.5°N · MONTRÉAL", 17.0, CREAM, anchor="end", tracking_em=0.12),

        _display_header(cx, 172.0, "BOOSTAO", 142.0, CREAM, tracking_em=0.075),
        f'<rect x="56.0" y="198.0" width="{W - 112.0:.1f}" height="18.0" rx="9.0" fill="{TAO_BLUE}"/>',

        f'<text x="56.0" y="362.0" text-anchor="start" font-family="Outfit" font-weight="800" '
        f'font-size="92.0" letter-spacing="-2.0" fill="{CREAM}">THINK.</text>',
        f'<text x="56.0" y="476.0" text-anchor="start" font-family="Outfit" font-weight="800" '
        f'font-size="92.0" letter-spacing="-2.0" fill="{CREAM}">BUILD.</text>',
        f'<text x="56.0" y="590.0" text-anchor="start" font-family="Outfit" font-weight="800" '
        f'font-size="92.0" letter-spacing="-2.0" fill="{TAO_BLUE}">LAUNCH.</text>',

        f'<rect x="56.0" y="632.0" width="360.0" height="22.0" rx="11.0" fill="{CREAM}"/>',
        _mono(56.0, 700.0, "ONE WORKBENCH · EVERY TOOL", 18.0, CREAM, anchor="start", tracking_em=0.10),
        _mono(56.0, 734.0, "BUILT IN QUÉBEC", 16.5, TAO_BLUE, anchor="start", tracking_em=0.14),

        paper_plane_solid(628.0, 338.0, 9.0, -26.0, CREAM, TAO_BLUE),
        f'<path d="M 622 480 Q 590 438 602 402" fill="none" stroke="{CREAM}" '
        f'stroke-width="7.5" stroke-dasharray="16,12" stroke-linecap="round"/>',

        _tao_centered(632.0, 622.0, 248.0, TAO_BLUE, CREAM),

        _star4(504.0, 274.0, 14.0, CREAM),
        _star4(734.0, 444.0, 13.0, TAO_BLUE),

        f'<rect x="56.0" y="800.0" width="{W - 112.0:.1f}" height="18.0" rx="9.0" fill="{CREAM}"/>',
        f'<rect x="56.0" y="828.0" width="{W - 112.0:.1f}" height="7.0" rx="3.5" fill="{TAO_BLUE}"/>',
        f'<text x="{cx:.2f}" y="886.0" text-anchor="middle" font-family="Outfit" font-weight="700" '
        f'font-size="17.0" letter-spacing="2.3" fill="{CREAM}">BOOSTAO  ·  AI &amp; PRODUCT STUDIO  ·  MONTRÉAL, QC</text>',
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_35_signal_giant_black_tao_tee(variant: str) -> dict:
    """35 — Oversized Tee (50 Bleu Signal): Pure 1-ink Charcoal (#121110) Option 05 front + monumental 6.8" raw black Tao back."""
    front = _front_opt05_lockup(CHARCOAL, CHARCOAL, CHARCOAL, None, tao_col=CHARCOAL)

    bw, bh = 11.2, 13.0
    W = bw * 72.0
    cx = W / 2.0  # 403.2
    cy = 488.0

    parts: list[str] = [
        _mono(cx, 40.0, "04 · SIGNAL  ·  FULL VOLTAGE", 17.5, CHARCOAL, tracking_em=0.14),
        _display_header(cx, 148.0, "BOOSTAO", 124.0, CHARCOAL, tracking_em=0.12),
        f'<rect x="64.0" y="176.0" width="{W - 128.0:.1f}" height="12.0" rx="6.0" fill="{CHARCOAL}"/>',

        _tao_centered(cx, cy, 492.0, CHARCOAL, None),
        paper_plane_solid(696.0, 248.0, 4.6, -26.0, CHARCOAL, None),

        f'<rect x="64.0" y="794.0" width="{W - 128.0:.1f}" height="14.0" rx="7.0" fill="{CHARCOAL}"/>',
        f'<rect x="64.0" y="818.0" width="{W - 128.0:.1f}" height="5.0" rx="2.5" fill="{CHARCOAL}"/>',
        _mono(64.0, 878.0, "TAO'S WORKSHOP", 18.0, CHARCOAL, anchor="start", tracking_em=0.12),
        _mono(W - 64.0, 878.0, "MONTRÉAL · QC", 18.0, CHARCOAL, anchor="end", tracking_em=0.12),
    ]
    back = svg_wrap(bw, bh, "\n".join(parts))
    return {"front": front, "back": (bw, bh, "full_back", back)}


def art_36_cream_offset_boostao_front(variant: str) -> dict:
    """36 — Front-Hero Oversized Tee (50 Noir): Giant 10" solid Cream Boostao with crisp electric Blue offset shadow + raw Tao, blank back."""
    fw, fh = 10.6, 7.6
    W = fw * 72.0  # 763.2
    cx = W * 0.5

    fs = 192.0
    m = measure_wordmark("Boostao", fs)
    ink_center = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_center
    ink_left = text_x + m["ink_left_offset"]
    ink_w = m["ink_w"]
    base_y = 286.0
    dx, dy = 11.0, 11.0

    parts: list[str] = [
        _mono(ink_left, 68.0, "TAO'S WORKSHOP", 18.0, TAO_BLUE, anchor="start", tracking_em=0.14),
        _mono(ink_left + ink_w, 68.0, "45.5°N · MONTRÉAL", 18.0, CREAM, anchor="end", tracking_em=0.12),

        boostao_wordmark(text_x + dx, base_y + dy, fs, TAO_BLUE, m["letter_spacing"], anchor="start"),
        boostao_wordmark(text_x, base_y, fs, CREAM, m["letter_spacing"], anchor="start"),

        f'<rect x="{ink_left + 8.0:.1f}" y="{base_y + 34.0:.1f}" width="{ink_w:.1f}" height="22.0" rx="11.0" fill="{TAO_BLUE}"/>',
        f'<rect x="{ink_left:.1f}" y="{base_y + 26.0:.1f}" width="{ink_w:.1f}" height="22.0" rx="11.0" fill="{CREAM}"/>',

        _mono(ink_left, 434.0, "ONE WORKBENCH · EVERY TOOL", 19.0, CREAM, anchor="start", tracking_em=0.12),
        _mono(ink_left, 468.0, "AI & PRODUCT STUDIO · QUÉBEC", 16.5, TAO_BLUE, anchor="start", tracking_em=0.13),
        _tao_centered(ink_left + ink_w - 72.0, 444.0, 152.0, TAO_BLUE, CREAM),
    ]
    front = (fw, fh, "center_chest", svg_wrap(fw, fh, "\n".join(parts)))
    return {"front": front, "back": None}


def art_37_cream_sun_spruces_front(variant: str) -> dict:
    """37 — Front-Hero Oversized Tee (50 Noir): True 2-ink soft-hand knockout — glowing solid Cream sun carved cleanly to raw Black spruces + raw Tao, blank back."""
    fw, fh = 10.4, 9.2
    W = fw * 72.0  # 748.8
    cx = W * 0.5

    base_y = 548.0
    sun_cx, sun_cy, sun_r = 258.0, 424.0, 174.0
    cid = f"b3-sun-{next(_CLIP_SEQ)}"
    mid = f"b3-tree-mask-{next(_CLIP_SEQ)}"

    spruce_cutouts = (
        _slender_spruce(126.0, base_y + 2.0, 158.0, "#000000")
        + _slender_spruce(212.0, base_y + 2.0, 228.0, "#000000")
        + _slender_spruce(306.0, base_y + 2.0, 186.0, "#000000")
        + _slender_spruce(386.0, base_y + 2.0, 136.0, "#000000")
    )
    defs = (
        f'<clipPath id="{cid}"><rect x="0" y="0" width="{W:.1f}" height="{base_y:.1f}"/></clipPath>\n'
        f'<mask id="{mid}"><rect x="0" y="0" width="{W:.1f}" height="{fh * 72.0:.1f}" fill="#FFFFFF"/>'
        f"{spruce_cutouts}</mask>"
    )

    parts: list[str] = [
        _mono(34.0, 34.0, "TAO'S WORKSHOP  ·  LAURENTIDES", 16.5, TAO_BLUE, anchor="start", tracking_em=0.14),
        _mono(W - 34.0, 34.0, "45.5°N · 73.6°W", 16.5, CREAM, anchor="end", tracking_em=0.11),

        _display_header(cx, 174.0, "BOOSTAO", 138.0, CREAM, tracking_em=0.065),
        f'<rect x="34.0" y="200.0" width="{W - 68.0:.1f}" height="14.0" rx="7.0" fill="{TAO_BLUE}"/>',

        f'<g clip-path="url(#{cid})" mask="url(#{mid})">'
        f'<circle cx="{sun_cx:.1f}" cy="{sun_cy:.1f}" r="{sun_r:.1f}" fill="{CREAM}"/>'
        f"</g>",

        _star4(454.0, 274.0, 13.0, CREAM),
        _star4(74.0, 272.0, 11.0, TAO_BLUE),

        _tao_centered(602.0, 418.0, 232.0, TAO_BLUE, CREAM),

        f'<rect x="34.0" y="{base_y + 6.0:.1f}" width="{W - 68.0:.1f}" height="16.0" rx="8.0" fill="{CREAM}"/>',
        _mono(34.0, 616.0, "ONE WORKBENCH", 18.0, CREAM, anchor="start", tracking_em=0.14),
        _mono(W - 34.0, 616.0, "MONTRÉAL, QUÉBEC", 18.0, TAO_BLUE, anchor="end", tracking_em=0.14),
    ]
    front = (fw, fh, "center_chest", svg_wrap(fw, fh, "\n".join(parts), defs=defs))
    return {"front": front, "back": None}


def art_38_blanc_midnight_window_front(variant: str) -> dict:
    """38 — Front-Hero Oversized Tee (50 Blanc): Dedicated crisp White tee — heavy Black BOOSTAO + solid Black window so electric Blue shines strictly on dark, blank back."""
    fw, fh = 10.4, 9.2
    W = fw * 72.0  # 748.8
    cx = W * 0.5
    bx, by, bw_box, bh_box = 34.0, 206.0, W - 68.0, 354.0

    parts: list[str] = [
        _mono(34.0, 36.0, "TAO'S WORKSHOP  ·  MONTRÉAL, QC", 16.5, CHARCOAL, anchor="start", tracking_em=0.14),
        _mono(W - 34.0, 36.0, "45.5°N · 73.6°W", 16.5, CHARCOAL, anchor="end", tracking_em=0.11),
        _display_header(cx, 174.0, "BOOSTAO", 138.0, CHARCOAL, tracking_em=0.065),

        f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw_box:.1f}" height="{bh_box:.1f}" rx="12.0" fill="{CHARCOAL}"/>',

        _tao_centered(bx + 172.0, by + bh_box * 0.50, 236.0, TAO_BLUE, WHITE),

        f'<text x="{bx + 324.0:.1f}" y="{by + 132.0:.1f}" text-anchor="start" font-family="Outfit" font-weight="800" '
        f'font-size="68.0" letter-spacing="-1.0" fill="{WHITE}">THINK.</text>',
        f'<text x="{bx + 324.0:.1f}" y="{by + 208.0:.1f}" text-anchor="start" font-family="Outfit" font-weight="800" '
        f'font-size="68.0" letter-spacing="-1.0" fill="{WHITE}">BUILD.</text>',
        f'<text x="{bx + 324.0:.1f}" y="{by + 284.0:.1f}" text-anchor="start" font-family="Outfit" font-weight="800" '
        f'font-size="68.0" letter-spacing="-1.0" fill="{TAO_BLUE}">LAUNCH.</text>',
        f'<rect x="{bx + 324.0:.1f}" y="{by + 304.0:.1f}" width="318.0" height="10.0" rx="5.0" fill="{TAO_BLUE}"/>',

        f'<rect x="34.0" y="576.0" width="{W - 68.0:.1f}" height="10.0" rx="5.0" fill="{CHARCOAL}"/>',
        _mono(34.0, 622.0, "ONE WORKBENCH  ·  EVERY TOOL", 18.0, CHARCOAL, anchor="start", tracking_em=0.13),
        _mono(W - 34.0, 622.0, "QUÉBEC", 18.0, CHARCOAL, anchor="end", tracking_em=0.15),
    ]
    front = (fw, fh, "center_chest", svg_wrap(fw, fh, "\n".join(parts)))
    return {"front": front, "back": None}


def art_39_blueprint_clean_crewneck(variant: str) -> dict:
    """39 — Clean Crewneck (50 Bleu Marin · Stocked): Executive-casual front-only Tao + Boostao embroidery on Blueprint Blue, clean unprinted back."""
    front = _front_opt05_lockup(CREAM, TAO_BLUE, GLOW, CREAM)
    return {"front": front, "back": None}


# ---------------------------------------------------------------------------
# Batch 3 Registry — Nic's 7 Finalized Propositions (Options 33–39)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "33",
        "slug": "33-laurentian-editorial-tee",
        "name": "Laurentian Editorial",
        "sub": "Tao-only front icon + wild Daylight-on-Noir peaks, clouds & glider back",
        "batch": 3,
        "category": "alpine",
        "vibe": "daylight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 3 Col",
        "setup_badge": "Noir Stocked Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE), ("Daylight Sky", SKY)],
        "desc": (
            "Subtle raw Tao-only icon on the left chest up front; wild open Laurentian Editorial back "
            "printed in warm Sunlit Cream, Tao Blue & Daylight Sky on C'est Beau's stocked Noir Oversized "
            "190 GSM Tee (ask C'est Beau if Bleu Marin is available on an alternate tee cut)."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 33 (Laurentian Editorial).\n"
            "Décoration: Sérigraphie 3 couleurs (Crème #F2EFE9, Bleu Tao #11AEED, Ciel Daylight #E2F2FD).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule (Bleu Tao + lunettes Crème).\n"
            "• Dos complet (11.20\" × 13.00\"): Éditorial BOOSTAO + soleil & nuages + avion en boucle + chaîne alpine + orignal + Tao.\n"
            "Note fournisseur: Confirmer également si le Bleu Marin (Blueprint) est disponible sur un t-shirt équivalent.\n"
            "Fichiers PDF vectoriels: 33-laurentian-editorial-tee-front.pdf & 33-laurentian-editorial-tee-back.pdf."
        ),
        "builder": art_33_laurentian_editorial_tee,
    },
    {
        "num": "34",
        "slug": "34-cream-stacked-monument-tee",
        "name": "Cream Stacked Monument",
        "sub": "Option 05 front + 2-ink solid Cream BOOSTAO / THINK.BUILD.LAUNCH & raw Tao",
        "batch": 3,
        "category": "architectural",
        "vibe": "daylight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Pure 2-ink Cream + Black + Tao Blue streetwear monument on stocked Noir. Pro-casual Option 05 "
            "front chest; full-width solid Cream BOOSTAO and stacked THINK. BUILD. LAUNCH. manifesto paired "
            "asymmetrically on the back with a huge solid Cream glider and raw electric Tao Blue Tao."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 34 (Cream Stacked Monument).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.55\" × 1.20\"): Lockup Tao + Boostao + double barre alignée.\n"
            "• Dos complet (11.20\" × 13.00\"): BOOSTAO + THINK. BUILD. LAUNCH. + grand avion en papier Crème + Tao brut.\n"
            "Fichiers PDF vectoriels: 34-cream-stacked-monument-tee-front.pdf & 34-cream-stacked-monument-tee-back.pdf."
        ),
        "builder": art_34_cream_stacked_monument_tee,
    },
    {
        "num": "35",
        "slug": "35-signal-giant-black-tao-tee",
        "name": "Signal Giant Black Tao",
        "sub": "Option 05 front + 1-ink raw 6.8\" BLACK TAO on electric Bleu Signal only",
        "batch": 3,
        "category": "glider",
        "vibe": "signal",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Bleu Signal · Confirm Dye)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 1 Col",
        "setup_badge": "1-Ink Pure Signal",
        "setup_same": True,
        "hero_side": "back",
        "colors": SIGNAL_ONLY_TEE_COLORS,
        "swatches": [("Charcoal Ink", CHARCOAL)],
        "desc": (
            "High-voltage 1-ink Blue & Black Signal wildcard on electric Bleu Signal cotton: Option 05 "
            "black front chest + monumental 6.8\" raw solid black Tao across the back with electric blue "
            "fabric knocking straight through the glasses (zero extra inks)."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Bleu Signal / teinture Bleuet à confirmer) · Option 35 (Signal Giant Black Tao).\n"
            "Décoration: Sérigraphie 1 couleur seulement (Noir Charbon #121110).\n"
            "• Poitrine gauche (3.55\" × 1.20\"): Lockup Tao + Boostao + double barre en noir.\n"
            "• Dos complet (11.20\" × 13.00\"): Grand Tao noir brut (6.8\") + BOOSTAO + avion en papier.\n"
            "Note fournisseur: Confirmer la disponibilité / délai / MOQ pour un t-shirt Bleu Signal (#11AEED).\n"
            "Fichiers PDF vectoriels: 35-signal-giant-black-tao-tee-front.pdf & 35-signal-giant-black-tao-tee-back.pdf."
        ),
        "builder": art_35_signal_giant_black_tao_tee,
    },
    {
        "num": "36",
        "slug": "36-cream-offset-boostao-front",
        "name": "Cream Offset Boostao Front",
        "sub": "Front-only giant 10\" solid Cream Boostao with electric Blue offset shadow on Noir",
        "batch": 3,
        "category": "architectural",
        "vibe": "daylight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Front-Only 2-Ink",
        "setup_same": True,
        "hero_side": "front",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Front-based Black + Cream + Blue streetwear icon on stocked Noir (blank back): giant 10\"-wide "
            "solid Cream Boostao casting a sharp flat electric Tao Blue screenprint offset shadow, paired "
            "with raw Tao and Montréal workshop credits."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 36 (Cream Offset Boostao Front).\n"
            "Décoration: Sérigraphie 2 couleurs devant seulement (Crème #F2EFE9 + Bleu Tao #11AEED) — dos vierge.\n"
            "• Poitrine centrée (10.60\" × 7.60\"): Grand mot-symbole Boostao Crème avec ombre décalée Bleu Tao + Tao brut.\n"
            "Fichier PDF vectoriel: 36-cream-offset-boostao-front-front.pdf."
        ),
        "builder": art_36_cream_offset_boostao_front,
    },
    {
        "num": "37",
        "slug": "37-cream-sun-spruces-front",
        "name": "Cream Sun & Spruces Front",
        "sub": "Front-only 2-ink Cream BOOSTAO + glowing Cream sun knocked out to Black pines",
        "batch": 3,
        "category": "alpine",
        "vibe": "daylight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Front-Only 2-Ink Knockout",
        "setup_same": True,
        "hero_side": "front",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "True 2-ink soft-hand knockout on stocked Noir (blank back): ONLY raw Black cotton carves four "
            "sharp 3-tier Laurentian spruce silhouettes out of the glowing solid Cream sun; ONLY electric "
            "Tao Blue sits directly on raw Black cotton (raw Tao + accents)."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 37 (Cream Sun & Spruces Front).\n"
            "Décoration: Sérigraphie 2 couleurs devant seulement (Crème #F2EFE9 + Bleu Tao #11AEED, défonce directe sur coton noir) — dos vierge.\n"
            "• Poitrine centrée (10.40\" × 9.20\"): BOOSTAO Crème + grand soleil Crème découpé par 4 épinettes noires + Tao brut Bleu Tao.\n"
            "Fichier PDF vectoriel: 37-cream-sun-spruces-front-front.pdf."
        ),
        "builder": art_37_cream_sun_spruces_front,
    },
    {
        "num": "38",
        "slug": "38-blanc-midnight-window-front",
        "name": "Blanc Midnight Window Front",
        "sub": "Dedicated White tee: Black BOOSTAO + solid Black window where electric Blue glows",
        "batch": 3,
        "category": "architectural",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Blanc · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Front-Only 2-Ink Blanc",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLANC_ONLY_TEE_COLORS,
        "swatches": [("Charcoal Ink", CHARCOAL), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Dedicated stocked pure-White (Blanc) summer tee (blank back): heavy Black BOOSTAO above a deep "
            "solid Black night window so raw electric Tao Blue Tao & LAUNCH. glow exclusively against Black "
            "instead of washing out on light cotton."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Blanc, en stock) · Option 38 (Blanc Midnight Window Front).\n"
            "Décoration: Sérigraphie 2 couleurs devant seulement (Noir Charbon #121110 + Bleu Tao #11AEED, défonce blanche) — dos vierge.\n"
            "• Poitrine centrée (10.40\" × 9.20\"): BOOSTAO noir + fenêtre noire mettant en valeur Tao Bleu Tao et THINK. BUILD. LAUNCH.\n"
            "Fichier PDF vectoriel: 38-blanc-midnight-window-front-front.pdf."
        ),
        "builder": art_38_blanc_midnight_window_front,
    },
    {
        "num": "39",
        "slug": "39-blueprint-clean-crewneck",
        "name": "Blueprint Clean Crewneck",
        "sub": "Front-only Tao + Boostao embroidery on stocked Blueprint Blue — clean blank back",
        "batch": 3,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": "Heavyweight Crewneck (50 Bleu Marin · Stocked)",
        "method": "embroidery",
        "method_label": "Broderie · 3 Col",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLUEPRINT_CREW_ONLY_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE), ("Glow Accent", GLOW)],
        "desc": (
            "Ultra-clean executive-casual Blueprint Blue (Bleu Marin) heavyweight crewneck featuring ONLY "
            "crisp embroidered Tao + Boostao + flush Tao Blue & Glow bars on the left chest, with a 100% "
            "clean unprinted back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 39 (Blueprint Clean Crewneck).\n"
            "Décoration: Broderie poitrine gauche 3 fils (Crème #F2EFE9, Bleu Tao #11AEED, Glow #7CE3FF) — dos vierge.\n"
            "• Poitrine gauche (3.55\" × 1.20\"): Lockup Tao + Boostao + double barre alignée.\n"
            "Fichier PDF vectoriel: 39-blueprint-clean-crewneck-front.pdf."
        ),
        "builder": art_39_blueprint_clean_crewneck,
    },
]

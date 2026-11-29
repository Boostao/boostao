#!/usr/bin/env python3
"""
Boostao Apparel Batch 4 — Noir Bold Statement & Geometric Tees (Options 58–63).

6 high-contrast streetwear & architectural tees designed exclusively on C'est Beau's
stocked Oversized 190 GSM Tee in Noir (50× Stocked) — synthesizing Nic, Bruno, and
François's Teams feedback:
  • Nic:     Bold typographic "Gros BOOSTAO" authority + sharp Noir contrast & front heroes
  • Bruno:   Batch 2 Option 27 (Five Icons Minimal) elevated onto crisp Noir
  • François: Standalone Tao at the back neck on front-hero tees

All 6 options use verified vector primitives from primitives.py (zero-bleed paper
planes, room_icon, corner_brackets, official 24×24 tao_filled, optically flush
boostao_lockup & boostao_wordmark_bar), flat spot inks only, zero "MONTREAL" or
fake coordinates, and 0 embedded fonts across all supplier PDFs:

  • 58 — Gros BOOSTAO Front      (Front Hero + Back-Neck Tao · 2-col screenprint)
  • 59 — Gros BOOSTAO Back       (Raw Tao Front + Massive BOOSTAO & Glider Back · 2-col)
  • 60 — Five Icons Noir         (Raw Tao Front + Framed 5 Room Icons & Boostao Back · 2-col)
  • 61 — Monumental Raw Tao      (Boostao Bar Front + Giant 6.6" Electric Tao Back · 3-col)
  • 62 — Offset Boostao Glider   (Offset Boostao + Glider Front + Back-Neck Tao · 2-col)
  • 63 — Origami Glider · TBL    (Tao+Boostao Front + Sculptural Glider & TBL Back · 2-col)
"""
from __future__ import annotations

from primitives import (
    CREAM,
    SWATCH_NOIR,
    TAO_BLUE,
    WHITE,
    boostao_lockup,
    boostao_wordmark,
    boostao_wordmark_bar,
    corner_brackets,
    measure_wordmark,
    paper_plane_outline,
    room_icon,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)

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

NOIR_TEE_BLANK_LABEL = "Oversized 190 GSM Tee (50 Noir · Stocked)"


# ---------------------------------------------------------------------------
# Precision Optical Helpers (Calibrated against rsvg-convert / Pango)
# ---------------------------------------------------------------------------

def _tao_centered(
    cx: float,
    cy: float,
    size: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = CREAM,
) -> str:
    """Place official 24×24 Tao mark so its exact optical center sits on (cx, cy)."""
    s = size / 24.0
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _front_tao_only(
    size_in: float = 1.65,
    zone: str = "left_chest",
    body_col: str = TAO_BLUE,
    glasses_col: str | None = CREAM,
) -> tuple[float, float, str, str]:
    """Standalone raw official Tao mark for left chest or back neck."""
    W = size_in * 72.0
    svg = svg_wrap(size_in, size_in, _tao_centered(W * 0.5, W * 0.5, W * 0.92, body_col, glasses_col))
    return (size_in, size_in, zone, svg)


def _uppercase_boostao_bar(
    cx: float,
    baseline_y: float,
    font_size: float,
    text_col: str = CREAM,
    bar_col: str = TAO_BLUE,
    bar_h: float = 24.0,
    bar_gap: float = 24.0,
) -> tuple[str, dict[str, float]]:
    """Monumental uppercase BOOSTAO with razor-tight architectural tracking and 100% flush bar.

    Calibrated directly against rsvg-convert (Pango/Cairo) at fs=158.0, ls=-0.025*fs:
      - Optical ink width = 4.6772 * font_size
      - text-anchor="middle" optical rightward bias = +0.0152 * font_size (compensated here!)
      - Optical cap top = baseline_y - 0.7247 * font_size
    """
    ls = round(-0.025 * font_size, 2)
    ink_w = 4.6772 * font_size
    bias = 0.0152 * font_size
    text_x = cx - bias
    ink_left = cx - ink_w * 0.5
    ink_right = cx + ink_w * 0.5
    cap_top = baseline_y - 0.7247 * font_size

    bar_y = baseline_y + bar_gap
    parts = [
        (
            f'<text x="{text_x:.2f}" y="{baseline_y:.2f}" text-anchor="middle" '
            f'font-family="Outfit" font-weight="800" font-size="{font_size:.2f}" '
            f'letter-spacing="{ls:.2f}" fill="{text_col}">BOOSTAO</text>'
        ),
        (
            f'<rect x="{ink_left:.2f}" y="{bar_y:.2f}" width="{ink_w:.2f}" height="{bar_h:.2f}" '
            f'rx="{bar_h * 0.5:.2f}" fill="{bar_col}"/>'
        ),
    ]
    metrics = {
        "left": ink_left,
        "right": ink_right,
        "width": ink_w,
        "top": cap_top,
        "baseline_y": baseline_y,
        "bar_y": bar_y,
        "bottom": bar_y + bar_h,
    }
    return "\n".join(parts), metrics


# ---------------------------------------------------------------------------
# THE 6 NOIR BOLD STATEMENT & GEOMETRIC TEE DESIGNS (OPTIONS 58–63)
# ---------------------------------------------------------------------------

def art_58_noir_gros_boostao_front(variant: str) -> dict:
    """58 — 'Gros BOOSTAO' Front Hero + Back-Neck Tao on stocked Noir."""
    # Front (10.6" × 3.2" center chest): monumental uppercase BOOSTAO + optically flush thick Tao Blue bar
    fw, fh = 10.6, 3.2
    W = fw * 72.0  # 763.2 pt
    cx = W * 0.5

    hero_svg, _ = _uppercase_boostao_bar(
        cx=cx,
        baseline_y=146.0,
        font_size=152.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=24.0,
        bar_gap=24.0,
    )
    front = (fw, fh, "center_chest", svg_wrap(fw, fh, hero_svg))

    # Back neck: standalone Tao (1.5", per François)
    back = _front_tao_only(size_in=1.50, zone="back_neck", body_col=TAO_BLUE, glasses_col=CREAM)
    return {"front": front, "back": back}


def art_59_noir_gros_boostao_back(variant: str) -> dict:
    """59 — 'Gros BOOSTAO' Back Statement: Raw Tao left chest + massive shoulder-blade BOOSTAO & glider."""
    front = _front_tao_only(size_in=1.65, zone="left_chest", body_col=TAO_BLUE, glasses_col=CREAM)

    # Back (11.0" × 4.6" upper back): massive BOOSTAO + flush Tao Blue ribbon bar + soaring paper plane above O
    bw, bh = 11.0, 4.6
    W = bw * 72.0  # 792.0 pt
    cx = W * 0.5

    hero_svg, hm = _uppercase_boostao_bar(
        cx=cx,
        baseline_y=246.0,
        font_size=152.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=24.0,
        bar_gap=24.0,
    )

    # Crisp zero-bleed paper plane lifting cleanly off top-right corner above the O
    # Launch arc clears the top of 'A'/'O' (cap_top ≈ 135.8) by >24pt and stops cleanly behind plane tail
    arc_d = "M 578.0 112.0 Q 618.0 82.0 650.0 74.0"
    parts = [
        f'<path d="{arc_d}" fill="none" stroke="{TAO_BLUE}" stroke-width="4.8" '
        f'stroke-dasharray="12,10" stroke-linecap="round"/>',
        paper_plane_outline(700.0, 56.0, 2.55, -22.0, CREAM, TAO_BLUE, stroke_w=2.1),
        hero_svg,
    ]
    back = (bw, bh, "full_back", svg_wrap(bw, bh, "\n".join(parts)))
    return {"front": front, "back": back}


def art_60_noir_five_icons_noir(variant: str) -> dict:
    """60 — Bruno's Option 27 Elevated on Noir: 5 minimal room icons in corner brackets + Boostao & flush bar."""
    front = _front_tao_only(size_in=1.65, zone="left_chest", body_col=TAO_BLUE, glasses_col=CREAM)

    # Back (10.6" × 7.6"): framed horizontal row of 5 room icons above bold centered Boostao + flush Tao Blue bar
    bw, bh = 10.6, 7.6
    W = bw * 72.0  # 763.2 pt
    cx = W * 0.5

    # Minimal Swiss corner brackets framing the 5-icon architectural band (100% solid spot ink)
    fx, fy, fw_box, fh_box = 32.0, 32.0, W - 64.0, 200.0
    parts: list[str] = [
        corner_brackets(
            x=fx,
            y=fy,
            w=fw_box,
            h=fh_box,
            length=36.0,
            stroke_col=TAO_BLUE,
            stroke_w=5.4,
            opacity=1.0,
        ),
    ]

    # 5 workshop room icons spaced evenly inside the bracket frame with generous gallery air
    rooms = ["study", "lounge", "connect", "validate", "launch"]
    icon_size = 96.0
    row_cy = fy + fh_box * 0.50
    inner_pad = 84.0
    step = (fw_box - 2.0 * inner_pad) / 4.0
    for idx, rname in enumerate(rooms):
        ix = fx + inner_pad + idx * step
        parts.append(room_icon(rname, ix, row_cy, icon_size, CREAM, TAO_BLUE, stroke_w=5.6))

    # Bold centered Boostao + optically flush Tao Blue bar anchored cleanly beneath the icon frame
    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=414.0,
        font_size=154.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=18.5,
        bar_gap=26.0,
    )
    parts.append(wm_svg)

    back = (bw, bh, "full_back", svg_wrap(bw, bh, "\n".join(parts)))
    return {"front": front, "back": back}


def art_61_noir_giant_tao_back(variant: str) -> dict:
    """61 — Monumental Raw Tao on Noir: Left-chest Boostao + bar front, giant 6.6" electric Tao + Cream bar back."""
    # Front (3.5" × 1.15" left chest): crisp Boostao + flush Tao Blue bar
    fw, fh = 3.50, 1.15
    Wf = fw * 72.0  # 252.0 pt
    front_wm, _ = boostao_wordmark_bar(
        cx=Wf * 0.5,
        baseline_y=53.0,
        font_size=62.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=8.4,
        bar_gap=13.0,
    )
    front = (fw, fh, "left_chest", svg_wrap(fw, fh, front_wm))

    # Back (8.8" × 9.4"): giant 6.6" raw electric Tao (Tao Blue + crisp White glasses) above ONE Cream bar
    bw, bh = 8.8, 9.4
    W = bw * 72.0  # 633.6 pt
    cx = W * 0.5

    # Official 24×24 visual bounds: w = 18.76/24 * size, h = 19.15/24 * size
    # size = 590pt -> exact 6.54" optical height × 6.41" optical width (monumental!)
    tao_size = 590.0
    tao_opt_w = (18.76 / 24.0) * tao_size  # 461.18 pt
    tao_cy = 276.0  # optical top ≈ 40.6, optical bottom ≈ 511.4

    bar_x = cx - tao_opt_w * 0.5
    bar_y = 598.0
    bar_h = 18.0

    parts = [
        _tao_centered(cx, tao_cy, tao_size, TAO_BLUE, WHITE),
        f'<rect x="{bar_x:.2f}" y="{bar_y:.2f}" width="{tao_opt_w:.2f}" height="{bar_h:.2f}" '
        f'rx="{bar_h * 0.5:.2f}" fill="{CREAM}"/>',
    ]
    back = (bw, bh, "full_back", svg_wrap(bw, bh, "\n".join(parts)))
    return {"front": front, "back": back}


def art_62_noir_offset_boostao_glider(variant: str) -> dict:
    """62 — Offset Boostao + Glider Front Hero + Back-Neck Tao on stocked Noir."""
    # Front (10.4" × 4.8" center chest): oversized Boostao (Cream) + sharp Tao Blue offset shadow + soaring glider over 'ao'
    fw, fh = 10.4, 4.8
    W = fw * 72.0  # 748.8 pt
    cx = W * 0.5

    fs = 184.0
    m = measure_wordmark("Boostao", fs)
    ink_mid = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    dx, dy = 10.0, 10.0
    # Center the combined foreground + shadow optical silhouette horizontally
    text_x = cx - ink_mid - dx * 0.5
    base_y = 294.0

    # Crisp soaring paper plane arcing cleanly over the lowercase 'ao' pocket
    arc_d = "M 448.0 144.0 Q 520.0 78.0 596.0 72.0"
    parts = [
        f'<path d="{arc_d}" fill="none" stroke="{TAO_BLUE}" stroke-width="5.2" '
        f'stroke-dasharray="14,12" stroke-linecap="round"/>',
        paper_plane_outline(652.0, 66.0, 2.75, -16.0, CREAM, TAO_BLUE, stroke_w=2.1),
        boostao_wordmark(text_x + dx, base_y + dy, fs, TAO_BLUE, m["letter_spacing"], anchor="start"),
        boostao_wordmark(text_x, base_y, fs, CREAM, m["letter_spacing"], anchor="start"),
    ]
    front = (fw, fh, "center_chest", svg_wrap(fw, fh, "\n".join(parts)))

    # Back neck: standalone Tao (1.45", per François)
    back = _front_tao_only(size_in=1.45, zone="back_neck", body_col=TAO_BLUE, glasses_col=CREAM)
    return {"front": front, "back": back}


def art_63_noir_glider_tbl_back(variant: str) -> dict:
    """63 — Sculptural Origami Glider + THINK. BUILD. LAUNCH. on stocked Noir."""
    # Front (3.5" × 1.15" left chest): optically locked Tao + Boostao lockup
    fw, fh = 3.50, 1.15
    Wf = fw * 72.0  # 252.0 pt
    lock_w = 222.0
    tao_s, fs_f, gap_f = solve_lockup_scale_for_width(lock_w)
    front_lock, _ = boostao_lockup(
        x=(Wf - lock_w) * 0.5,
        y=12.0,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=CREAM,
        bar_style="single",
        font_size=fs_f,
        gap=gap_f,
        bar_h=6.8,
    )
    front = (fw, fh, "left_chest", svg_wrap(fw, fh, front_lock))

    # Back (10.2" × 10.0"): large sculptural zero-bleed origami glider banking upward along bold sweeping arc
    # directly above bold centered THINK. BUILD. LAUNCH. (Cream + Tao Blue LAUNCH.)
    bw, bh = 10.2, 10.0
    W = bw * 72.0  # 734.4 pt
    cx = W * 0.5

    # Single bold sweeping flight arc launching from lower-left up toward the glider's tail notch
    # Glider at (492, 198), scale=8.4, angle=-26° -> tail notch at (430, 237), bottom tail at (366, 319)
    # Arc stops at (356, 296) -> clear open air before tail notch, zero collision with lower wing!
    arc_d = "M 74.0 456.0 C 174.0 426.0, 274.0 364.0, 356.0 296.0"

    # Calibrated directly against rsvg-convert (fs=55.0, ls=0.6, dx=8.0 between words):
    # exact symmetric 14.5pt word gaps, total optical ink width = 639.00pt, center bias = -1.20pt.
    tbl_fs = 55.0
    tbl_ls = 0.60
    tbl_text_x = cx + 1.20
    bar_w = 639.00
    bar_x = cx - bar_w * 0.5
    tbl_y = 594.0

    parts = [
        f'<path d="{arc_d}" fill="none" stroke="{TAO_BLUE}" stroke-width="8.5" '
        f'stroke-dasharray="22,16" stroke-linecap="round"/>',
        paper_plane_outline(492.0, 198.0, 8.4, -26.0, CREAM, TAO_BLUE, stroke_w=1.38),
        (
            f'<text x="{tbl_text_x:.2f}" y="{tbl_y:.2f}" text-anchor="middle" '
            f'font-family="Outfit" font-weight="800" font-size="{tbl_fs:.2f}" '
            f'letter-spacing="{tbl_ls:.2f}">'
            f'<tspan fill="{CREAM}">THINK.</tspan>'
            f'<tspan fill="{CREAM}" dx="8.0"> BUILD.</tspan>'
            f'<tspan fill="{TAO_BLUE}" dx="8.0"> LAUNCH.</tspan>'
            f"</text>"
        ),
        f'<rect x="{bar_x:.2f}" y="{tbl_y + 26.0:.2f}" width="{bar_w:.2f}" height="12.0" '
        f'rx="6.0" fill="{TAO_BLUE}"/>',
    ]
    back = (bw, bh, "full_back", svg_wrap(bw, bh, "\n".join(parts)))
    return {"front": front, "back": back}


# ---------------------------------------------------------------------------
# Batch 4 Registry — Noir Bold Statement & Geometric Tees (Options 58–63)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "58",
        "slug": "58-noir-gros-boostao-front",
        "name": "Gros BOOSTAO Front",
        "sub": "Monumental uppercase BOOSTAO + flush Tao Blue bar front, standalone Tao back neck",
        "batch": 4,
        "category": "glider",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Pure Swiss streetwear authority on stocked Noir: monumental uppercase BOOSTAO in warm "
            "Sunlit Cream with razor-tight Outfit ExtraBold tracking, grounded by ONE optically flush "
            "thick Tao Blue bar across the chest and a standalone Tao mark at the back neck."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 58 (Gros BOOSTAO Front).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine centrée (10.60\" × 3.20\"): Grand BOOSTAO majuscule Crème + barre Bleu Tao alignée au pixel.\n"
            "• Nuque dos (1.50\" × 1.50\"): Icône Tao seule (Bleu Tao + lunettes Crème).\n"
            "Fichiers PDF vectoriels: 58-noir-gros-boostao-front-front.pdf & 58-noir-gros-boostao-front-back.pdf."
        ),
        "builder": art_58_noir_gros_boostao_front,
    },
    {
        "num": "59",
        "slug": "59-noir-gros-boostao-back",
        "name": "Gros BOOSTAO Back",
        "sub": "Raw Tao left chest + massive shoulder-blade BOOSTAO, flush bar & soaring glider",
        "batch": 4,
        "category": "glider",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Clean raw Tao left-chest hit up front; across the upper shoulder blades on the back, "
            "a massive uppercase BOOSTAO in Sunlit Cream anchored by an optically flush Tao Blue ribbon "
            "bar with a zero-bleed origami paper plane lifting cleanly off the top-right corner above the O."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 59 (Gros BOOSTAO Back).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule (Bleu Tao + lunettes Crème).\n"
            "• Haut du dos (11.00\" × 4.60\"): Grand BOOSTAO majuscule Crème + barre Bleu Tao alignée + avion en papier au-dessus du O.\n"
            "Fichiers PDF vectoriels: 59-noir-gros-boostao-back-front.pdf & 59-noir-gros-boostao-back-back.pdf."
        ),
        "builder": art_59_noir_gros_boostao_back,
    },
    {
        "num": "60",
        "slug": "60-noir-five-icons-noir",
        "name": "Five Icons Noir",
        "sub": "Option 27 elevated on Noir: 5 room icons in corner brackets + Boostao & flush bar",
        "batch": 4,
        "category": "architectural",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Bruno's Batch 2 favorite elevated onto high-contrast stocked Noir: raw Tao left-chest mark "
            "and a gallery-framed horizontal row of Boostao's five minimal Workshop room icons (Study, "
            "Lounge, Connect, Validate, Launch) inside Swiss corner brackets above bold Boostao + flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 60 (Five Icons Noir).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Icône Tao seule (Bleu Tao + lunettes Crème).\n"
            "• Dos (10.60\" × 7.60\"): Rangée horizontale des 5 icônes d'atelier encadrées par coins architecturaux + Boostao & barre Bleu Tao.\n"
            "Fichiers PDF vectoriels: 60-noir-five-icons-noir-front.pdf & 60-noir-five-icons-noir-back.pdf."
        ),
        "builder": art_60_noir_five_icons_noir,
    },
    {
        "num": "61",
        "slug": "61-noir-giant-tao-back",
        "name": "Monumental Raw Tao",
        "sub": "Boostao + bar left chest, giant 6.6\" electric Tao (White glasses) + Cream bar back",
        "batch": 4,
        "category": "minimal",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 3 Col",
        "setup_badge": "Noir 3-Ink Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Tao Blue", TAO_BLUE), ("Crisp White", WHITE), ("Sunlit Cream", CREAM)],
        "desc": (
            "Pure mascot monumentality on stocked Noir: restrained Boostao + flush Tao Blue bar on the "
            "left chest, paired with a giant 6.6\" raw electric Tao (Tao Blue + crisp White glasses) "
            "floating cleanly with gallery whitespace above one razor-crisp Sunlit Cream architectural bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 61 (Monumental Raw Tao).\n"
            "Décoration: Sérigraphie 3 couleurs (Bleu Tao #11AEED, Blanc Pur #FFFFFF, Crème #F2EFE9).\n"
            "• Poitrine gauche (3.50\" × 1.15\"): Mot-symbole Boostao Crème + barre Bleu Tao alignée.\n"
            "• Dos (8.80\" × 9.40\"): Grand Tao brut 6.6\" (Bleu Tao + lunettes blanches) au-dessus d'une barre Crème centrée.\n"
            "Fichiers PDF vectoriels: 61-noir-giant-tao-back-front.pdf & 61-noir-giant-tao-back-back.pdf."
        ),
        "builder": art_61_noir_giant_tao_back,
    },
    {
        "num": "62",
        "slug": "62-noir-offset-boostao-glider",
        "name": "Offset Boostao Glider",
        "sub": "Oversized Cream Boostao + sharp Tao Blue offset shadow & glider front, Tao back neck",
        "batch": 4,
        "category": "glider",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Bold front-hero streetwear statement on stocked Noir: oversized Sunlit Cream Boostao "
            "casting a razor-sharp architectural Tao Blue offset shadow, crowned by a zero-bleed "
            "origami glider arcing cleanly over the lowercase 'ao', finished with standalone Tao at the back neck."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 62 (Offset Boostao Glider).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine centrée (10.40\" × 4.80\"): Grand Boostao Crème avec ombre décalée Bleu Tao + avion en papier au-dessus du 'ao'.\n"
            "• Nuque dos (1.45\" × 1.45\"): Icône Tao seule (Bleu Tao + lunettes Crème).\n"
            "Fichiers PDF vectoriels: 62-noir-offset-boostao-glider-front.pdf & 62-noir-offset-boostao-glider-back.pdf."
        ),
        "builder": art_62_noir_offset_boostao_glider,
    },
    {
        "num": "63",
        "slug": "63-noir-glider-tbl-back",
        "name": "Origami Glider · TBL",
        "sub": "Tao + Boostao left chest + sculptural origami glider & THINK. BUILD. LAUNCH. back",
        "batch": 4,
        "category": "glider",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": NOIR_TEE_BLANK_LABEL,
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Setup",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Clean Tao + Boostao left-chest lockup up front; on the back, a large sculptural zero-bleed "
            "origami paper plane in Sunlit Cream with a Tao Blue inner fold banking upward along a single "
            "bold sweeping flight arc directly above bold centered THINK. BUILD. LAUNCH."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 63 (Origami Glider · TBL).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.50\" × 1.15\"): Lockup Tao + Boostao + barre Bleu Tao alignée.\n"
            "• Dos complet (10.20\" × 10.00\"): Grand avion origami sculptural + trajectoire ascendante + THINK. BUILD. LAUNCH.\n"
            "Fichiers PDF vectoriels: 63-noir-glider-tbl-back-front.pdf & 63-noir-glider-tbl-back-back.pdf."
        ),
        "builder": art_63_noir_glider_tbl_back,
    },
]

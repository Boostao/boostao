#!/usr/bin/env python3
"""
Boostao Apparel Batch 7 — Track 5: Executive Bleu Marin Crewneck Finalists (Options 141–148).

Synthesizing full team convergence on stocked C'est Beau Heavyweight Crewnecks
(50× Bleu Marin · #11223E, satin Broderie / Embroidery, 100% clean unprinted backs):
  • Nic picked Option 101 or 102; Bruno picked Option 102 ("juste le nounous");
    all three locked capital `B` `Boostao` in Outfit-ExtraBold (NEVER lowercase)
    and 100% clean unprinted backs (`back: None`).
  • Official unmodified 24×24 `TAO_BODY` imported from `primitives.py` (never Cream/White body).
  • Optically calibrated Outfit-ExtraBold wordmarks and mathematically flush underline bars.

The 8 Batch-7 Bleu Marin Crewneck Finalists (Options 141–148):
  • 141 — Navy 101 Capital Double Bar  (3.5" left-chest Boostao + paired Tao Blue & Glow bars)
  • 142 — Navy 102 Micro Tao           (1.35" Lacoste/Polo-scale left-chest raw Tao)
  • 143 — Navy 102 Bold Tao            (1.95" confident left-chest raw Tao for client calls)
  • 144 — Navy 102 Outline Tao         (1.70" ultra-minimal 1-thread Tao Blue outline Tao)
  • 145 — Navy Center Clean No-Bar     (8.0" centered Tao + Boostao, zero underline bar)
  • 146 — Navy Tao Flush Bar           (1.55" raw Tao over one optically flush Tao Blue bar)
  • 147 — Navy Boostao Single Bar      (3.5" left-chest Boostao over one flush Tao Blue bar)
  • 148 — Navy Crest Title TBL         (3.9" left-chest 1.35" Tao + Boostao + Think. Build. Launch.)
"""
from __future__ import annotations

from primitives import (
    CREAM,
    GLOW,
    SWATCH_NAVY,
    TAO_BLUE,
    WHITE,
    boostao_lockup,
    boostao_wordmark,
    boostao_wordmark_bar,
    measure_wordmark,
    pil_font,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
    tao_outline,
    tao_visual_bounds,
)

CREW_NAVY_BLANK_LABEL = "Heavyweight Crewneck (50 Bleu Marin · Stocked)"

BLEU_MARIN_CREW_COLORS = [
    {
        "key": "marin",
        "label": "Bleu Marin",
        "hex": "#11223E",
        "swatch": SWATCH_NAVY,
        "variant": "dark",
        "front_blank": "crew_navy_front",
        "back_blank": "crew_navy_back",
    },
]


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
    """Place official 24×24 Tao mark so its exact optical bounding box is centered on (cx, cy)."""
    s = size / 24.0
    # Visual bounds inside 24×24: x=[2.62..21.38] (mid 12.00), y=[2.40..21.55] (mid 11.975)
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _tao_centered_outline(
    cx: float,
    cy: float,
    size: float,
    stroke_col: str = TAO_BLUE,
    stroke_w: float = 1.75,
) -> str:
    """Place official 24×24 outline Tao mark so its optical bounding box is centered on (cx, cy)."""
    s = size / 24.0
    return tao_outline(cx - 12.00 * s, cy - 11.975 * s, size, stroke_col, stroke_w)


def _front_raw_tao(
    size_in: float,
    body_fill: str = TAO_BLUE,
    glasses_col: str | None = WHITE,
    fill_ratio: float = 0.96,
) -> tuple[float, float, str, str]:
    """Standalone raw official Tao mark centered inside a square left-chest artboard."""
    W = size_in * 72.0
    svg = svg_wrap(
        size_in,
        size_in,
        _tao_centered_filled(W * 0.5, W * 0.5, W * fill_ratio, body_fill, glasses_col),
    )
    return (size_in, size_in, "left_chest", svg)


def _solve_wordmark_fs(target_ink_w: float) -> float:
    """Solve exact Outfit-ExtraBold font_size so 'Boostao' optical ink width equals target_ink_w."""
    m100 = measure_wordmark("Boostao", 100.0)
    return round(100.0 * (target_ink_w / m100["ink_w"]), 2)


def _centered_wordmark_bars_svg(
    w_in: float,
    h_in: float,
    target_ink_w: float,
    text_col: str = CREAM,
    bar_col: str = TAO_BLUE,
    bar_h: float = 7.4,
    bar_gap: float = 10.2,
    rule_col: str | None = None,
    rule_h: float | None = None,
) -> str:
    """Horizontally and vertically center capital-B 'Boostao' + optically flush bar(s)."""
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
    tao_ratio: float = 1.14,
    gap_ratio: float = 0.25,
) -> str:
    """Horizontally and vertically center 'Tao + Boostao' inside (w_in, h_in)."""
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


def _measure_outfit_bold(
    text: str,
    font_size: float,
    tracking_em: float = -0.015,
) -> dict[str, float]:
    """Measure Outfit-Bold optical bounds for crisp Title Case micro tagline alignment."""
    ref_size = 1000
    f_ref = pil_font("Outfit-Bold.ttf", ref_size)
    scale = font_size / ref_size
    ls = round(font_size * tracking_em, 2)

    raw_adv = f_ref.getlength(text) * scale
    adv_w = raw_adv + max(0, len(text) - 1) * ls
    bbox = f_ref.getbbox(text, anchor="ls")
    cap_h = abs(bbox[1]) * scale

    # Calibrated Outfit-Bold sidebearings for 'T' and '.'
    lsb = (0.018 if text.startswith("T") else 0.040) * font_size
    rsb = (0.052 if text.endswith(".") else 0.030) * font_size
    ink_left = lsb
    ink_right = adv_w - rsb
    return {
        "advance_w": adv_w,
        "ink_left_offset": ink_left,
        "ink_right_offset": ink_right,
        "ink_w": max(1.0, ink_right - ink_left),
        "cap_h": cap_h,
        "letter_spacing": ls,
    }


# ---------------------------------------------------------------------------
# OPTIONS 141–148: EXECUTIVE BLEU MARIN CREWNECK FINALISTS (CLEAN BACKS)
# ---------------------------------------------------------------------------

def art_141_navy_101_capital_doublebar(variant: str) -> dict:
    """141 — Exact capital-B upgrade of Nic's favorite 101: 3.5" left-chest Boostao + Tao Blue & Glow bars; clean back."""
    fw, fh = 3.50, 1.15
    front_svg = _centered_wordmark_bars_svg(
        w_in=fw,
        h_in=fh,
        target_ink_w=234.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=7.4,
        bar_gap=10.2,
        rule_col=GLOW,
        rule_h=3.0,
    )
    return {
        "front": (fw, fh, "left_chest", front_svg),
        "back": None,
    }


def art_142_navy_102_micro_tao(variant: str) -> dict:
    """142 — Quiet-luxury Lacoste/Polo scale evolution of Bruno's 102: tight 1.35" left-chest raw Tao; clean back."""
    front = _front_raw_tao(size_in=1.35, body_fill=TAO_BLUE, glasses_col=WHITE, fill_ratio=0.96)
    return {
        "front": front,
        "back": None,
    }


def art_143_navy_102_bold_tao(variant: str) -> dict:
    """143 — Confident 1.95" satin-embroidered raw Tao on left chest for client-call presence; clean back."""
    front = _front_raw_tao(size_in=1.95, body_fill=TAO_BLUE, glasses_col=WHITE, fill_ratio=0.96)
    return {
        "front": front,
        "back": None,
    }


def art_144_navy_102_outline_tao(variant: str) -> dict:
    """144 — Ultra-minimal 1-thread quiet luxury: sleek 1.70" electric Tao Blue outline Tao on left chest; clean back."""
    fw, fh = 1.70, 1.70
    W = fw * 72.0
    svg = svg_wrap(
        fw,
        fh,
        _tao_centered_outline(W * 0.5, W * 0.5, W * 0.94, stroke_col=TAO_BLUE, stroke_w=1.75),
    )
    return {
        "front": (fw, fh, "left_chest", svg),
        "back": None,
    }


def art_145_navy_center_clean_nobar(variant: str) -> dict:
    """145 — Pure gallery minimalism: centered 8.0" Tao + Boostao with ZERO underline bar; clean back."""
    fw, fh = 8.00, 1.80
    front_svg = _centered_lockup_svg(
        w_in=fw,
        h_in=fh,
        lock_w=548.0,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="none",
        tao_ratio=1.14,
        gap_ratio=0.25,
    )
    return {
        "front": (fw, fh, "center_chest", front_svg),
        "back": None,
    }


def art_146_navy_tao_flush_bar(variant: str) -> dict:
    """146 — Subtle text-free pocket mark: 1.55" raw Tao over ONE crisp optically flush Tao Blue bar; clean back."""
    fw, fh = 1.55, 1.85
    W, H = fw * 72.0, fh * 72.0

    tao_size = W * 0.96  # 107.14 pt nominal -> 83.75 pt optical W × 85.49 pt optical H
    s = tao_size / 24.0
    tao_vis_w = 18.76 * s
    tao_vis_h = 19.15 * s

    bar_gap = 12.0
    bar_h = 8.2
    total_h = tao_vis_h + bar_gap + bar_h

    opt_left = (W - tao_vis_w) * 0.5
    opt_top = (H - total_h) * 0.5
    tao_x = opt_left - 2.62 * s
    tao_y = opt_top - 2.40 * s
    tao_left, _, tao_right, tao_bottom = tao_visual_bounds(tao_x, tao_y, tao_size)

    bar_w = tao_right - tao_left
    bar_y = tao_bottom + bar_gap

    inner = "\n".join([
        tao_filled(tao_x, tao_y, tao_size, TAO_BLUE, WHITE),
        (
            f'<rect x="{tao_left:.2f}" y="{bar_y:.2f}" width="{bar_w:.2f}" '
            f'height="{bar_h:.2f}" rx="{bar_h * 0.5:.2f}" fill="{TAO_BLUE}"/>'
        ),
    ])
    return {
        "front": (fw, fh, "left_chest", svg_wrap(fw, fh, inner)),
        "back": None,
    }


def art_147_navy_boostao_single_bar(variant: str) -> dict:
    """147 — Clean 3.5" left-chest Boostao (Cream) over ONE crisp optically flush Tao Blue bar; clean back."""
    fw, fh = 3.50, 1.05
    front_svg = _centered_wordmark_bars_svg(
        w_in=fw,
        h_in=fh,
        target_ink_w=234.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=7.8,
        bar_gap=10.4,
        rule_col=None,
    )
    return {
        "front": (fw, fh, "left_chest", front_svg),
        "back": None,
    }


def art_148_navy_crest_title_tbl(variant: str) -> dict:
    """148 — Executive 3.9" left-chest lockup: 1.35" raw Tao beside Boostao + micro Title Case Think. Build. Launch.; clean back."""
    fw, fh = 3.90, 1.35
    W, H = fw * 72.0, fh * 72.0  # 280.8 × 97.2 pt

    lock_w = 266.0  # 3.69" crisp optical width inside 3.90" artboard
    tao_size = 1.35 * 72.0  # exact 1.35" nominal Tao mark (97.2 pt -> 75.98 × 77.56 pt optical)
    s = tao_size / 24.0
    tao_vis_w = 18.76 * s
    tao_vis_h = 19.15 * s

    col_gap = 14.5
    right_col_w = lock_w - tao_vis_w - col_gap

    # Solve exact font sizes so BOTH 'Boostao' and 'Think. Build. Launch.' match right_col_w optically
    fs_word = _solve_wordmark_fs(right_col_w)
    m_word = measure_wordmark("Boostao", fs_word)

    tbl_part1 = "Think. Build."
    tbl_part2 = "Launch."
    tbl_full = f"{tbl_part1} {tbl_part2}"
    tbl_track = -0.015
    # Measure the three words cleanly with explicit space so librsvg never collapses tspan whitespace
    m_tbl_100 = _measure_outfit_bold(tbl_full, 100.0, tbl_track)
    fs_tbl = round(100.0 * (right_col_w / m_tbl_100["ink_w"]), 2)
    m_tbl = _measure_outfit_bold(tbl_full, fs_tbl, tbl_track)
    m_part2 = _measure_outfit_bold(tbl_part2, fs_tbl, tbl_track)

    # Vertical stack of right column centered against Tao's optical midpoint
    row_gap = 13.5
    stack_h = m_word["cap_h"] + row_gap + m_tbl["cap_h"]

    x_left = (W - lock_w) * 0.5
    tao_opt_top = (H - tao_vis_h) * 0.5
    tao_x = x_left - 2.62 * s
    tao_y = tao_opt_top - 2.40 * s
    _, tao_top, tao_right, tao_bottom = tao_visual_bounds(tao_x, tao_y, tao_size)
    tao_mid_y = 0.5 * (tao_top + tao_bottom)

    col_left = tao_right + col_gap
    col_right = col_left + right_col_w
    stack_top = tao_mid_y - 0.5 * stack_h + 1.0  # +1pt optical balance under Tao's ears
    word_baseline_y = stack_top + m_word["cap_h"]
    tbl_baseline_y = word_baseline_y + row_gap + m_tbl["cap_h"]

    word_x = col_left - m_word["ink_left_offset"]
    tbl_x1 = col_left - m_tbl["ink_left_offset"]
    # Flush-right 'Launch.' onto col_right (exact match with Boostao's right edge) with identical word gap
    tbl_x2 = col_right - m_part2["ink_right_offset"]

    tbl_svg = "\n".join([
        (
            f'<text x="{tbl_x1:.2f}" y="{tbl_baseline_y:.2f}" text-anchor="start" '
            f'font-family="Outfit" font-weight="700" font-size="{fs_tbl:.2f}" '
            f'letter-spacing="{m_tbl["letter_spacing"]:.2f}" fill="{CREAM}">{tbl_part1}</text>'
        ),
        (
            f'<text x="{tbl_x2:.2f}" y="{tbl_baseline_y:.2f}" text-anchor="start" '
            f'font-family="Outfit" font-weight="700" font-size="{fs_tbl:.2f}" '
            f'letter-spacing="{m_tbl["letter_spacing"]:.2f}" fill="{TAO_BLUE}">{tbl_part2}</text>'
        ),
    ])

    inner = "\n".join([
        tao_filled(tao_x, tao_y, tao_size, TAO_BLUE, WHITE),
        boostao_wordmark(word_x, word_baseline_y, fs_word, CREAM, m_word["letter_spacing"], anchor="start"),
        tbl_svg,
    ])
    return {
        "front": (fw, fh, "left_chest", svg_wrap(fw, fh, inner)),
        "back": None,
    }


# ---------------------------------------------------------------------------
# BATCH 7 TRACK 5 REGISTRY — EXECUTIVE BLEU MARIN CREWNECKS (OPTIONS 141–148)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "141",
        "slug": "141-navy-101-capital-doublebar",
        "name": "Navy 101 Capital Double Bar",
        "sub": "Capital-B upgrade of 101: 3.5\" left-chest Boostao + paired bars · clean back",
        "batch": 7,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Sky Glow", GLOW),
        ],
        "desc": (
            "Direct capital-B finalist upgrade of Nic's favourite Option 101 on stocked Bleu Marin: "
            "crisp 3.5\" left-chest Boostao in Sunlit Cream (Outfit ExtraBold) resting over "
            "mathematically flush paired Tao Blue and Sky Glow satin bars — 100% clean unprinted back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 141 (Navy 101 Capital Double Bar).\n"
            "Décoration: Broderie poitrine 3 fils seulement (Crème #F2EFE9, Bleu Tao #11AEED, Bleu Ciel #7CE3FF) — dos vierge.\n"
            "• Poitrine gauche (3.50\" × 1.15\"): Mot-symbole Boostao (Crème) + double barre alignée (Bleu Tao + Bleu Ciel).\n"
            "Fichier PDF vectoriel (polices vectorisées): 141-navy-101-capital-doublebar-front.pdf."
        ),
        "builder": art_141_navy_101_capital_doublebar,
    },
    {
        "num": "142",
        "slug": "142-navy-102-micro-tao",
        "name": "Navy 102 Micro Tao",
        "sub": "Lacoste/Polo scale evolution of 102: tight 1.35\" left-chest Tao · clean back",
        "batch": 7,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Quiet-luxury Lacoste/Polo-scale refinement of Bruno's favourite Option 102 on stocked "
            "Bleu Marin: tight, razor-crisp 1.35\" satin-embroidered raw Tao (Tao Blue + Crisp White "
            "glasses) on left chest — zero text, zero noise, 100% clean unprinted back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 142 (Navy 102 Micro Tao).\n"
            "Décoration: Broderie poitrine 2 fils seulement (Bleu Tao #11AEED, Blanc #FFFFFF) — dos vierge.\n"
            "• Poitrine gauche (1.35\" × 1.35\"): Micro-logo Tao brodé au point satin format discret (sans texte).\n"
            "Fichier PDF vectoriel (polices vectorisées): 142-navy-102-micro-tao-front.pdf."
        ),
        "builder": art_142_navy_102_micro_tao,
    },
    {
        "num": "143",
        "slug": "143-navy-102-bold-tao",
        "name": "Navy 102 Bold Tao",
        "sub": "Confident 1.95\" left-chest Tao for clear presence on client calls · clean back",
        "batch": 7,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Confident executive scale-up of Option 102 on stocked Bleu Marin: bold 1.95\" "
            "satin-embroidered raw Tao (Tao Blue + Crisp White glasses) on left chest that reads "
            "unmistakably across boardrooms and client video calls — 100% clean unprinted back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 143 (Navy 102 Bold Tao).\n"
            "Décoration: Broderie poitrine 2 fils seulement (Bleu Tao #11AEED, Blanc #FFFFFF) — dos vierge.\n"
            "• Poitrine gauche (1.95\" × 1.95\"): Logo Tao affirmé brodé au point satin (sans texte).\n"
            "Fichier PDF vectoriel (polices vectorisées): 143-navy-102-bold-tao-front.pdf."
        ),
        "builder": art_143_navy_102_bold_tao,
    },
    {
        "num": "144",
        "slug": "144-navy-102-outline-tao",
        "name": "Navy 102 Outline Tao",
        "sub": "1-thread quiet luxury: sleek 1.70\" electric Tao Blue outline Tao · clean back",
        "batch": 7,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 1 Thread",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Ultra-minimal single-thread quiet luxury on stocked Bleu Marin: sleek 1.70\" satin-line "
            "outline Tao stitched exclusively in electric Tao Blue so the deep navy fleece breathes "
            "right through the silhouette — 1-thread setup, 100% clean unprinted back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 144 (Navy 102 Outline Tao).\n"
            "Décoration: Broderie poitrine 1 fil seulement (Bleu Tao #11AEED) — dos vierge.\n"
            "• Poitrine gauche (1.70\" × 1.70\"): Contour vectoriel Tao brodé en Bleu Tao (sans texte).\n"
            "Fichier PDF vectoriel (polices vectorisées): 144-navy-102-outline-tao-front.pdf."
        ),
        "builder": art_144_navy_102_outline_tao,
    },
    {
        "num": "145",
        "slug": "145-navy-center-clean-nobar",
        "name": "Navy Center Clean No-Bar",
        "sub": "Pure gallery minimalism: 8.0\" centered Tao + Boostao, zero bar · clean back",
        "batch": 7,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Pure gallery-grade minimalism on stocked Bleu Marin: centered 8.0\" official Tao "
            "(Tao Blue + Crisp White glasses) paired with capital-B Boostao in Sunlit Cream "
            "(Outfit ExtraBold) stripped of all underline bars — 100% clean unprinted back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 145 (Navy Center Clean No-Bar).\n"
            "Décoration: Broderie poitrine 3 fils seulement (Crème #F2EFE9, Bleu Tao #11AEED, Blanc #FFFFFF) — dos vierge.\n"
            "• Poitrine centre (8.00\" × 1.80\"): Lockup centré Tao + Boostao sans barre de soulignement.\n"
            "Fichier PDF vectoriel (polices vectorisées): 145-navy-center-clean-nobar-front.pdf."
        ),
        "builder": art_145_navy_center_clean_nobar,
    },
    {
        "num": "146",
        "slug": "146-navy-tao-flush-bar",
        "name": "Navy Tao Flush Bar",
        "sub": "Text-free pocket mark: 1.55\" raw Tao over one flush Tao Blue bar · clean back",
        "batch": 7,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Architectural text-free pocket mark on stocked Bleu Marin: crisp 1.55\" satin-embroidered "
            "raw Tao (Tao Blue + Crisp White glasses) anchored neatly over ONE mathematically flush "
            "Tao Blue underline bar — zero text, 100% clean unprinted back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 146 (Navy Tao Flush Bar).\n"
            "Décoration: Broderie poitrine 2 fils seulement (Bleu Tao #11AEED, Blanc #FFFFFF) — dos vierge.\n"
            "• Poitrine gauche (1.55\" × 1.85\"): Logo Tao seul au-dessus d'une barre Bleu Tao parfaitement alignée.\n"
            "Fichier PDF vectoriel (polices vectorisées): 146-navy-tao-flush-bar-front.pdf."
        ),
        "builder": art_146_navy_tao_flush_bar,
    },
    {
        "num": "147",
        "slug": "147-navy-boostao-single-bar",
        "name": "Navy Boostao Single Bar",
        "sub": "Clean 3.5\" left-chest Boostao over one flush Tao Blue bar · clean back",
        "batch": 7,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 2 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
        ],
        "desc": (
            "Restrained 2-thread executive pocket signature on stocked Bleu Marin: clean 3.5\" "
            "left-chest capital-B Boostao in Sunlit Cream (Outfit ExtraBold) anchored by ONE "
            "optically flush Tao Blue satin bar — no icon, 100% clean unprinted back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 147 (Navy Boostao Single Bar).\n"
            "Décoration: Broderie poitrine 2 fils seulement (Crème #F2EFE9, Bleu Tao #11AEED) — dos vierge.\n"
            "• Poitrine gauche (3.50\" × 1.05\"): Mot-symbole Boostao (Crème) + barre simple Bleu Tao alignée.\n"
            "Fichier PDF vectoriel (polices vectorisées): 147-navy-boostao-single-bar-front.pdf."
        ),
        "builder": art_147_navy_boostao_single_bar,
    },
    {
        "num": "148",
        "slug": "148-navy-crest-title-tbl",
        "name": "Navy Crest Title TBL",
        "sub": "3.9\" crest: 1.35\" Tao + Boostao & micro Think. Build. Launch. · clean back",
        "batch": 7,
        "category": "tbl",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "Front-Only Embroidery",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Executive 3.9\" left-chest conference crest on stocked Bleu Marin: 1.35\" raw Tao "
            "(Tao Blue + Crisp White glasses) beside optically aligned capital-B Boostao (Sunlit Cream) "
            "and compact Title Case Think. Build. Launch. (Cream + Tao Blue Launch.) — clean back."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 148 (Navy Crest Title TBL).\n"
            "Décoration: Broderie poitrine 3 fils seulement (Crème #F2EFE9, Bleu Tao #11AEED, Blanc #FFFFFF) — dos vierge.\n"
            "• Poitrine gauche (3.90\" × 1.35\"): Lockup Tao 1.35\" + Boostao (Crème) + Think. Build. Launch. (Launch. Bleu Tao).\n"
            "Fichier PDF vectoriel (polices vectorisées): 148-navy-crest-title-tbl-front.pdf."
        ),
        "builder": art_148_navy_crest_title_tbl,
    },
]

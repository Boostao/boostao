#!/usr/bin/env python3
"""
Boostao Apparel Batch 4 — Team Convergence: Bleu Marin Crewnecks (Options 40–45).

6 clean, restrained, executive-casual embroidery editions on C'est Beau's stocked
Heavyweight Crewneck in Bleu Marin (50× single-colourway setup):

  • 40 — Studio Center Tao         (8.4" centered Tao + Boostao + single bar + 1.5" Tao back neck)
  • 41 — Double Bar Tao            (3.5" left-chest Boostao + paired Tao Blue/Glow bars + 1.5" Tao neck)
  • 42 — Center Wordmark Tao       (7.2" centered Boostao + single flush bar + 1.55" Tao back neck)
  • 43 — Pocket Tao & TBL Neck     (1.65" left-chest Tao + 3.9" micro THINK. BUILD. LAUNCH. back neck)
  • 44 — Stacked Chest Clean       (Compact Tao 1.7" over Boostao 4.8" + flush bar, clean blank back)
  • 45 — Left Crest Outline Tao    (3.7" left-chest Tao + Boostao + bar + 1.5" Glow outline Tao neck)

Hard Brand & Production Invariants strictly enforced:
  • Single colourway: Heavyweight Crewneck in Bleu Marin (#11223E, 50× stocked).
  • Official 24×24 Tao mark imported from primitives.py (TAO_BLUE solid or GLOW outline — never cream/white body).
  • Optically calibrated Outfit-ExtraBold wordmarks and flush underline bars from primitives.py.
  • 100% flat embroidery thread colours (zero gradients, zero fake coordinates, zero city tags).
  • 0 embedded fonts across all supplier PDFs (Ghostscript -dNoOutputFonts).
"""
from __future__ import annotations

from primitives import (
    CREAM,
    GLOW,
    TAO_BLUE,
    WHITE,
    boostao_lockup,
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
        "swatch": "#11223E",
        "variant": "dark",
        "front_blank": "crew_navy_front",
        "back_blank": "crew_navy_back",
    },
]


# ---------------------------------------------------------------------------
# Optically Calibrated Shared Helpers
# ---------------------------------------------------------------------------

def _tao_centered_filled(
    cx: float,
    cy: float,
    size: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = WHITE,
) -> str:
    """Place official filled Tao mark so its optical bounding box is centered on (cx, cy)."""
    s = size / 24.0
    # Visual bounds in 24x24: x=[2.62..21.38] (mid 12.00), y=[2.40..21.55] (mid 11.975)
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _tao_centered_outline(
    cx: float,
    cy: float,
    size: float,
    stroke_col: str = GLOW,
    stroke_w: float = 1.85,
) -> str:
    """Place official outline Tao mark so its optical bounding box is centered on (cx, cy)."""
    s = size / 24.0
    return tao_outline(cx - 12.00 * s, cy - 11.975 * s, size, stroke_col, stroke_w)


def _back_neck_tao_filled(
    size_in: float = 1.50,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = WHITE,
) -> tuple[float, float, str, str]:
    """Standalone embroidered Tao at back neck (centered optically inside size_in square)."""
    W = size_in * 72.0
    # Optical bounds span 78.2% W x 79.8% H of nominal size -> size = 0.96 * W leaves crisp margin
    svg = svg_wrap(
        size_in,
        size_in,
        _tao_centered_filled(W * 0.5, W * 0.5, W * 0.96, body_fill, glasses_stroke),
    )
    return (size_in, size_in, "back_neck", svg)


def _solve_wordmark_font_size(target_ink_w: float, text: str = "Boostao") -> float:
    """Solve exact Outfit-ExtraBold font_size so wordmark optical ink width equals target_ink_w."""
    m100 = measure_wordmark(text, 100.0)
    return round(100.0 * (target_ink_w / m100["ink_w"]), 2)


def _centered_lockup_svg(
    w_in: float,
    h_in: float,
    lock_w: float,
    ink_col: str = CREAM,
    accent_col: str = TAO_BLUE,
    glasses_col: str | None = WHITE,
    bar_style: str = "single",
    rule_col: str | None = None,
    bar_h: float | None = None,
    rule_h: float | None = None,
    tao_ratio: float = 1.14,
    gap_ratio: float = 0.25,
) -> str:
    """Horizontally and vertically center an optically flush Tao + Boostao lockup inside (w_in, h_in)."""
    W, H = w_in * 72.0, h_in * 72.0
    tao_s, fs, gap = solve_lockup_scale_for_width(lock_w, tao_ratio=tao_ratio, gap_ratio=gap_ratio)
    x = (W - lock_w) * 0.5
    # First pass at y=0 to obtain exact optical lockup height
    _, probe = boostao_lockup(
        x=x,
        y=0.0,
        tao_size=tao_s,
        ink_col=ink_col,
        accent_col=accent_col,
        glasses_col=glasses_col,
        bar_style=bar_style,
        rule_col=rule_col,
        font_size=fs,
        gap=gap,
        bar_h=bar_h,
        rule_h=rule_h,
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
        rule_col=rule_col,
        font_size=fs,
        gap=gap,
        bar_h=bar_h,
        rule_h=rule_h,
    )
    return svg_wrap(w_in, h_in, inner)


def _centered_wordmark_bar_svg(
    w_in: float,
    h_in: float,
    target_ink_w: float,
    text_col: str = CREAM,
    bar_col: str = TAO_BLUE,
    bar_h: float | None = None,
    bar_gap: float | None = None,
    rule_col: str | None = None,
    rule_h: float | None = None,
) -> str:
    """Horizontally and vertically center Boostao + flush underline bar(s) inside (w_in, h_in)."""
    W, H = w_in * 72.0, h_in * 72.0
    fs = _solve_wordmark_font_size(target_ink_w)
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
    # probe["top"] == -cap_h when baseline_y == 0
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


# ---------------------------------------------------------------------------
# THE 6 BATCH-4 BLEU MARIN CREWNECK DESIGNS (OPTIONS 40–45)
# ---------------------------------------------------------------------------

def art_40_navy_studio_center_tao(variant: str) -> dict:
    """40 — Evolution of Option 22 on Bleu Marin: centered 8.4" Tao + Boostao + single flush bar + 1.5" Tao back neck."""
    fw, fh = 8.40, 2.35
    front_svg = _centered_lockup_svg(
        w_in=fw,
        h_in=fh,
        lock_w=574.0,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="single",
        bar_h=14.8,
        tao_ratio=1.14,
        gap_ratio=0.25,
    )
    back = _back_neck_tao_filled(1.50, TAO_BLUE, WHITE)
    return {
        "front": (fw, fh, "center_chest", front_svg),
        "back": back,
    }


def art_41_navy_double_bar_tao(variant: str) -> dict:
    """41 — Evolution of Option 13 on Bleu Marin: left-chest 3.5" Boostao + paired Tao Blue & Glow bars + 1.5" Tao neck."""
    fw, fh = 3.50, 1.15
    front_svg = _centered_wordmark_bar_svg(
        w_in=fw,
        h_in=fh,
        target_ink_w=228.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=7.4,
        bar_gap=10.5,
        rule_col=GLOW,
        rule_h=2.8,
    )
    back = _back_neck_tao_filled(1.50, TAO_BLUE, WHITE)
    return {
        "front": (fw, fh, "left_chest", front_svg),
        "back": back,
    }


def art_42_navy_center_wordmark_tao(variant: str) -> dict:
    """42 — Ultra-clean executive crewneck: bold centered 7.2" Boostao + single flush bar (no front icon) + 1.55" Tao neck."""
    fw, fh = 7.20, 2.15
    front_svg = _centered_wordmark_bar_svg(
        w_in=fw,
        h_in=fh,
        target_ink_w=488.0,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=15.5,
        bar_gap=22.0,
        rule_col=None,
    )
    back = _back_neck_tao_filled(1.55, TAO_BLUE, WHITE)
    return {
        "front": (fw, fh, "center_chest", front_svg),
        "back": back,
    }


def art_43_navy_pocket_tao_tbl_neck(variant: str) -> dict:
    """43 — Quiet luxury: standalone 1.65" Tao on left chest + crisp micro 3.9" THINK. BUILD. LAUNCH. at back neck."""
    fw, fh = 1.65, 1.65
    Wf = fw * 72.0
    front_svg = svg_wrap(
        fw,
        fh,
        _tao_centered_filled(Wf * 0.5, Wf * 0.5, Wf * 0.96, TAO_BLUE, WHITE),
    )

    # Back Neck: 3.90" x 0.60" (280.8 x 43.2 pt) — micro THINK. BUILD. LAUNCH. (Outfit ExtraBold)
    # Render each word explicitly so inter-word spacing is 100% identical (no rsvg tspan space collapse)
    bw, bh = 3.90, 0.60
    Wb, Hb = bw * 72.0, bh * 72.0
    words = [("THINK.", CREAM), ("BUILD.", CREAM), ("LAUNCH.", TAO_BLUE)]
    ref_size = 1000
    f_ref = pil_font("Outfit-ExtraBold.ttf", ref_size)
    tracking_em = 0.065
    word_gap_em = 0.42  # crisp, deliberate word gap identical between THINK./BUILD. and BUILD./LAUNCH.

    def _adv_1000(w: str) -> float:
        return f_ref.getlength(w) + max(0, len(w) - 1) * (ref_size * tracking_em)

    word_advs_1000 = [_adv_1000(w) for w, _ in words]
    total_adv_1000 = sum(word_advs_1000) + (len(words) - 1) * (ref_size * word_gap_em)
    target_w = 256.0  # leaves 12.4 pt clean margin on each side of 280.8 pt canvas
    fs = round(ref_size * (target_w / total_adv_1000), 2)
    scale = fs / ref_size
    ls = round(fs * tracking_em, 2)
    word_gap = round(fs * word_gap_em, 2)

    bbox = f_ref.getbbox("THINK. BUILD. LAUNCH.", anchor="ls")
    cap_h = abs(bbox[1]) * scale
    baseline_y = (Hb + cap_h) * 0.5

    # Position each word start optically centered across Wb
    word_ws = [a * scale for a in word_advs_1000]
    total_w = sum(word_ws) + (len(words) - 1) * word_gap
    cur_x = (Wb - total_w) * 0.5
    text_parts: list[str] = []
    for (w_txt, w_col), w_w in zip(words, word_ws):
        text_parts.append(
            f'<text x="{cur_x:.2f}" y="{baseline_y:.2f}" text-anchor="start" '
            f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
            f'letter-spacing="{ls:.2f}" fill="{w_col}">{w_txt}</text>'
        )
        cur_x += w_w + word_gap

    back_svg = svg_wrap(bw, bh, "\n".join(text_parts))
    return {
        "front": (fw, fh, "left_chest", front_svg),
        "back": (bw, bh, "back_neck", back_svg),
    }


def art_44_navy_stacked_chest_clean(variant: str) -> dict:
    """44 — Compact centered vertical chest stack: Tao 1.7" over Boostao 4.8" + flush bar; 100% clean unprinted back."""
    fw, fh = 4.80, 3.30
    W, H = fw * 72.0, fh * 72.0
    cx = W * 0.5

    # Top: Official Tao (1.70" = 122.4 pt grid, TAO_BLUE + WHITE glasses)
    tao_size = 122.4
    s = tao_size / 24.0
    tao_vis_h = (19.15 / 24.0) * tao_size  # 97.67 pt

    # Bottom: Boostao (CREAM) + single flush TAO_BLUE bar spanning ~4.42" optical ink inside 4.80"
    fs = _solve_wordmark_font_size(318.0)
    bar_h = 11.8
    bar_gap = 16.5
    _, wm_probe = boostao_wordmark_bar(
        cx=cx,
        baseline_y=0.0,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    wm_total_h = wm_probe["bottom"] - wm_probe["top"]
    stack_gap = 22.0
    combined_h = tao_vis_h + stack_gap + wm_total_h
    top_y = (H - combined_h) * 0.5

    # Position Tao so its optical top == top_y and optical center_x == cx
    tao_x = cx - 12.00 * s
    tao_y = top_y - 2.40 * s
    _, _, _, tao_bottom = tao_visual_bounds(tao_x, tao_y, tao_size)

    # Position Boostao so its cap top == tao_bottom + stack_gap
    wm_top_y = tao_bottom + stack_gap
    baseline_y = wm_top_y - wm_probe["top"]
    wm_svg, _ = boostao_wordmark_bar(
        cx=cx,
        baseline_y=baseline_y,
        font_size=fs,
        text_col=CREAM,
        bar_col=TAO_BLUE,
        bar_h=bar_h,
        bar_gap=bar_gap,
    )
    front_svg = svg_wrap(
        fw,
        fh,
        tao_filled(tao_x, tao_y, tao_size, TAO_BLUE, WHITE) + "\n" + wm_svg,
    )
    return {
        "front": (fw, fh, "center_chest", front_svg),
        "back": None,
    }


def art_45_navy_left_crest_outline_tao(variant: str) -> dict:
    """45 — Executive left-chest 3.7" Tao + Boostao + flush bar + sleek architectural 1.5" Glow tao_outline at back neck."""
    fw, fh = 3.70, 1.15
    front_svg = _centered_lockup_svg(
        w_in=fw,
        h_in=fh,
        lock_w=244.0,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=WHITE,
        bar_style="single",
        bar_h=6.6,
        tao_ratio=1.14,
        gap_ratio=0.25,
    )

    bw, bh = 1.50, 1.50
    Wb = bw * 72.0
    back_svg = svg_wrap(
        bw,
        bh,
        _tao_centered_outline(Wb * 0.5, Wb * 0.5, Wb * 0.95, GLOW, stroke_w=1.85),
    )
    return {
        "front": (fw, fh, "left_chest", front_svg),
        "back": (bw, bh, "back_neck", back_svg),
    }


# ---------------------------------------------------------------------------
# Batch 4 Bleu Marin Crewneck Registry (Options 40–45)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "40",
        "slug": "40-navy-studio-center-tao",
        "name": "Navy Studio Center Tao",
        "sub": "Centered Tao + Boostao & single bar + standalone Tao back neck",
        "batch": 4,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "50× Bleu Marin Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Evolution of Nic's favourite Option 22 tailored exclusively to C'est Beau's stocked "
            "Bleu Marin heavyweight crewneck: crisp 8.4\" centered Tao + Boostao embroidery in "
            "Sunlit Cream and electric Tao Blue (with Crisp White glasses) over ONE optically "
            "flush underline bar, finished with a standalone 1.5\" Tao at the back neck."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 40 (Navy Studio Center Tao).\n"
            "Décoration: Broderie 3 fils (Crème #F2EFE9, Bleu Tao #11AEED, Blanc #FFFFFF).\n"
            "• Poitrine centre (8.40\" × 2.35\"): Lockup Tao + Boostao sur une seule barre Bleu Tao alignée.\n"
            "• Nuque dos (1.50\" × 1.50\", 1.4\" sous le col): Logo Tao seul (Bleu Tao + lunettes Blanc).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 40-navy-studio-center-tao-front.pdf & 40-navy-studio-center-tao-back.pdf."
        ),
        "builder": art_40_navy_studio_center_tao,
    },
    {
        "num": "41",
        "slug": "41-navy-double-bar-tao",
        "name": "Navy Double Bar Tao",
        "sub": "Left-chest Boostao + paired Tao Blue & Glow bars + Tao neck",
        "batch": 4,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 4 Threads",
        "setup_badge": "50× Bleu Marin Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Sky Glow", GLOW),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Evolution of Option 13 refined for Bleu Marin: clean 3.5\" left-chest Boostao "
            "typography in Sunlit Cream over mathematically flush paired Tao Blue and Sky Glow "
            "bars (no front icon), balanced by a standalone 1.5\" embroidered Tao mark below "
            "the back collar."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 41 (Navy Double Bar Tao).\n"
            "Décoration: Broderie 4 fils (Crème #F2EFE9, Bleu Tao #11AEED, Bleu Ciel #7CE3FF, Blanc #FFFFFF).\n"
            "• Poitrine gauche (3.50\" × 1.15\"): Boostao (Crème) + double barre alignée (Bleu Tao + Bleu Ciel).\n"
            "• Nuque dos (1.50\" × 1.50\", 1.4\" sous le col): Logo Tao seul (Bleu Tao + lunettes Blanc).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 41-navy-double-bar-tao-front.pdf & 41-navy-double-bar-tao-back.pdf."
        ),
        "builder": art_41_navy_double_bar_tao,
    },
    {
        "num": "42",
        "slug": "42-navy-center-wordmark-tao",
        "name": "Navy Center Wordmark Tao",
        "sub": "Bold centered Boostao + single flush bar + standalone Tao neck",
        "batch": 4,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "50× Bleu Marin Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Ultra-clean executive crewneck separating wordmark and mascot with gallery-grade "
            "restraint: bold 7.2\" centered Sunlit Cream Boostao embroidery anchored by ONE flush "
            "Tao Blue bar across the chest (zero front icon), signed off by a 1.55\" standalone "
            "Tao at the back neck."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 42 (Navy Center Wordmark Tao).\n"
            "Décoration: Broderie 3 fils (Crème #F2EFE9, Bleu Tao #11AEED, Blanc #FFFFFF).\n"
            "• Poitrine centre (7.20\" × 2.15\"): Mot-symbole Boostao centré (Crème) + barre simple Bleu Tao alignée.\n"
            "• Nuque dos (1.55\" × 1.55\", 1.4\" sous le col): Logo Tao seul (Bleu Tao + lunettes Blanc).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 42-navy-center-wordmark-tao-front.pdf & 42-navy-center-wordmark-tao-back.pdf."
        ),
        "builder": art_42_navy_center_wordmark_tao,
    },
    {
        "num": "43",
        "slug": "43-navy-pocket-tao-tbl-neck",
        "name": "Navy Pocket Tao & TBL Neck",
        "sub": "Standalone Tao left chest + micro THINK. BUILD. LAUNCH. neck",
        "batch": 4,
        "category": "tbl",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 3 Threads",
        "setup_badge": "50× Bleu Marin Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Tao Blue", TAO_BLUE),
            ("Sunlit Cream", CREAM),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Quiet luxury with subtle team manifesto energy: a standalone 1.65\" satin-stitched "
            "Tao (Tao Blue + Crisp White glasses) anchors the left chest, answered below the back "
            "collar by a crisp 3.9\" micro line reading THINK. BUILD. LAUNCH. in Sunlit Cream with "
            "LAUNCH. highlighted in electric Tao Blue."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 43 (Navy Pocket Tao & TBL Neck).\n"
            "Décoration: Broderie 3 fils (Bleu Tao #11AEED, Crème #F2EFE9, Blanc #FFFFFF).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Logo Tao seul (Bleu Tao + lunettes Blanc).\n"
            "• Nuque dos (3.90\" × 0.60\", 1.4\" sous le col): Micro-signature THINK. BUILD. (Crème) LAUNCH. (Bleu Tao).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 43-navy-pocket-tao-tbl-neck-front.pdf & 43-navy-pocket-tao-tbl-neck-back.pdf."
        ),
        "builder": art_43_navy_pocket_tao_tbl_neck,
    },
    {
        "num": "44",
        "slug": "44-navy-stacked-chest-clean",
        "name": "Navy Stacked Chest Clean",
        "sub": "Compact Tao-over-Boostao chest stack — 100% clean blank back",
        "batch": 4,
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
            ("Tao Blue", TAO_BLUE),
            ("Sunlit Cream", CREAM),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Tailored, single-hit front embroidery on stocked Bleu Marin with a 100% clean "
            "unprinted back: a poised 1.7\" official Tao mark sits centered directly over a "
            "compact 4.8\" Sunlit Cream Boostao wordmark and single optically flush Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 44 (Navy Stacked Chest Clean).\n"
            "Décoration: Broderie poitrine 3 fils seulement (Bleu Tao #11AEED, Crème #F2EFE9, Blanc #FFFFFF) — dos vierge.\n"
            "• Poitrine centre (4.80\" × 3.30\"): Empilement vertical centré — Tao (1.7\") au-dessus de Boostao + barre alignée.\n"
            "Fichier PDF vectoriel (polices vectorisées): 44-navy-stacked-chest-clean-front.pdf."
        ),
        "builder": art_44_navy_stacked_chest_clean,
    },
    {
        "num": "45",
        "slug": "45-navy-left-crest-outline-tao",
        "name": "Navy Left Crest Outline Tao",
        "sub": "Executive left-chest lockup + architectural Glow Tao outline neck",
        "batch": 4,
        "category": "minimal",
        "vibe": "blueprint",
        "track": "crew",
        "blank_label": CREW_NAVY_BLANK_LABEL,
        "method": "embroidery",
        "method_label": "Broderie · 4 Threads",
        "setup_badge": "50× Bleu Marin Setup",
        "setup_same": True,
        "hero_side": "front",
        "colors": BLEU_MARIN_CREW_COLORS,
        "swatches": [
            ("Sunlit Cream", CREAM),
            ("Tao Blue", TAO_BLUE),
            ("Sky Glow", GLOW),
            ("Crisp White", WHITE),
        ],
        "desc": (
            "Executive-casual left-chest lockup (3.7\" Tao + Boostao over ONE crisp flush Tao "
            "Blue bar) paired with an architectural 1.5\" Sky Glow (#7CE3FF) blueprint outline "
            "Tao stitched delicately onto the Bleu Marin back yoke."
        ),
        "quote": (
            "Projet Boostao — 50× Crewneck Ouaté (Bleu Marin, en stock) · Option 45 (Navy Left Crest Outline Tao).\n"
            "Décoration: Broderie 4 fils (Crème #F2EFE9, Bleu Tao #11AEED, Bleu Ciel #7CE3FF, Blanc #FFFFFF).\n"
            "• Poitrine gauche (3.70\" × 1.15\"): Lockup Tao + Boostao + barre simple Bleu Tao alignée.\n"
            "• Nuque dos (1.50\" × 1.50\", 1.4\" sous le col): Logo Tao contour architectural (Bleu Ciel #7CE3FF).\n"
            "Fichiers PDF vectoriels (polices vectorisées): 45-navy-left-crest-outline-tao-front.pdf & 45-navy-left-crest-outline-tao-back.pdf."
        ),
        "builder": art_45_navy_left_crest_outline_tao,
    },
]

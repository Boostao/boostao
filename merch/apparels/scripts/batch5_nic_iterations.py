#!/usr/bin/env python3
"""
Boostao Apparel Batch 5 — Nic's Noir Streetwear Trio (Options 64–66).

Three locked-in high-contrast Oversized 190 GSM Tees on stocked Noir (50× Noir,
pure 2-ink Sunlit Cream #F2EFE9 + Tao Blue #11AEED, zero gradients, zero tiny details):
  • 64 — Noir TBL Centered + Glider   (46 × 48 blend: center-aligned big THINK./BUILD./LAUNCH. + compact glider)
  • 65 — Noir Cropped Arch Window     (54 sun-arch outdoor scene in a tall vertical arch window + big bold vertical BOOSTAO)
  • 66 — Noir Cropped Tao Window      (Giant cropped official Tao staring from a bold Cream poster window + heavy flush BOOSTAO)
"""
from __future__ import annotations

import itertools
import math

from primitives import (
    CREAM,
    SWATCH_NOIR,
    TAO_BLUE,
    boostao_lockup,
    moose_svg,
    paper_plane_outline,
    pil_font,
    pine_tree,
    solve_lockup_scale_for_width,
    svg_wrap,
    tao_filled,
)

_CLIP_SEQ = itertools.count(700)

NOIR_ONLY_TEE_COLORS = [
    {
        "key": "noir",
        "label": "Noir",
        "hex": "#161719",
        "swatch": SWATCH_NOIR,
        "variant": "dark",
        "front_blank": "tee_noir_front",
        "back_blank": "tee_noir_back",
    },
]

_OPTICAL_LSB = {
    "T": 0.0180,
    "B": 0.0620,
    "L": 0.0620,
}
_OPTICAL_RSB = {
    ".": 0.0520,
    "K": 0.0080,
    "D": 0.0270,
    "H": 0.0620,
    "O": 0.0320,
}


def _measure_display(
    text: str,
    font_size: float,
    tracking_em: float = -0.02,
) -> dict[str, float]:
    """Exact optical ink bounds for Outfit-ExtraBold uppercase display words."""
    ref_size = 1000
    f_ref = pil_font("Outfit-ExtraBold.ttf", ref_size)
    scale = font_size / ref_size
    ls = round(font_size * tracking_em, 2)

    raw_adv = f_ref.getlength(text) * scale
    adv_w = raw_adv + max(0, len(text) - 1) * ls

    bbox = f_ref.getbbox(text, anchor="ls")
    cap_h = abs(bbox[1]) * scale

    lsb = _OPTICAL_LSB.get(text[0], 0.04) * font_size
    rsb = _OPTICAL_RSB.get(text[-1], 0.04) * font_size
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


def _display_centered(
    cx: float,
    baseline_y: float,
    text: str,
    font_size: float,
    fill: str,
    tracking_em: float = -0.02,
) -> tuple[str, dict[str, float]]:
    m = _measure_display(text, font_size, tracking_em)
    ink_mid = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_mid
    ink_left = text_x + m["ink_left_offset"]
    ink_right = text_x + m["ink_right_offset"]
    svg = (
        f'<text x="{text_x:.2f}" y="{baseline_y:.2f}" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{font_size:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">{text}</text>'
    )
    return svg, {
        "left": ink_left,
        "right": ink_right,
        "width": ink_right - ink_left,
        "top": baseline_y - m["cap_h"],
        "bottom": baseline_y,
        "cap_h": m["cap_h"],
    }


def _tao_centered(
    cx: float,
    cy: float,
    size: float,
    body_fill: str = TAO_BLUE,
    glasses_stroke: str | None = CREAM,
) -> str:
    s = size / 24.0
    return tao_filled(cx - 12.00 * s, cy - 11.975 * s, size, body_fill, glasses_stroke)


def _front_tao_boostao_bar(
    width_in: float = 3.6,
    glasses_col: str = CREAM,
) -> tuple[float, float, str, str]:
    """Crisp left-chest Tao + Boostao + single optically flush Tao Blue bar."""
    fw, fh = width_in, 1.15
    Wf, Hf = fw * 72.0, fh * 72.0
    target_w = round(Wf - 26.0, 2)
    tao_s, fs, gap = solve_lockup_scale_for_width(target_w)
    _, probe = boostao_lockup(
        x=0.0,
        y=0.0,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=glasses_col,
        bar_style="single",
        font_size=fs,
        gap=gap,
        bar_h=6.8,
    )
    y0 = max(6.0, (Hf - probe["height"]) / 2.0)
    lock, _ = boostao_lockup(
        x=(Wf - target_w) / 2.0,
        y=y0,
        tao_size=tao_s,
        ink_col=CREAM,
        accent_col=TAO_BLUE,
        glasses_col=glasses_col,
        bar_style="single",
        font_size=fs,
        gap=gap,
        bar_h=6.8,
    )
    return (fw, fh, "left_chest", svg_wrap(fw, fh, lock))


def _front_tao_only(
    size_in: float = 1.65,
    body_fill: str = TAO_BLUE,
    glasses_col: str | None = CREAM,
) -> tuple[float, float, str, str]:
    W = size_in * 72.0
    svg = svg_wrap(size_in, size_in, _tao_centered(W * 0.5, W * 0.5, W * 0.92, body_fill, glasses_col))
    return (size_in, size_in, "left_chest", svg)


def _cubic_bezier_dots(
    p0: tuple[float, float],
    c1: tuple[float, float],
    c2: tuple[float, float],
    p1: tuple[float, float],
    n_dots: int,
    radius: float,
    fill: str,
) -> str:
    """Arc-length-uniform circular dots along a cubic Bezier."""
    samples = 400
    pts: list[tuple[float, float]] = []
    cum: list[float] = [0.0]
    for i in range(samples + 1):
        t = i / samples
        u = 1.0 - t
        x = (
            u * u * u * p0[0]
            + 3.0 * u * u * t * c1[0]
            + 3.0 * u * t * t * c2[0]
            + t * t * t * p1[0]
        )
        y = (
            u * u * u * p0[1]
            + 3.0 * u * u * t * c1[1]
            + 3.0 * u * t * t * c2[1]
            + t * t * t * p1[1]
        )
        pts.append((x, y))
        if i > 0:
            cum.append(cum[-1] + math.hypot(x - pts[-2][0], y - pts[-2][1]))

    total_len = cum[-1]
    circles: list[str] = []
    for k in range(n_dots):
        target = (k / max(1, n_dots - 1)) * total_len
        idx = 0
        while idx < samples and cum[idx + 1] < target:
            idx += 1
        seg = max(1e-6, cum[idx + 1] - cum[idx])
        frac = (target - cum[idx]) / seg
        dx = pts[idx][0] + frac * (pts[idx + 1][0] - pts[idx][0])
        dy = pts[idx][1] + frac * (pts[idx + 1][1] - pts[idx][1])
        circles.append(f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="{radius:.2f}" fill="{fill}"/>')
    return "\n".join(circles)


def _vertical_boostao_bold(
    left_x: float,
    panel_top: float,
    panel_bottom: float,
    fill: str,
    tracking_em: float = -0.015,
) -> tuple[str, float]:
    """BIG, BOLD vertical BOOSTAO rotated -90 deg (reading bottom-to-top, flush panel_bottom..panel_top)."""
    target_h = panel_bottom - panel_top
    m100 = _measure_display("BOOSTAO", 100.0, tracking_em=tracking_em)
    fs = round(100.0 * (target_h / m100["ink_w"]), 2)
    m = _measure_display("BOOSTAO", fs, tracking_em=tracking_em)
    tx = left_x + m["cap_h"]
    ty = panel_bottom + m["ink_left_offset"]
    svg = (
        f'<g transform="translate({tx:.2f},{ty:.2f}) rotate(-90)">'
        f'<text x="0" y="0" text-anchor="start" '
        f'font-family="Outfit" font-weight="800" font-size="{fs:.2f}" '
        f'letter-spacing="{m["letter_spacing"]:.2f}" fill="{fill}">BOOSTAO</text>'
        f'</g>'
    )
    return svg, left_x + m["cap_h"]


# ---------------------------------------------------------------------------
# 64: NOIR TBL CENTERED + GLIDER (46 × 48 BLEND WINNER)
# ---------------------------------------------------------------------------

def art_64_noir_tbl_centered_glider(variant: str) -> dict:
    """64 — 46 × 48 Blend: Center-aligned monumental THINK./BUILD./LAUNCH. + compact glider."""
    front = _front_tao_boostao_bar(width_in=3.6, glasses_col=CREAM)

    bw, bh = 10.6, 9.2
    W, H = bw * 72.0, bh * 72.0  # 763.2 x 662.4 pt
    cx = W * 0.5
    target_w = 640.0

    m100 = _measure_display("LAUNCH.", 100.0, tracking_em=-0.02)
    fs = round(100.0 * (target_w / m100["ink_w"]), 2)
    cap_h = m100["cap_h"] * (fs / 100.0)

    line_step = round(fs * 1.03, 1)
    bar_gap = 40.0
    bar_h = 20.0
    block_h = cap_h + 2.0 * line_step + bar_gap + bar_h
    top_y = (H - block_h) / 2.0 - 8.0
    y1 = top_y + cap_h
    y2 = y1 + line_step
    y3 = y2 + line_step

    s1, _ = _display_centered(cx, y1, "THINK.", fs, CREAM, tracking_em=-0.02)
    s2, _ = _display_centered(cx, y2, "BUILD.", fs, CREAM, tracking_em=-0.02)
    s3, m3 = _display_centered(cx, y3, "LAUNCH.", fs, TAO_BLUE, tracking_em=-0.02)

    bar_y = y3 + bar_gap
    bar = (
        f'<rect x="{m3["left"]:.2f}" y="{bar_y:.2f}" width="{m3["width"]:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    plane_cx = m3["right"] + 16.0
    plane_cy = y2 - cap_h * 0.52

    p0 = (m3["right"] + 16.0, y3 - cap_h * 0.20)
    c1 = (m3["right"] + 30.0, y3 - cap_h * 0.64)
    c2 = (plane_cx - 10.0, plane_cy + 48.0)
    p1 = (plane_cx - 22.0, plane_cy + 16.0)
    trail = _cubic_bezier_dots(p0, c1, c2, p1, n_dots=6, radius=4.0, fill=TAO_BLUE)

    glider = paper_plane_outline(
        cx=plane_cx,
        cy=plane_cy,
        scale=2.05,
        angle_deg=-36.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.3,
        show_keel=True,
    )

    back = svg_wrap(bw, bh, "\n".join([s1, s2, s3, bar, trail, glider]))
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 65: NOIR CROPPED ARCH WINDOW (54 OUTDOOR ARCH + BIG BOLD VERTICAL BOOSTAO)
# ---------------------------------------------------------------------------

def art_65_noir_cropped_arch_window(variant: str) -> dict:
    """65 — Option 54 Sun-Arch outdoor scene in a tall vertical arch window + Tao Blue bar + BIG vertical BOOSTAO."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 8.4, 11.2
    W, H = bw * 72.0, bh * 72.0  # 604.8 x 806.4 pt

    px = 24.0
    py = 28.0
    pw = 356.0
    ph = 748.0
    pb = py + ph
    pr = px + pw
    r_arch = pw / 2.0
    sw = 6.0

    arch_path = (
        f"M {px:.2f},{pb:.2f} "
        f"L {px:.2f},{py + r_arch:.2f} "
        f"A {r_arch:.2f},{r_arch:.2f} 0 0 1 {pr:.2f},{py + r_arch:.2f} "
        f"L {pr:.2f},{pb:.2f} Z"
    )

    cid = f"crop-arch-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><path d="{arch_path}"/></clipPath>'

    # Pure 2-ink eclipsed winter sun clipped strictly above the mountain ridgeline
    base_y = pb - 10.0
    p1_apex = (px + 104.0, py + 412.0)
    p1_left = (px - 60.0, base_y)
    p2_apex = (px + 238.0, py + 318.0)
    p2_left = (px + 72.0, base_y)
    p2_right = (pr + 68.0, base_y)
    x1, y1, x2, y2 = p1_apex[0], p1_apex[1], px + 258.0, base_y
    x3, y3, x4, y4 = p2_left[0], p2_left[1], p2_apex[0], p2_apex[1]
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    sx = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    sy = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    saddle = (sx, sy)

    cid_sky = f"sky-arch-{next(_CLIP_SEQ)}"
    sky_poly = (
        f"{px - 70:.1f},{py - 10:.1f} {pr + 70:.1f},{py - 10:.1f} "
        f"{p2_right[0]:.1f},{p2_right[1]:.1f} {p2_apex[0]:.1f},{p2_apex[1]:.1f} "
        f"{saddle[0]:.1f},{saddle[1]:.1f} {p1_apex[0]:.1f},{p1_apex[1]:.1f} "
        f"{p1_left[0]:.1f},{p1_left[1]:.1f}"
    )
    defs += f'<clipPath id="{cid_sky}"><polygon points="{sky_poly}"/></clipPath>'

    sun_cx = px + pw * 0.44
    sun_cy = py + 236.0
    sun_r = 112.0
    sun = f'<g clip-path="url(#{cid_sky})"><circle cx="{sun_cx:.1f}" cy="{sun_cy:.1f}" r="{sun_r:.1f}" fill="{TAO_BLUE}"/></g>'

    glider = paper_plane_outline(
        cx=px + 286.0,
        cy=py + 158.0,
        scale=1.95,
        angle_deg=-20.0,
        main_col=CREAM,
        accent_col=TAO_BLUE,
        stroke_w=2.2,
        show_keel=True,
    )

    p1_line = (
        f'<polyline points="{p1_left[0]:.1f},{p1_left[1]:.1f} '
        f'{p1_apex[0]:.1f},{p1_apex[1]:.1f} {saddle[0]:.1f},{saddle[1]:.1f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.6" stroke-linejoin="round"/>'
    )
    p2_facet = (
        f'<polygon points="{p2_apex[0]:.1f},{p2_apex[1]:.1f} '
        f'{p2_right[0]:.1f},{p2_right[1]:.1f} '
        f'{p2_apex[0] + 64:.1f},{base_y:.1f}" fill="{TAO_BLUE}"/>'
    )
    p2_line = (
        f'<polyline points="{p2_left[0]:.1f},{p2_left[1]:.1f} '
        f'{p2_apex[0]:.1f},{p2_apex[1]:.1f} {p2_right[0]:.1f},{p2_right[1]:.1f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="5.8" stroke-linejoin="round"/>'
    )

    pines = "\n".join([
        pine_tree(px + 42.0, pb - 4.0, 82.0, CREAM),
        pine_tree(px + 82.0, pb - 4.0, 56.0, CREAM),
        pine_tree(pr - 46.0, pb - 4.0, 68.0, CREAM),
    ])
    moose = moose_svg(
        x=px + 178.0,
        baseline_y=pb - 4.0,
        height=60.0,
        fill=CREAM,
        looking_up=True,
    )

    clipped_scene = (
        f'<g clip-path="url(#{cid})">'
        f'{sun}\n{glider}\n'
        f'{p1_line}\n'
        f'{p2_facet}\n{p2_line}\n'
        f'{pines}\n{moose}'
        f'</g>'
    )

    arch_frame = (
        f'<path d="{arch_path}" fill="none" stroke="{CREAM}" '
        f'stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    )

    bar_x = pr + 20.0
    bar_w = 12.0
    vert_bar = (
        f'<rect x="{bar_x:.2f}" y="{py:.2f}" width="{bar_w:.2f}" '
        f'height="{ph:.2f}" rx="{bar_w / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    vert_text, _ = _vertical_boostao_bold(
        left_x=bar_x + bar_w + 18.0,
        panel_top=py,
        panel_bottom=pb,
        fill=CREAM,
        tracking_em=-0.015,
    )

    back = svg_wrap(
        bw,
        bh,
        "\n".join([clipped_scene, arch_frame, vert_bar, vert_text]),
        defs=defs,
    )
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# 66: NOIR CROPPED TAO WINDOW (GIANT CROPPED OFFICIAL TAO POSTER)
# ---------------------------------------------------------------------------

def art_66_noir_cropped_tao_window(variant: str) -> dict:
    """66 — Giant Cropped 'Staring' Tao Window + heavy flush BOOSTAO bar on Noir (2-ink)."""
    front = _front_tao_only(size_in=1.65, body_fill=TAO_BLUE, glasses_col=CREAM)

    bw, bh = 9.8, 10.6
    W, H = bw * 72.0, bh * 72.0  # 705.6 x 763.2 pt

    wx, wy = 44.0, 36.0
    ww = W - 2.0 * wx  # 617.6 pt
    wh = 532.0
    wb = wy + wh

    cid = f"tao-crop-{next(_CLIP_SEQ)}"
    defs = f'<clipPath id="{cid}"><rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}"/></clipPath>'

    tao_size = 760.0
    s = tao_size / 24.0
    tao_x = (wx + ww * 0.50) - 12.0 * s + 18.0
    tao_y = wy - 18.0
    giant_tao = (
        f'<g clip-path="url(#{cid})">'
        + tao_filled(tao_x, tao_y, tao_size, body_fill=TAO_BLUE, glasses_stroke=CREAM)
        + "</g>"
    )

    frame = (
        f'<rect x="{wx:.2f}" y="{wy:.2f}" width="{ww:.2f}" height="{wh:.2f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="7.0" stroke-linejoin="miter"/>'
    )

    m100 = _measure_display("BOOSTAO", 100.0, tracking_em=0.015)
    fs = round(100.0 * (ww / m100["ink_w"]), 2)
    m_b = _measure_display("BOOSTAO", fs, tracking_em=0.015)
    b_baseline = wb + 26.0 + m_b["cap_h"]
    b_svg, _ = _display_centered(W * 0.5, b_baseline, "BOOSTAO", fs, CREAM, tracking_em=0.015)

    bar_y = b_baseline + 22.0
    bar_h = 18.0
    bar = (
        f'<rect x="{wx:.2f}" y="{bar_y:.2f}" width="{ww:.2f}" '
        f'height="{bar_h:.2f}" rx="{bar_h / 2.0:.2f}" fill="{TAO_BLUE}"/>'
    )

    back = svg_wrap(bw, bh, "\n".join([giant_tao, frame, b_svg, bar]), defs=defs)
    return {"front": front, "back": (bw, bh, "full_back", back)}


# ---------------------------------------------------------------------------
# OPTIONS REGISTRY (BATCH 5 · NIC'S NOIR TRIO: 64–66)
# ---------------------------------------------------------------------------

OPTIONS = [
    {
        "num": "64",
        "slug": "64-noir-tbl-centered-glider",
        "name": "Noir TBL Centered + Glider",
        "sub": "46 × 48 blend · Center-aligned THINK. / BUILD. / LAUNCH. + compact takeoff glider",
        "batch": 5,
        "category": "tbl",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Centered",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Center-aligned monumental THINK. / BUILD. / LAUNCH. with balanced Tao Blue underline bar and a "
            "compact origami glider taking off cleanly from the end of LAUNCH."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 64 (Noir TBL Centered + Glider).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (3.60\" × 1.15\"): Tao + Boostao + barre alignée Bleu Tao.\n"
            "• Dos complet (10.60\" × 9.20\"): THINK. / BUILD. / LAUNCH. centré monumental + petit avion en papier.\n"
            "Fichiers PDF vectoriels: 64-noir-tbl-centered-glider-front.pdf & 64-noir-tbl-centered-glider-back.pdf."
        ),
        "builder": art_64_noir_tbl_centered_glider,
    },
    {
        "num": "65",
        "slug": "65-noir-cropped-arch-window",
        "name": "Noir Cropped Arch Window",
        "sub": "Option 54 sun-arch outdoor scene in a tall vertical window + big bold vertical BOOSTAO",
        "batch": 5,
        "category": "alpine",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Arch",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Option 54's eclipsed winter sun, glider, faceted peaks, sparse pines & moose stretched into a "
            "tall cropped vertical arch window alongside a Tao Blue vertical bar and big bold vertical BOOSTAO."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 65 (Noir Cropped Arch Window).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (8.40\" × 11.20\"): Fenêtre arche verticale (soleil éclipsé, avion, sommets, sapins, orignal) + barre verticale + BOOSTAO vertical massif.\n"
            "Fichiers PDF vectoriels: 65-noir-cropped-arch-window-front.pdf & 65-noir-cropped-arch-window-back.pdf."
        ),
        "builder": art_65_noir_cropped_arch_window,
    },
    {
        "num": "66",
        "slug": "66-noir-cropped-tao-window",
        "name": "Noir Cropped Tao Window",
        "sub": "Giant cropped official Tao staring from a bold Cream window + heavy flush BOOSTAO",
        "batch": 5,
        "category": "architectural",
        "vibe": "midnight",
        "track": "tee",
        "blank_label": "Oversized 190 GSM Tee (50 Noir · Stocked)",
        "method": "screenprint",
        "method_label": "Sérigraphie · 2 Col",
        "setup_badge": "Noir 2-Ink Poster",
        "setup_same": True,
        "hero_side": "back",
        "colors": NOIR_ONLY_TEE_COLORS,
        "swatches": [("Sunlit Cream", CREAM), ("Tao Blue", TAO_BLUE)],
        "desc": (
            "Bold streetwear poster crop on Noir: a massive official Tao Blue Tao cropped tightly inside a "
            "heavy Sunlit Cream window so the ears and pill glasses stare straight out, anchored by monumental "
            "flush BOOSTAO + Tao Blue bar."
        ),
        "quote": (
            "Projet Boostao — 50× T-Shirt Oversized 190 GSM (Noir, en stock) · Option 66 (Noir Cropped Tao Window).\n"
            "Décoration: Sérigraphie 2 couleurs (Crème #F2EFE9 + Bleu Tao #11AEED).\n"
            "• Poitrine gauche (1.65\" × 1.65\"): Tao brut Bleu Tao.\n"
            "• Dos complet (9.80\" × 10.60\"): Fenêtre recadrée Tao géant + BOOSTAO massif aligné + barre Bleu Tao.\n"
            "Fichiers PDF vectoriels: 66-noir-cropped-tao-window-front.pdf & 66-noir-cropped-tao-window-back.pdf."
        ),
        "builder": art_66_noir_cropped_tao_window,
    },
]

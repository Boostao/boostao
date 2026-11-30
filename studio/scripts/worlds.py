#!/usr/bin/env python3
"""
Boostao Digital Studio — Series 01: Eight Flagship Parametric Worlds.

Each world composes natively across ALL 5 aspect ratios:
  - desktop-4k   (3840x2160, 16:9)
  - ultrawide-5k (5120x2160, 21:9)
  - laptop-16x10 (3840x2400, 16:10)
  - tablet-ipad  (2732x2048, 4:3)
  - mobile       (1440x3120, 9:19.5 — dedicated portrait layout with clean top lock-screen clock zone)

Every world interleaves atmospheric numpy layers (silky skies, mist, aurora, caustics, fluted glass,
35mm grain) with razor-sharp canonical Boostao SVG vectors (rsvg-convert + Outfit/DM Mono lock).
"""
from __future__ import annotations

import math
from typing import Callable

import numpy as np
from PIL import Image

from atmosphere import (
    add_aurora_curtains,
    add_mist_band,
    add_radial_glow,
    add_vignette_and_grain,
    composite_rgba,
    make_caustic_field,
    make_fluted_vault,
    make_sky_gradient,
    render_svg_rgba,
)
from palette import (
    CHARCOAL,
    CREAM,
    GLOW,
    GLOW_ICE,
    TAO_BLUE,
    TAO_DEEP,
    TAO_INK,
    TAO_PALE,
    WHITE,
    WOOD_LIT,
    WOOD_SHADOW,
    _line_intersect,
    _move_toward,
    _offset_line,
    boostao_lockup,
    corner_brackets,
    measure_wordmark,
    mix_hex,
    moose_svg,
    paper_plane_outline,
    paper_plane_solid,
    pine_tree,
    tao_filled,
    tao_outline,
    validate_tao_invariant,
)


def _svg_canvas(w: int, h: int, inner: str, defs: str = "") -> str:
    d = f"<defs>\n{defs}\n</defs>\n" if defs else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">\n{d}{inner}\n</svg>\n'
    )


def _ridge_path(
    w: int,
    h: int,
    pts_norm: list[tuple[float, float]],
    fill: str,
    stroke: str | None = None,
    stroke_w: float = 0.0,
    opacity: float = 1.0,
) -> str:
    """Closed mountain ridge silhouette polygon from normalized (x, y) control points."""
    coords = " ".join(f"{x * w:.1f},{y * h:.1f}" for x, y in pts_norm)
    poly = f"-20,{h + 20} -20,{pts_norm[0][1] * h:.1f} {coords} {w + 20},{pts_norm[-1][1] * h:.1f} {w + 20},{h + 20}"
    out = [f'<polygon points="{poly}" fill="{fill}" opacity="{opacity:.3f}"/>']
    if stroke and stroke_w > 0:
        line_pts = " ".join(f"{x * w:.1f},{y * h:.1f}" for x, y in pts_norm)
        out.append(
            f'<polyline points="{line_pts}" fill="none" stroke="{stroke}" '
            f'stroke-width="{stroke_w:.2f}" stroke-linejoin="round" stroke-linecap="round" opacity="{opacity:.3f}"/>'
        )
    return "\n".join(out)


def _smooth_ridge_pts(
    seed: int,
    y_base: float,
    amp: float,
    n_pts: int = 44,
    peaks: list[tuple[float, float, float]] | None = None,
) -> list[tuple[float, float]]:
    """Deterministic natural mountain ridgeline with optional signature peaks (cx, height, width)."""
    rng = np.random.default_rng(seed)
    xs = np.linspace(0.0, 1.0, n_pts)
    ys = np.full(n_pts, y_base, dtype=np.float64)
    # Multi-octave ridge harmonics
    for freq, weight in [(3.2, 0.45), (7.5, 0.28), (15.0, 0.16), (29.0, 0.08)]:
        phase = rng.uniform(0, 6.283)
        ys -= amp * weight * np.abs(np.sin(xs * freq + phase))
    if peaks:
        for cx, ph, pw in peaks:
            # Triangular-gaussian alpine peak profile
            d = np.abs(xs - cx) / max(1e-4, pw)
            ys -= ph * np.exp(-np.power(d, 1.35) * 1.8)
    return [(float(x), float(np.clip(y, 0.08, 0.96))) for x, y in zip(xs, ys)]


def _quiet_tao_badge(
    w: int,
    h: int,
    theme: dict,
    is_portrait: bool,
    corner: str = "br",
    on_dark_fg: bool = False,
) -> str:
    """Discreet canonical Tao signature tucked safely clear of docks/taskbars/clocks."""
    unit = min(w, h)
    size = unit * (0.044 if not is_portrait else 0.068)
    pad_x = w * (0.036 if not is_portrait else 0.065)
    pad_y = h * (0.075 if not is_portrait else 0.055)
    if corner == "br":
        x, y = w - pad_x - size, h - pad_y - size
    elif corner == "tr":
        x, y = w - pad_x - size, h * (0.055 if not is_portrait else 0.065)
    elif corner == "bl":
        x, y = pad_x, h - pad_y - size
    else:
        x, y = pad_x, h * 0.055
    # When sitting over a dark charcoal foreground silhouette (e.g. ridge_fg on Sky/Signal),
    # use canonical TAO_BLUE (#11AEED) so the solid Tao body never vanishes into #121110!
    body_col = TAO_BLUE if on_dark_fg else theme["tao_body"]
    return (
        f'<g opacity="0.90">'
        f'{tao_filled(x, y, size, body_col, theme["tao_glasses"])}'
        f"</g>"
    )


def _conifer_line(
    w: int,
    h: int,
    pts_norm: list[tuple[float, float]],
    fill: str,
    count: int,
    h_min: float,
    h_max: float,
    seed: int = 7,
    x_range: tuple[float, float] = (0.0, 1.0),
) -> str:
    """Organic spruce/hemlock treeline anchored cleanly along a normalized ridge polyline."""
    rng = np.random.default_rng(seed)
    xs_r = np.array([p[0] for p in pts_norm])
    ys_r = np.array([p[1] for p in pts_norm])
    parts: list[str] = []
    for i in range(count):
        t = x_range[0] + (x_range[1] - x_range[0]) * (i + rng.uniform(0.15, 0.85)) / count
        y_ground = float(np.interp(t, xs_r, ys_r)) * h + h * 0.008
        th = rng.uniform(h_min, h_max) * min(w, h)
        parts.append(pine_tree(t * w, y_ground, th, fill))
    return "\n".join(parts)


# ===========================================================================
# WORLD 01 — SKEENA TRANSECT (Northern BC · BEC Elevation Stratification)
# ===========================================================================

def render_skeena_transect(w: int, h: int, theme: dict) -> Image.Image:
    validate_tao_invariant(theme)
    is_p = h > w
    is_light = theme["mode"] == "light"
    unit = min(w, h)

    # 1. Silky Coast Mountain sky + luminous high-altitude glow
    canvas = make_sky_gradient(
        w, h,
        [(0.0, theme["sky_top"]), (0.48, theme["sky_mid"]), (0.82, theme["sky_horizon"]), (1.0, theme["bg"])],
    )
    sun_x = 0.68 if not is_p else 0.50
    sun_y = 0.28 if not is_p else 0.42
    canvas = add_radial_glow(
        canvas, sun_x, sun_y,
        rx=0.34 if not is_p else 0.58,
        ry=0.30 if not is_p else 0.22,
        hex_col=theme["sun_glow"],
        strength=0.42 if not is_light else 0.34,
        mode="screen" if not is_light else "normal",
    )

    # 2. Far glaciated alpine peaks (BAFA zone — Boreal Altai Fescue Alpine)
    y_shift = 0.08 if is_p else 0.0
    far_peaks = [
        (0.24, 0.19, 0.14),
        (0.46, 0.25, 0.16),
        (0.66, 0.22, 0.13),
        (0.84, 0.17, 0.15),
    ]
    far_pts = _smooth_ridge_pts(101, 0.56 + y_shift, 0.055, n_pts=68, peaks=far_peaks)
    far_svg = _svg_canvas(
        w, h,
        _ridge_path(w, h, far_pts, theme["ridge_far"], stroke=theme["accent_bright"], stroke_w=unit * 0.0014, opacity=0.95),
    )
    canvas = composite_rgba(canvas, render_svg_rgba(far_svg, w, h))

    # High alpine mist veil
    canvas = add_mist_band(canvas, 0.54 + y_shift, 0.085, theme["mist_soft"], opacity=0.28 if not is_light else 0.55, seed=14)

    # 3. Mid ESSF (Engelmann Spruce–Subalpine Fir) & SBS (Sub-Boreal Spruce) stratified ridges
    mid_peaks = [(0.18, 0.15, 0.18), (0.58, 0.16, 0.19), (0.89, 0.14, 0.16)]
    mid_pts = _smooth_ridge_pts(202, 0.68 + y_shift, 0.05, n_pts=64, peaks=mid_peaks)

    # Subtle glowing faceted snow/glacier catchlights on main Skeena peak
    mid_layer = [
        _ridge_path(w, h, mid_pts, theme["ridge_mid"], stroke=theme["accent"], stroke_w=unit * 0.0018, opacity=0.98),
        _conifer_line(w, h, mid_pts, theme["ridge_mid"], count=36 if not is_p else 18, h_min=0.018, h_max=0.036, seed=31),
    ]
    canvas = composite_rgba(canvas, render_svg_rgba(_svg_canvas(w, h, "\n".join(mid_layer)), w, h))

    # Skeena River valley mist layer
    canvas = add_mist_band(canvas, 0.72 + y_shift * 0.8, 0.072, theme["mist"], opacity=0.34 if not is_light else 0.64, seed=29)

    # 4. Foreground ICH / CWH (Interior & Coastal Western Hemlock) ridges + Skeena River S-curve!
    near_left = [(0.0, 0.72 + y_shift * 0.6), (0.16, 0.74 + y_shift * 0.5), (0.34, 0.78 + y_shift * 0.4), (0.52, 0.85 + y_shift * 0.2), (0.68, 0.90), (1.0, 0.93)]
    near_right = [(0.0, 0.95), (0.40, 0.90), (0.62, 0.80 + y_shift * 0.4), (0.80, 0.74 + y_shift * 0.5), (1.0, 0.71 + y_shift * 0.6)]

    # Winding luminous Skeena River carving down the valley floor with smooth misty headwaters fade
    rx0, ry0 = w * 0.49, h * (0.76 + y_shift * 0.45)
    river_col = theme["accent_bright"] if not is_light else theme["accent"]
    river_defs = (
        f'<linearGradient id="skeena-river-grad" x1="0" y1="{ry0:.1f}" x2="0" y2="{h * 1.02:.1f}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="{river_col}" stop-opacity="0.0"/>'
        f'<stop offset="22%" stop-color="{river_col}" stop-opacity="0.65"/>'
        f'<stop offset="100%" stop-color="{river_col}" stop-opacity="0.88"/>'
        f'</linearGradient>'
        f'<linearGradient id="skeena-river-core" x1="0" y1="{ry0:.1f}" x2="0" y2="{h * 1.02:.1f}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="{WHITE if not is_light else CREAM}" stop-opacity="0.0"/>'
        f'<stop offset="28%" stop-color="{WHITE if not is_light else CREAM}" stop-opacity="0.72"/>'
        f'<stop offset="100%" stop-color="{WHITE if not is_light else CREAM}" stop-opacity="0.85"/>'
        f'</linearGradient>'
    )
    river_d = (
        f'M {rx0:.1f},{ry0:.1f} '
        f'C {w * 0.56:.1f},{h * (0.80 + y_shift * 0.35):.1f} {w * 0.37:.1f},{h * (0.84 + y_shift * 0.22):.1f} {w * 0.47:.1f},{h * 0.905:.1f} '
        f'C {w * 0.54:.1f},{h * 0.945:.1f} {w * 0.43:.1f},{h * 0.975:.1f} {w * 0.37:.1f},{h * 1.02:.1f}'
    )
    river_svg = (
        f'<path d="{river_d}" fill="none" stroke="url(#skeena-river-grad)" stroke-width="{unit * 0.011:.2f}" stroke-linecap="round"/>'
        f'<path d="{river_d}" fill="none" stroke="url(#skeena-river-core)" stroke-width="{unit * 0.0028:.2f}" stroke-linecap="round"/>'
    )

    fg_parts = [
        _ridge_path(w, h, near_left, theme["ridge_near"], opacity=0.95),
        _ridge_path(w, h, near_right, theme["ridge_fg"], opacity=0.97),
        _conifer_line(w, h, near_left, theme["ridge_near"], count=26 if not is_p else 14, h_min=0.026, h_max=0.056, seed=71, x_range=(0.0, 0.46)),
        _conifer_line(w, h, near_right, theme["ridge_fg"], count=28 if not is_p else 14, h_min=0.028, h_max=0.064, seed=83, x_range=(0.56, 1.0)),
        river_svg,
    ]
    canvas = composite_rgba(canvas, render_svg_rgba(_svg_canvas(w, h, "\n".join(fg_parts), defs=river_defs), w, h))

    # 5. Subtle BEC Elevation Transect Scale (DM Mono hairline scientific craft on left margin)
    bec_zones = [
        ("BAFA", "1850m", 0.34 + y_shift * 0.9),
        ("ESSF", "1350m", 0.48 + y_shift * 0.75),
        ("SBS",  "900m",  0.61 + y_shift * 0.6),
        ("ICH",  "450m",  0.74 + y_shift * 0.45),
        ("CWH",  "VALLEY", 0.86 + y_shift * 0.2),
    ]
    line_col = theme["grid_line"]
    fs = round(unit * (0.0132 if not is_p else 0.0205), 1)
    rail_x = w * (0.046 if not is_p else 0.075)
    tick_len = unit * 0.015
    # Determine local y of the foreground dark ridge at rail_x so labels over dark ridges flip to crisp light ink!
    dark_ridge_y = float(np.interp(rail_x / float(w), [p[0] for p in near_left], [p[1] for p in near_left])) - 0.03
    overlay_parts = [
        f'<line x1="{rail_x:.1f}" y1="{h * (0.31 + y_shift * 0.9):.1f}" x2="{rail_x:.1f}" y2="{h * (0.89 + y_shift * 0.2):.1f}" '
        f'stroke="{line_col}" stroke-width="{max(1.2, unit * 0.0012):.2f}" opacity="0.48"/>'
    ]
    for code, elev, yn in bec_zones:
        yy = h * yn
        over_dark_fg = (yn >= dark_ridge_y) and (theme["mode"] in ("light", "vivid"))
        lbl_col = CREAM if over_dark_fg else theme["ink"]
        sub_col = GLOW_ICE if over_dark_fg else theme["ink_soft"]
        tick_col = GLOW if (not is_light or over_dark_fg) else theme["accent_deep"]
        # Subtle dashed elevation stratum across the scene
        overlay_parts.append(
            f'<line x1="{rail_x:.1f}" y1="{yy:.1f}" x2="{w * (0.94 if not is_p else 0.92):.1f}" y2="{yy:.1f}" '
            f'stroke="{CREAM if over_dark_fg else line_col}" stroke-width="{max(1.0, unit * 0.0008):.2f}" '
            f'stroke-dasharray="{unit * 0.004:.1f},{unit * 0.012:.1f}" opacity="{0.26 if over_dark_fg else 0.22:.2f}"/>'
        )
        # Solid tick + crisp DM Mono BEC zone badge
        overlay_parts.append(
            f'<line x1="{rail_x - tick_len * 0.4:.1f}" y1="{yy:.1f}" x2="{rail_x + tick_len:.1f}" y2="{yy:.1f}" '
            f'stroke="{tick_col}" stroke-width="{max(1.6, unit * 0.0017):.2f}" opacity="0.92"/>'
        )
        overlay_parts.append(
            f'<text x="{rail_x + tick_len * 1.45:.1f}" y="{yy - fs * 0.28:.1f}" '
            f'font-family="DM Mono" font-weight="500" font-size="{fs:.1f}" letter-spacing="{fs * 0.10:.2f}" '
            f'fill="{lbl_col}" opacity="0.90">{code}</text>'
            f'<text x="{rail_x + tick_len * 1.45:.1f}" y="{yy + fs * 0.95:.1f}" '
            f'font-family="DM Mono" font-weight="400" font-size="{fs * 0.78:.1f}" letter-spacing="{fs * 0.06:.2f}" '
            f'fill="{sub_col}" opacity="0.78">{elev}</text>'
        )

    # Quiet corner canonical Tao (on mobile br sits on dark ridge_fg -> on_dark_fg=True!)
    overlay_parts.append(_quiet_tao_badge(w, h, theme, is_p, corner="tr" if not is_p else "br", on_dark_fg=is_p))
    canvas = composite_rgba(canvas, render_svg_rgba(_svg_canvas(w, h, "\n".join(overlay_parts)), w, h))

    return add_vignette_and_grain(canvas, vignette_strength=0.18, grain_sigma=theme["grain_sigma"], seed=101, is_light=is_light)


# ===========================================================================
# WORLD 02 — SEVEN SISTERS MIST (Skeena Alpine · Zero-Text Aurora & Fog)
# ===========================================================================

def render_seven_sisters_mist(w: int, h: int, theme: dict) -> Image.Image:
    validate_tao_invariant(theme)
    is_p = h > w
    is_light = theme["mode"] == "light"
    unit = min(w, h)

    # 1. Atmospheric sky + Northern BC aurora curtains (or luminous high-altitude sky glow on light)
    canvas = make_sky_gradient(
        w, h,
        [(0.0, theme["sky_top"]), (0.45, theme["sky_mid"]), (0.78, theme["sky_horizon"]), (1.0, theme["ridge_fg"])],
    )
    canvas = add_aurora_curtains(
        canvas,
        theme["aurora_a"],
        theme["aurora_b"],
        y_top=0.04 if not is_p else 0.14,
        y_bot=0.52 if not is_p else 0.56,
        strength=0.52 if not is_light else 0.30,
        seed=77,
        is_light=is_light,
    )
    # Soft moon / winter sun orb nestled gracefully off-axis above the Seven Sisters massif
    orb_x, orb_y = (0.34 if not is_p else 0.34), (0.27 if not is_p else 0.34)
    canvas = add_radial_glow(canvas, orb_x, orb_y, rx=0.16 if not is_p else 0.32, ry=0.18 if not is_p else 0.14, hex_col=theme["sun_glow"], strength=0.45 if not is_light else 0.35, mode="screen" if not is_light else "normal")

    # 2. The iconic Seven Sisters sawtooth massif (7 distinct alpine spires with natural shoulders!)
    ys = 0.09 if is_p else 0.0
    if not is_p:
        sisters = [
            (0.14, 0.14, 0.062),
            (0.24, 0.19, 0.058),
            (0.35, 0.25, 0.068),
            (0.47, 0.31, 0.078),  # Orion / Hero peak
            (0.60, 0.26, 0.066),
            (0.72, 0.21, 0.062),
            (0.84, 0.16, 0.066),
        ]
    else:
        sisters = [
            (0.05, 0.11, 0.11),
            (0.19, 0.17, 0.12),
            (0.35, 0.21, 0.12),
            (0.54, 0.27, 0.14),
            (0.70, 0.20, 0.12),
            (0.85, 0.16, 0.11),
            (0.97, 0.10, 0.10),
        ]

    # Delicate luminous contour echo lines floating behind the hero massif
    r1_pts = _smooth_ridge_pts(301, 0.62 + ys, 0.032, n_pts=96, peaks=sisters)
    echo_lines = []
    for k, dy in enumerate([0.022, 0.046, 0.072]):
        shifted = [(x, max(0.06, y - dy)) for x, y in r1_pts]
        lpts = " ".join(f"{x * w:.1f},{y * h:.1f}" for x, y in shifted)
        echo_lines.append(
            f'<polyline points="{lpts}" fill="none" stroke="{theme["grid_line"]}" '
            f'stroke-width="{max(1.0, unit * 0.001):.2f}" opacity="{0.26 - k * 0.07:.2f}"/>'
        )
    orb_r = unit * (0.042 if not is_p else 0.062)
    echo_lines.append(
        f'<circle cx="{orb_x * w:.1f}" cy="{orb_y * h:.1f}" r="{orb_r:.1f}" fill="{theme["sun_core"]}" opacity="0.90"/>'
    )
    echo_lines.append(
        _ridge_path(w, h, r1_pts, theme["ridge_far"], stroke=theme["accent_bright"], stroke_w=unit * 0.0018, opacity=0.96)
    )
    canvas = composite_rgba(canvas, render_svg_rgba(_svg_canvas(w, h, "\n".join(echo_lines)), w, h))

    # Mist band 1 between far massif and mid shoulders
    canvas = add_mist_band(canvas, 0.61 + ys, 0.085, theme["mist_soft"], opacity=0.32 if not is_light else 0.62, seed=41)

    # 3. Mid subalpine ridge
    r2_pts = _smooth_ridge_pts(302, 0.72 + ys * 0.85, 0.045, n_pts=72, peaks=[(0.22, 0.12, 0.15), (0.76, 0.14, 0.16)])
    mid_svg = _svg_canvas(
        w, h,
        _ridge_path(w, h, r2_pts, theme["ridge_mid"], stroke=theme["accent"], stroke_w=unit * 0.0014, opacity=0.98)
        + "\n"
        + _conifer_line(w, h, r2_pts, theme["ridge_mid"], count=42 if not is_p else 20, h_min=0.016, h_max=0.032, seed=45),
    )
    canvas = composite_rgba(canvas, render_svg_rgba(mid_svg, w, h))

    # Mist band 2 rolling deeply across the valley
    canvas = add_mist_band(canvas, 0.76 + ys * 0.65, 0.075, theme["mist"], opacity=0.38 if not is_light else 0.70, seed=53)

    # 4. Crisp foreground forest silhouette + quiet Tao mark (100% zero text!)
    r3_pts = _smooth_ridge_pts(303, 0.86 + ys * 0.35, 0.035, n_pts=56, peaks=[(0.12, 0.06, 0.16), (0.88, 0.07, 0.18)])
    fg_svg = _svg_canvas(
        w, h,
        _ridge_path(w, h, r3_pts, theme["ridge_fg"], opacity=0.99)
        + "\n"
        + _conifer_line(w, h, r3_pts, theme["ridge_fg"], count=48 if not is_p else 22, h_min=0.022, h_max=0.052, seed=61)
        + "\n"
        + _quiet_tao_badge(w, h, theme, is_p, corner="br", on_dark_fg=True),
    )
    canvas = composite_rgba(canvas, render_svg_rgba(fg_svg, w, h))

    return add_vignette_and_grain(canvas, vignette_strength=0.20, grain_sigma=theme["grain_sigma"], seed=202, is_light=is_light)


# ===========================================================================
# WORLD 03 — LAURENTIAN SUN CLEARING (Québec Heritage · Faceted Peaks + Moose)
# ===========================================================================

def render_laurentian_clearing(w: int, h: int, theme: dict) -> Image.Image:
    """Widescreen 4K atmospheric evolution of Mug #19 & Apparel #65/#152 with exact intersection peaks + moose."""
    validate_tao_invariant(theme)
    is_p = h > w
    is_light = theme["mode"] == "light"
    unit = min(w, h)

    # 1. Silky Laurentian sky + warm/cool sun halo
    canvas = make_sky_gradient(
        w, h,
        [(0.0, theme["sky_top"]), (0.52, theme["sky_mid"]), (0.85, theme["sky_horizon"]), (1.0, theme["bg"])],
    )

    # Scene hero bounding box: centered cleanly, leaving breathing space for icons & mobile clock
    if is_p:
        sc_w = w * 0.90
        sc_h = sc_w * 0.62
        sc_x = (w - sc_w) * 0.5
        sc_y = h * 0.43
    else:
        sc_h = h * 0.58
        sc_w = min(w * 0.72, sc_h * 1.72)
        sc_x = (w - sc_w) * 0.5
        sc_y = h * 0.23

    sx = sc_w / 600.0
    sy = sc_h / 360.0
    s_avg = 0.5 * (sx + sy)
    px = lambda u: sc_x + u * sx
    py = lambda v: sc_y + v * sy

    # Luminous atmospheric halo behind the winter sun
    sun_cx_n = px(124.0) / w
    sun_cy_n = py(68.0) / h
    canvas = add_radial_glow(
        canvas, sun_cx_n, sun_cy_n,
        rx=0.26 if not is_p else 0.46,
        ry=0.34 if not is_p else 0.22,
        hex_col=theme["sun_glow"],
        strength=0.48 if not is_light else 0.34,
        mode="screen" if not is_light else "normal",
    )

    # Soft distant Laurentian backdrop hills + valley mist behind hero faceted peaks
    bg_pts = _smooth_ridge_pts(404, (py(348.0) / h) - 0.04, 0.055, n_pts=56, peaks=[(0.15, 0.09, 0.20), (0.84, 0.11, 0.22)])
    bg_svg = _svg_canvas(w, h, _ridge_path(w, h, bg_pts, theme["ridge_far"], opacity=0.60 if not is_light else 0.52))
    canvas = composite_rgba(canvas, render_svg_rgba(bg_svg, w, h))
    canvas = add_mist_band(canvas, py(335.0) / h, 0.075, theme["mist_soft"], opacity=0.30 if not is_light else 0.62, seed=88)

    # 2. Exact analytical faceted Laurentian 3-peak hero vector (ZERO crossing strokes!)
    base_y = py(348.0)
    M_L, M_P, M_R = (px(164.0), base_y), (px(318.0), py(92.0)), (px(464.0), base_y)
    L_L, L_P, L_R_full = (px(12.0), base_y), (px(128.0), py(154.0)), (px(244.0), base_y)
    R_L_full, R_P, R_R = (px(398.0), base_y), (px(506.0), py(172.0)), (px(588.0), base_y)

    I_LM = _line_intersect(L_P, L_R_full, M_L, M_P)
    I_MR = _line_intersect(R_L_full, R_P, M_P, M_R)

    sw_main = max(3.2, 5.4 * s_avg)
    sw_sec = round(sw_main * 0.88, 2)
    sw_right = round(sw_main * 0.84, 2)
    L_stop = _move_toward(I_LM, L_P, sw_sec * 0.28)
    R_start = _move_toward(I_MR, R_P, sw_right * 0.28)

    pad = sw_main * 1.78
    base_facet_y = base_y - pad
    horiz_a, horiz_b = (px(0.0), base_facet_y), (px(600.0), base_facet_y)

    m_right_in = _offset_line(M_P, M_R, pad, side=1)
    m_left_in = _offset_line(M_L, M_P, pad, side=1)
    m_facet_top = _line_intersect(m_left_in[0], m_left_in[1], m_right_in[0], m_right_in[1])
    m_facet_br = _line_intersect(m_right_in[0], m_right_in[1], horiz_a, horiz_b)
    m_facet_bl = (px(368.0), base_facet_y)
    m_facet_apex = _move_toward(m_facet_top, m_facet_br, pad * 0.45)

    l_right_in = _offset_line(L_P, L_R_full, pad, side=1)
    l_left_in = _offset_line(L_L, L_P, pad, side=1)
    m_left_out = _offset_line(M_L, M_P, pad, side=-1)
    l_facet_top_raw = _line_intersect(l_left_in[0], l_left_in[1], l_right_in[0], l_right_in[1])
    l_facet_mid = _line_intersect(l_right_in[0], l_right_in[1], m_left_out[0], m_left_out[1])
    l_facet_br = _line_intersect(m_left_out[0], m_left_out[1], horiz_a, horiz_b)
    l_facet_apex = _move_toward(l_facet_top_raw, l_facet_mid, pad * 0.45)
    l_facet_bl = (px(138.0), base_facet_y)

    stroke_col = theme["ink"]
    accent_col = theme["facet_fill"]
    sun_col = theme["sun_core"] if not is_light else theme["accent"]

    # Ground fill below baseline for rooted widescreen elegance
    ground_fill = theme["ridge_fg"] if theme["mode"] == "dark" else (
        mix_hex(theme["bg"], theme["ridge_far"], 0.45) if is_light else mix_hex(TAO_BLUE, CHARCOAL, 0.14)
    )

    parts = [
        # Soft grounded valley plateau below baseline
        f'<rect x="0" y="{base_y:.1f}" width="{w}" height="{h - base_y + 10:.1f}" fill="{ground_fill}" opacity="0.55"/>',
        # Crisp winter sun orb
        f'<circle cx="{px(124.0):.1f}" cy="{py(68.0):.1f}" r="{36.0 * s_avg:.1f}" fill="{sun_col}"/>',
        # Sweeping dashed glider flight arc
        f'<path d="M {px(176.0):.1f} {py(118.0):.1f} Q {px(306.0):.1f} {py(20.0):.1f} {px(446.0):.1f} {py(58.0):.1f}" '
        f'fill="none" stroke="{accent_col}" stroke-width="{3.2 * s_avg:.2f}" '
        f'stroke-dasharray="{10.0 * s_avg:.1f},{8.8 * s_avg:.1f}" stroke-linecap="round"/>',
        # Zero-bleed origami glider
        paper_plane_outline(px(494.0), py(60.0), 2.30 * s_avg, -12.0, stroke_col, accent_col, stroke_w=2.0),
        # Faceted snow fills
        f'<polygon points="{l_facet_apex[0]:.2f},{l_facet_apex[1]:.2f} {l_facet_mid[0]:.2f},{l_facet_mid[1]:.2f} '
        f'{l_facet_br[0]:.2f},{l_facet_br[1]:.2f} {l_facet_bl[0]:.2f},{l_facet_bl[1]:.2f}" fill="{accent_col}" opacity="0.92"/>',
        f'<polygon points="{m_facet_apex[0]:.2f},{m_facet_apex[1]:.2f} {m_facet_br[0]:.2f},{m_facet_br[1]:.2f} '
        f'{m_facet_bl[0]:.2f},{m_facet_bl[1]:.2f}" fill="{accent_col}" opacity="0.92"/>',
        # Mountain ridge strokes (exact analytical T-junctions)
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw_sec:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw_right:.2f}" stroke-linejoin="round" stroke-linecap="butt"/>',
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw_main:.2f}" stroke-linejoin="round" stroke-linecap="round"/>',
        # Guaranteed-clearance Laurentian spruce clusters
        pine_tree(px(68.0), base_y, 64.0 * sy, stroke_col),
        pine_tree(px(106.0), base_y, 46.0 * sy, stroke_col),
        pine_tree(px(506.0), base_y, 64.0 * sy, stroke_col),
        pine_tree(px(544.0), base_y, 46.0 * sy, stroke_col),
        # Parks-Québec Moose Easter egg in sunlit valley clearing looking up at the glider!
        moose_svg(px(248.0), base_y, 58.0 * sy, stroke_col, looking_up=True),
        # Full-bleed crisp architectural horizon baseline
        f'<line x1="{w * 0.05:.1f}" y1="{base_y + sw_main * 0.25:.1f}" x2="{w * 0.95:.1f}" y2="{base_y + sw_main * 0.25:.1f}" '
        f'stroke="{stroke_col}" stroke-width="{max(2.6, sw_main * 0.65):.2f}" stroke-linecap="round" opacity="0.88"/>',
        # Quiet canonical Tao mark
        _quiet_tao_badge(w, h, theme, is_p, corner="br"),
    ]
    canvas = composite_rgba(canvas, render_svg_rgba(_svg_canvas(w, h, "\n".join(parts)), w, h))

    return add_vignette_and_grain(canvas, vignette_strength=0.16, grain_sigma=theme["grain_sigma"], seed=303, is_light=is_light)


# ===========================================================================
# WORLD 04 — PAPER GLIDER ASCENT (Ultra-Calm Open Sky + Flight Trajectory)
# ===========================================================================

def render_paper_glider_ascent(w: int, h: int, theme: dict) -> Image.Image:
    validate_tao_invariant(theme)
    is_p = h > w
    is_light = theme["mode"] == "light"
    unit = min(w, h)

    # 1. Vast calm sky with soft warm/electric horizon glow
    canvas = make_sky_gradient(
        w, h,
        [(0.0, theme["sky_top"]), (0.58, theme["sky_mid"]), (0.90, theme["sky_horizon"]), (1.0, theme["ridge_far"])],
        tilt_x=-0.16,
    )
    gx = 0.74 if not is_p else 0.62
    gy = 0.34 if not is_p else 0.44
    canvas = add_radial_glow(
        canvas, gx, gy,
        rx=0.38 if not is_p else 0.62,
        ry=0.38 if not is_p else 0.26,
        hex_col=theme["sun_glow"],
        strength=0.45 if not is_light else 0.34,
        mode="screen" if not is_light else "normal",
    )

    # Low, calm distant ridgelines hugging the bottom 18% (massive icon-safe sky!)
    h_base = 0.85 if not is_p else 0.82
    far_pts = _smooth_ridge_pts(501, h_base, 0.042, n_pts=60, peaks=[(0.22, 0.055, 0.24), (0.78, 0.048, 0.22)])
    near_pts = _smooth_ridge_pts(502, h_base + 0.055, 0.028, n_pts=56, peaks=[(0.62, 0.038, 0.25)])
    hills_svg = _svg_canvas(
        w, h,
        _ridge_path(w, h, far_pts, theme["ridge_far"], opacity=0.72)
        + "\n"
        + _ridge_path(w, h, near_pts, theme["ridge_mid"], opacity=0.86),
    )
    canvas = composite_rgba(canvas, render_svg_rgba(hills_svg, w, h))
    canvas = add_mist_band(canvas, h_base + 0.02, 0.065, theme["mist_soft"], opacity=0.32 if not is_light else 0.60, seed=64)

    # 2. Sweeping graceful flight arc + zero-bleed origami glider banking cleanly in upper-right
    if not is_p:
        p0 = (w * 0.14, h * 0.78)
        c1 = (w * 0.34, h * 0.72)
        c2 = (w * 0.46, h * 0.38)
        p1 = (w * 0.69, h * 0.34)
        plane_pos = (w * 0.735, h * 0.325)
        plane_angle = -16.0
        plane_scale = unit * 0.0036
    else:
        p0 = (w * 0.12, h * 0.76)
        c1 = (w * 0.28, h * 0.66)
        c2 = (w * 0.44, h * 0.50)
        p1 = (w * 0.67, h * 0.43)
        plane_pos = (w * 0.735, h * 0.41)
        plane_angle = -26.0
        plane_scale = unit * 0.0050

    arc_col = theme["accent_bright"] if not is_light else theme["accent"]
    plane_main = theme["ink"]
    plane_fold = theme["accent"] if theme["mode"] != "vivid" else CREAM

    # Soft luminous glow trail + crisp architectural dashed trajectory
    fg_parts = [
        f'<path d="M {p0[0]:.1f},{p0[1]:.1f} C {c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p1[0]:.1f},{p1[1]:.1f}" '
        f'fill="none" stroke="{arc_col}" stroke-width="{unit * 0.0042:.2f}" '
        f'stroke-dasharray="{unit * 0.013:.1f},{unit * 0.012:.1f}" stroke-linecap="round" opacity="0.72"/>',
        # Origin dot on the horizon
        f'<circle cx="{p0[0]:.1f}" cy="{p0[1]:.1f}" r="{unit * 0.0055:.1f}" fill="{arc_col}" opacity="0.85"/>',
        # Subtle altitude tick rings around the glider's sky quadrant
        f'<circle cx="{plane_pos[0]:.1f}" cy="{plane_pos[1]:.1f}" r="{unit * 0.145:.1f}" fill="none" '
        f'stroke="{theme["grid_line"]}" stroke-width="{max(1.0, unit * 0.001):.2f}" '
        f'stroke-dasharray="{unit * 0.003:.1f},{unit * 0.010:.1f}" opacity="0.22"/>',
        # Precision solid or outline glider (clean solid with zero nose poke-through!)
        paper_plane_solid(plane_pos[0], plane_pos[1], plane_scale, plane_angle, plane_main, fold_col=plane_fold),
        _quiet_tao_badge(w, h, theme, is_p, corner="bl"),
    ]
    canvas = composite_rgba(canvas, render_svg_rgba(_svg_canvas(w, h, "\n".join(fg_parts)), w, h))

    return add_vignette_and_grain(canvas, vignette_strength=0.14, grain_sigma=theme["grain_sigma"], seed=404, is_light=is_light)


# ===========================================================================
# WORLD 05 — TAO'S DRAFTING PLATE (Architectural Blueprint / Workshop CAD)
# ===========================================================================

def render_tao_drafting_plate(w: int, h: int, theme: dict) -> Image.Image:
    validate_tao_invariant(theme)
    is_p = h > w
    is_light = theme["mode"] == "light"
    unit = min(w, h)

    # 1. Precision drafting paper / blueprint surface + soft overhead studio lamp pool
    canvas = make_sky_gradient(
        w, h,
        [(0.0, theme["bg"]), (0.5, theme["sky_mid"]), (1.0, theme["sky_top"])],
        tilt_x=0.08,
    )
    cx_n = 0.50
    cy_n = 0.49 if not is_p else 0.56
    canvas = add_radial_glow(
        canvas, cx_n, cy_n,
        rx=0.38 if not is_p else 0.65,
        ry=0.42 if not is_p else 0.28,
        hex_col=theme["sun_glow"],
        strength=0.30 if not is_light else 0.24,
        mode="screen" if not is_light else "normal",
    )

    cx = w * cx_n
    cy = h * cy_n
    gcol = theme["grid_line"]
    ink = theme["ink"]
    accent = theme["accent_bright"] if not is_light else theme["accent_deep"]

    # 2. Architectural grid + golden-ratio concentric rings + 45° tangents + canonical Tao!
    step = unit * (0.048 if not is_p else 0.068)
    grid_lines: list[str] = []
    # Vertical & horizontal fine drafting grid centered on (cx, cy)
    nx = int(w / step) + 2
    ny = int(h / step) + 2
    for i in range(-nx, nx + 1):
        gx = cx + i * step
        if 0 <= gx <= w:
            major = (i % 4 == 0)
            grid_lines.append(
                f'<line x1="{gx:.1f}" y1="0" x2="{gx:.1f}" y2="{h}" stroke="{gcol}" '
                f'stroke-width="{max(1.0, unit * (0.0012 if major else 0.0007)):.2f}" '
                f'opacity="{0.18 if major else 0.075:.3f}"/>'
            )
    for j in range(-ny, ny + 1):
        gy = cy + j * step
        if 0 <= gy <= h:
            major = (j % 4 == 0)
            grid_lines.append(
                f'<line x1="0" y1="{gy:.1f}" x2="{w}" y2="{gy:.1f}" stroke="{gcol}" '
                f'stroke-width="{max(1.0, unit * (0.0012 if major else 0.0007)):.2f}" '
                f'opacity="{0.18 if major else 0.075:.3f}"/>'
            )

    # Golden-ratio concentric construction circles around canonical Tao
    tao_sz = unit * (0.28 if not is_p else 0.42)
    r0 = tao_sz * 0.56
    r1 = r0 * 1.38
    r2 = r1 * 1.48
    r3 = r2 * 1.35

    diag = r2 * 0.92
    sw_fine = max(1.3, unit * 0.0014)
    sw_med = max(1.8, unit * 0.0020)

    parts = grid_lines + [
        # Radial construction rings
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r1:.1f}" fill="none" stroke="{accent}" stroke-width="{sw_med:.2f}" opacity="0.48"/>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r2:.1f}" fill="none" stroke="{gcol}" stroke-width="{sw_fine:.2f}" '
        f'stroke-dasharray="{unit * 0.008:.1f},{unit * 0.008:.1f}" opacity="0.40"/>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r3:.1f}" fill="none" stroke="{gcol}" stroke-width="{sw_fine:.2f}" opacity="0.18"/>',
        # Crosshair axes + 45° tangents
        f'<line x1="{cx - r3:.1f}" y1="{cy:.1f}" x2="{cx + r3:.1f}" y2="{cy:.1f}" stroke="{gcol}" stroke-width="{sw_fine:.2f}" opacity="0.28"/>',
        f'<line x1="{cx:.1f}" y1="{cy - r3:.1f}" x2="{cx:.1f}" y2="{cy + r3:.1f}" stroke="{gcol}" stroke-width="{sw_fine:.2f}" opacity="0.28"/>',
        f'<line x1="{cx - diag:.1f}" y1="{cy - diag:.1f}" x2="{cx + diag:.1f}" y2="{cy + diag:.1f}" stroke="{gcol}" stroke-width="{sw_fine:.2f}" stroke-dasharray="{unit * 0.005:.1f},{unit * 0.009:.1f}" opacity="0.24"/>',
        f'<line x1="{cx - diag:.1f}" y1="{cy + diag:.1f}" x2="{cx + diag:.1f}" y2="{cy - diag:.1f}" stroke="{gcol}" stroke-width="{sw_fine:.2f}" stroke-dasharray="{unit * 0.005:.1f},{unit * 0.009:.1f}" opacity="0.24"/>',
        # Dimension ticks along horizontal axis
        f'<circle cx="{cx - r1:.1f}" cy="{cy:.1f}" r="{unit * 0.0045:.1f}" fill="{accent}"/>',
        f'<circle cx="{cx + r1:.1f}" cy="{cy:.1f}" r="{unit * 0.0045:.1f}" fill="{accent}"/>',
        f'<circle cx="{cx:.1f}" cy="{cy - r1:.1f}" r="{unit * 0.0045:.1f}" fill="{accent}"/>',
        f'<circle cx="{cx:.1f}" cy="{cy + r1:.1f}" r="{unit * 0.0045:.1f}" fill="{accent}"/>',
        # Architectural crop brackets framing the workspace cleanly
        corner_brackets(
            w * (0.06 if not is_p else 0.08),
            h * (0.09 if not is_p else 0.30),
            w * (0.88 if not is_p else 0.84),
            h * (0.82 if not is_p else 0.56),
            length=unit * 0.032,
            stroke_col=gcol,
            stroke_w=sw_med,
            opacity=0.45,
        ),
    ]

    # Canonical Hero Tao mark — blueprint outline ghost slightly larger + crisp filled canonical Tao!
    if theme["id"] == "blueprint":
        # Pure schematic precision: glowing blueprint outline with soft filled core accent
        parts.append(tao_filled(cx - tao_sz * 0.5, cy - tao_sz * 0.5, tao_sz, theme["tao_body"], theme["tao_glasses"]))
        parts.append(
            f'<g opacity="0.52">'
            f'{tao_outline(cx - tao_sz * 0.62, cy - tao_sz * 0.62, tao_sz * 1.24, GLOW, stroke_w=0.48)}'
            f"</g>"
        )
    else:
        parts.append(
            f'<g opacity="0.28">'
            f'{tao_outline(cx - tao_sz * 0.62, cy - tao_sz * 0.62, tao_sz * 1.24, gcol, stroke_w=0.45)}'
            f"</g>"
        )
        parts.append(tao_filled(cx - tao_sz * 0.5, cy - tao_sz * 0.5, tao_sz, theme["tao_body"], theme["tao_glasses"]))

    # Subtle DM Mono CAD plate spec callout in bottom-left margin
    fs = round(unit * (0.0125 if not is_p else 0.018), 1)
    bx = w * (0.082 if not is_p else 0.105)
    by = h * (0.885 if not is_p else 0.835)
    parts.append(
        f'<text x="{bx:.1f}" y="{by:.1f}" font-family="DM Mono" font-weight="500" font-size="{fs:.1f}" '
        f'letter-spacing="{fs * 0.10:.2f}" fill="{theme["ink_soft"]}" opacity="0.78">'
        f'TAO · 24×24 GRID · 1:1.618</text>'
    )

    # On Daylight Cream ONLY: crisp ≤2.5% Workshop Wood scale rule along lower edge (Brand Guide Stop 03!)
    if theme.get("wood"):
        bar_w = w * (0.28 if not is_p else 0.44)
        bar_h = max(6.0, unit * 0.008)
        bar_x = w * (0.92 if not is_p else 0.895) - bar_w
        bar_y = by - bar_h * 0.85
        parts.append(
            f'<rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="{bar_h * 0.45:.1f}" fill="{WOOD_LIT}" opacity="0.92"/>'
        )
        # Fine millimetre graduation notches on the wooden drafting rule
        for k in range(1, 12):
            tx = bar_x + bar_w * (k / 12.0)
            th = bar_h * (0.65 if k % 3 == 0 else 0.38)
            parts.append(
                f'<line x1="{tx:.1f}" y1="{bar_y:.1f}" x2="{tx:.1f}" y2="{bar_y + th:.1f}" '
                f'stroke="{WOOD_SHADOW}" stroke-width="{max(1.0, unit * 0.001):.2f}"/>'
            )

    canvas = composite_rgba(canvas, render_svg_rgba(_svg_canvas(w, h, "\n".join(parts)), w, h))
    return add_vignette_and_grain(canvas, vignette_strength=0.16, grain_sigma=theme["grain_sigma"], seed=505, is_light=is_light)


# ===========================================================================
# WORLD 06 — THE NEON VAULT (Fluted Glass Light Bars + Architectural Boostao)
# ===========================================================================

def render_neon_vault(w: int, h: int, theme: dict) -> Image.Image:
    validate_tao_invariant(theme)
    is_p = h > w
    is_light = theme["mode"] == "light"
    unit = min(w, h)

    # 1. Sculptural fluted-glass vertical light refraction bars
    n_flutes = 32 if not is_p else 18
    canvas = make_fluted_vault(
        w, h,
        base_top=theme["sky_top"],
        base_bot=theme["sky_horizon"],
        beam_a=theme["aurora_a"],
        beam_b=theme["aurora_b"],
        n_flutes=n_flutes,
        is_light=is_light,
    )

    # 2. Refined architectural framing + optically calibrated Tao + Boostao Outfit lockup
    # Placed in the calm lower-middle safe zone so desktop icons & mobile lock-screen clocks stay pristine!
    ink = theme["ink"]
    accent = theme["accent"] if theme["mode"] != "vivid" else CHARCOAL
    lock_w = unit * (0.35 if not is_p else 0.62)
    tao_sz = lock_w * 0.215
    font_sz = round(tao_sz / 1.16, 2)

    # Compute exact lockup width using measure_wordmark so we center it optically to the pixel!
    m = measure_wordmark("Boostao", font_sz)
    tao_ink_w = (18.76 / 24.0) * tao_sz
    gap = round(font_sz * 0.28, 2)
    actual_w = tao_ink_w + gap + m["ink_w"]

    lx = (w - actual_w) * 0.5
    ly = h * (0.47 if not is_p else 0.56) - tao_sz * 0.5

    lockup_svg, lmet = boostao_lockup(
        x=lx,
        y=ly,
        tao_size=tao_sz,
        ink_col=ink,
        accent_col=accent,
        glasses_col=theme["tao_glasses"],
        bar_style="flush_pair",
        rule_col=ink,
        font_size=font_sz,
        gap=gap,
        tao_col=theme["tao_body"],
    )

    # Subtle translucent architectural glass card backing behind lockup on busy ribs + clean frame brackets
    pad_x = tao_sz * 0.82
    pad_y = tao_sz * 0.58
    bx = lmet["left"] - pad_x
    by = lmet["top"] - pad_y
    bw = lmet["width"] + 2 * pad_x
    bh = lmet["height"] + 2 * pad_y

    panel_fill = theme["bg"] if not is_light else theme["sky_mid"]
    border_col = theme["grid_line"] if not is_light else theme["ink"]
    panel_op = 0.76 if is_light else (0.64 if theme["mode"] == "vivid" else 0.68)

    parts = [
        f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{unit * 0.015:.1f}" '
        f'fill="{panel_fill}" opacity="{panel_op:.2f}"/>',
        f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{unit * 0.015:.1f}" '
        f'fill="none" stroke="{border_col}" stroke-width="{max(1.5, unit * 0.0015):.2f}" opacity="0.42"/>',
        corner_brackets(
            w * (0.05 if not is_p else 0.08),
            h * (0.075 if not is_p else 0.30),
            w * (0.90 if not is_p else 0.84),
            h * (0.85 if not is_p else 0.56),
            length=unit * 0.026,
            stroke_col=border_col,
            stroke_w=max(1.5, unit * 0.0016),
            opacity=0.32,
        ),
        lockup_svg,
    ]
    canvas = composite_rgba(canvas, render_svg_rgba(_svg_canvas(w, h, "\n".join(parts)), w, h))

    return add_vignette_and_grain(canvas, vignette_strength=0.22, grain_sigma=theme["grain_sigma"], seed=606, is_light=is_light)


# ===========================================================================
# WORLD 07 — TOPOGRAPHIC CAUSTICS (Zero-Text Optical Caustics + Contours)
# ===========================================================================

def _extract_contour_svg_paths(
    field: np.ndarray,
    w: int,
    h: int,
    levels: list[float],
    stroke_col: str,
    accent_col: str,
    unit: float,
) -> str:
    """Fast vectorized marching-squares contour line extractor -> crisp SVG <path> elements."""
    # Downsample scalar field to crisp smooth grid (~160px on long axis) for fluid curves
    fh, fw = field.shape
    step = max(1, min(fw, fh) // 130)
    grid = field[::step, ::step]
    gh, gw = grid.shape
    sx = w / float(gw - 1)
    sy = h / float(gh - 1)

    v00 = grid[:-1, :-1]
    v10 = grid[:-1, 1:]
    v11 = grid[1:, 1:]
    v01 = grid[1:, :-1]

    xs = np.arange(gw - 1, dtype=np.float32)[None, :]
    ys = np.arange(gh - 1, dtype=np.float32)[:, None]

    # Marching squares lookup: edges 0=top, 1=right, 2=bottom, 3=left
    ms_edges = {
        1: [(3, 2)], 2: [(2, 1)], 3: [(3, 1)], 4: [(0, 1)],
        5: [(3, 0), (2, 1)], 6: [(0, 2)], 7: [(3, 0)], 8: [(3, 0)],
        9: [(0, 2)], 10: [(0, 1), (3, 2)], 11: [(0, 1)], 12: [(3, 1)],
        13: [(2, 1)], 14: [(3, 2)],
    }

    paths: list[str] = []
    for idx, lv in enumerate(levels):
        b0 = (v00 >= lv).astype(np.int8)
        b1 = (v10 >= lv).astype(np.int8)
        b2 = (v11 >= lv).astype(np.int8)
        b3 = (v01 >= lv).astype(np.int8)
        code = (b0 << 3) | (b1 << 2) | (b2 << 1) | b3

        segs: list[str] = []
        active_r, active_c = np.nonzero((code > 0) & (code < 15))
        if len(active_r) == 0:
            continue

        def edge_pt(e: int, r: int, c: int) -> tuple[float, float]:
            a00, a10, a11, a01 = float(v00[r, c]), float(v10[r, c]), float(v11[r, c]), float(v01[r, c])
            if e == 0:
                t = (lv - a00) / (a10 - a00 + 1e-9)
                return ((c + t) * sx, r * sy)
            if e == 1:
                t = (lv - a10) / (a11 - a10 + 1e-9)
                return ((c + 1.0) * sx, (r + t) * sy)
            if e == 2:
                t = (lv - a01) / (a11 - a01 + 1e-9)
                return ((c + t) * sx, (r + 1.0) * sy)
            t = (lv - a00) / (a01 - a00 + 1e-9)
            return (c * sx, (r + t) * sy)

        for r, c in zip(active_r.tolist(), active_c.tolist()):
            for e1, e2 in ms_edges[int(code[r, c])]:
                x1, y1 = edge_pt(e1, r, c)
                x2, y2 = edge_pt(e2, r, c)
                segs.append(f"M{x1:.1f},{y1:.1f}L{x2:.1f},{y2:.1f}")

        is_index = (idx % 3 == 0)
        col = accent_col if is_index else stroke_col
        sw = max(1.1, unit * (0.0017 if is_index else 0.00095))
        op = 0.56 if is_index else 0.28
        paths.append(f'<path d="{"".join(segs)}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" stroke-linecap="round" opacity="{op:.2f}"/>')

    return "\n".join(paths)


def render_topographic_caustics(w: int, h: int, theme: dict) -> Image.Image:
    validate_tao_invariant(theme)
    is_p = h > w
    is_light = theme["mode"] == "light"
    unit = min(w, h)

    # 1. Optical caustic ground + scalar elevation field
    canvas, elev = make_caustic_field(
        w, h,
        bg_a=theme["sky_top"],
        bg_b=theme["sky_horizon"],
        caustic_a=theme["aurora_c"],
        caustic_b=theme["aurora_b"],
        is_light=is_light,
        seed=707,
    )

    # 2. Razor-sharp topographic elevation contours + whisper-quiet Tao corner mark (100% zero text!)
    levels = np.linspace(-0.95, 0.95, 13).tolist()
    contour_svg = _extract_contour_svg_paths(
        elev, w, h, levels,
        stroke_col=theme["grid_line"],
        accent_col=theme["accent_bright"] if not is_light else theme["accent_deep"],
        unit=unit,
    )
    parts = [contour_svg, _quiet_tao_badge(w, h, theme, is_p, corner="br")]
    if is_p:
        # Gentle top lock-screen clock-zone veil so mobile clock numerals read cleanly over caustics
        veil_defs = (
            f'<linearGradient id="caustic-top-veil" x1="0" y1="0" x2="0" y2="{h * 0.28:.1f}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0%" stop-color="{theme["sky_top"]}" stop-opacity="0.52"/>'
            f'<stop offset="65%" stop-color="{theme["sky_top"]}" stop-opacity="0.22"/>'
            f'<stop offset="100%" stop-color="{theme["sky_top"]}" stop-opacity="0.0"/>'
            f'</linearGradient>'
        )
        parts.insert(0, f'<rect x="0" y="0" width="{w}" height="{h * 0.28:.1f}" fill="url(#caustic-top-veil)"/>')
        canvas = composite_rgba(canvas, render_svg_rgba(_svg_canvas(w, h, "\n".join(parts), defs=veil_defs), w, h))
    else:
        canvas = composite_rgba(canvas, render_svg_rgba(_svg_canvas(w, h, "\n".join(parts)), w, h))

    return add_vignette_and_grain(canvas, vignette_strength=0.18, grain_sigma=theme["grain_sigma"], seed=707, is_light=is_light)


# ===========================================================================
# WORLD 08 — TAO PEEKING (Playful Pop · Arch Portal + Peeking Tao + Glider)
# ===========================================================================

def render_tao_peeking(w: int, h: int, theme: dict) -> Image.Image:
    validate_tao_invariant(theme)
    is_p = h > w
    is_light = theme["mode"] == "light"
    unit = min(w, h)

    # 1. Joyful atmospheric backdrop with bright centered spotlight halo
    canvas = make_sky_gradient(
        w, h,
        [(0.0, theme["sky_top"]), (0.55, theme["sky_mid"]), (1.0, theme["sky_horizon"])],
    )
    cx_n = 0.50
    cy_n = 0.64 if not is_p else 0.66
    canvas = add_radial_glow(
        canvas, cx_n, cy_n,
        rx=0.42 if not is_p else 0.72,
        ry=0.45 if not is_p else 0.30,
        hex_col=theme["sun_glow"],
        strength=0.48 if not is_light else 0.32,
        mode="screen" if not is_light else "normal",
    )

    # 2. Playful oversized canonical Tao peeking cleanly over a crisp architectural ledge/arch
    # Positioned thoughtfully so on desktop Tao peeks right above the dock, and on mobile sits
    # cheerfully in the lower half well below the lock-screen clock!
    ledge_y = h * (0.875 if not is_p else 0.855)
    tao_sz = unit * (0.50 if not is_p else 0.65)
    # Show Tao's ears, forehead, and iconic pill glasses peeking joyfully above the horizon ledge!
    tao_x = (w - tao_sz) * 0.5
    tao_y = ledge_y - tao_sz * 0.77

    # Clean clipPath so Tao tucks crisply behind the horizon ledge!
    clip_id = "tao-ledge-clip"
    defs = f'<clipPath id="{clip_id}"><rect x="0" y="0" width="{w}" height="{ledge_y:.1f}"/></clipPath>'

    # Architectural halo arch behind Tao + playful looping origami glider orbiting Tao's ear!
    arch_r = tao_sz * (0.68 if not is_p else 0.64)
    arch_cx = w * 0.5
    arch_cy = ledge_y
    arch_col = theme["accent_bright"] if not is_light else theme["accent"]
    ledge_fill = theme["ridge_fg"] if theme["mode"] != "light" else theme["surface"]
    ledge_stroke = theme["ink"]

    # Cheerful dashed flight loop arching from Tao's left ear up to a small origami glider on the right
    if not is_p:
        a0 = (arch_cx - tao_sz * 0.52, tao_y + tao_sz * 0.22)
        ac = (arch_cx + tao_sz * 0.04, tao_y - tao_sz * 0.38)
        a1 = (arch_cx + tao_sz * 0.54, tao_y - tao_sz * 0.04)
        plane_x = arch_cx + tao_sz * 0.64
        plane_y = tao_y + tao_sz * 0.01
        plane_ang = 18.0
        plane_s = unit * 0.0023
    else:
        a0 = (arch_cx - tao_sz * 0.44, tao_y + tao_sz * 0.14)
        ac = (arch_cx - tao_sz * 0.04, tao_y - tao_sz * 0.42)
        a1 = (arch_cx + tao_sz * 0.36, tao_y - tao_sz * 0.24)
        plane_x = arch_cx + tao_sz * 0.47
        plane_y = tao_y - tao_sz * 0.18
        plane_ang = 14.0
        plane_s = unit * 0.0033

    sw_ledge = max(3.0, unit * 0.0032)
    parts = [
        # Soft translucent geometric arch portal behind Tao
        f'<path d="M {arch_cx - arch_r:.1f},{ledge_y:.1f} A {arch_r:.1f},{arch_r:.1f} 0 0 1 {arch_cx + arch_r:.1f},{ledge_y:.1f} Z" '
        f'fill="{arch_col}" opacity="{0.14 if not is_light else 0.16:.2f}"/>',
        f'<path d="M {arch_cx - arch_r:.1f},{ledge_y:.1f} A {arch_r:.1f},{arch_r:.1f} 0 0 1 {arch_cx + arch_r:.1f},{ledge_y:.1f}" '
        f'fill="none" stroke="{arch_col}" stroke-width="{max(2.0, unit * 0.0022):.2f}" opacity="0.52"/>',
        # Outer dashed orbit ring
        f'<path d="M {arch_cx - arch_r * 1.22:.1f},{ledge_y:.1f} A {arch_r * 1.22:.1f},{arch_r * 1.22:.1f} 0 0 1 {arch_cx + arch_r * 1.22:.1f},{ledge_y:.1f}" '
        f'fill="none" stroke="{theme["grid_line"]}" stroke-width="{max(1.2, unit * 0.0012):.2f}" '
        f'stroke-dasharray="{unit * 0.007:.1f},{unit * 0.010:.1f}" opacity="0.32"/>',
        # Playful dashed paper plane arc + zero-bleed glider
        f'<path d="M {a0[0]:.1f},{a0[1]:.1f} Q {ac[0]:.1f},{ac[1]:.1f} {a1[0]:.1f},{a1[1]:.1f}" '
        f'fill="none" stroke="{arch_col}" stroke-width="{max(2.2, unit * 0.0028):.2f}" '
        f'stroke-dasharray="{unit * 0.010:.1f},{unit * 0.009:.1f}" stroke-linecap="round" opacity="0.82"/>',
        paper_plane_solid(
            plane_x, plane_y, plane_s, plane_ang,
            fill_col=theme["ink"],
            fold_col=theme["accent"] if theme["mode"] != "vivid" else CREAM,
        ),
        # Canonical Tao peeking cleanly from behind the ledge!
        f'<g clip-path="url(#{clip_id})">'
        f'{tao_filled(tao_x, tao_y, tao_sz, theme["tao_body"], theme["tao_glasses"])}'
        f"</g>",
        # Clean dock/bar ledge shelf below Tao
        f'<rect x="0" y="{ledge_y:.1f}" width="{w}" height="{h - ledge_y + 10:.1f}" fill="{ledge_fill}" opacity="0.95"/>',
        f'<line x1="0" y1="{ledge_y:.1f}" x2="{w}" y2="{ledge_y:.1f}" stroke="{ledge_stroke}" stroke-width="{sw_ledge:.2f}" opacity="0.85"/>',
    ]
    canvas = composite_rgba(canvas, render_svg_rgba(_svg_canvas(w, h, "\n".join(parts), defs=defs), w, h))

    return add_vignette_and_grain(canvas, vignette_strength=0.14, grain_sigma=theme["grain_sigma"], seed=808, is_light=is_light)


# ===========================================================================
# World Registry & Metadata (Bilingual EN / FR)
# ===========================================================================

WORLDS: list[dict] = [
    {
        "id": "01-skeena-transect",
        "num": "01",
        "category": "bc-bec",
        "name_en": "Skeena Transect",
        "name_fr": "Transect Skeena",
        "tag_en": "Northern BC · BEC",
        "tag_fr": "Nord C.-B. · BEC",
        "desc_en": "Coast Mountains & Skeena River valley stratified into Biogeoclimatic elevation bands (CWH · ICH · SBS · ESSF · BAFA) with misty cedar-hemlock ridges.",
        "desc_fr": "Chaîne Côtière et vallée de la Skeena stratifiées selon les zones biogéoclimatiques (CWH · ICH · SBS · ESSF · BAFA) dans la brume nordique.",
        "hero_theme": "blueprint",
        "render": render_skeena_transect,
    },
    {
        "id": "02-seven-sisters-mist",
        "num": "02",
        "category": "bc-bec",
        "name_en": "Seven Sisters Mist",
        "name_fr": "Brume des Sept Sœurs",
        "tag_en": "Skeena Alpine · Zero Text",
        "tag_fr": "Alpin Skeena · Sans texte",
        "desc_en": "Zero-text Northern BC alpine silhouette rising out of layered river-valley fog beneath aurora light curtains and delicate elevation contours.",
        "desc_fr": "Silhouette alpine du nord de la C.-B. émergeant du brouillard de vallée sous des rideaux d'aurores et des courbes de niveau fines.",
        "hero_theme": "midnight",
        "render": render_seven_sisters_mist,
    },
    {
        "id": "03-laurentian-clearing",
        "num": "03",
        "category": "quebec",
        "name_en": "Laurentian Sun Clearing",
        "name_fr": "Clairière Laurentienne",
        "tag_en": "Québec Heritage · Moose",
        "tag_fr": "Patrimoine Québec · Orignal",
        "desc_en": "Widescreen 4K evolution of approved Mug #19 & Apparel #65/#152: faceted Laurentian peaks, luminous winter sun, origami glider, and the moose Easter egg.",
        "desc_fr": "Évolution panoramique 4K de nos classiques : sommets laurentiens facettés, soleil d'hiver, planeur en papier et clin d'œil à l'orignal.",
        "hero_theme": "cream",
        "render": render_laurentian_clearing,
    },
    {
        "id": "04-paper-glider-ascent",
        "num": "04",
        "category": "minimal",
        "name_en": "Paper Glider Ascent",
        "name_fr": "Ascension du Planeur",
        "tag_en": "Calm Sky · Icon Safe",
        "tag_fr": "Ciel calme · Épuré",
        "desc_en": "Expansive atmospheric sky and distant ridgeline with the origami paper glider banking along a clean flight trajectory — built for uncluttered desktops.",
        "desc_fr": "Grand ciel atmosphérique et crête lointaine où le planeur en papier trace sa trajectoire — pensé pour des bureaux dégagés.",
        "hero_theme": "sky",
        "render": render_paper_glider_ascent,
    },
    {
        "id": "05-tao-drafting-plate",
        "num": "05",
        "category": "workshop",
        "name_en": "Tao's Drafting Plate",
        "name_fr": "Planche à Dessin de Tao",
        "tag_en": "Workshop · Blueprint CAD",
        "tag_fr": "Atelier · Plan CAD",
        "desc_en": "Precision orthographic grid and golden-ratio construction arcs around the canonical 24×24 Tao mark, with a warm wood drafting rule on Daylight Cream.",
        "desc_fr": "Grille orthographique et arcs au nombre d'or autour du Tao 24×24 officiel, avec règle d'atelier en bois chaleureux en thème Crème.",
        "hero_theme": "blueprint",
        "render": render_tao_drafting_plate,
    },
    {
        "id": "06-neon-vault",
        "num": "06",
        "category": "workshop",
        "name_en": "The Neon Vault",
        "name_fr": "La Voûte Néon",
        "tag_en": "Fluted Light · Lockup",
        "tag_fr": "Verre cannelé · Signature",
        "desc_en": "Sculptural fluted-glass vertical light bars inspired by boostao.ca Stop 02, framing an optically calibrated Tao + Boostao Outfit signature.",
        "desc_fr": "Barres lumineuses sur verre cannelé inspirées de boostao.ca, encadrant la signature optique Tao + Boostao en Outfit.",
        "hero_theme": "midnight",
        "render": render_neon_vault,
    },
    {
        "id": "07-topographic-caustics",
        "num": "07",
        "category": "minimal",
        "name_en": "Topographic Caustics",
        "name_fr": "Caustiques Topographiques",
        "tag_en": "Zen Shader · Zero Text",
        "tag_fr": "Shader Zen · Sans texte",
        "desc_en": "Distraction-free desktop zen blending mathematical topographic elevation curves with luminous optical caustics and fine 35mm film grain.",
        "desc_fr": "Sérénité visuelle combinant courbes topographiques mathématiques, caustiques lumineuses et grain photographique 35 mm.",
        "hero_theme": "midnight",
        "render": render_topographic_caustics,
    },
    {
        "id": "08-tao-peeking",
        "num": "08",
        "category": "playful",
        "name_en": "Tao Peeking",
        "name_fr": "Tao en Coucou",
        "tag_en": "Playful Pop · Dock Safe",
        "tag_fr": "Ludique · Au-dessus du dock",
        "desc_en": "Playful canonical Tao peeking above the desktop dock or mobile bar inside a crisp geometric arch with an orbiting origami glider.",
        "desc_fr": "Tao officiel qui fait un clin d'œil au-dessus du dock ou de la barre mobile sous une arche géométrique avec planeur en orbite.",
        "hero_theme": "signal",
        "render": render_tao_peeking,
    },
]

WORLDS_BY_ID: dict[str, dict] = {w["id"]: w for w in WORLDS}

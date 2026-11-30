#!/usr/bin/env python3
"""
Boostao Digital Studio — Hybrid Studio Atmospheric & Compositing Engine.

Combines:
  1. Banding-free multi-stop sky/atmospheric gradients (numpy float32 + subtle dither)
  2. Shader-inspired procedural atmospheric layers:
       - Radial luminous sun / moon / horizon glow halos
       - Volumetric layered river-valley mist & elevation fog
       - Aurora light curtains (ported from assets/effects/aurora-curtains spirit)
       - Sculptural fluted-glass vertical refraction bars & volumetric light shafts
       - Optical water/light caustics field (smooth trigonometric domain warping)
       - Subtle architectural radial vignette + fine 35mm photographic grain
  3. Razor-sharp SVG vector rendering via rsvg-convert (with Outfit/DM Mono FontConfig lock)
  4. True multi-layer depth compositing: atmospheric layers and vector layers interleave!
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from palette import fc_env, hex_to_rgb


def _rgb_f32(hex_col: str) -> np.ndarray:
    r, g, b = hex_to_rgb(hex_col)
    return np.array([r, g, b], dtype=np.float32)


def _coords(w: int, h: int) -> tuple[np.ndarray, np.ndarray]:
    """Return normalized (X, Y) coordinate grids in [0, 1] with shape (h, w)."""
    x = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    return x, y


def render_svg_rgba(svg_str: str, w: int, h: int) -> Image.Image:
    """Render an SVG string cleanly to an RGBA PIL Image at exact (w, h) using rsvg-convert."""
    with tempfile.NamedTemporaryFile(suffix=".svg", mode="w", encoding="utf-8", delete=False) as tf:
        tf.write(svg_str)
        svg_path = Path(tf.name)
    png_path = svg_path.with_suffix(".png")
    try:
        subprocess.run(
            [
                "rsvg-convert",
                "-w", str(w),
                "-h", str(h),
                "-f", "png",
                "-o", str(png_path),
                str(svg_path),
            ],
            check=True,
            env=fc_env(),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        with Image.open(png_path) as im:
            return im.convert("RGBA")
    finally:
        svg_path.unlink(missing_ok=True)
        png_path.unlink(missing_ok=True)


def make_sky_gradient(
    w: int,
    h: int,
    stops: list[tuple[float, str]],
    tilt_x: float = 0.0,
) -> np.ndarray:
    """Smooth multi-stop linear sky gradient in float32 RGB [0..255], shape (h, w, 3)."""
    x, y = _coords(w, h)
    if tilt_x != 0.0:
        t = np.clip(y + (x - 0.5) * tilt_x, 0.0, 1.0)
    else:
        t = np.broadcast_to(y, (h, w))

    out = np.zeros((h, w, 3), dtype=np.float32)
    stops_sorted = sorted(stops, key=lambda s: s[0])
    pos0, col0 = stops_sorted[0][0], _rgb_f32(stops_sorted[0][1])
    out[t <= pos0] = col0

    for (p0, c0_h), (p1, c1_h) in zip(stops_sorted[:-1], stops_sorted[1:]):
        c0 = _rgb_f32(c0_h)
        c1 = _rgb_f32(c1_h)
        mask = (t >= p0) & (t <= p1)
        if np.any(mask):
            u = (t[mask] - p0) / max(1e-6, p1 - p0)
            # Smoothstep ease slightly for silky skies
            u = u * u * (3.0 - 2.0 * u)
            out[mask] = c0[None, :] + (c1 - c0)[None, :] * u[:, None]

    pos_last, col_last = stops_sorted[-1][0], _rgb_f32(stops_sorted[-1][1])
    out[t >= pos_last] = col_last
    return out


def add_radial_glow(
    canvas: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    hex_col: str,
    strength: float = 0.5,
    mode: str = "screen",
    falloff: float = 2.0,
) -> np.ndarray:
    """Add an elliptical soft atmospheric glow at normalized (cx, cy) with radii (rx, ry)."""
    h, w, _ = canvas.shape
    x, y = _coords(w, h)
    dx = (x - cx) / max(1e-5, rx)
    dy = (y - cy) / max(1e-5, ry)
    d2 = dx * dx + dy * dy
    a = np.exp(-np.power(d2, falloff * 0.5) * 2.2) * strength
    a = np.clip(a, 0.0, 1.0)[:, :, None]
    col = _rgb_f32(hex_col)[None, None, :]

    if mode == "screen":
        return 255.0 - (255.0 - canvas) * (1.0 - a * (col / 255.0))
    elif mode == "add":
        return np.clip(canvas + col * a, 0.0, 255.0)
    else:
        return canvas * (1.0 - a) + col * a


def add_mist_band(
    canvas: np.ndarray,
    y_center: float,
    band_h: float,
    hex_col: str,
    opacity: float = 0.35,
    seed: int = 11,
    wave_amp: float = 0.025,
) -> np.ndarray:
    """Soft undulating valley mist / atmospheric haze band across the frame."""
    h, w, _ = canvas.shape
    x, y = _coords(w, h)
    rng = np.random.default_rng(seed)
    p1, p2, p3 = rng.uniform(0, 6.28, 3)
    wave = (
        np.sin(x * 4.5 + p1) * 0.50
        + np.sin(x * 9.2 + p2) * 0.30
        + np.cos(x * 16.0 + p3) * 0.20
    ) * wave_amp
    dy = (y - (y_center + wave)) / max(1e-4, band_h)
    # Asymmetric gaussian: slightly tighter below, drifting softly upward
    sigma = np.where(dy < 0.0, 1.35, 0.80)
    density = np.exp(-0.5 * (dy / sigma) ** 2)
    # Subtle horizontal wisps
    wisp = 0.78 + 0.22 * np.sin(x * 11.0 + y * 5.0 + p1) * np.cos(x * 6.5 - p2)
    alpha = np.clip(density * wisp * opacity, 0.0, 0.92)[:, :, None]
    col = _rgb_f32(hex_col)[None, None, :]
    return canvas * (1.0 - alpha) + col * alpha


def add_aurora_curtains(
    canvas: np.ndarray,
    col_a: str,
    col_b: str,
    y_top: float = 0.05,
    y_bot: float = 0.56,
    strength: float = 0.45,
    seed: int = 42,
    is_light: bool = False,
) -> np.ndarray:
    """Flowing Northern BC / Laurentian atmospheric aurora light curtains."""
    h, w, _ = canvas.shape
    x, y = _coords(w, h)
    rng = np.random.default_rng(seed)
    p1, p2, p3 = rng.uniform(0, 6.28, 3)

    # Ribbon spine curving gracefully across the upper sky
    ribbon1 = y_top + (y_bot - y_top) * (0.45 + 0.20 * np.sin(x * 4.2 + p1) + 0.08 * np.cos(x * 8.5 + p2))
    ribbon2 = y_top + (y_bot - y_top) * (0.62 + 0.16 * np.cos(x * 3.5 + p3) + 0.09 * np.sin(x * 7.1 + p1))

    # Vertical fluted shimmer rays
    rays1 = 0.55 + 0.45 * np.sin(x * 28.0 + np.sin(x * 5.0 + p1) * 3.0)
    rays2 = 0.50 + 0.50 * np.cos(x * 41.0 + np.cos(x * 6.5 + p2) * 2.6)

    # Vertical envelope: sharp bottom edge, fading softly upward like real aurora
    d1 = y - ribbon1
    env1 = np.where(d1 < 0.0, np.exp(-(np.maximum(0.0, -d1) / 0.16) ** 1.4), np.exp(-(np.maximum(0.0, d1) / 0.045) ** 2.0))
    d2 = y - ribbon2
    env2 = np.where(d2 < 0.0, np.exp(-(np.maximum(0.0, -d2) / 0.13) ** 1.4), np.exp(-(np.maximum(0.0, d2) / 0.038) ** 2.0))

    # Taper gently near left/right edges
    edge = np.maximum(0.0, np.sin(np.clip(x, 0.0, 1.0) * np.pi)) ** 0.35
    a1 = np.clip(env1 * (0.55 + 0.45 * rays1) * edge * strength, 0.0, 0.85)[:, :, None]
    a2 = np.clip(env2 * (0.55 + 0.45 * rays2) * edge * strength * 0.72, 0.0, 0.85)[:, :, None]

    ca = _rgb_f32(col_a)[None, None, :]
    cb = _rgb_f32(col_b)[None, None, :]

    if is_light:
        out = canvas * (1.0 - a1 * 0.55) + ca * (a1 * 0.55)
        out = out * (1.0 - a2 * 0.45) + cb * (a2 * 0.45)
        return out
    else:
        out = 255.0 - (255.0 - canvas) * (1.0 - a1 * (ca / 255.0))
        out = 255.0 - (255.0 - out) * (1.0 - a2 * (cb / 255.0))
        return out


def make_fluted_vault(
    w: int,
    h: int,
    base_top: str,
    base_bot: str,
    beam_a: str,
    beam_b: str,
    n_flutes: int = 28,
    is_light: bool = False,
) -> np.ndarray:
    """Sculptural architectural fluted-glass vertical light bars (Neon Vault world)."""
    canvas = make_sky_gradient(w, h, [(0.0, base_top), (0.55, base_bot), (1.0, base_top)])
    x, y = _coords(w, h)

    # Smooth horizontal focal light beams behind fluted glass
    beam_center = np.exp(-((x - 0.52) / 0.34) ** 2) * np.exp(-((y - 0.46) / 0.44) ** 2)
    beam_left = np.exp(-((x - 0.24) / 0.22) ** 2) * np.exp(-((y - 0.56) / 0.48) ** 2)
    beam_right = np.exp(-((x - 0.78) / 0.24) ** 2) * np.exp(-((y - 0.36) / 0.42) ** 2)

    # Fluted glass cylindrical refraction wave along X
    phase = (x * n_flutes) % 1.0
    # Smooth specular highlight ridge inside each vertical glass rib
    flute_spec = np.exp(-((phase - 0.28) / 0.14) ** 2) * 0.72 + np.exp(-((phase - 0.78) / 0.20) ** 2) * 0.22
    flute_shadow = np.exp(-((phase - 0.04) / 0.055) ** 2) * 0.45

    ca = _rgb_f32(beam_a)[None, None, :]
    cb = _rgb_f32(beam_b)[None, None, :]

    intensity_a = np.clip((beam_center * 0.85 + beam_left * 0.45) * (0.40 + 0.90 * flute_spec), 0.0, 1.0)[:, :, None]
    intensity_b = np.clip((beam_right * 0.75 + beam_center * 0.38) * (0.30 + 0.95 * flute_spec), 0.0, 1.0)[:, :, None]

    if is_light:
        canvas = canvas * (1.0 - intensity_a * 0.32) + ca * (intensity_a * 0.32)
        canvas = canvas * (1.0 - intensity_b * 0.26) + cb * (intensity_b * 0.26)
        canvas = canvas * (1.0 - flute_shadow[:, :, None] * 0.08)
    else:
        canvas = 255.0 - (255.0 - canvas) * (1.0 - intensity_a * 0.72 * (ca / 255.0))
        canvas = 255.0 - (255.0 - canvas) * (1.0 - intensity_b * 0.55 * (cb / 255.0))
        canvas = canvas * (1.0 - flute_shadow[:, :, None] * 0.32)

    return np.clip(canvas, 0.0, 255.0)


def make_caustic_field(
    w: int,
    h: int,
    bg_a: str,
    bg_b: str,
    caustic_a: str,
    caustic_b: str,
    is_light: bool = False,
    seed: int = 7,
) -> tuple[np.ndarray, np.ndarray]:
    """Luminous optical caustic field + elevation scalar field (for topographic contours)."""
    # Compute at 1/2 resolution then smoothly upscale for super fast, silky 4K/5K math!
    sw, sh = max(480, w // 2), max(480, h // 2)
    x, y = _coords(sw, sh)
    aspect = sw / float(sh)
    ux = (x - 0.5) * aspect * 2.6
    uy = (y - 0.5) * 2.6

    # Smooth domain-warped scalar elevation field (used both for caustics & SVG contours)
    wx = ux + 0.42 * np.sin(uy * 1.45 + 0.7) + 0.22 * np.cos(ux * 2.1 - uy * 1.3)
    wy = uy + 0.42 * np.cos(ux * 1.35 - 0.4) + 0.20 * np.sin(ux * 1.8 + uy * 2.0)

    elev = (
        0.55 * np.sin(wx * 1.35 + wy * 0.95)
        + 0.35 * np.cos(wx * 2.10 - wy * 1.70 + 0.8)
        + 0.22 * np.sin(np.hypot(wx - 0.35, wy + 0.25) * 2.8)
        + 0.14 * np.cos(wx * 3.4 + wy * 2.6 - 1.1)
    )

    # Optical caustic ribbons: sharp bright interference creases where wave phases align
    c1 = np.abs(np.sin(wx * 2.4 + np.cos(wy * 2.1) * 1.3))
    c2 = np.abs(np.cos(wy * 2.6 - np.sin(wx * 2.0) * 1.25))
    caustic = np.power(np.clip(1.0 - np.minimum(c1, c2), 0.0, 1.0), 3.2)
    soft_swell = np.clip((elev + 1.1) / 2.2, 0.0, 1.0)

    base = make_sky_gradient(sw, sh, [(0.0, bg_a), (0.52, bg_b), (1.0, bg_a)], tilt_x=0.25)
    ca = _rgb_f32(caustic_a)[None, None, :]
    cb = _rgb_f32(caustic_b)[None, None, :]

    if is_light:
        out = base * (1.0 - soft_swell[:, :, None] * 0.20) + ca * (soft_swell[:, :, None] * 0.20)
        out = out * (1.0 - caustic[:, :, None] * 0.28) + cb * (caustic[:, :, None] * 0.28)
    else:
        out = 255.0 - (255.0 - base) * (1.0 - soft_swell[:, :, None] * 0.36 * (ca / 255.0))
        out = 255.0 - (255.0 - out) * (1.0 - caustic[:, :, None] * 0.56 * (cb / 255.0))

    out_im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BICUBIC)
    return np.asarray(out_im, dtype=np.float32), elev


def composite_rgba(canvas_rgb: np.ndarray, overlay_rgba: Image.Image, opacity: float = 1.0) -> np.ndarray:
    """Alpha-composite a PIL RGBA layer onto float32 RGB canvas."""
    arr = np.asarray(overlay_rgba, dtype=np.float32)
    alpha = (arr[:, :, 3:4] / 255.0) * opacity
    rgb = arr[:, :, :3]
    return canvas_rgb * (1.0 - alpha) + rgb * alpha


def add_vignette_and_grain(
    canvas: np.ndarray,
    vignette_strength: float = 0.18,
    grain_sigma: float = 2.2,
    seed: int = 101,
    is_light: bool = False,
) -> Image.Image:
    """Apply subtle studio vignette + fine monochromatic 35mm film grain (also eliminates 8-bit banding)."""
    h, w, _ = canvas.shape
    x, y = _coords(w, h)
    r2 = ((x - 0.5) * 1.45) ** 2 + ((y - 0.5) * 1.45) ** 2
    vig = np.clip(1.0 - np.clip(r2 - 0.25, 0.0, 2.0) * vignette_strength, 0.65, 1.0)[:, :, None]

    if is_light:
        # Gentle warm paper falloff on light themes (never muddy dark corners)
        out = canvas * (0.94 + 0.06 * vig)
    else:
        out = canvas * vig

    if grain_sigma > 0.0:
        rng = np.random.default_rng(seed)
        # Generate tileable-looking fine monochrome luminance grain fast
        noise = rng.normal(0.0, grain_sigma, size=(h, w, 1)).astype(np.float32)
        out = out + noise

    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8), mode="RGB")


def soft_blur_depth(im: Image.Image, radius: float = 14.0) -> Image.Image:
    """Gentle camera lens bokeh blur for Video Call Backdrops."""
    return im.filter(ImageFilter.GaussianBlur(radius=radius))

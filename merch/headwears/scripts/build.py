#!/usr/bin/env python3
"""
Boostao Headwears Merch Builder — C'est Beau Corpo 2026 Ribbed Cuffed Tuques
  • Batch 1 (01–25):
    - Track 1: Direct Cuff Embroidery (Options 01–10)
    - Track 2: Sewn Woven / Embroidered Cuff Patches (Options 11–19)
    - Track 3: Fold-Over Woven Clip Tabs on Cuff Edge (Options 20–25)
  • Batch 2 · Team Feedback (26–50):
    - Track A: Dark Tao Clip Tabs + Back Boostao Combos (Options 26–33)
    - Track B: Rect 14 + Tao Woven Labels (Options 34–39)
    - Track C: Branded Outdoor Seals & Patches (Options 40–45)
    - Track D: Offset #03/#08/#10 Clean Evolutions (Options 46–50)

Modular generator script. Run from anywhere:
    python3 merch/headwears/scripts/build.py
    python3 merch/headwears/scripts/build.py --only 26 27 28 ... 50
    python3 merch/headwears/scripts/build.py --track clip_tab

Outputs:
  - merch/headwears/art/*.svg, *.pdf       (gitignored: print/stitch vector art & 0-font outlined PDFs)
  - merch/headwears/mockups/*.png          (gitignored: full-res 1024x1024 studio tuque renders)
  - merch/headwears/proofs/*.png           (gitignored: proof plates & overview contact sheets)
  - merch/headwears/web/*.webp             (tracked in Git: lightweight web assets)
  - merch/headwears/web/manifest.json/.js  (tracked in Git: dynamic catalog manifest for index.html)
"""
from __future__ import annotations

import argparse
import importlib
import json
import math
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# ---------------------------------------------------------------------------
# Workspace Paths & Shared Primitives Import
# ---------------------------------------------------------------------------

SCRIPTS_DIR = Path(__file__).resolve().parent
HEADWEARS_DIR = SCRIPTS_DIR.parent
APPARELS_SCRIPTS_DIR = HEADWEARS_DIR.parent / "apparels" / "scripts"

for _p in (str(SCRIPTS_DIR), str(APPARELS_SCRIPTS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from primitives import (  # noqa: E402
    BLUEPRINT,
    CHARCOAL,
    CREAM,
    GLOW,
    TAO_BLUE,
    TAO_INK,
    TAO_PALE,
    WHITE,
    ensure_fonts,
    fc_env,
    pil_font,
)

BLANKS_DIR = SCRIPTS_DIR / "blanks"
CACHE_DIR = HEADWEARS_DIR / ".cache"
RASTER_DIR = CACHE_DIR / "raster"
ART_DIR = HEADWEARS_DIR / "art"
MOCKUPS_DIR = HEADWEARS_DIR / "mockups"
PROOFS_DIR = HEADWEARS_DIR / "proofs"
WEB_DIR = HEADWEARS_DIR / "web"

TRACK_MODULES = [
    "track1_embroidery",
    "track2_patches",
    "track3_clip_tabs",
    "batch2_darktao_tabs",
    "batch2_rect_labels",
    "batch2_branded_seals",
    "batch2_offset_clean",
]

# ---------------------------------------------------------------------------
# Per-blank studio flat-lay cuff placement calibration (1024x1024 studio photos)
# Pixel-measured from tuque_noir_front.jpg & tuque_charbon_front.jpg:
#   Beanie bbox:  x=177..848, y=194..829
#   Folded cuff:  x=178..846 (w=668px, cx=512), y=588..818 (h=230px, cy=703)
#   Bottom edge:  y=821 at x=512 (center), y=816 at x=660 (wearer's left)
#   Scale:        80.0 px/inch (~8.35" flat-lay cuff width)
# ---------------------------------------------------------------------------

BLANK_GEOM = {
    "tuque_noir_front": {
        "file": "tuque_noir_front.jpg",
        "fallback": "tuque_noir_front.jpg",
        "flip_x": False,
        "is_dark": True,
        "cuff_left": 178,
        "cuff_right": 846,
        "cuff_top": 588,
        "cuff_bottom": 818,
        "edge_bottom_left": 818,
        "edge_bottom_center": 822,
        "px_per_in": 80.0,
    },
    "tuque_noir_back": {
        "file": "tuque_noir_back.jpg",
        "fallback": "tuque_noir_front.jpg",
        "flip_x": False,
        "is_dark": True,
        "cuff_left": 178,
        "cuff_right": 846,
        "cuff_top": 588,
        "cuff_bottom": 818,
        "edge_bottom_left": 818,
        "edge_bottom_center": 822,
        "px_per_in": 80.0,
    },
    "tuque_charbon_front": {
        "file": "tuque_charbon_front.jpg",
        "fallback": "tuque_charbon_front.jpg",
        "flip_x": False,
        "is_dark": True,
        "cuff_left": 178,
        "cuff_right": 846,
        "cuff_top": 588,
        "cuff_bottom": 818,
        "edge_bottom_left": 818,
        "edge_bottom_center": 822,
        "px_per_in": 80.0,
    },
    "tuque_charbon_back": {
        "file": "tuque_charbon_back.jpg",
        "fallback": "tuque_charbon_front.jpg",
        "flip_x": False,
        "is_dark": True,
        "cuff_left": 178,
        "cuff_right": 846,
        "cuff_top": 588,
        "cuff_bottom": 818,
        "edge_bottom_left": 818,
        "edge_bottom_center": 822,
        "px_per_in": 80.0,
    },
}


def resolve_zone_rect(geom: dict, zone: str, tw: int, th: int) -> tuple[int, int]:
    """Return top-left (x0, y0) pixel coordinates on the 1024x1024 blank for a headwear zone."""
    cl = geom["cuff_left"]
    cr = geom["cuff_right"]
    ct = geom["cuff_top"]
    cb = geom["cuff_bottom"]
    cx = (cl + cr) * 0.5  # 512.0
    cy = (ct + cb) * 0.5  # 703.0

    if zone in ("cuff_center", "cuff_back_center"):
        x0 = int(round(cx - tw / 2))
        x0 = max(cl + 22, min(cr - 22 - tw, x0))
        y0 = int(round(cy - th / 2))
        # Clamp gently inside cuff band (y=596..808) so tall patches never bleed over the top fold
        y0 = max(ct + 8, min(cb - 10 - th, y0))
    elif zone == "cuff_left":
        # Wearer's left = viewer's right (cx=645); clamp horizontally inside cuff_right - 22 (<= 824px)
        ax = 645.0
        x0 = int(round(ax - tw / 2))
        x0 = max(cl + 22, min(cr - 22 - tw, x0))
        y0 = int(round(cy - th / 2))
        y0 = max(ct + 8, min(cb - 10 - th, y0))
    elif zone == "cuff_right":
        # Wearer's right = viewer's left (cx=379); clamp horizontally inside cuff_left + 22
        ax = 379.0
        x0 = int(round(ax - tw / 2))
        x0 = max(cl + 22, min(cr - 22 - tw, x0))
        y0 = int(round(cy - th / 2))
        y0 = max(ct + 8, min(cb - 10 - th, y0))
    elif zone == "cuff_edge_left":
        # Wearer's left = viewer's right (cx=660), clamped right onto bottom cuff fold edge
        ax = 660.0
        x0 = int(round(ax - tw / 2))
        x0 = max(cl + 22, min(cr - 22 - tw, x0))
        y0 = int(round(geom["edge_bottom_left"] - th))
    elif zone == "cuff_edge_center":
        x0 = int(round(cx - tw / 2))
        x0 = max(cl + 22, min(cr - 22 - tw, x0))
        y0 = int(round(geom["edge_bottom_center"] - th))
    else:
        raise ValueError(f"Unsupported headwear zone: {zone!r}")

    return x0, y0


# ---------------------------------------------------------------------------
# Dynamic Option Registry Loader
# ---------------------------------------------------------------------------

def load_all_options() -> list[dict]:
    """Import track1_embroidery, track2_patches, track3_clip_tabs and return sorted OPTIONS."""
    all_opts: list[dict] = []
    seen_slugs: set[str] = set()
    for mod_name in TRACK_MODULES:
        mod_path = SCRIPTS_DIR / f"{mod_name}.py"
        if not mod_path.exists():
            continue
        mod = importlib.import_module(mod_name)
        opts = getattr(mod, "OPTIONS", [])
        for opt in opts:
            slug = opt["slug"]
            if slug in seen_slugs:
                raise ValueError(f"Duplicate option slug '{slug}' in {mod_name}")
            seen_slugs.add(slug)
            all_opts.append(opt)
    all_opts.sort(key=lambda o: (int(o["num"]), o["slug"]))
    return all_opts


# ---------------------------------------------------------------------------
# SVG -> Outlined PDF (0 embedded fonts) & Hi-Res Transparent PNG
# ---------------------------------------------------------------------------

def validate_svg_brand_font(svg_path: Path) -> None:
    """Hard Brand-Asset Invariant:
    1) Every <text> containing 'boostao' (case-insensitive) MUST use font-family='Outfit'.
    2) Brand wordmark must always be capital-B 'Boostao' (reject lowercase 'boostao').
    """
    root = ET.parse(svg_path).getroot()
    for elem in root.iter():
        if elem.tag.split("}")[-1] == "text":
            txt = "".join(elem.itertext()).strip()
            if "boostao" in txt.lower():
                ff = elem.attrib.get("font-family", "").strip()
                primary = ff.split(",")[0].strip().strip("'\"")
                if primary != "Outfit":
                    raise ValueError(
                        f"Brand-font violation in {svg_path.name}: <text> {txt!r} uses "
                        f"font-family={ff!r} (must be 'Outfit')"
                    )
                if "boostao" in txt:
                    raise ValueError(
                        f"Brand-case violation in {svg_path.name}: <text> {txt!r} contains "
                        f"lowercase 'boostao' (must be capital-B 'Boostao')"
                    )


def render_svg_assets(svg_path: Path, pdf_path: Path, png_path: Path, target_w_px: int) -> None:
    validate_svg_brand_font(svg_path)
    env = fc_env()
    # 1) Render hi-res transparent PNG for tuque compositing & flat spec
    subprocess.run(
        ["rsvg-convert", "--width", str(target_w_px), "-o", str(png_path), str(svg_path)],
        env=env,
        check=True,
    )
    # 2) Convert SVG -> raw PDF -> outlined PDF (zero embedded fonts via Ghostscript)
    raw_pdf = CACHE_DIR / f"{svg_path.stem}-raw.pdf"
    subprocess.run(
        ["rsvg-convert", "--format=pdf", "-o", str(raw_pdf), str(svg_path)],
        env=env,
        check=True,
    )
    subprocess.run(
        [
            "gs", "-o", str(pdf_path), "-sDEVICE=pdfwrite",
            "-dNoOutputFonts", "-dCompatibilityLevel=1.5",
            "-dQUIET", "-dBATCH", "-dNOPAUSE",
            str(raw_pdf),
        ],
        check=True,
    )


# ---------------------------------------------------------------------------
# Realistic Ribbed-Tuque Compositor (Embroidery / Sewn Patch / Fold-Over Clip Tab)
# ---------------------------------------------------------------------------

_BLANK_CACHE: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}


def load_blank_image(blank_key: str) -> Image.Image:
    geom = BLANK_GEOM[blank_key]
    p = BLANKS_DIR / geom["file"]
    if not p.exists():
        p = BLANKS_DIR / geom["fallback"]
        im = Image.open(p).convert("RGB")
        if geom.get("flip_x"):
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
    else:
        im = Image.open(p).convert("RGB")
    if im.size != (1024, 1024):
        im = im.resize((1024, 1024), Image.LANCZOS)
    return im


def load_blank_and_maps(blank_key: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (rgb_float, rib_delta, macro_delta) for a 1024x1024 studio ribbed tuque blank."""
    if blank_key in _BLANK_CACHE:
        return _BLANK_CACHE[blank_key]
    im = load_blank_image(blank_key)
    arr = np.asarray(im, dtype=np.float32) / 255.0
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    luma_img = Image.fromarray((np.clip(luma, 0.0, 1.0) * 255).astype(np.uint8), mode="L")
    smooth_fine = np.asarray(luma_img.filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255.0
    smooth_mid = np.asarray(luma_img.filter(ImageFilter.GaussianBlur(14.0)), dtype=np.float32) / 255.0
    smooth_macro = np.asarray(luma_img.filter(ImageFilter.GaussianBlur(52.0)), dtype=np.float32) / 255.0
    rib_delta = smooth_fine - smooth_mid
    macro_delta = smooth_mid - smooth_macro
    _BLANK_CACHE[blank_key] = (arr, rib_delta, macro_delta)
    return arr, rib_delta, macro_delta


def _blurred_mask(alpha: np.ndarray, radius: float) -> np.ndarray:
    im = Image.fromarray((np.clip(alpha, 0.0, 1.0) * 255).astype(np.uint8), mode="L")
    im = im.filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(im, dtype=np.float32) / 255.0


def composite_on_tuque(
    blank_key: str,
    art_png: Path,
    w_in: float,
    h_in: float,
    zone: str,
    method: str,
) -> Image.Image:
    geom = BLANK_GEOM[blank_key]
    base, rib_delta, macro_delta = load_blank_and_maps(blank_key)
    out = base.copy()

    px_per_in = geom["px_per_in"]
    tw = max(16, int(round(w_in * px_per_in)))
    th = max(16, int(round(h_in * px_per_in)))

    art = Image.open(art_png).convert("RGBA").resize((tw, th), Image.LANCZOS)
    art_arr = np.asarray(art, dtype=np.float32) / 255.0

    # Pad artwork slightly so drop shadows never clip at the artwork bounding box
    pad = 14
    pw, ph = tw + pad * 2, th + pad * 2
    rgb_pad = np.zeros((ph, pw, 3), dtype=np.float32)
    alpha_pad = np.zeros((ph, pw), dtype=np.float32)
    rgb_pad[pad:pad + th, pad:pad + tw] = art_arr[:, :, :3]
    alpha_pad[pad:pad + th, pad:pad + tw] = art_arr[:, :, 3]

    x0_art, y0_art = resolve_zone_rect(geom, zone, tw, th)
    x0 = x0_art - pad
    y0 = y0_art - pad
    x1 = x0 + pw
    y1 = y0 + ph

    sx0 = max(0, -x0)
    sy0 = max(0, -y0)
    dx0 = max(0, x0)
    dy0 = max(0, y0)
    dx1 = min(1024, x1)
    dy1 = min(1024, y1)
    sx1 = sx0 + (dx1 - dx0)
    sy1 = sy0 + (dy1 - dy0)

    rgb = rgb_pad[sy0:sy1, sx0:sx1]
    alpha = alpha_pad[sy0:sy1, sx0:sx1]
    patch_base = out[dy0:dy1, dx0:dx1]
    patch_rib = rib_delta[dy0:dy1, dx0:dx1]
    patch_macro = macro_delta[dy0:dy1, dx0:dx1]

    yy, xx = np.mgrid[0:rgb.shape[0], 0:rgb.shape[1]]

    if method == "embroidery":
        # Direct embroidery sitting IN the 1x1 ribbed cuff:
        # 1) Tight stitch-sink shadow on the dark knit directly beneath stitches
        sh_alpha = np.roll(np.roll(alpha, 1, axis=0), 1, axis=1)
        sh_alpha[0, :] = 0
        sh_alpha[:, 0] = 0
        sh_soft = _blurred_mask(sh_alpha, 1.0)
        patch_base = patch_base * (1.0 - sh_soft[:, :, None] * 0.44)

        # 2) Satin thread sheen + gentle 1x1 vertical rib contour modulation
        stitch = 0.5 + 0.5 * np.sin((xx * 2.1 + yy * 0.65) * 1.45)
        sheen = 0.93 + 0.12 * stitch
        eroded = np.minimum(alpha, np.roll(np.roll(alpha, 1, axis=0), 1, axis=1))
        bevel = np.clip(alpha - eroded, 0.0, 1.0)
        # Subtle rib + macro tuque curvature shading so embroidery sits naturally in the ribs
        rib_mod = np.clip(1.0 + patch_rib * 1.45 + patch_macro * 1.25, 0.80, 1.18)

        styled = np.clip(rgb * sheen[:, :, None] * rib_mod[:, :, None] + bevel[:, :, None] * 0.11, 0.0, 1.0)
        eff_alpha = alpha * 0.985

    elif method == "patch":
        # Sewn woven / merrow-edge patch sitting ON TOP of the ribbed cuff:
        # 1) Realistic soft sewn drop shadow cast onto the ribbed knit underneath
        sh = np.roll(np.roll(alpha, 3, axis=0), 2, axis=1)
        sh[:3, :] = 0
        sh[:, :2] = 0
        sh_blur = _blurred_mask(sh, 3.2)
        # Plus a tight ambient occlusion rim right around the merrow edge
        ao_blur = _blurred_mask(alpha, 1.6)
        shadow_mask = np.clip(sh_blur * 0.52 + ao_blur * 0.24, 0.0, 0.68) * (1.0 - alpha * 0.85)
        patch_base = patch_base * (1.0 - shadow_mask[:, :, None])

        # 2) Patch surface: crisp woven twill micro-texture + gentle macro curvature ONLY
        # (NO harsh knit-rib bleed-through — patch sits cleanly above the ribbing!)
        twill = 0.5 + 0.5 * np.sin((xx * 1.6 - yy * 1.6) * 1.35)
        woven_tex = 0.97 + 0.05 * twill
        macro_mod = np.clip(1.0 + patch_macro * 0.85, 0.88, 1.10)

        # Crisp top-left merrow-edge light catch so border feels thick and stitched
        eroded2 = np.minimum(alpha, np.roll(np.roll(alpha, 2, axis=0), 2, axis=1))
        edge_hi = np.clip(alpha - eroded2, 0.0, 1.0)

        styled = np.clip(rgb * woven_tex[:, :, None] * macro_mod[:, :, None] + edge_hi[:, :, None] * 0.09, 0.0, 1.0)
        eff_alpha = alpha * 0.995

    elif method == "clip_tab":
        # Fold-over woven clip tab clamped onto the bottom edge of the ribbed cuff:
        # 1) Soft directional clamped shadow cast onto the cuff ribs + ambient occlusion
        sh = np.roll(np.roll(alpha, 2, axis=0), 2, axis=1)
        sh[:2, :] = 0
        sh[:, :2] = 0
        sh_blur = _blurred_mask(sh, 2.8)
        ao_blur = _blurred_mask(alpha, 1.4)
        shadow_mask = np.clip(sh_blur * 0.48 + ao_blur * 0.22, 0.0, 0.64) * (1.0 - alpha * 0.85)
        patch_base = patch_base * (1.0 - shadow_mask[:, :, None])

        # 2) Subtle woven damask sheen + macro lighting
        weave = 0.5 + 0.5 * np.sin(xx * 2.4) * np.sin(yy * 2.4)
        woven_tex = 0.975 + 0.04 * weave
        macro_mod = np.clip(1.0 + patch_macro * 0.75, 0.90, 1.08)

        # 3) Realistic fold-over curvature shading at the very bottom edge (where tab folds under cuff)
        art_bottom_local = (pad + th) - sy0
        dist_from_bottom = np.clip(art_bottom_local - yy, 0, 999).astype(np.float32)
        fold_shade = np.where(
            dist_from_bottom < 7.0,
            0.84 + 0.16 * (dist_from_bottom / 7.0),
            1.0,
        )
        # Subtle catch-light just above the bottom fold crease (5–9px up)
        fold_hi = np.exp(-((dist_from_bottom - 8.5) / 2.6) ** 2) * 0.045

        # Crisp top stitched lip highlight
        eroded = np.minimum(alpha, np.roll(alpha, 1, axis=0))
        top_bevel = np.clip(alpha - eroded, 0.0, 1.0)

        styled = np.clip(
            rgb * woven_tex[:, :, None] * macro_mod[:, :, None] * fold_shade[:, :, None]
            + fold_hi[:, :, None]
            + top_bevel[:, :, None] * 0.06,
            0.0,
            1.0,
        )
        eff_alpha = alpha * 0.995

    else:
        raise ValueError(f"Unsupported headwear method: {method!r}")

    blended = patch_base * (1.0 - eff_alpha[:, :, None]) + styled * eff_alpha[:, :, None]
    out[dy0:dy1, dx0:dx1] = blended
    return Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), mode="RGB")


# ---------------------------------------------------------------------------
# Presentation Plates: Duo Showcase, Flat Spec Sheet, Full Proof Card, Overview
# ---------------------------------------------------------------------------

def draw_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font,
    bg: str,
    fg: str,
    border: str = CHARCOAL,
    pad_x: int = 16,
    pad_y: int = 7,
) -> int:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    w = tw + pad_x * 2
    h = th + pad_y * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=max(1, (h - 2) // 2), fill=bg, outline=border, width=2)
    draw.text((x + pad_x, y + pad_y - 2), text, font=font, fill=fg)
    return w


def _crop_cuff_detail(
    im: Image.Image,
    blank_key: str,
    zone: str,
    w_in: float,
    h_in: float,
    aspect: float = 1.0,
) -> Image.Image:
    """Return a crisp tight studio zoom around the decorated cuff area."""
    geom = BLANK_GEOM[blank_key]
    px_per_in = geom["px_per_in"]
    tw = max(16, int(round(w_in * px_per_in)))
    th = max(16, int(round(h_in * px_per_in)))
    x0, y0 = resolve_zone_rect(geom, zone, tw, th)
    cx = x0 + tw / 2.0
    cy = y0 + th / 2.0

    # Ensure generous framing around the artwork while zooming tight into the ribbed cuff
    half_w = max(138.0, tw * 0.92, th * 0.92 * aspect)
    half_h = half_w / aspect
    half_w = min(half_w, 420.0)
    half_h = min(half_h, 420.0)

    cx = max(half_w, min(1024.0 - half_w, cx))
    cy = max(half_h, min(1024.0 - half_h, cy))
    box = (
        int(round(cx - half_w)),
        int(round(cy - half_h)),
        int(round(cx + half_w)),
        int(round(cy + half_h)),
    )
    return im.crop(box)


def _feather_mask(w: int, h: int, margin: int = 44) -> Image.Image:
    """Create a smooth edge-feathered alpha mask so studio backdrops blend seamlessly with zero rectangle seam."""
    y = np.arange(h, dtype=np.float32)
    x = np.arange(w, dtype=np.float32)
    wy = np.minimum(np.minimum(y / margin, (h - 1 - y) / margin), 1.0)
    wx = np.minimum(np.minimum(x / margin, (w - 1 - x) / margin), 1.0)
    m = np.clip(wy[:, None] * wx[None, :], 0.0, 1.0)
    # Smoothstep curve for ultra-soft transition
    m = m * m * (3.0 - 2.0 * m)
    return Image.fromarray((m * 255).astype(np.uint8), mode="L")


def _median_border_hex(im: Image.Image) -> str:
    arr = np.asarray(im, dtype=np.uint8)
    border = np.concatenate([arr[4, :, :], arr[-5, :, :], arr[:, 4, :], arr[:, -5, :]], axis=0)
    med = np.median(border, axis=0).astype(int)
    return "#{:02x}{:02x}{:02x}".format(int(med[0]), int(med[1]), int(med[2]))


def make_duo_showcase(opt: dict, renders: dict[str, Image.Image], art_meta: dict) -> Image.Image:
    """1600x1100 studio card image: Noir + Charbon side-by-side + cuff zoom (or back view inset)."""
    W, H = 1600, 1100
    canvas = Image.new("RGB", (W, H), "#E5E9EE")
    draw = ImageDraw.Draw(canvas)

    c1, c2 = opt["colors"][0], opt["colors"][1]
    im1 = renders[f"{c1['key']}_front"].resize((760, 760), Image.LANCZOS)
    im2 = renders[f"{c2['key']}_front"].resize((760, 760), Image.LANCZOS)

    bg1 = _median_border_hex(im1)
    bg2 = _median_border_hex(im2)
    draw.rectangle([0, 0, 800, H], fill=bg1)
    draw.rectangle([800, 0, W, H], fill=bg2)
    fmask = _feather_mask(760, 760, margin=56)
    canvas.paste(im1, (20, 134), fmask)
    canvas.paste(im2, (820, 134), fmask)
    draw.line([(800, 0), (800, H)], fill="#C5D2E0", width=2)

    f_mono = pil_font("DMMono-Medium.ttf", 19)
    f_mono_sm = pil_font("DMMono-Regular.ttf", 15)

    draw_pill(draw, 44, 34, f"25× {c1['label'].upper()} · FRONT CUFF", f_mono, "#FFFFFF", CHARCOAL, CHARCOAL, 18, 9)
    draw_pill(draw, 828, 34, f"25× {c2['label'].upper()} · FRONT CUFF", f_mono, "#FFFFFF", CHARCOAL, CHARCOAL, 18, 9)

    # Center-bottom crisp detail inset (sits cleanly below both tuques with zero overlap):
    # - Dual-sided option (e.g. Option 10): shows BACK CUFF detail!
    # - Front-only options: shows crisp CUFF DETAIL ZOOM on Charbon!
    ins_w, ins_h = 336, 220
    ins_x, ins_y = (W - ins_w) // 2, 782

    if art_meta.get("back") is not None:
        b_info = art_meta["back"]
        inset_crop = _crop_cuff_detail(
            renders[f"{c1['key']}_back"],
            c1["back_blank"],
            b_info["zone"],
            b_info["w_in"],
            b_info["h_in"],
            aspect=(ins_w - 8) / (ins_h - 8),
        )
        inset_lbl = "BACK CUFF DETAIL"
    else:
        f_info = art_meta["front"]
        # Zoom on Charbon for ultra-clear knit rib texture + embroidery/patch edge visibility
        inset_crop = _crop_cuff_detail(
            renders[f"{c2['key']}_front"],
            c2["front_blank"],
            f_info["zone"],
            f_info["w_in"],
            f_info["h_in"],
            aspect=(ins_w - 8) / (ins_h - 8),
        )
        inset_lbl = "CUFF DETAIL ZOOM"

    inset_im = inset_crop.resize((ins_w - 8, ins_h - 8), Image.LANCZOS)
    draw.rounded_rectangle(
        [ins_x - 4, ins_y - 4, ins_x + ins_w + 4, ins_y + ins_h + 4],
        radius=20, fill="#FFFFFF", outline=CHARCOAL, width=3,
    )
    mask = Image.new("L", (ins_w - 8, ins_h - 8), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, ins_w - 9, ins_h - 9], radius=14, fill=255)
    canvas.paste(inset_im, (ins_x + 4, ins_y + 4), mask)

    bw = draw.textbbox((0, 0), inset_lbl, font=f_mono_sm)
    tw_lbl = bw[2] - bw[0]
    lx = ins_x + (ins_w - tw_lbl - 24) // 2
    draw.rounded_rectangle([lx, ins_y - 16, lx + tw_lbl + 24, ins_y + 14], radius=15, fill=CHARCOAL)
    draw.text((lx + 12, ins_y - 12), inset_lbl, font=f_mono_sm, fill=CREAM)

    badge_bg = TAO_BLUE if opt.get("setup_same", True) else CREAM
    draw_pill(
        draw, 44, H - 72,
        f"{opt['method_label'].upper()} · {opt['setup_badge'].upper()}",
        f_mono_sm, badge_bg, CHARCOAL, CHARCOAL, 16, 8,
    )

    sx = W - 44
    for sw_name, sw_hex in reversed(opt["swatches"]):
        tb = draw.textbbox((0, 0), sw_name, font=f_mono_sm)
        pw = (tb[2] - tb[0]) + 46
        sx -= pw
        draw.rounded_rectangle([sx, H - 72, sx + pw, H - 36], radius=18, fill="#FFFFFF", outline=CHARCOAL, width=2)
        draw.ellipse([sx + 12, H - 62, sx + 28, H - 46], fill=sw_hex, outline=CHARCOAL, width=1)
        draw.text((sx + 35, H - 64), sw_name, font=f_mono_sm, fill=CHARCOAL)
        sx -= 10

    return canvas


def _draw_blueprint_grid(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, step: int = 40) -> None:
    grid_col = "#1B344D"
    for gx in range(x0 + step, x1, step):
        draw.line([(gx, y0 + 2), (gx, y1 - 2)], fill=grid_col, width=1)
    for gy in range(y0 + step, y1, step):
        draw.line([(x0 + 2, gy), (x1 - 2, gy)], fill=grid_col, width=1)


def make_flat_spec_sheet(opt: dict, art_meta: dict) -> Image.Image:
    """1600x1100 dark studio blueprint/charcoal grid flat artwork spec card with inch callouts."""
    W, H = 1600, 1100
    bg = "#0C1A2B"
    fg = "#E8FAFF"
    card_border = "#2E5475"
    panel_bg = "#13263E"

    canvas = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(canvas)

    f_title = pil_font("Outfit-ExtraBold.ttf", 38)
    f_mono = pil_font("DMMono-Medium.ttf", 18)
    f_mono_sm = pil_font("DMMono-Regular.ttf", 16)
    f_sub = pil_font("Outfit-Medium.ttf", 21)

    title_txt = f"OPTION {opt['num']} · {opt['name'].upper()} — HEADWEAR VECTOR SPEC"
    for sz in (38, 34, 30, 26):
        f_title = pil_font("Outfit-ExtraBold.ttf", sz)
        if draw.textbbox((0, 0), title_txt, font=f_title)[2] <= W - 108:
            break
    draw.text((54, 40), title_txt, font=f_title, fill=fg)
    draw.text((54, 90), f"{opt['blank_label']}  |  {opt['method_label']}  |  {opt['setup_badge']}", font=f_sub, fill=TAO_PALE)

    has_back = art_meta.get("back") is not None
    if has_back:
        panels = [
            ("FRONT CUFF ARTWORK", art_meta["front"], 54, 152, 720, 810),
            ("BACK CUFF ARTWORK", art_meta["back"], 826, 152, 720, 810),
        ]
    else:
        panels = [
            ("FRONT CUFF ARTWORK", art_meta["front"], 54, 152, 1492, 810),
        ]

    for title, info, px, py, pw, ph in panels:
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=16, fill=panel_bg, outline=card_border, width=2)
        _draw_blueprint_grid(draw, px + 4, py + 58, px + pw - 4, py + ph - 4, step=44)
        zone_label = info["zone"].replace("_", " ").upper()
        spec_txt = f"{title} · {zone_label} · {info['w_in']:.2f}\" W × {info['h_in']:.2f}\" H"
        draw.text((px + 24, py + 20), spec_txt, font=f_mono, fill=GLOW)
        draw.line([(px + 24, py + 54), (px + pw - 24, py + 54)], fill=card_border, width=2)

        im = Image.open(info["png"]).convert("RGBA")
        max_w, max_h = pw - 160, ph - 170
        scale = min(max_w / im.width, max_h / im.height)
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        im_r = im.resize((nw, nh), Image.LANCZOS)
        ax = px + (pw - nw) // 2
        ay = py + 76 + (max_h - nh) // 2
        canvas.paste(im_r, (ax, ay), im_r)

        # Clean blueprint dimension brackets around the rendered vector
        dim_col = "#5ED0FA"
        # Width dimension line below artwork
        wy = ay + nh + 26
        draw.line([(ax, wy), (ax + nw, wy)], fill=dim_col, width=2)
        draw.line([(ax, wy - 7), (ax, wy + 7)], fill=dim_col, width=2)
        draw.line([(ax + nw, wy - 7), (ax + nw, wy + 7)], fill=dim_col, width=2)
        w_txt = f'{info["w_in"]:.2f}" W'
        wb = draw.textbbox((0, 0), w_txt, font=f_mono_sm)
        draw.text((ax + (nw - (wb[2] - wb[0])) // 2, wy + 8), w_txt, font=f_mono_sm, fill=dim_col)

        # Height dimension line to the right of artwork
        hx = ax + nw + 26
        draw.line([(hx, ay), (hx, ay + nh)], fill=dim_col, width=2)
        draw.line([(hx - 7, ay), (hx + 7, ay)], fill=dim_col, width=2)
        draw.line([(hx - 7, ay + nh), (hx + 7, ay + nh)], fill=dim_col, width=2)
        h_txt = f'{info["h_in"]:.2f}" H'
        draw.text((hx + 12, ay + nh // 2 - 10), h_txt, font=f_mono_sm, fill=dim_col)

    # Swatch bar along bottom
    sx = 54
    sy = 994
    draw.text((sx, sy + 10), "SWATCHES:", font=f_mono_sm, fill=TAO_PALE)
    sx += 116
    for sw_name, sw_hex in opt["swatches"]:
        tb = draw.textbbox((0, 0), f"{sw_name} ({sw_hex})", font=f_mono_sm)
        pw = (tb[2] - tb[0]) + 46
        draw.rounded_rectangle([sx, sy, sx + pw, sy + 40], radius=20, fill="#13263E", outline=card_border, width=2)
        draw.ellipse([sx + 12, sy + 10, sx + 30, sy + 28], fill=sw_hex, outline=fg, width=1)
        draw.text((sx + 38, sy + 10), f"{sw_name} ({sw_hex})", font=f_mono_sm, fill=fg)
        sx += pw + 12

    return canvas


def make_proof_card(opt: dict, renders: dict[str, Image.Image], art_meta: dict) -> Image.Image:
    """1920x1320 full review proof card: Noir + Charbon + detail zoom (+ back) + flat art + swatches."""
    W, H = 1920, 1320
    canvas = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([0, 0, W, 178], fill="#E2F2FD")
    draw.line([(0, 178), (W, 178)], fill=CHARCOAL, width=4)

    f_eyebrow = pil_font("DMMono-Medium.ttf", 19)
    f_h1 = pil_font("Outfit-ExtraBold.ttf", 52)
    f_sub = pil_font("Outfit-Medium.ttf", 21)
    f_mono = pil_font("DMMono-Medium.ttf", 18)
    f_mono_sm = pil_font("DMMono-Regular.ttf", 16)

    cat_lbl = opt.get("category_label", opt["category"]).upper()
    batch_num = int(opt.get("batch", 1 if int(opt["num"]) <= 25 else 2))
    batch_tag = f"BATCH {batch_num} · " if batch_num >= 2 else ""
    draw.text((54, 24), f"BOOSTAO HEADWEARS · C'EST BEAU CORPO 2026 · {batch_tag}{cat_lbl} · OPTION {opt['num']}", font=f_eyebrow, fill=TAO_INK)
    max_sub_w = 1370 - 54 - 28  # guaranteed 28px clearance before right-hand badge box
    h1_font = f_h1
    for sz in (52, 46, 42, 38, 34):
        cand = pil_font("Outfit-ExtraBold.ttf", sz)
        if draw.textbbox((0, 0), opt["name"], font=cand)[2] <= max_sub_w:
            h1_font = cand
            break
    draw.text((54, 54), opt["name"], font=h1_font, fill=CHARCOAL)

    sub_text = f"{opt['blank_label']}  —  {opt['sub']}"
    sub_font = f_sub
    if draw.textbbox((0, 0), sub_text, font=sub_font)[2] > max_sub_w:
        sub_font = pil_font("Outfit-Medium.ttf", 18)
    while draw.textbbox((0, 0), sub_text, font=sub_font)[2] > max_sub_w and len(sub_text) > 20:
        sub_text = sub_text[:-2].rstrip() + "…"
    draw.text((54, 122), sub_text, font=sub_font, fill="#2B2F36")

    badge_box = [1370, 32, 1866, 144]
    draw.rounded_rectangle(badge_box, radius=14, fill="#FFFFFF", outline=CHARCOAL, width=3)
    m_lbl_txt = opt["method_label"].upper()
    m_font = f_eyebrow
    for sz in (19, 17, 15, 14):
        cand = pil_font("DMMono-Medium.ttf", sz)
        if draw.textbbox((0, 0), m_lbl_txt, font=cand)[2] <= 446:
            m_font = cand
            break
    draw.text((1396, 48), m_lbl_txt, font=m_font, fill=TAO_INK)
    draw.text((1396, 78), opt["setup_badge"], font=pil_font("Outfit-ExtraBold.ttf", 28), fill=CHARCOAL)
    draw.text((1396, 112), "50 UNITS (25 NOIR + 25 CHARBON)", font=f_mono_sm, fill="#434C56")

    c1, c2 = opt["colors"][0], opt["colors"][1]
    f_info = art_meta["front"]
    b_info = art_meta.get("back")

    # Left 2x2 grid (582 x 526 tiles):
    # Top row: Noir Front, Charbon Front
    # Bottom row:
    #   - If dual-sided (Option 10): Noir Back + Charbon Back
    #   - Otherwise: Noir Cuff Detail Zoom + Charbon Cuff Detail Zoom
    if b_info is not None:
        bottom_left = (f"25× {c1['label'].upper()} · BACK CUFF", renders[f"{c1['key']}_back"], False)
        bottom_right = (f"25× {c2['label'].upper()} · BACK CUFF", renders[f"{c2['key']}_back"], False)
    else:
        zoom_c1 = _crop_cuff_detail(
            renders[f"{c1['key']}_front"], c1["front_blank"],
            f_info["zone"], f_info["w_in"], f_info["h_in"], aspect=546 / 454,
        )
        zoom_c2 = _crop_cuff_detail(
            renders[f"{c2['key']}_front"], c2["front_blank"],
            f_info["zone"], f_info["w_in"], f_info["h_in"], aspect=546 / 454,
        )
        bottom_left = (f"{c1['label'].upper()} · CUFF DETAIL ZOOM", zoom_c1, True)
        bottom_right = (f"{c2['label'].upper()} · CUFF DETAIL ZOOM", zoom_c2, True)

    tiles = [
        (f"25× {c1['label'].upper()} · FRONT", renders[f"{c1['key']}_front"], False, 54, 206),
        (f"25× {c2['label'].upper()} · FRONT", renders[f"{c2['key']}_front"], False, 658, 206),
        (bottom_left[0], bottom_left[1], bottom_left[2], 54, 756),
        (bottom_right[0], bottom_right[1], bottom_right[2], 658, 756),
    ]

    tw, th = 582, 526
    tile_fmask = _feather_mask(476, 476, margin=36)
    for label, im, is_zoom, tx, ty in tiles:
        tile_bg = _median_border_hex(im) if not is_zoom else "#E5E9EE"
        draw.rounded_rectangle([tx, ty, tx + tw, ty + th], radius=16, fill=tile_bg, outline=CHARCOAL, width=3)
        if is_zoom:
            im_r = im.resize((546, 454), Image.LANCZOS)
            zmask = Image.new("L", (546, 454), 0)
            ImageDraw.Draw(zmask).rounded_rectangle([0, 0, 545, 453], radius=10, fill=255)
            canvas.paste(im_r, (tx + 18, ty + 56), zmask)
        else:
            im_r = im.resize((476, 476), Image.LANCZOS)
            canvas.paste(im_r, (tx + (tw - 476) // 2, ty + 42), tile_fmask)
        bb = draw.textbbox((0, 0), label, font=f_mono_sm)
        pw = (bb[2] - bb[0]) + 32
        draw.rounded_rectangle([tx + 16, ty + 14, tx + 16 + pw, ty + 48], radius=17, fill="#FFFFFF", outline=CHARCOAL, width=2)
        draw.text((tx + 32, ty + 20), label, font=f_mono_sm, fill=CHARCOAL)
        draw.rounded_rectangle([tx, ty, tx + tw, ty + th], radius=16, fill=None, outline=CHARCOAL, width=3)

    # Right sidebar: Production Art + Swatches + Notes
    rx, ry, rw, rh = 1272, 206, 594, 1076
    draw.rounded_rectangle([rx, ry, rx + rw, ry + rh], radius=16, fill="#FFFFFF", outline=CHARCOAL, width=3)

    draw.rounded_rectangle([rx, ry, rx + rw, ry + 64], radius=16, fill=BLUEPRINT, outline=CHARCOAL, width=3)
    draw.rectangle([rx + 3, ry + 42, rx + rw - 3, ry + 64], fill=BLUEPRINT)
    draw.text((rx + 24, ry + 20), "PRODUCTION ART & THREAD / PATCH SPEC", font=f_mono, fill=GLOW)

    preview_bg = "#0C1A2B"
    spec_lbl_col = GLOW

    if b_info is not None:
        # Two stacked dark preview panels (Front + Back)
        draw.rounded_rectangle([rx + 24, ry + 86, rx + rw - 24, ry + 416], radius=12, fill=preview_bg, outline="#2E5475", width=2)
        draw.text(
            (rx + 38, ry + 98),
            f"FRONT ({f_info['zone'].replace('_', ' ').upper()}) · {f_info['w_in']:.2f}\" × {f_info['h_in']:.2f}\"",
            font=f_mono_sm, fill=spec_lbl_col,
        )
        f_im = Image.open(f_info["png"]).convert("RGBA")
        s1 = min((rw - 110) / f_im.width, 250 / f_im.height)
        f_im_r = f_im.resize((max(1, int(f_im.width * s1)), max(1, int(f_im.height * s1))), Image.LANCZOS)
        canvas.paste(f_im_r, (rx + (rw - f_im_r.width) // 2, ry + 136 + (250 - f_im_r.height) // 2), f_im_r)

        draw.rounded_rectangle([rx + 24, ry + 436, rx + rw - 24, ry + 756], radius=12, fill=preview_bg, outline="#2E5475", width=2)
        draw.text(
            (rx + 38, ry + 448),
            f"BACK ({b_info['zone'].replace('_', ' ').upper()}) · {b_info['w_in']:.2f}\" × {b_info['h_in']:.2f}\"",
            font=f_mono_sm, fill=spec_lbl_col,
        )
        b_im = Image.open(b_info["png"]).convert("RGBA")
        s2 = min((rw - 110) / b_im.width, 240 / b_im.height)
        b_im_r = b_im.resize((max(1, int(b_im.width * s2)), max(1, int(b_im.height * s2))), Image.LANCZOS)
        canvas.paste(b_im_r, (rx + (rw - b_im_r.width) // 2, ry + 486 + (240 - b_im_r.height) // 2), b_im_r)
    else:
        # One large crisp dark preview panel for front cuff artwork
        draw.rounded_rectangle([rx + 24, ry + 86, rx + rw - 24, ry + 756], radius=12, fill=preview_bg, outline="#2E5475", width=2)
        _draw_blueprint_grid(draw, rx + 28, ry + 134, rx + rw - 28, ry + 752, step=42)
        draw.text(
            (rx + 38, ry + 100),
            f"FRONT ({f_info['zone'].replace('_', ' ').upper()}) · {f_info['w_in']:.2f}\" × {f_info['h_in']:.2f}\"",
            font=f_mono_sm, fill=spec_lbl_col,
        )
        draw.line([(rx + 36, ry + 130), (rx + rw - 36, ry + 130)], fill="#2E5475", width=2)
        f_im = Image.open(f_info["png"]).convert("RGBA")
        s1 = min((rw - 120) / f_im.width, 540 / f_im.height)
        f_im_r = f_im.resize((max(1, int(f_im.width * s1)), max(1, int(f_im.height * s1))), Image.LANCZOS)
        canvas.paste(f_im_r, (rx + (rw - f_im_r.width) // 2, ry + 160 + (540 - f_im_r.height) // 2), f_im_r)

    sy = ry + 774
    n_sw = len(opt["swatches"])
    sw_step = 26 if n_sw >= 4 else 32
    note_step = 24
    draw.text((rx + 28, sy), "DECORATION SWATCHES", font=f_mono, fill=TAO_INK)
    sy += 26 if n_sw >= 4 else 30
    for sw_name, sw_hex in opt["swatches"]:
        draw.ellipse([rx + 28, sy, rx + 48, sy + 20], fill=sw_hex, outline=CHARCOAL, width=2)
        draw.text((rx + 60, sy), f"{sw_name}  ({sw_hex})", font=f_mono_sm, fill=CHARCOAL)
        sy += sw_step

    sy += 8
    draw.line([(rx + 28, sy), (rx + rw - 28, sy)], fill="#CBD4DC", width=2)
    sy += 12
    files_note = f"{opt['slug']}-front.pdf" if b_info is None else f"{opt['slug']}-{{front,back}}.pdf"
    note_lines = [
        "SUPPLIER: C'est Beau (custom@cestbeau.co)",
        f"SPLIT:    25× {c1['label']} + 25× {c2['label']}",
        f"SETUP:    {opt['setup_badge']}",
        f"FILES:    {files_note}",
    ]
    f_note = pil_font("DMMono-Regular.ttf", 14) if len(opt["slug"]) > 26 else f_mono_sm
    for ln in note_lines:
        draw.text((rx + 28, sy), ln, font=f_note if ln.startswith("FILES:") else f_mono_sm, fill="#2B2F36")
        sy += note_step

    return canvas


def make_overview_grid(title: str, subtitle: str, items: list[tuple[dict, Image.Image]], cols: int = 2) -> Image.Image:
    rows = max(1, math.ceil(len(items) / cols))
    card_w, card_h = 840, 648
    pad = 36
    header_h = 140
    W = pad + cols * (card_w + pad)
    H = header_h + pad + rows * (card_h + pad)

    canvas = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, W, header_h], fill="#E2F2FD")
    draw.line([(0, header_h), (W, header_h)], fill=CHARCOAL, width=4)

    draw.text((pad, 24), "BOOSTAO HEADWEARS · C'EST BEAU CORPO 2026", font=pil_font("DMMono-Medium.ttf", 18), fill=TAO_INK)
    draw.text((pad, 50), title, font=pil_font("Outfit-ExtraBold.ttf", 44), fill=CHARCOAL)
    draw.text((pad, 102), subtitle, font=pil_font("Outfit-Medium.ttf", 20), fill="#2B2F36")

    f_num = pil_font("DMMono-Medium.ttf", 16)
    f_nm = pil_font("Outfit-ExtraBold.ttf", 24)
    img_w = card_w - 24
    img_h = int(round(img_w * 1100 / 1600))
    img_mask = Image.new("L", (img_w, img_h), 0)
    ImageDraw.Draw(img_mask).rounded_rectangle([0, 0, img_w - 1, img_h - 1], radius=10, fill=255)

    for idx, (opt, duo_im) in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * (card_w + pad)
        y = header_h + pad + r * (card_h + pad)
        draw.rounded_rectangle([x, y, x + card_w, y + card_h], radius=16, fill="#FFFFFF", outline=CHARCOAL, width=3)
        im_r = duo_im.resize((img_w, img_h), Image.LANCZOS)
        canvas.paste(im_r, (x + 12, y + 72), img_mask)
        badge_bg = TAO_BLUE if opt.get("setup_same", True) else CREAM
        f_badge = pil_font("DMMono-Medium.ttf", 14)
        bb = draw.textbbox((0, 0), opt["setup_badge"], font=f_badge)
        pill_w = (bb[2] - bb[0]) + 24
        max_text_w = card_w - 36 - pill_w - 14
        eyebrow_txt = f"OPTION {opt['num']} · {opt['method_label'].upper()}"
        num_font = f_num
        for sz in (16, 14, 13):
            cand = pil_font("DMMono-Medium.ttf", sz)
            if draw.textbbox((0, 0), eyebrow_txt, font=cand)[2] <= max_text_w:
                num_font = cand
                break
        nm_font = f_nm
        for sz in (24, 21, 19, 17):
            cand = pil_font("Outfit-ExtraBold.ttf", sz)
            if draw.textbbox((0, 0), opt["name"], font=cand)[2] <= max_text_w:
                nm_font = cand
                break
        draw.text((x + 20, y + 12), eyebrow_txt, font=num_font, fill=TAO_INK)
        draw.text((x + 20, y + 36), opt["name"], font=nm_font, fill=CHARCOAL)
        draw_pill(draw, x + card_w - 16 - pill_w, y + 16, opt["setup_badge"], f_badge, badge_bg, CHARCOAL, CHARCOAL, 12, 6)
        draw.rounded_rectangle([x, y, x + card_w, y + card_h], radius=16, fill=None, outline=CHARCOAL, width=3)

    return canvas


# ---------------------------------------------------------------------------
# Web Manifest Generator (web/manifest.json & web/manifest.js)
# ---------------------------------------------------------------------------

def _fmt_spec(zone: str, w_in: float, h_in: float) -> str:
    z_lbl = zone.replace("_", " ").title()
    return f'{z_lbl} · {w_in:.2f}" × {h_in:.2f}"'


def write_manifest(all_options: list[dict]) -> Path:
    """Write web/manifest.json & web/manifest.js containing all headwear metadata."""
    WEB_DIR.mkdir(parents=True, exist_ok=True)
    entries = []
    categories: list[str] = []

    for opt in all_options:
        primary_var = opt["colors"][0]["variant"]
        built = opt["builder"](primary_var)
        fw, fh, fz, _ = built["front"]
        back_built = built.get("back")
        if back_built is not None:
            bw, bh, bz, _ = back_built
            back_spec = _fmt_spec(bz, bw, bh)
            back_obj = {"w_in": round(bw, 2), "h_in": round(bh, 2), "zone": bz}
        else:
            back_spec = "None (Clean Ribbed Back)"
            back_obj = None

        c1 = opt["colors"][0]
        c2 = opt["colors"][1]
        split_label = f"25 {c1['label']} + 25 {c2['label']}"
        cat = opt["category"]
        if cat not in categories:
            categories.append(cat)

        batch_num = int(opt.get("batch", 1 if int(opt["num"]) <= 25 else 2))
        back_method = (opt.get("back_method") or opt["method"]) if back_obj is not None else None
        entries.append({
            "num": opt["num"],
            "slug": opt["slug"],
            "name": opt["name"],
            "sub": opt["sub"],
            "batch": batch_num,
            "subtrack": opt.get("subtrack"),
            "category": cat,
            "category_label": opt.get("category_label", cat.replace("_", " ").title()),
            "blank_label": opt["blank_label"],
            "split": split_label,
            "method": opt["method"],
            "back_method": back_method,
            "method_label": opt["method_label"],
            "setup_badge": opt["setup_badge"],
            "setup_same": bool(opt.get("setup_same", True)),
            "hero_side": opt.get("hero_side", "front"),
            "has_back": back_obj is not None,
            "front_spec": _fmt_spec(fz, fw, fh),
            "back_spec": back_spec,
            "front": {"w_in": round(fw, 2), "h_in": round(fh, 2), "zone": fz},
            "back": back_obj,
            "colors": [
                {
                    "key": c["key"],
                    "label": c["label"],
                    "hex": c.get("swatch", c.get("hex", "#161719")),
                    "swatch": c.get("swatch", c.get("hex", "#161719")),
                    "variant": c["variant"],
                }
                for c in opt["colors"]
            ],
            "swatches": [[n, h] for n, h in opt["swatches"]],
            "desc": opt.get("desc", opt["sub"]),
            "quote": opt.get("quote", ""),
        })

    manifest = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(entries),
        "categories": categories,
        "options": entries,
    }
    manifest_json = json.dumps(manifest, indent=2, ensure_ascii=False)
    pid = os.getpid()
    dst = WEB_DIR / "manifest.json"
    tmp_json = WEB_DIR / f".manifest.{pid}.json.tmp"
    tmp_json.write_text(manifest_json + "\n", encoding="utf-8")
    tmp_json.replace(dst)

    dst_js = WEB_DIR / "manifest.js"
    tmp_js = WEB_DIR / f".manifest.{pid}.js.tmp"
    tmp_js.write_text(f"window.BOOSTAO_HEADWEAR_MANIFEST = {manifest_json};\n", encoding="utf-8")
    tmp_js.replace(dst_js)
    print(f"✓ Wrote {dst} & {dst_js.name} ({len(entries)} options across {categories})")
    return dst


# ---------------------------------------------------------------------------
# Main Build Pipeline
# ---------------------------------------------------------------------------

def save_webp(im: Image.Image, dst: Path, max_w: int = 1280, quality: int = 86) -> None:
    if im.width > max_w:
        nh = int(round(im.height * (max_w / im.width)))
        im = im.resize((max_w, nh), Image.LANCZOS)
    im.save(dst, "WEBP", quality=quality, method=6)


def _opt_batch(opt: dict) -> int:
    return int(opt.get("batch", 1 if int(opt["num"]) <= 25 else 2))


def _load_existing_duo(slug: str) -> Image.Image | None:
    for p in (PROOFS_DIR / f"{slug}-duo.png", WEB_DIR / f"{slug}-duo.webp"):
        if p.exists():
            return Image.open(p).convert("RGB")
    return None


def build_all(
    only: set[str] | None = None,
    tracks: set[str] | None = None,
    skip_overviews: bool = False,
) -> None:
    ensure_fonts()
    for d in (ART_DIR, MOCKUPS_DIR, PROOFS_DIR, WEB_DIR, RASTER_DIR):
        d.mkdir(parents=True, exist_ok=True)

    all_options = load_all_options()
    if not all_options:
        print("No headwear track modules found yet.")
        return

    duo_items: list[tuple[dict, Image.Image]] = []

    for opt in all_options:
        slug = opt["slug"]
        skip_only = bool(only and opt["num"] not in only and slug not in only)
        skip_track = bool(tracks and opt["category"] not in tracks)
        if skip_only or skip_track:
            existing = _load_existing_duo(slug)
            if existing is not None:
                duo_items.append((opt, existing))
            continue

        print(f"▶ Building Option {opt['num']} — {opt['name']} ({opt['method_label']})")

        variants = list(dict.fromkeys(c["variant"] for c in opt["colors"]))
        variant_art: dict[str, dict] = {}

        for var in variants:
            built = opt["builder"](var)
            suffix = "" if opt.get("setup_same", True) else f"-{var}"
            variant_art[var] = {}
            for side in ("front", "back"):
                side_data = built.get(side)
                if side_data is None:
                    variant_art[var][side] = None
                    continue
                w_in, h_in, zone, svg_str = side_data
                svg_path = ART_DIR / f"{slug}-{side}{suffix}.svg"
                pdf_path = ART_DIR / f"{slug}-{side}{suffix}.pdf"
                png_path = RASTER_DIR / f"{slug}-{side}{suffix}.png"
                svg_path.write_text(svg_str, encoding="utf-8")
                target_px = max(720, int(round(w_in * 300)))
                render_svg_assets(svg_path, pdf_path, png_path, target_px)
                variant_art[var][side] = {
                    "w_in": w_in, "h_in": h_in, "zone": zone,
                    "svg": svg_path, "pdf": pdf_path, "png": png_path,
                }

        renders: dict[str, Image.Image] = {}
        for col in opt["colors"]:
            var = col["variant"]
            for side in ("front", "back"):
                info = variant_art[var][side]
                if side == "back" and info is None:
                    continue
                blank_key = col[f"{side}_blank"]
                side_method = opt["method"] if side == "front" else (opt.get("back_method") or opt["method"])
                im = composite_on_tuque(
                    blank_key, info["png"], info["w_in"], info["h_in"], info["zone"], side_method
                )
                key = f"{col['key']}_{side}"
                renders[key] = im
                im.save(MOCKUPS_DIR / f"{slug}-{col['key']}-{side}.png")
                save_webp(im, WEB_DIR / f"{slug}-{col['key']}-{side}.webp", max_w=960, quality=86)

        primary_var = variants[0]
        duo_im = make_duo_showcase(opt, renders, variant_art[primary_var])
        duo_im.save(PROOFS_DIR / f"{slug}-duo.png")
        save_webp(duo_im, WEB_DIR / f"{slug}-duo.webp", max_w=1280, quality=86)
        duo_items.append((opt, duo_im))

        flat_im = make_flat_spec_sheet(opt, variant_art[primary_var])
        flat_im.save(PROOFS_DIR / f"{slug}-flat.png")
        save_webp(flat_im, WEB_DIR / f"{slug}-flat.webp", max_w=1280, quality=88)

        proof_im = make_proof_card(opt, renders, variant_art[primary_var])
        proof_im.save(PROOFS_DIR / f"{slug}-proof-card.png")
        save_webp(proof_im, WEB_DIR / f"{slug}-proof-card.webp", max_w=1440, quality=86)

    write_manifest(all_options)

    if not skip_overviews and duo_items:
        print("▶ Building headwear overview contact sheets...")

        def save_overview(stem: str, title: str, sub: str, items: list[tuple[dict, Image.Image]], cols: int, max_w: int = 1800) -> None:
            if not items:
                return
            ov = make_overview_grid(title, sub, items, cols=cols)
            ov.save(PROOFS_DIR / f"{stem}.png")
            save_webp(ov, WEB_DIR / f"{stem}.webp", max_w=max_w, quality=86)

        b1_items = [x for x in duo_items if _opt_batch(x[0]) == 1]
        b2_items = [x for x in duo_items if _opt_batch(x[0]) == 2]
        b2_darktao = [x for x in b2_items if x[0].get("subtrack") == "darktao_tabs"]
        b2_rect = [x for x in b2_items if x[0].get("subtrack") == "rect_labels"]
        b2_seals = [x for x in b2_items if x[0].get("subtrack") == "branded_seals"]
        b2_offset = [x for x in b2_items if x[0].get("subtrack") == "offset_clean"]

        t1_items = [x for x in b1_items if x[0]["category"] == "embroidery"]
        t2_items = [x for x in b1_items if x[0]["category"] == "patch"]
        t3_items = [x for x in b1_items if x[0]["category"] == "clip_tab"]

        save_overview(
            "all-headwears-overview",
            f"Complete Headwears Collection ({len(duo_items)} Concepts · Tuques)",
            "C'est Beau Corpo 2026 Ribbed Cuffed Tuques · Noir + Charbon · Batch 1 (01–25) & Batch 2 Team Feedback (26–50)",
            duo_items,
            cols=5 if len(duo_items) >= 25 else 4,
            max_w=2200 if len(duo_items) > 25 else 2000,
        )
        save_overview(
            "batch2-headwears-overview",
            f"Batch 2 · Team Feedback Tuques ({len(b2_items)} Concepts · Options 26–50)",
            "Dark Tao Blue-Eye Clip Tabs, Rect 14 + Tao Woven Labels, Branded Alpine Seals & Offset #03/#08/#10 Clean Evolutions",
            b2_items,
            cols=5,
            max_w=2000,
        )
        save_overview(
            "batch2-darktao-tabs-overview",
            f"Batch 2A · Dark Tao Clip Tabs + Back Boostao ({len(b2_darktao)} Concepts · Options 26–33)",
            "Dark Charcoal / Navy Tao with #11AEED Blue Eyes on Signal/Cream/Noir Clip Tabs + Mixed Back Finishes",
            b2_darktao,
            cols=2,
            max_w=1600,
        )
        save_overview(
            "batch2-rect-labels-overview",
            f"Batch 2B · Rect 14 + Tao Woven Labels ({len(b2_rect)} Concepts · Options 34–39)",
            "Sewn Rectangular & Square Woven Étiquettes Combining #14, Tao / Dark Tao Blue Eyes & #03 Offset Placement",
            b2_rect,
            cols=2,
            max_w=1600,
        )
        save_overview(
            "batch2-branded-seals-overview",
            f"Batch 2C · Branded Outdoor Seals & Patches ({len(b2_seals)} Concepts · Options 40–45)",
            "Option #17 Alpine Moose & #11 Arch-65 Woven Seals Upgraded with Unmistakable Boostao Branding",
            b2_seals,
            cols=2,
            max_w=1600,
        )
        save_overview(
            "batch2-offset-clean-overview",
            f"Batch 2D · Offset #03/#08/#10 Clean Evolutions ({len(b2_offset)} Concepts · Options 46–50)",
            "Direct Embroidery & Sleek Woven Étiquette Evolutions of #03, #08 & #10 · Zero Gliders · 100% Identical Setup",
            b2_offset,
            cols=2,
            max_w=1600,
        )
        save_overview(
            "batch1-headwears-overview",
            f"Batch 1 · Initial Tuque Exploration ({len(b1_items)} Concepts · Options 01–25)",
            "C'est Beau Corpo 2026 Ribbed Cuffed Tuques · Direct Embroidery (01–10), Patches (11–19) & Clip Tabs (20–25)",
            b1_items,
            cols=5,
            max_w=2000,
        )
        save_overview(
            "track1-embroidery-overview",
            f"Track 1 · Direct Cuff Embroidery ({len(t1_items)} Concepts · Options 01–10)",
            "High-density satin embroidery on Noir + Charbon ribbed cuffs · 100% Identical Setup",
            t1_items,
            cols=2,
            max_w=1600,
        )
        save_overview(
            "track2-patches-overview",
            f"Track 2 · Sewn Woven Cuff Patches ({len(t2_items)} Concepts · Options 11–19)",
            "Crisp merrow-edge woven patches sewn onto Noir + Charbon ribbed cuffs · 100% Identical Setup",
            t2_items,
            cols=3,
            max_w=1800,
        )
        save_overview(
            "track3-clip-tabs-overview",
            f"Track 3 · Fold-Over Woven Clip Tabs ({len(t3_items)} Concepts · Options 20–25)",
            "Clamped bottom cuff-edge woven tags inspired by C'est Beau Catalog p. 22 · 100% Identical Setup",
            t3_items,
            cols=2,
            max_w=1600,
        )

    print("✓ Done! All headwear vector PDFs, studio mockups, proof cards, manifest.js, and WebP previews built.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="Optional option numbers or slugs to rebuild")
    ap.add_argument("--track", nargs="*", choices=["embroidery", "patch", "clip_tab"], help="Optional track(s) to rebuild")
    ap.add_argument("--skip-overviews", action="store_true", help="Skip regenerating overview contact sheets")
    args = ap.parse_args()
    build_all(
        set(args.only) if args.only else None,
        tracks=set(args.track) if args.track else None,
        skip_overviews=args.skip_overviews,
    )

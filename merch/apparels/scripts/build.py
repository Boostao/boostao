#!/usr/bin/env python3
"""
Boostao Apparel Merch Builder — C'est Beau Corpo 2026 Local Blanks
  • Track A: Oversized 190 GSM Tee (25 Naturel + 25 Gris Charbon, Made in Canada)
  • Track B: Heavyweight Crewneck / Ouaté (25 Bleu Marin + 25 Noir, Made in Québec/Canada)

Modular generator script. Run from anywhere:
    python3 merch/apparels/scripts/build.py
    python3 merch/apparels/scripts/build.py --only 02 06
    python3 merch/apparels/scripts/build.py --qa

Dynamically loads:
  - batch1_fixed.py                 (Options 01–08)
  - batch2_minimal_crests.py        (if present)
  - batch2_alpine_quebec.py         (if present)
  - batch2_glider_studio.py         (if present)
  - batch2_architectural_graphic.py (if present)

Outputs:
  - merch/apparels/art/*.svg, *.pdf       (gitignored: print/embroidery vector art & 0-font outlined PDFs)
  - merch/apparels/mockups/*.png          (gitignored: full-res 1024x1024 studio garment renders)
  - merch/apparels/proofs/*.png           (gitignored: proof plates, overviews & primitives-qa.png)
  - merch/apparels/web/*.webp             (tracked in Git: lightweight web assets)
  - merch/apparels/web/manifest.json      (tracked in Git: dynamic catalog manifest for index.html)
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

# Ensure scripts directory is importable regardless of current working directory
_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from primitives import (  # noqa: E402
    ART_DIR,
    BLANKS_DIR,
    BLUEPRINT,
    CACHE_DIR,
    CHARCOAL,
    CREAM,
    GLOW,
    MOCKUPS_DIR,
    PROOFS_DIR,
    RASTER_DIR,
    TAO_BLUE,
    TAO_INK,
    TAO_PALE,
    WEB_DIR,
    WHITE,
    alpine_scene,
    boostao_lockup,
    boostao_wordmark_bar,
    corner_brackets,
    ensure_fonts,
    fc_env,
    paper_plane_outline,
    paper_plane_solid,
    pil_font,
    room_icon,
    svg_wrap,
)

BATCH_MODULES = [
    "batch1_fixed",
    "batch2_minimal_crests",
    "batch2_alpine_quebec",
    "batch2_glider_studio",
    "batch2_architectural_graphic",
    "batch3_nic_capsule",
    "batch4_navy_crewnecks",
    "batch4_noir_tbl",
    "batch4_noir_laurentian",
    "batch4_noir_bold",
    "batch5_nic_iterations",
    "batch6_arch_vertical",
    "batch6_tao_windows",
    "batch6_outdoor_alpine",
    "batch6_conference_tbl",
    "batch6_clean_minimal",
    "batch7_arch65_mastery",
    "batch7_circles_portals",
    "batch7_conf94_titlecase",
    "batch7_outdoor_refined",
    "batch7_navy_finalists",
    "batch8_production",
]

# Per-blank studio flat-lay placement calibration (1024x1024 studio images)
BLANK_GEOM = {
    "tee_naturel_front": {
        "file": "tee_naturel_front.jpg",
        "is_dark": False,
        "px_per_in": 25.0,
        "center_x": 506,
        "left_chest": (602, 344),
        "center_chest": (506, 352),
    },
    "tee_naturel_back": {
        "file": "tee_naturel_back.jpg",
        "is_dark": False,
        "px_per_in": 25.0,
        "center_x": 506,
        "back_neck": (506, 224),
        "full_back": (506, 286),
    },
    "tee_blanc_front": {
        "file": "tee_blanc_front.jpg",
        "is_dark": False,
        "px_per_in": 25.0,
        "center_x": 506,
        "left_chest": (602, 344),
        "center_chest": (506, 352),
    },
    "tee_blanc_back": {
        "file": "tee_blanc_back.jpg",
        "is_dark": False,
        "px_per_in": 25.0,
        "center_x": 506,
        "back_neck": (506, 224),
        "full_back": (506, 286),
    },
    "tee_charbon_front": {
        "file": "tee_charbon_front.jpg",
        "is_dark": True,
        "px_per_in": 25.0,
        "center_x": 516,
        "left_chest": (612, 352),
        "center_chest": (516, 358),
    },
    "tee_charbon_back": {
        "file": "tee_charbon_back.jpg",
        "is_dark": True,
        "px_per_in": 25.0,
        "center_x": 516,
        "back_neck": (516, 232),
        "full_back": (516, 294),
    },
    "tee_noir_front": {
        "file": "tee_noir_front.jpg",
        "is_dark": True,
        "px_per_in": 25.0,
        "center_x": 516,
        "left_chest": (612, 352),
        "center_chest": (516, 358),
    },
    "tee_noir_back": {
        "file": "tee_noir_back.jpg",
        "is_dark": True,
        "px_per_in": 25.0,
        "center_x": 516,
        "back_neck": (516, 232),
        "full_back": (516, 294),
    },
    "tee_navy_front": {
        "file": "tee_navy_front.jpg",
        "is_dark": True,
        "px_per_in": 25.0,
        "center_x": 516,
        "left_chest": (612, 352),
        "center_chest": (516, 358),
    },
    "tee_navy_back": {
        "file": "tee_navy_back.jpg",
        "is_dark": True,
        "px_per_in": 25.0,
        "center_x": 516,
        "back_neck": (516, 232),
        "full_back": (516, 294),
    },
    "crew_navy_front": {
        "file": "crew_navy_front.jpg",
        "is_dark": True,
        "px_per_in": 22.8,
        "center_x": 514,
        "left_chest": (602, 350),
        "center_chest": (514, 360),
    },
    "crew_navy_back": {
        "file": "crew_navy_back.jpg",
        "is_dark": True,
        "px_per_in": 22.8,
        "center_x": 514,
        "back_neck": (514, 238),
        "full_back": (514, 292),
    },
    "crew_noir_front": {
        "file": "crew_noir_front.jpg",
        "is_dark": True,
        "px_per_in": 23.4,
        "center_x": 512,
        "left_chest": (602, 330),
        "center_chest": (512, 344),
    },
    "crew_noir_back": {
        "file": "crew_noir_back.jpg",
        "is_dark": True,
        "px_per_in": 23.4,
        "center_x": 512,
        "back_neck": (512, 208),
        "full_back": (512, 272),
    },
    "tee_signal_front": {
        "file": "tee_signal_front.jpg",
        "is_dark": False,
        "px_per_in": 25.0,
        "center_x": 506,
        "left_chest": (602, 344),
        "center_chest": (506, 352),
    },
    "tee_signal_back": {
        "file": "tee_signal_back.jpg",
        "is_dark": False,
        "px_per_in": 25.0,
        "center_x": 506,
        "back_neck": (506, 224),
        "full_back": (506, 286),
    },
    "crew_signal_front": {
        "file": "crew_signal_front.jpg",
        "is_dark": False,
        "px_per_in": 22.8,
        "center_x": 514,
        "left_chest": (602, 350),
        "center_chest": (514, 360),
    },
    "crew_signal_back": {
        "file": "crew_signal_back.jpg",
        "is_dark": False,
        "px_per_in": 22.8,
        "center_x": 514,
        "back_neck": (514, 238),
        "full_back": (514, 292),
    },
}


# ---------------------------------------------------------------------------
# Dynamic Option Registry Loader
# ---------------------------------------------------------------------------

def load_all_options() -> list[dict]:
    """Import batch1_fixed + any present batch2_* modules and return sorted OPTIONS."""
    all_opts: list[dict] = []
    seen_slugs: set[str] = set()
    for mod_name in BATCH_MODULES:
        mod_path = _SCRIPTS_DIR / f"{mod_name}.py"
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
    """Hard Brand-Asset Invariant: every <text> containing 'boostao' must use font-family='Outfit'."""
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


def render_svg_png(svg_path: Path, png_path: Path, target_w_px: int) -> None:
    validate_svg_brand_font(svg_path)
    subprocess.run(
        ["rsvg-convert", "--width", str(target_w_px), "-o", str(png_path), str(svg_path)],
        env=fc_env(),
        check=True,
    )


def render_svg_assets(svg_path: Path, pdf_path: Path, png_path: Path, target_w_px: int) -> None:
    validate_svg_brand_font(svg_path)
    env = fc_env()
    # 1) Render hi-res transparent PNG for garment compositing & flat spec
    subprocess.run(
        ["rsvg-convert", "--width", str(target_w_px), "-o", str(png_path), str(svg_path)],
        env=env,
        check=True,
    )
    # 2) Convert SVG -> raw PDF -> outlined PDF (zero embedded fonts via Ghostscript)
    raw_pdf = CACHE_DIR / f"{svg_path.stem}-raw.pdf"
    subprocess.run(
        ["rsvg-convert", "-f", "pdf", "-o", str(raw_pdf), str(svg_path)],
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
# Realistic Garment Compositor (Fabric Fold Shading + Embroidery Stitch Relief)
# ---------------------------------------------------------------------------

_BLANK_CACHE: dict[str, tuple[np.ndarray, np.ndarray]] = {}


def load_blank_and_folds(blank_key: str) -> tuple[np.ndarray, np.ndarray]:
    if blank_key in _BLANK_CACHE:
        return _BLANK_CACHE[blank_key]
    geom = BLANK_GEOM[blank_key]
    im = Image.open(BLANKS_DIR / geom["file"]).convert("RGB")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    luma_img = Image.fromarray((luma * 255).astype(np.uint8), mode="L")
    smooth_small = np.asarray(luma_img.filter(ImageFilter.GaussianBlur(1.5)), dtype=np.float32) / 255.0
    smooth_large = np.asarray(luma_img.filter(ImageFilter.GaussianBlur(42.0)), dtype=np.float32) / 255.0
    fold_delta = smooth_small - smooth_large
    _BLANK_CACHE[blank_key] = (arr, fold_delta)
    return arr, fold_delta


def composite_on_garment(
    blank_key: str,
    art_png: Path,
    w_in: float,
    h_in: float,
    zone: str,
    method: str,
) -> Image.Image:
    geom = BLANK_GEOM[blank_key]
    base, fold_delta = load_blank_and_folds(blank_key)
    out = base.copy()

    px_per_in = geom["px_per_in"]
    tw = max(16, int(round(w_in * px_per_in)))
    th = max(16, int(round(h_in * px_per_in)))

    art = Image.open(art_png).convert("RGBA").resize((tw, th), Image.LANCZOS)
    art_arr = np.asarray(art, dtype=np.float32) / 255.0
    rgb = art_arr[:, :, :3].copy()
    alpha = art_arr[:, :, 3].copy()

    ax, ay = geom[zone]
    x0 = int(round(ax - tw / 2))
    y0 = int(round(ay))
    x1 = x0 + tw
    y1 = y0 + th

    sx0 = max(0, -x0)
    sy0 = max(0, -y0)
    dx0 = max(0, x0)
    dy0 = max(0, y0)
    dx1 = min(1024, x1)
    dy1 = min(1024, y1)
    sx1 = sx0 + (dx1 - dx0)
    sy1 = sy0 + (dy1 - dy0)

    rgb = rgb[sy0:sy1, sx0:sx1]
    alpha = alpha[sy0:sy1, sx0:sx1]
    patch_base = out[dy0:dy1, dx0:dx1]
    patch_fold = fold_delta[dy0:dy1, dx0:dx1]

    if method == "embroidery":
        sh_alpha = np.roll(np.roll(alpha, 1, axis=0), 1, axis=1)
        sh_alpha[0, :] = 0
        sh_alpha[:, 0] = 0
        shadow_strength = 0.28 if not geom["is_dark"] else 0.42
        patch_base = patch_base * (1.0 - sh_alpha[:, :, None] * shadow_strength)

        yy, xx = np.mgrid[0:rgb.shape[0], 0:rgb.shape[1]]
        stitch = 0.5 + 0.5 * np.sin((xx * 1.9 + yy * 0.7) * 1.45)
        sheen = 0.94 + 0.11 * stitch
        eroded = np.minimum(alpha, np.roll(np.roll(alpha, 1, axis=0), 1, axis=1))
        bevel = np.clip(alpha - eroded, 0.0, 1.0)
        fold_mod = np.clip(1.0 + patch_fold * 1.35, 0.80, 1.18)

        styled = np.clip(rgb * sheen[:, :, None] * fold_mod[:, :, None] + bevel[:, :, None] * 0.10, 0.0, 1.0)
        eff_alpha = alpha * 0.985
    else:
        fold_gain = 1.9 if not geom["is_dark"] else 2.2
        fold_mod = np.clip(1.0 + patch_fold * fold_gain, 0.76, 1.20)
        if not geom["is_dark"]:
            ink_luma = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
            mult_w = np.clip((0.55 - ink_luma) * 1.1, 0.0, 0.42)[:, :, None]
            styled = np.clip(rgb * fold_mod[:, :, None] * (1.0 - mult_w) + (rgb * patch_base * 1.12) * mult_w, 0.0, 1.0)
        else:
            styled = np.clip(rgb * fold_mod[:, :, None], 0.0, 1.0)
        eff_alpha = alpha * 0.955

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


def make_duo_showcase(opt: dict, renders: dict[str, Image.Image], variant_art: dict[str, dict]) -> Image.Image:
    """1600x1100 studio card image: BOTH colours in the 25+25 split side-by-side + secondary inset."""
    W, H = 1600, 1100
    canvas = Image.new("RGB", (W, H), "#ECF1F7")
    draw = ImageDraw.Draw(canvas)

    single_col = (len(opt["colors"]) == 1)
    c1 = opt["colors"][0]
    c2 = opt["colors"][1] if not single_col else c1
    hero = opt["hero_side"]
    other = "back" if hero == "front" else "front"

    if single_col:
        im1 = renders[f"{c1['key']}_front"].resize((760, 760), Image.LANCZOS)
        im2 = renders[f"{c1['key']}_back"].resize((760, 760), Image.LANCZOS)
    else:
        im1 = renders[f"{c1['key']}_{hero}"].resize((760, 760), Image.LANCZOS)
        im2 = renders[f"{c2['key']}_{hero}"].resize((760, 760), Image.LANCZOS)
    bg1 = "#{:02x}{:02x}{:02x}".format(*im1.getpixel((12, 12)))
    bg2 = "#{:02x}{:02x}{:02x}".format(*im2.getpixel((12, 12)))
    draw.rectangle([0, 0, 800, H], fill=bg1)
    draw.rectangle([800, 0, W, H], fill=bg2)
    canvas.paste(im1, (20, 146))
    canvas.paste(im2, (820, 146))
    draw.line([(800, 0), (800, H)], fill="#C5D2E0", width=2)

    f_mono = pil_font("DMMono-Medium.ttf", 19)
    f_mono_sm = pil_font("DMMono-Regular.ttf", 15)

    if single_col:
        draw_pill(draw, 44, 38, f"50× {c1['label'].upper()} · FRONT VIEW", f_mono, "#FFFFFF", CHARCOAL, CHARCOAL, 18, 9)
        back_lbl = "BACK VIEW (CLEAN)" if variant_art[c1["variant"]].get("back") is None else "BACK VIEW"
        draw_pill(draw, 828, 38, f"50× {c1['label'].upper()} · {back_lbl}", f_mono, "#FFFFFF", CHARCOAL, CHARCOAL, 18, 9)
    else:
        side_lbl = "FRONT VIEW" if hero == "front" else "BACK VIEW"
        draw_pill(draw, 44, 38, f"25× {c1['label'].upper()} · {side_lbl}", f_mono, "#FFFFFF", CHARCOAL, CHARCOAL, 18, 9)
        draw_pill(draw, 828, 38, f"25× {c2['label'].upper()} · {side_lbl}", f_mono, "#FFFFFF", CHARCOAL, CHARCOAL, 18, 9)

    # Secondary side inset (only for 2-colorway options when the other side has artwork)
    if not single_col and variant_art[c1["variant"]].get(other) is not None:
        ins_w, ins_h = 232, 232
        ins_x, ins_y = (W - ins_w) // 2, H - 108 - ins_h
        inset_src = renders[f"{c1['key']}_{other}"]
        other_zone = variant_art[c1["variant"]][other]["zone"]
        other_geom = BLANK_GEOM[c1[f"{other}_blank"]]
        ax, ay = other_geom[other_zone]
        if other_zone in ("back_neck", "left_chest"):
            half = 175
            cy_crop = ay + 36
            cx_crop = max(half, min(1024 - half, ax))
        elif other_zone == "center_chest":
            half = 240
            cy_crop = ay + 64
            cx_crop = ax
        else:
            half = 330
            cy_crop = ay + 160
            cx_crop = ax
        cy_crop = max(half, min(1024 - half, cy_crop))
        crop_box = (int(cx_crop - half), int(cy_crop - half), int(cx_crop + half), int(cy_crop + half))
        inset_im = inset_src.crop(crop_box).resize((ins_w - 8, ins_h - 8), Image.LANCZOS)

        draw.rounded_rectangle([ins_x - 4, ins_y - 4, ins_x + ins_w + 4, ins_y + ins_h + 4], radius=20, fill="#FFFFFF", outline=CHARCOAL, width=3)
        mask = Image.new("L", (ins_w - 8, ins_h - 8), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, ins_w - 9, ins_h - 9], radius=14, fill=255)
        canvas.paste(inset_im, (ins_x + 4, ins_y + 4), mask)

        other_lbl = "FRONT DETAIL" if other == "front" else "BACK DETAIL"
        bw = draw.textbbox((0, 0), other_lbl, font=f_mono_sm)
        tw = bw[2] - bw[0]
        lx = ins_x + (ins_w - tw - 24) // 2
        draw.rounded_rectangle([lx, ins_y - 16, lx + tw + 24, ins_y + 14], radius=15, fill=CHARCOAL)
        draw.text((lx + 12, ins_y - 12), other_lbl, font=f_mono_sm, fill=CREAM)

    badge_bg = TAO_BLUE if opt["setup_same"] else CREAM
    draw_pill(draw, 44, H - 72, f"{opt['method_label'].upper()} · {opt['setup_badge'].upper()}", f_mono_sm, badge_bg, CHARCOAL, CHARCOAL, 16, 8)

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


def _art_panel_bg(opt: dict, is_dark_only: bool, default_light: str) -> str:
    if opt["colors"][0]["variant"] == "signal":
        return TAO_BLUE
    if is_dark_only:
        return "#13263E"
    if opt["setup_same"]:
        # Identical setup on light+dark tees typically uses Tao Blue + White -> soft slate shows white crisply
        return "#DCE4EE"
    return default_light


def make_flat_spec_sheet(opt: dict, art_meta: dict) -> Image.Image:
    """1600x1100 clean vector artwork spec sheet with physical inch callouts."""
    W, H = 1600, 1100
    is_dark_only = (opt["colors"][0]["variant"] == "dark")
    bg = "#0C1A2B" if is_dark_only else "#F4F2EC"
    fg = "#E8FAFF" if is_dark_only else CHARCOAL
    card_border = "#2E5475" if is_dark_only else "#CBD4DC"

    canvas = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(canvas)

    f_title = pil_font("Outfit-ExtraBold.ttf", 38)
    f_mono = pil_font("DMMono-Medium.ttf", 18)
    f_sub = pil_font("Outfit-Medium.ttf", 21)

    draw.text((54, 42), f"OPTION {opt['num']} · {opt['name'].upper()} — VECTOR ARTWORK SPEC", font=f_title, fill=fg)
    draw.text((54, 92), f"{opt['blank_label']}  |  {opt['method_label']}  |  {opt['setup_badge']}", font=f_sub, fill=TAO_PALE if is_dark_only else TAO_INK)

    panel_bg = _art_panel_bg(opt, is_dark_only, "#FFFFFF")
    panels = [
        ("FRONT ARTWORK", art_meta["front"], 54, 152, 720, 870),
        ("BACK ARTWORK", art_meta["back"], 826, 152, 720, 870),
    ]
    for title, info, px, py, pw, ph in panels:
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=16, fill=panel_bg, outline=card_border, width=2)
        if info is None:
            spec_txt = f"{title} · NONE (CLEAN UNPRINTED BACK)"
            draw.text((px + 24, py + 22), spec_txt, font=f_mono, fill=TAO_PALE if is_dark_only else TAO_INK)
            draw.line([(px + 24, py + 54), (px + pw - 24, py + 54)], fill=card_border, width=2)
            draw.text((px + 170, py + ph // 2), "CLEAN UNPRINTED BACK", font=f_mono, fill=TAO_PALE if is_dark_only else TAO_INK)
            continue
        zone_label = info["zone"].replace("_", " ").upper()
        spec_txt = f"{title} · {zone_label} · {info['w_in']:.2f}\" W × {info['h_in']:.2f}\" H"
        draw.text((px + 24, py + 22), spec_txt, font=f_mono, fill=TAO_PALE if is_dark_only else TAO_INK)
        draw.line([(px + 24, py + 54), (px + pw - 24, py + 54)], fill=card_border, width=2)

        im = Image.open(info["png"]).convert("RGBA")
        max_w, max_h = pw - 96, ph - 140
        scale = min(max_w / im.width, max_h / im.height)
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        im_r = im.resize((nw, nh), Image.LANCZOS)
        ax = px + (pw - nw) // 2
        ay = py + 72 + (max_h - nh) // 2
        canvas.paste(im_r, (ax, ay), im_r)

    return canvas


def make_proof_card(opt: dict, renders: dict[str, Image.Image], art_meta: dict) -> Image.Image:
    """1920x1320 studio production proof card showing ALL 4 garment views + specs."""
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

    batch_lbl = f"BATCH {opt.get('batch', 1)}"
    if opt.get("approved_label"):
        batch_lbl = f"{batch_lbl} · {opt['approved_label']}"
    draw.text((54, 24), f"BOOSTAO MERCH · C'EST BEAU CORPO 2026 · {batch_lbl} · OPTION {opt['num']}", font=f_eyebrow, fill=TAO_INK)
    draw.text((54, 52), opt["name"], font=f_h1, fill=CHARCOAL)
    draw.text((54, 120), f"{opt['blank_label']}  —  {opt['sub']}", font=f_sub, fill="#2B2F36")

    single_col = (len(opt["colors"]) == 1)
    badge_box = [1370, 32, 1866, 144]
    draw.rounded_rectangle(badge_box, radius=14, fill="#FFFFFF", outline=CHARCOAL, width=3)
    draw.text((1396, 48), opt["method_label"].upper(), font=f_eyebrow, fill=TAO_INK)
    draw.text((1396, 78), opt["setup_badge"], font=pil_font("Outfit-ExtraBold.ttf", 28), fill=CHARCOAL)
    units_sub = "50 UNITS (SINGLE COLOUR) · GOTS ORGANIC" if single_col else "50 UNITS (25 + 25 SPLIT) · GOTS ORGANIC"
    draw.text((1396, 112), units_sub, font=f_mono_sm, fill="#434C56")

    c1 = opt["colors"][0]
    if single_col:
        tw, th = 582, 1076
        tiles = [
            (f"50× {c1['label'].upper()} · FRONT", renders[f"{c1['key']}_front"], 54, 206),
            (f"50× {c1['label'].upper()} · BACK", renders[f"{c1['key']}_back"], 658, 206),
        ]
        for label, im, tx, ty in tiles:
            corner_rgb = im.getpixel((12, 12))
            tile_bg = "#{:02x}{:02x}{:02x}".format(*corner_rgb)
            draw.rounded_rectangle([tx, ty, tx + tw, ty + th], radius=16, fill=tile_bg, outline=CHARCOAL, width=3)
            im_r = im.resize((556, 556), Image.LANCZOS)
            canvas.paste(im_r, (tx + (tw - 556) // 2, ty + (th - 556) // 2 + 18))
            draw.rounded_rectangle([tx + 16, ty + 14, tx + 356, ty + 48], radius=17, fill="#FFFFFF", outline=CHARCOAL, width=2)
            draw.text((tx + 32, ty + 20), label, font=f_mono_sm, fill=CHARCOAL)
    else:
        c2 = opt["colors"][1]
        tiles = [
            (f"25× {c1['label'].upper()} · FRONT", renders[f"{c1['key']}_front"], 54, 206),
            (f"25× {c1['label'].upper()} · BACK", renders[f"{c1['key']}_back"], 658, 206),
            (f"25× {c2['label'].upper()} · FRONT", renders[f"{c2['key']}_front"], 54, 756),
            (f"25× {c2['label'].upper()} · BACK", renders[f"{c2['key']}_back"], 658, 756),
        ]
        tw, th = 582, 526
        for label, im, tx, ty in tiles:
            corner_rgb = im.getpixel((12, 12))
            tile_bg = "#{:02x}{:02x}{:02x}".format(*corner_rgb)
            draw.rounded_rectangle([tx, ty, tx + tw, ty + th], radius=16, fill=tile_bg, outline=CHARCOAL, width=3)
            im_r = im.resize((480, 480), Image.LANCZOS)
            canvas.paste(im_r, (tx + (tw - 480) // 2, ty + 40))
            draw.rounded_rectangle([tx + 16, ty + 14, tx + 324, ty + 48], radius=17, fill="#FFFFFF", outline=CHARCOAL, width=2)
            draw.text((tx + 32, ty + 20), label, font=f_mono_sm, fill=CHARCOAL)

    rx, ry, rw, rh = 1272, 206, 594, 1076
    draw.rounded_rectangle([rx, ry, rx + rw, ry + rh], radius=16, fill="#FFFFFF", outline=CHARCOAL, width=3)

    draw.rounded_rectangle([rx, ry, rx + rw, ry + 64], radius=16, fill=BLUEPRINT, outline=CHARCOAL, width=3)
    draw.rectangle([rx + 3, ry + 42, rx + rw - 3, ry + 64], fill=BLUEPRINT)
    draw.text((rx + 24, ry + 20), "PRODUCTION ART & THREAD / INK SPEC", font=f_mono, fill=GLOW)

    is_signal_primary = (opt["colors"][0]["variant"] == "signal")
    is_dark_only = (opt["colors"][0]["variant"] == "dark") and not is_signal_primary
    preview_bg = TAO_BLUE if is_signal_primary else ("#0C1A2B" if is_dark_only else ("#DCE4EE" if opt["setup_same"] else "#F6F5F0"))
    spec_lbl_col = CHARCOAL if is_signal_primary else (GLOW if is_dark_only else TAO_INK)

    draw.rounded_rectangle([rx + 24, ry + 86, rx + rw - 24, ry + 326], radius=12, fill=preview_bg, outline="#CBD4DC", width=2)
    f_info = art_meta["front"]
    draw.text((rx + 38, ry + 96), f"FRONT ({f_info['zone'].replace('_', ' ').upper()}) · {f_info['w_in']:.2f}\" × {f_info['h_in']:.2f}\"",
              font=f_mono_sm, fill=spec_lbl_col)
    f_im = Image.open(f_info["png"]).convert("RGBA")
    s1 = min((rw - 96) / f_im.width, 182 / f_im.height)
    f_im_r = f_im.resize((max(1, int(f_im.width * s1)), max(1, int(f_im.height * s1))), Image.LANCZOS)
    canvas.paste(f_im_r, (rx + (rw - f_im_r.width) // 2, ry + 128 + (182 - f_im_r.height) // 2), f_im_r)

    draw.rounded_rectangle([rx + 24, ry + 346, rx + rw - 24, ry + 786], radius=12, fill=preview_bg, outline="#CBD4DC", width=2)
    b_info = art_meta.get("back")
    if b_info is None:
        draw.text((rx + 38, ry + 356), "BACK · NONE (CLEAN UNPRINTED BACK)", font=f_mono_sm, fill=spec_lbl_col)
        draw.text((rx + 148, ry + 556), "NO BACK DECORATION", font=f_mono, fill=spec_lbl_col)
    else:
        draw.text((rx + 38, ry + 356), f"BACK ({b_info['zone'].replace('_', ' ').upper()}) · {b_info['w_in']:.2f}\" × {b_info['h_in']:.2f}\"",
                  font=f_mono_sm, fill=spec_lbl_col)
        b_im = Image.open(b_info["png"]).convert("RGBA")
        s2 = min((rw - 96) / b_im.width, 384 / b_im.height)
        b_im_r = b_im.resize((max(1, int(b_im.width * s2)), max(1, int(b_im.height * s2))), Image.LANCZOS)
        canvas.paste(b_im_r, (rx + (rw - b_im_r.width) // 2, ry + 388 + (384 - b_im_r.height) // 2), b_im_r)

    sy = ry + (798 if len(opt["swatches"]) >= 4 else 812)
    sw_step = 29 if len(opt["swatches"]) >= 4 else 34
    note_step = 23 if len(opt["swatches"]) >= 4 else 26
    draw.text((rx + 28, sy), "DECORATION SWATCHES", font=f_mono, fill=TAO_INK)
    sy += 28 if len(opt["swatches"]) >= 4 else 32
    for sw_name, sw_hex in opt["swatches"]:
        draw.ellipse([rx + 28, sy, rx + 50, sy + 22], fill=sw_hex, outline=CHARCOAL, width=2)
        draw.text((rx + 62, sy + 1), f"{sw_name}  ({sw_hex})", font=f_mono_sm, fill=CHARCOAL)
        sy += sw_step

    sy += 8 if len(opt["swatches"]) >= 4 else 12
    draw.line([(rx + 28, sy), (rx + rw - 28, sy)], fill="#CBD4DC", width=2)
    sy += 12 if len(opt["swatches"]) >= 4 else 18
    split_note = f"50× {c1['label']}" if single_col else f"25× {c1['label']} + 25× {c2['label']}"
    files_note = f"{opt['slug']}-front.pdf" if b_info is None else f"{opt['slug']}-{{front,back}}.pdf"
    note_lines = [
        "SUPPLIER: C'est Beau (custom@cestbeau.co)",
        f"SPLIT:    {split_note}",
        f"SETUP:    {opt['setup_badge']}",
        f"FILES:    {files_note}",
    ]
    f_note = pil_font("DMMono-Regular.ttf", 14) if len(opt["slug"]) > 28 else f_mono_sm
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

    draw.text((pad, 24), "BOOSTAO MERCH · C'EST BEAU CORPO 2026", font=pil_font("DMMono-Medium.ttf", 18), fill=TAO_INK)
    draw.text((pad, 50), title, font=pil_font("Outfit-ExtraBold.ttf", 44), fill=CHARCOAL)
    draw.text((pad, 102), subtitle, font=pil_font("Outfit-Medium.ttf", 20), fill="#2B2F36")

    f_num = pil_font("DMMono-Medium.ttf", 16)
    f_nm = pil_font("Outfit-ExtraBold.ttf", 24)
    img_w = card_w - 24
    img_h = int(round(img_w * 1100 / 1600))  # 561px inside 578px available body
    img_mask = Image.new("L", (img_w, img_h), 0)
    ImageDraw.Draw(img_mask).rounded_rectangle([0, 0, img_w - 1, img_h - 1], radius=10, fill=255)

    for idx, (opt, duo_im) in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * (card_w + pad)
        y = header_h + pad + r * (card_h + pad)
        draw.rounded_rectangle([x, y, x + card_w, y + card_h], radius=16, fill="#FFFFFF", outline=CHARCOAL, width=3)
        im_r = duo_im.resize((img_w, img_h), Image.LANCZOS)
        canvas.paste(im_r, (x + 12, y + 72), img_mask)
        draw.text((x + 20, y + 12), f"OPTION {opt['num']} · {opt['method_label'].upper()}", font=f_num, fill=TAO_INK)
        draw.text((x + 20, y + 34), opt["name"], font=f_nm, fill=CHARCOAL)
        badge_bg = TAO_BLUE if opt["setup_same"] else CREAM
        f_badge = pil_font("DMMono-Medium.ttf", 14)
        bb = draw.textbbox((0, 0), opt["setup_badge"], font=f_badge)
        pill_w = (bb[2] - bb[0]) + 24
        draw_pill(draw, x + card_w - 16 - pill_w, y + 16, opt["setup_badge"], f_badge, badge_bg, CHARCOAL, CHARCOAL, 12, 6)
        # Re-stroke outer card border on top so border is guaranteed crisp & unbroken
        draw.rounded_rectangle([x, y, x + card_w, y + card_h], radius=16, fill=None, outline=CHARCOAL, width=3)

    return canvas


# ---------------------------------------------------------------------------
# High-Res 4x Primitives QA Plate (proofs/primitives-qa.png)
# ---------------------------------------------------------------------------

def build_primitives_qa() -> Path:
    """Generate proofs/primitives-qa.png: 4x zoomed inspection plate of every fixed primitive."""
    ensure_fonts()
    PROOFS_DIR.mkdir(parents=True, exist_ok=True)
    RASTER_DIR.mkdir(parents=True, exist_ok=True)

    W, H = 2000, 1520
    canvas = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(canvas)

    # Header
    draw.rectangle([0, 0, W, 132], fill="#E2F2FD")
    draw.line([(0, 132), (W, 132)], fill=CHARCOAL, width=4)
    draw.text((48, 22), "BOOSTAO PRIMITIVES QA · 4× MICROSCOPY VERIFICATION", font=pil_font("DMMono-Medium.ttf", 18), fill=TAO_INK)
    draw.text((48, 48), "Zero-Bleed Gliders · Exact Alpine Junctions · Optical Lockup Bars", font=pil_font("Outfit-ExtraBold.ttf", 40), fill=CHARCOAL)

    f_lbl = pil_font("DMMono-Medium.ttf", 17)
    f_sm = pil_font("DMMono-Regular.ttf", 15)

    def render_tmp_svg(name: str, svg_str: str, width_px: int) -> Image.Image:
        sp = CACHE_DIR / f"qa-{name}.svg"
        pp = RASTER_DIR / f"qa-{name}.png"
        sp.write_text(svg_str, encoding="utf-8")
        render_svg_png(sp, pp, width_px)
        return Image.open(pp).convert("RGBA")

    # -----------------------------------------------------------------------
    # PANEL 1 (Top-Left): Paper Planes 4x Zoom (Outline & Solid)
    # -----------------------------------------------------------------------
    p1 = (44, 160, 976, 810)
    draw.rounded_rectangle(p1, radius=16, fill="#FFFFFF", outline=CHARCOAL, width=3)
    draw.text((68, 178), "01 · PAPER PLANES (4× ZOOM) — ZERO FOLD BLEED / ZERO NOSE POKE-THROUGH", font=f_lbl, fill=TAO_INK)
    draw.line([(68, 206), (952, 206)], fill="#CBD4DC", width=2)

    # 1a: Outline plane on Light + Dark
    svg_pp_out_l = svg_wrap(4.0, 2.1, paper_plane_outline(144, 72, 5.0, -12, CHARCOAL, TAO_BLUE, stroke_w=2.05))
    im_out_l = render_tmp_svg("pp-out-l", svg_pp_out_l, 400)
    draw.rounded_rectangle([68, 224, 496, 480], radius=12, fill="#F8F7F4", outline="#CBD4DC", width=2)
    canvas.paste(im_out_l, (82, 232), im_out_l)
    draw.text((84, 452), "Outline (Light) — Clipped inner folds", font=f_sm, fill="#434C56")

    svg_pp_out_d = svg_wrap(4.0, 2.1, paper_plane_outline(144, 72, 5.0, -12, CREAM, TAO_BLUE, stroke_w=2.05))
    im_out_d = render_tmp_svg("pp-out-d", svg_pp_out_d, 400)
    draw.rounded_rectangle([514, 224, 952, 480], radius=12, fill="#0E2036", outline="#2E5475", width=2)
    canvas.paste(im_out_d, (534, 232), im_out_d)
    draw.text((530, 452), "Outline (Dark) — Unbroken outer nose", font=f_sm, fill=GLOW)

    # 1b: Solid plane (White fold wedge & Transparent knockout)
    svg_pp_sol_w = svg_wrap(4.0, 2.1, paper_plane_solid(144, 72, 5.0, -10, TAO_BLUE, WHITE))
    im_sol_w = render_tmp_svg("pp-sol-w", svg_pp_sol_w, 400)
    draw.rounded_rectangle([68, 500, 496, 786], radius=12, fill="#DCE4EE", outline="#CBD4DC", width=2)
    canvas.paste(im_sol_w, (82, 524), im_sol_w)
    draw.text((84, 758), "Solid (White Wedge) — Zero poke-through", font=f_sm, fill="#2B2F36")

    svg_pp_sol_k = svg_wrap(4.0, 2.1, paper_plane_solid(144, 72, 5.0, -10, TAO_BLUE, None))
    im_sol_k = render_tmp_svg("pp-sol-k", svg_pp_sol_k, 400)
    draw.rounded_rectangle([514, 500, 952, 786], radius=12, fill="#18191C", outline="#2E5475", width=2)
    canvas.paste(im_sol_k, (534, 524), im_sol_k)
    draw.text((530, 758), "Solid (Knockout) — Tapered fabric cutout", font=f_sm, fill=CREAM)

    # -----------------------------------------------------------------------
    # PANEL 2 (Top-Right): Alpine Scene & 4x Junction Close-Ups
    # -----------------------------------------------------------------------
    p2 = (1004, 160, 1956, 810)
    draw.rounded_rectangle(p2, radius=16, fill="#FFFFFF", outline=CHARCOAL, width=3)
    draw.text((1028, 178), "02 · ALPINE RANGE & JUNCTIONS — ZERO CROSSINGS / GUARANTEED CLEARANCE", font=f_lbl, fill=TAO_INK)
    draw.line([(1028, 206), (1932, 206)], fill="#CBD4DC", width=2)

    scene_svg, _ = alpine_scene(24, 16, 620, 368, CREAM, TAO_BLUE, stroke_w=6.0)
    svg_alp = svg_wrap(9.3, 5.6, scene_svg)
    im_alp_hi = render_tmp_svg("alpine-hi", svg_alp, 1800)

    # Full alpine scene box
    draw.rounded_rectangle([1028, 224, 1932, 560], radius=12, fill="#0E2036", outline="#2E5475", width=2)
    im_alp_fit = im_alp_hi.resize((520, int(520 * im_alp_hi.height / im_alp_hi.width)), Image.LANCZOS)
    canvas.paste(im_alp_fit, (1046, 238), im_alp_fit)
    # Callout legend on right of full alpine preview
    notes = [
        "CHECKLIST:",
        "• Single flight arc (0 collisions)",
        "• Left peak stops behind center",
        "• Right peak starts behind center",
        "• Uniform snow facet inset pad",
        "• Right pines clear of M_R slope",
        "• Moose centered in open valley",
    ]
    ny = 252
    for i, ln in enumerate(notes):
        draw.text((1588, ny), ln, font=f_lbl if i == 0 else f_sm, fill=GLOW if i == 0 else CREAM)
        ny += 34

    # Three zoomed-in 4x crops along bottom of Panel 2
    # Crop A: Left/Center junction + left pines
    # Crop B: Moose + center snow facet
    # Crop C: Right/Center junction + right pines (previously impaled!)
    ah, aw = im_alp_hi.height, im_alp_hi.width
    crops = [
        ("LEFT JUNCTION + FACET", (int(aw * 0.22), int(ah * 0.42), int(aw * 0.50), int(ah * 0.94))),
        ("VALLEY MOOSE CLEARANCE", (int(aw * 0.34), int(ah * 0.56), int(aw * 0.68), int(ah * 0.98))),
        ("RIGHT JUNCTION + PINES", (int(aw * 0.62), int(ah * 0.44), int(aw * 0.96), int(ah * 0.98))),
    ]
    for idx, (clbl, cbox) in enumerate(crops):
        cx0 = 1028 + idx * 306
        draw.rounded_rectangle([cx0, 578, cx0 + 292, 786], radius=10, fill="#0E2036", outline=TAO_BLUE, width=2)
        c_im = im_alp_hi.crop(cbox)
        sc = min(272 / c_im.width, 166 / c_im.height)
        c_r = c_im.resize((max(1, int(c_im.width * sc)), max(1, int(c_im.height * sc))), Image.LANCZOS)
        canvas.paste(c_r, (cx0 + (292 - c_r.width) // 2, 586 + (166 - c_r.height) // 2), c_r)
        draw.text((cx0 + 12, 758), clbl, font=f_sm, fill=GLOW)

    # -----------------------------------------------------------------------
    # PANEL 3 (Bottom-Left): Optically Locked Boostao Lockups + Guide Lines
    # -----------------------------------------------------------------------
    p3 = (44, 838, 1210, 1480)
    draw.rounded_rectangle(p3, radius=16, fill="#FFFFFF", outline=CHARCOAL, width=3)
    draw.text((68, 856), "03 · OPTICALLY LOCKED BOOSTAO LOCKUPS (PINK GUIDES = EXACT TAO_LEFT & WORD_RIGHT)", font=f_lbl, fill=TAO_INK)
    draw.line([(68, 884), (1186, 884)], fill="#CBD4DC", width=2)

    # Lockup A: Light flush_pair with optical alignment guide ticks
    lock_l, ml = boostao_lockup(32, 26, 72, BLUEPRINT, TAO_BLUE, WHITE, bar_style="flush_pair", rule_col=BLUEPRINT)
    guides_l = (
        f'<line x1="{ml["left"]:.2f}" y1="6" x2="{ml["left"]:.2f}" y2="146" stroke="#FF3B7F" stroke-width="1.2" stroke-dasharray="4,3"/>'
        f'<line x1="{ml["right"]:.2f}" y1="6" x2="{ml["right"]:.2f}" y2="146" stroke="#FF3B7F" stroke-width="1.2" stroke-dasharray="4,3"/>'
    )
    im_lock_l = render_tmp_svg("lock-l", svg_wrap(6.0, 2.2, lock_l + guides_l), 530)
    draw.rounded_rectangle([68, 902, 616, 1170], radius=12, fill="#F8F7F4", outline="#CBD4DC", width=2)
    canvas.paste(im_lock_l, (78, 932), im_lock_l)
    draw.text((84, 1140), "flush_pair (Light) — Fat & thin bars 100% flush", font=f_sm, fill="#434C56")

    # Lockup B: Dark flush_pair (Crewneck) with optical guides
    lock_d, md = boostao_lockup(32, 26, 72, CREAM, TAO_BLUE, WHITE, bar_style="flush_pair", rule_col=GLOW)
    guides_d = (
        f'<line x1="{md["left"]:.2f}" y1="6" x2="{md["left"]:.2f}" y2="146" stroke="#FF3B7F" stroke-width="1.2" stroke-dasharray="4,3"/>'
        f'<line x1="{md["right"]:.2f}" y1="6" x2="{md["right"]:.2f}" y2="146" stroke="#FF3B7F" stroke-width="1.2" stroke-dasharray="4,3"/>'
    )
    im_lock_d = render_tmp_svg("lock-d", svg_wrap(6.0, 2.2, lock_d + guides_d), 530)
    draw.rounded_rectangle([636, 902, 1186, 1170], radius=12, fill="#0E2036", outline="#2E5475", width=2)
    canvas.paste(im_lock_d, (646, 932), im_lock_d)
    draw.text((652, 1140), "flush_pair (Dark / Crew) — Exact pixel lock", font=f_sm, fill=GLOW)

    # Lockup C: word_bar_full_rule variant + centered wordmark_bar
    lock_w, mw = boostao_lockup(32, 26, 72, CHARCOAL, TAO_BLUE, WHITE, bar_style="word_bar_full_rule", rule_col=CHARCOAL)
    guides_w = (
        f'<line x1="{mw["left"]:.2f}" y1="6" x2="{mw["left"]:.2f}" y2="146" stroke="#FF3B7F" stroke-width="1.2" stroke-dasharray="4,3"/>'
        f'<line x1="{mw["word_left"]:.2f}" y1="6" x2="{mw["word_left"]:.2f}" y2="146" stroke="#11AEED" stroke-width="1.0" stroke-dasharray="3,3"/>'
        f'<line x1="{mw["right"]:.2f}" y1="6" x2="{mw["right"]:.2f}" y2="146" stroke="#FF3B7F" stroke-width="1.2" stroke-dasharray="4,3"/>'
    )
    im_lock_w = render_tmp_svg("lock-w", svg_wrap(6.0, 2.2, lock_w + guides_w), 530)
    draw.rounded_rectangle([68, 1190, 616, 1458], radius=12, fill="#F8F7F4", outline="#CBD4DC", width=2)
    canvas.paste(im_lock_w, (78, 1220), im_lock_w)
    draw.text((84, 1428), "word_bar_full_rule — Optional variant for Batch 2", font=f_sm, fill="#434C56")

    wm_b, mwb = boostao_wordmark_bar(216, 84, 68, TAO_BLUE, TAO_BLUE, bar_h=10, bar_gap=16, rule_col=BLUEPRINT)
    guides_wb = (
        f'<line x1="{mwb["left"]:.2f}" y1="16" x2="{mwb["left"]:.2f}" y2="132" stroke="#FF3B7F" stroke-width="1.2" stroke-dasharray="4,3"/>'
        f'<line x1="{mwb["right"]:.2f}" y1="16" x2="{mwb["right"]:.2f}" y2="132" stroke="#FF3B7F" stroke-width="1.2" stroke-dasharray="4,3"/>'
    )
    im_wb = render_tmp_svg("wm-bar", svg_wrap(6.0, 2.2, wm_b + guides_wb), 530)
    draw.rounded_rectangle([636, 1190, 1186, 1458], radius=12, fill="#F8F7F4", outline="#CBD4DC", width=2)
    canvas.paste(im_wb, (646, 1220), im_wb)
    draw.text((652, 1428), "boostao_wordmark_bar — Flush centered back-neck", font=f_sm, fill="#434C56")

    # -----------------------------------------------------------------------
    # PANEL 4 (Bottom-Right): 5-Room Architectural Icons (Zero Text)
    # -----------------------------------------------------------------------
    p4 = (1236, 838, 1956, 1480)
    draw.rounded_rectangle(p4, radius=16, fill="#FFFFFF", outline=CHARCOAL, width=3)
    draw.text((1260, 856), "04 · 5-ROOM MINIMAL ICONS (ZERO TEXT)", font=f_lbl, fill=TAO_INK)
    draw.line([(1260, 884), (1932, 884)], fill="#CBD4DC", width=2)

    icon_parts = [corner_brackets(16, 16, 544, 380, 24, CHARCOAL, stroke_w=2.8, opacity=0.45)]
    names = ["study", "lounge", "connect", "validate", "launch"]
    coords = [(118, 122), (288, 122), (458, 122), (204, 286), (374, 286)]
    for rname, (ix, iy) in zip(names, coords):
        icon_parts.append(f'<rect x="{ix - 56}" y="{iy - 56}" width="112" height="112" rx="14" fill="none" stroke="{CHARCOAL}" stroke-width="3.8"/>')
        icon_parts.append(room_icon(rname, ix, iy, 64, CHARCOAL, TAO_BLUE, stroke_w=3.8))
    im_icons = render_tmp_svg("room-icons", svg_wrap(8.0, 5.7, "\n".join(icon_parts)), 640)
    draw.rounded_rectangle([1260, 902, 1932, 1458], radius=12, fill="#F8F7F4", outline="#CBD4DC", width=2)
    canvas.paste(im_icons, (1276, 944), im_icons)
    draw.text((1280, 1428), "Study · Lounge · Connect · Validate · Launch (pure geometry)", font=f_sm, fill="#434C56")

    out_path = PROOFS_DIR / "primitives-qa.png"
    canvas.save(out_path)
    print(f"✓ Wrote {out_path}")
    return out_path


# ---------------------------------------------------------------------------
# Web Manifest Generator (web/manifest.json)
# ---------------------------------------------------------------------------

def _fmt_spec(zone: str, w_in: float, h_in: float) -> str:
    z_lbl = zone.replace("_", " ").title()
    return f'{z_lbl} · {w_in:.2f}" × {h_in:.2f}"'


def write_manifest(all_options: list[dict]) -> Path:
    """Write web/manifest.json containing all option metadata & physical inch specs."""
    WEB_DIR.mkdir(parents=True, exist_ok=True)
    entries = []
    batches: set[int] = set()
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
            back_spec = "None (Clean Unprinted Back)"
            back_obj = None

        c1 = opt["colors"][0]
        track_label = "Heavyweight Crewneck" if opt["track"] == "crew" else "Oversized 190 GSM Tee"
        if len(opt["colors"]) == 1:
            split_label = f"50 {c1['label']}"
        else:
            c2 = opt["colors"][1]
            split_label = f"25 {c1['label']} + 25 {c2['label']}"
        batch_num = int(opt.get("batch", 1))
        cat = opt.get("category", "minimal")
        batches.add(batch_num)
        if cat not in categories:
            categories.append(cat)

        is_approved = bool(opt.get("approved", False)) or str(opt["num"]) == "65"
        approved_label = (
            opt.get("approved_label")
            or ("APPROVED · PRODUCTION" if is_approved else "")
        )

        entries.append({
            "num": opt["num"],
            "slug": opt["slug"],
            "name": opt["name"],
            "sub": opt["sub"],
            "batch": batch_num,
            "category": cat,
            "vibe": opt.get("vibe", ""),
            "track": opt["track"],
            "track_label": track_label,
            "approved": is_approved,
            "approved_label": approved_label,
            "blank_label": opt["blank_label"],
            "split": split_label,
            "method": opt["method"],
            "method_label": opt["method_label"],
            "setup_badge": opt["setup_badge"],
            "setup_same": bool(opt["setup_same"]),
            "hero_side": opt["hero_side"],
            "front_spec": _fmt_spec(fz, fw, fh),
            "back_spec": back_spec,
            "front": {"w_in": round(fw, 2), "h_in": round(fh, 2), "zone": fz},
            "back": back_obj,
            "colors": [
                {
                    "key": c["key"],
                    "label": c["label"],
                    "hex": c["swatch"],
                    "swatch": c["swatch"],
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
        "batches": sorted(batches),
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
    tmp_js.write_text(f"window.BOOSTAO_APPAREL_MANIFEST = {manifest_json};\n", encoding="utf-8")
    tmp_js.replace(dst_js)
    print(f"✓ Wrote {dst} & {dst_js.name} ({len(entries)} options across batches {sorted(batches)})")
    return dst


# ---------------------------------------------------------------------------
# Main Build Pipeline
# ---------------------------------------------------------------------------

def save_webp(im: Image.Image, dst: Path, max_w: int = 1280, quality: int = 86) -> None:
    if im.width > max_w:
        nh = int(round(im.height * (max_w / im.width)))
        im = im.resize((max_w, nh), Image.LANCZOS)
    im.save(dst, "WEBP", quality=quality, method=6)


def build_all(
    only: set[str] | None = None,
    qa_only: bool = False,
    batches: set[int] | None = None,
) -> None:
    ensure_fonts()
    for d in (ART_DIR, MOCKUPS_DIR, PROOFS_DIR, WEB_DIR, RASTER_DIR):
        d.mkdir(parents=True, exist_ok=True)

    if (not only and not batches) or qa_only:
        build_primitives_qa()
    if qa_only:
        return

    all_options = load_all_options()
    duo_items: list[tuple[dict, Image.Image]] = []

    for opt in all_options:
        if only and opt["num"] not in only and opt["slug"] not in only:
            continue
        opt_batch = int(opt.get("batch", 1))
        slug = opt["slug"]
        if batches and opt_batch not in batches:
            duo_png = PROOFS_DIR / f"{slug}-duo.png"
            duo_webp = WEB_DIR / f"{slug}-duo.webp"
            if duo_png.exists():
                duo_items.append((opt, Image.open(duo_png).convert("RGB")))
                continue
            if duo_webp.exists():
                duo_items.append((opt, Image.open(duo_webp).convert("RGB")))
                continue
            # Fall through and build if cached duo image is missing
        print(f"▶ Building Option {opt['num']} — {opt['name']} ({opt['blank_label']})")

        variants = list(dict.fromkeys(c["variant"] for c in opt["colors"]))
        variant_art: dict[str, dict] = {}

        for var in variants:
            built = opt["builder"](var)
            suffix = "" if opt["setup_same"] else f"-{var}"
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
                target_px = max(600, int(round(w_in * 180)))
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
                blank_key = col[f"{side}_blank"]
                if info is None:
                    im = Image.open(BLANKS_DIR / BLANK_GEOM[blank_key]["file"]).convert("RGB")
                else:
                    im = composite_on_garment(
                        blank_key, info["png"], info["w_in"], info["h_in"], info["zone"], opt["method"]
                    )
                key = f"{col['key']}_{side}"
                renders[key] = im
                im.save(MOCKUPS_DIR / f"{slug}-{col['key']}-{side}.png")
                save_webp(im, WEB_DIR / f"{slug}-{col['key']}-{side}.webp", max_w=960, quality=86)

        duo_im = make_duo_showcase(opt, renders, variant_art)
        duo_im.save(PROOFS_DIR / f"{slug}-duo.png")
        save_webp(duo_im, WEB_DIR / f"{slug}-duo.webp", max_w=1280, quality=86)
        duo_items.append((opt, duo_im))

        primary_var = variants[0]
        flat_im = make_flat_spec_sheet(opt, variant_art[primary_var])
        flat_im.save(PROOFS_DIR / f"{slug}-flat.png")
        save_webp(flat_im, WEB_DIR / f"{slug}-flat.webp", max_w=1280, quality=88)

        proof_im = make_proof_card(opt, renders, variant_art[primary_var])
        proof_im.save(PROOFS_DIR / f"{slug}-proof-card.png")
        save_webp(proof_im, WEB_DIR / f"{slug}-proof-card.webp", max_w=1440, quality=86)

    # Always refresh web/manifest.json for the entire catalog
    write_manifest(all_options)

    if not only and duo_items:
        print("▶ Building overview contact sheets...")
        tee_items = [x for x in duo_items if x[0]["track"] == "tee"]
        crew_items = [x for x in duo_items if x[0]["track"] == "crew"]
        batch1_items = [x for x in duo_items if int(x[0].get("batch", 1)) == 1]
        batch2_items = [x for x in duo_items if int(x[0].get("batch", 1)) == 2]
        batch3_items = [x for x in duo_items if int(x[0].get("batch", 1)) == 3]
        batch4_items = [x for x in duo_items if int(x[0].get("batch", 1)) == 4]
        batch6_items = [x for x in duo_items if int(x[0].get("batch", 1)) == 6]
        batch7_items = [x for x in duo_items if int(x[0].get("batch", 1)) == 7]
        all_cols = min(4, 4 if len(duo_items) > 10 else 2)
        track_cols = min(4, 4 if max(len(tee_items), len(crew_items)) > 8 else 2)

        def save_overview(stem: str, title: str, sub: str, items: list[tuple[dict, Image.Image]], cols: int, max_w: int = 1600) -> None:
            if not items:
                return
            ov = make_overview_grid(title, sub, items, cols=cols)
            ov.save(PROOFS_DIR / f"{stem}.png")
            save_webp(ov, WEB_DIR / f"{stem}.webp", max_w=max_w, quality=86)

        save_overview(
            "all-apparel-overview",
            f"Complete Apparel Collection ({len(duo_items)} Concepts)",
            "Oversized 190 GSM Tees & Heavyweight Crewnecks · C'est Beau Corpo 2026",
            duo_items,
            cols=all_cols,
            max_w=1800 if all_cols == 4 else 1600,
        )
        save_overview(
            "oversized-tees-overview",
            f"Oversized 190 GSM Tees ({len(tee_items)} Concepts) · 25 Naturel + 25 Gris Charbon",
            "100% GOTS Organic Cotton · Made in Canada · Broderie & Sérigraphie",
            tee_items,
            cols=track_cols,
            max_w=1800 if track_cols == 4 else 1600,
        )
        save_overview(
            "crewnecks-overview",
            f"Heavyweight Crewnecks ({len(crew_items)} Concepts) · 25 Bleu Marin + 25 Noir",
            "100% Identical Thread & Ink Setup across both dark garments · Made locally",
            crew_items,
            cols=track_cols,
            max_w=1800 if track_cols == 4 else 1600,
        )
        if batch1_items and (not batches or 1 in batches):
            save_overview(
                "batch1-overview",
                f"Batch 1 · Core Apparel Collection ({len(batch1_items)} Concepts)",
                "Defect-free, brand-only refreshed editions — Options 01–08",
                batch1_items,
                cols=2,
            )
        if batch2_items and (not batches or 2 in batches):
            cat_specs = [
                ("minimal", "batch2-minimal-overview", "Batch 2 · Minimal & Pocket Crests", "Quiet luxury embroidery & micro-crest silhouettes"),
                ("alpine", "batch2-alpine-overview", "Batch 2 · Alpine & Québec Editions", "Laurentian peaks, winter sun, moose & paper gliders"),
                ("glider", "batch2-glider-overview", "Batch 2 · Glider & Studio Lockups", "Zero-bleed origami gliders & optically locked studio bars"),
                ("architectural", "batch2-arch-overview", "Batch 2 · Architectural & Graphic", "Swiss 5-room geometry, blueprint schematics & Bauhaus grids"),
            ]
            for cat_key, stem, title, sub in cat_specs:
                cat_items = [x for x in batch2_items if x[0].get("category") == cat_key]
                if cat_items:
                    save_overview(
                        stem,
                        f"{title} ({len(cat_items)} Concepts)",
                        sub,
                        cat_items,
                        cols=2 if len(cat_items) <= 6 else 4,
                    )

        if batch3_items and (not batches or 3 in batches):
            save_overview(
                "batch3-overview",
                f"Nic Finalized Capsule ({len(batch3_items)} Concepts · Options 33–39)",
                "7 focused streetwear & executive-casual propositions on Noir, Blanc, Bleu Marin & Bleu Signal",
                batch3_items,
                cols=2,
                max_w=1600,
            )

        if batch4_items and (not batches or 4 in batches):
            save_overview(
                "batch4-overview",
                f"Batch 4 · Team Convergence ({len(batch4_items)} Concepts · Options 40–63)",
                "Bleu Marin Heavyweight Crewnecks (40–45) & Noir Oversized 190 GSM Tees (46–63) · Think. Build. Launch.",
                batch4_items,
                cols=4 if len(batch4_items) > 8 else 2,
                max_w=1800,
            )
            b4_tracks = [
                (range(40, 46), "batch4-crewnecks-overview", "Batch 4 · Bleu Marin Crewnecks (40–45)", "Clean, restrained executive-casual embroidery on Heavyweight Ouaté"),
                (range(46, 52), "batch4-tbl-overview", "Batch 4 · Noir THINK. BUILD. LAUNCH. Tees (46–51)", "Editorial & studio typography on Oversized 190 GSM Noir"),
                (range(52, 58), "batch4-laurentian-overview", "Batch 4 · Noir Laurentian & Alpine Tees (52–57)", "Zero-city-label Québec alpine, moose & winter sky editions on Noir"),
                (range(58, 64), "batch4-bold-overview", "Batch 4 · Noir Bold Statement Tees (58–63)", "Monumental Tao, 5-room icons & sculptural gliders on Noir"),
            ]
            for num_range, stem, title, sub in b4_tracks:
                track_items = [x for x in batch4_items if int(x[0]["num"]) in num_range]
                if track_items:
                    save_overview(
                        stem,
                        f"{title} ({len(track_items)} Concepts)",
                        sub,
                        track_items,
                        cols=2,
                        max_w=1600,
                    )

        if batch6_items and (not batches or 6 in batches):
            save_overview(
                "batch6-overview",
                f"Batch 6 · Complete Expansion ({len(batch6_items)} Concepts · Options 67–106)",
                "Arch/Vertical Windows (67–74) · Tao Windows (75–82) · Outdoor Alpine (83–90) · Conference TBL (91–98) · Clean Minimal (99–106)",
                batch6_items,
                cols=4,
                max_w=1800,
            )
            b6_tracks = [
                (range(67, 75), "batch6-arch-overview", "Batch 6 · Arch & Vertical Windows (67–74)", "Refined Option 65 & Merrell-inspired tall vertical portals on Noir 190 GSM Tees"),
                (range(75, 83), "batch6-tao-overview", "Batch 6 · Cropped Tao Windows (75–82)", "Option 66 evolutions — giant cropped Tao inside architectural portals on Noir 190 GSM Tees"),
                (range(83, 91), "batch6-outdoor-overview", "Batch 6 · Outdoor & Alpine Editorial (83–90)", "Clean Québec alpine, Sépaq snowcaps & editorial studio marks on Noir Tees"),
                (range(91, 99), "batch6-tbl-overview", "Batch 6 · Conference THINK. BUILD. LAUNCH. (91–98)", "Refined Option 64 evolutions, lowercase & stepped TBL conference tees on Noir"),
                (range(99, 107), "batch6-minimal-overview", "Batch 6 · Clean Minimal Crests & Crewnecks (99–106)", "Bleu Marin clean-back crewnecks (99–104) & ultra-clean Noir minimal tees (105–106)"),
            ]
            for num_range, stem, title, sub in b6_tracks:
                track_items = [x for x in batch6_items if int(x[0]["num"]) in num_range]
                if track_items:
                    save_overview(
                        stem,
                        f"{title} ({len(track_items)} Concepts)",
                        sub,
                        track_items,
                        cols=2,
                        max_w=1600,
                    )

        if batch7_items and (not batches or 7 in batches):
            save_overview(
                "batch7-overview",
                f"Batch 7 · Finalist Refinements ({len(batch7_items)} Concepts · Options 109–148)",
                "65/73 Arch Mastery (109–116) · 81/84 Circle Portals (117–124) · 94/64 Title Case (125–132) · Outdoor Editorial (133–140) · Navy Crewnecks (141–148)",
                batch7_items,
                cols=4,
                max_w=1800,
            )
            b7_tracks = [
                (range(109, 117), "batch7-arch65-overview", "Batch 7 · 65/73 Arch Mastery (109–116)", "Refined arch portals & Merrell-scale editorial framing on Noir 190 GSM Tees"),
                (range(117, 125), "batch7-circles-overview", "Batch 7 · 81/84 Circle Portals (117–124)", "Cropped Tao circular apertures & precision orbital portals on Noir 190 GSM Tees"),
                (range(125, 133), "batch7-conf94-overview", "Batch 7 · 94/64 Title Case Conference TBL (125–132)", "Title-case Think. Build. Launch. editorial conference tees on Noir 190 GSM Tees"),
                (range(133, 141), "batch7-outdoor-overview", "Batch 7 · Outdoor & Alpine Editorial Refined (133–140)", "Polished Québec alpine, winter sun & trail studio editions on Noir 190 GSM Tees"),
                (range(141, 149), "batch7-navy-overview", "Batch 7 · Bleu Marin Crewneck Finalists (141–148)", "Refined executive-casual clean-back & heritage embroidery on Bleu Marin Ouaté"),
            ]
            for num_range, stem, title, sub in b7_tracks:
                track_items = [x for x in batch7_items if int(x[0]["num"]) in num_range]
                if track_items:
                    save_overview(
                        stem,
                        f"{title} ({len(track_items)} Concepts)",
                        sub,
                        track_items,
                        cols=2,
                        max_w=1600,
                    )

        approved_items = [
            x for x in duo_items
            if bool(x[0].get("approved", False)) or str(x[0]["num"]) == "65"
        ]
        if approved_items:
            save_overview(
                "approved-production-overview",
                f"Approved for Production ({len(approved_items)} Apparels · Options #65 & #152)",
                "C'est Beau Corpo 2026 — Locked Production Run (Oversized Noir Tee + Heavyweight Crewneck)",
                approved_items,
                cols=min(2, len(approved_items)),
                max_w=1600,
            )

    print("✓ Done! All vector PDFs, studio mockups, proof cards, manifest.json, and WebP previews built.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="Optional option numbers or slugs to rebuild")
    ap.add_argument("--batch", nargs="*", type=int, help="Optional batch number(s) to rebuild while reusing cached duo sheets for other batches")
    ap.add_argument("--qa", action="store_true", help="Only build proofs/primitives-qa.png")
    args = ap.parse_args()
    build_all(
        set(args.only) if args.only else None,
        qa_only=args.qa,
        batches=set(args.batch) if args.batch else None,
    )

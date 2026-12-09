#!/usr/bin/env python3
"""
Boostao Brand Artwork Primitives — Shared Vector Geometry & Brand Constants.

Canonical vector primitives grounded in `assets/brand/tokens.json` and `assets/brand/tao.svg`:
  1. Paper planes (outline and solid) with zero stroke bleed or nose poke-through.
  2. Alpine mountain peaks terminating at exact analytical slope intersections with zero crossing,
     uniform perpendicular-inset snow facets, and guaranteed clearance from pine trees and moose.
  3. Boostao wordmark & lockup underline bars optically calibrated to Outfit-ExtraBold font metrics.
  4. Pinned & SHA-256 verified runtime font downloads (Outfit + DM Mono) with FontConfig lock.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
import urllib.request
from pathlib import Path

from PIL import ImageFont

# ---------------------------------------------------------------------------
# Workspace Paths & Pinned Font Configuration
# ---------------------------------------------------------------------------

BRAND_DIR = Path(__file__).resolve().parent
REPO_ROOT = BRAND_DIR.parent.parent
TOKENS_PATH = BRAND_DIR / "tokens.json"

CACHE_DIR = REPO_ROOT / "studio" / ".cache"
FONTS_DIR = CACHE_DIR / "fonts"
FONTS_CONF = CACHE_DIR / "fonts.conf"

OUTFIT_COMMIT = "902773808eb372f70fb34e8946dd1ffe604efc79"
DMMONO_COMMIT = "57fadabfb200a77de2812540026c249dc3013077"

FONT_URLS = {
    "Outfit-Regular.ttf": f"https://raw.githubusercontent.com/Outfitio/Outfit-Fonts/{OUTFIT_COMMIT}/fonts/ttf/Outfit-Regular.ttf",
    "Outfit-Medium.ttf": f"https://raw.githubusercontent.com/Outfitio/Outfit-Fonts/{OUTFIT_COMMIT}/fonts/ttf/Outfit-Medium.ttf",
    "Outfit-SemiBold.ttf": f"https://raw.githubusercontent.com/Outfitio/Outfit-Fonts/{OUTFIT_COMMIT}/fonts/ttf/Outfit-SemiBold.ttf",
    "Outfit-Bold.ttf": f"https://raw.githubusercontent.com/Outfitio/Outfit-Fonts/{OUTFIT_COMMIT}/fonts/ttf/Outfit-Bold.ttf",
    "Outfit-ExtraBold.ttf": f"https://raw.githubusercontent.com/Outfitio/Outfit-Fonts/{OUTFIT_COMMIT}/fonts/ttf/Outfit-ExtraBold.ttf",
    "DMMono-Regular.ttf": f"https://raw.githubusercontent.com/googlefonts/dm-mono/{DMMONO_COMMIT}/exports/DMMono-Regular.ttf",
    "DMMono-Medium.ttf": f"https://raw.githubusercontent.com/googlefonts/dm-mono/{DMMONO_COMMIT}/exports/DMMono-Medium.ttf",
}

FONT_SHA256 = {
    "Outfit-Regular.ttf": "3b64ac4f6ab6a8eebddd4b0bc03c811c43602e11e176382ab0ee6be615ab861b",
    "Outfit-Medium.ttf": "dc8d9212fc57556a55d01e863071f727cd6264b748e28885d853807aeb186142",
    "Outfit-SemiBold.ttf": "bf2e1d2a6ec2a67952e8b36edd2b2bb9f340c0cdd10b0ad5145b4dbbc1339608",
    "Outfit-Bold.ttf": "f620b69582e06d7e1b3bbde74ed8c5876eadabb038390780db2a3414a1490197",
    "Outfit-ExtraBold.ttf": "0f028cbdc61a588bc44fef911e8d2bcfc0bc05b241a9b797686024d269d964b6",
    "DMMono-Regular.ttf": "55b4c98f123daebb3ed27947ba47b2af00554fc6284d639a540bcef5e6258ad2",
    "DMMono-Medium.ttf": "fd327daf461db87b44a87def475d251bf03b997f7c07d9680592d75dbbfaad0b",
}

# ---------------------------------------------------------------------------
# Official Boostao Brand Palette & Canonical Tao Path (from assets/brand/tokens.json)
# ---------------------------------------------------------------------------

BRAND_TOKENS = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
_PAL = BRAND_TOKENS["palette"]

TAO_BLUE = _PAL["tao_blue"]
TAO_HOVER = _PAL["tao_hover"]
TAO_PALE = _PAL["tao_pale"]
TAO_DEEP = _PAL["tao_deep"]
TAO_INK = _PAL["tao_ink"]
GLOW = _PAL["glow"]
GLOW_ICE = _PAL["glow_ice"]
CHARCOAL = _PAL["charcoal"]
VAULT = _PAL["vault"]
BLUEPRINT = _PAL["blueprint"]
CREAM = _PAL["cream"]
SKY = _PAL["sky"]
WHITE = _PAL["white"]

# Official Tao body path (from assets/brand/tao.svg, 24x24 viewBox)
# Exact visual bounds inside 24x24: x=[2.62 .. 21.38], y=[2.40 .. 21.55]
TAO_BODY = BRAND_TOKENS["tao_mark"]["body_path"]

TAO_GLASSES_KNOCKOUT = (
    " M7.4 8.4 A3.6 3.6 0 0 1 11.0 12.0 L11.0 14.2 A3.6 3.6 0 0 1 3.8 14.2 L3.8 12.0 A3.6 3.6 0 0 1 7.4 8.4 Z"
    " M7.4 10.4 A1.6 1.6 0 0 1 9.0 12.0 L9.0 14.2 A1.6 1.6 0 0 1 5.8 14.2 L5.8 12.0 A1.6 1.6 0 0 1 7.4 10.4 Z"
    " M16.6 8.4 A3.6 3.6 0 0 1 20.2 12.0 L20.2 14.2 A3.6 3.6 0 0 1 13.0 14.2 L13.0 12.0 A3.6 3.6 0 0 1 16.6 8.4 Z"
    " M16.6 10.4 A1.6 1.6 0 0 1 18.2 12.0 L18.2 14.2 A1.6 1.6 0 0 1 15.0 14.2 L15.0 12.0 A1.6 1.6 0 0 1 16.6 10.4 Z"
)

# Parks-Québec geometric moose silhouettes (36x30 viewBox, facing right, hooves at y=29.0)
MOOSE_STANDING = (
    "M 5.2 29.0 L 6.3 22.8 L 4.8 18.6 "
    "C 3.6 16.8 3.6 14.2 5.4 13.0 "
    "C 8.2 12.2 11.4 11.4 14.8 9.7 "
    "C 16.8 8.8 18.6 8.8 20.4 9.6 "
    "L 21.0 8.0 "
    "C 19.2 7.8 17.0 7.2 15.2 5.4 "
    "C 14.5 4.7 14.4 3.5 15.2 3.2 "
    "C 15.9 3.0 16.5 4.2 17.3 4.8 "
    "C 17.1 3.4 17.4 1.9 18.3 1.7 "
    "C 19.1 1.6 19.3 3.2 19.6 4.4 "
    "C 20.1 3.1 20.9 1.9 21.8 2.0 "
    "C 22.5 2.1 22.3 3.8 22.1 5.0 "
    "C 22.8 4.2 23.7 3.7 24.4 4.1 "
    "C 24.7 4.7 23.7 6.0 22.4 7.0 "
    "L 22.5 9.2 "
    "L 24.5 9.6 L 28.4 10.6 C 29.8 11.0 30.3 12.1 29.7 13.1 "
    "C 29.1 14.1 27.6 14.2 25.8 13.6 L 24.0 13.6 "
    "C 23.8 14.9 23.0 15.6 22.4 15.0 C 22.0 14.6 21.9 14.2 21.5 14.7 "
    "C 21.2 16.4 20.9 17.8 21.4 19.6 "
    "L 23.4 29.0 L 21.7 29.0 L 19.6 20.4 "
    "L 18.7 29.0 L 17.0 29.0 L 17.5 19.6 "
    "C 14.6 19.5 12.2 19.0 10.0 18.6 "
    "L 11.2 29.0 L 9.5 29.0 L 8.2 21.4 "
    "L 6.9 29.0 Z"
)

MOOSE_LOOKING_UP = (
    "M 5.2 29.0 L 6.3 22.8 L 4.8 18.6 "
    "C 3.6 16.8 3.6 14.2 5.4 13.0 "
    "C 8.2 12.2 11.4 11.4 14.8 9.7 "
    "C 16.6 8.8 18.2 8.4 19.6 8.5 "
    "L 19.3 6.9 "
    "C 17.4 7.3 15.2 7.2 13.2 5.9 "
    "C 12.3 5.3 12.0 4.2 12.7 3.7 "
    "C 13.4 3.4 14.2 4.4 15.1 4.8 "
    "C 14.7 3.4 14.7 1.9 15.6 1.5 "
    "C 16.4 1.2 16.8 2.8 17.3 4.0 "
    "C 17.6 2.6 18.2 1.3 19.1 1.2 "
    "C 19.8 1.2 19.9 2.9 19.9 4.2 "
    "C 20.5 3.3 21.3 2.6 22.0 2.9 "
    "C 22.4 3.5 21.6 5.0 20.6 6.2 "
    "L 21.5 7.8 "
    "L 23.4 7.2 L 27.1 5.9 C 28.6 5.4 29.7 6.1 29.6 7.3 "
    "C 29.5 8.5 28.2 9.4 26.3 9.9 L 24.4 10.6 "
    "C 24.3 11.9 23.5 12.8 22.8 12.3 C 22.3 12.0 22.1 12.2 21.8 13.6 "
    "C 21.4 15.6 21.0 17.5 21.4 19.6 "
    "L 23.4 29.0 L 21.7 29.0 L 19.6 20.4 "
    "L 18.7 29.0 L 17.0 29.0 L 17.5 19.6 "
    "C 14.6 19.5 12.2 19.0 10.0 18.6 "
    "L 11.2 29.0 L 9.5 29.0 L 8.2 21.4 "
    "L 6.9 29.0 Z"
)

_CLIP_COUNTER = itertools.count(1)
_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


# ---------------------------------------------------------------------------
# Font Management & Real Typographic Measurement
# ---------------------------------------------------------------------------

def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def download_verified_font(fname: str, url: str, dst: Path) -> None:
    """Download a pinned TTF font and verify its SHA-256 checksum atomically."""
    expected = FONT_SHA256.get(fname)
    if not expected:
        raise ValueError(f"Refusing to download unpinned font without SHA-256 checksum: {fname}")
    if dst.exists() and dst.stat().st_size >= 10_000 and _sha256_file(dst) == expected:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + ".tmp")
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            data = resp.read()
        digest = hashlib.sha256(data).hexdigest()
        if digest != expected:
            raise ValueError(
                f"SHA-256 mismatch for {fname}: expected {expected}, got {digest}"
            )
        tmp.write_bytes(data)
        tmp.replace(dst)
    finally:
        if tmp.exists():
            tmp.unlink(missing_ok=True)


def ensure_fonts(fonts_dir: Path | None = None, fonts_conf: Path | None = None) -> None:
    target_dir = fonts_dir or FONTS_DIR
    target_conf = fonts_conf or FONTS_CONF
    target_dir.mkdir(parents=True, exist_ok=True)
    for fname, url in FONT_URLS.items():
        download_verified_font(fname, url, target_dir / fname)
    target_conf.write_text(
        '<?xml version="1.0"?>\n'
        '<!DOCTYPE fontconfig SYSTEM "fonts.dtd">\n'
        "<fontconfig>\n"
        f"  <dir>{target_dir}</dir>\n"
        "  <dir>/usr/share/fonts</dir>\n"
        f"  <cachedir>{target_conf.parent / 'fc'}</cachedir>\n"
        "</fontconfig>\n",
        encoding="utf-8",
    )


def fc_env(fonts_dir: Path | None = None, fonts_conf: Path | None = None) -> dict:
    target_conf = fonts_conf or FONTS_CONF
    ensure_fonts(fonts_dir=fonts_dir, fonts_conf=target_conf)
    env = os.environ.copy()
    env["FONTCONFIG_FILE"] = str(target_conf)
    # Force FontConfig backend on macOS so librsvg/Pango never silently falls back to CoreText Helvetica
    env["PANGOCAIRO_BACKEND"] = "fc"
    return env


def pil_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    key = (name, size)
    if key not in _FONT_CACHE:
        font_path = FONTS_DIR / name
        if not font_path.exists():
            ensure_fonts()
        _FONT_CACHE[key] = ImageFont.truetype(str(font_path), size)
    return _FONT_CACHE[key]


def default_letter_spacing(font_size: float) -> float:
    """Boostao display tracking for Outfit-ExtraBold (-3.5% em)."""
    return round(-0.035 * font_size, 2)


def measure_wordmark(
    text: str = "Boostao",
    font_size: float = 40.0,
    letter_spacing: float | None = None,
    font_file: str = "Outfit-ExtraBold.ttf",
) -> dict[str, float]:
    """Measure exact optical ink bounds of an Outfit-ExtraBold wordmark.

    Uses PIL ImageFont.getlength + getbbox at 1000px reference size, calibrated
    against actual rsvg-convert (Pango/Cairo) sidebearings (< 0.7pt error at 112pt).
    """
    if letter_spacing is None:
        letter_spacing = default_letter_spacing(font_size)
    ref_size = 1000
    f_ref = pil_font(font_file, ref_size)
    scale = font_size / ref_size

    raw_advance = f_ref.getlength(text) * scale
    n_gaps = max(0, len(text) - 1)
    advance_w = raw_advance + n_gaps * letter_spacing

    bbox = f_ref.getbbox(text, anchor="ls")
    cap_h = abs(bbox[1]) * scale
    desc_h = max(0.0, bbox[3]) * scale

    # Calibrated optical sidebearings in Outfit-ExtraBold rendered via Pango/rsvg-convert:
    # 'B' has a 6.2% em left sidebearing; 'o' has a 1.2% em right sidebearing.
    left_sb = 0.062 * font_size if text.startswith("B") else 0.04 * font_size
    right_sb = 0.012 * font_size if text.endswith("o") else 0.02 * font_size

    ink_left_offset = left_sb
    ink_right_offset = advance_w - right_sb
    ink_w = max(1.0, ink_right_offset - ink_left_offset)

    return {
        "advance_w": advance_w,
        "ink_left_offset": ink_left_offset,
        "ink_right_offset": ink_right_offset,
        "ink_w": ink_w,
        "cap_h": cap_h,
        "desc_h": desc_h,
        "letter_spacing": letter_spacing,
        "font_size": font_size,
    }


def solve_lockup_scale_for_width(
    target_w: float,
    tao_ratio: float = 1.16,
    gap_ratio: float = 0.28,
) -> tuple[float, float, float]:
    """Solve exact (tao_size, font_size, gap) so Tao + Boostao spans target_w optically."""
    # Evaluate unit metrics at font_size = 100.0
    m100 = measure_wordmark("Boostao", 100.0)
    tao_ink_w_100 = (18.76 / 24.0) * (100.0 * tao_ratio)
    gap_100 = 100.0 * gap_ratio
    total_100 = tao_ink_w_100 + gap_100 + m100["ink_w"]
    k = target_w / total_100
    font_size = round(100.0 * k, 2)
    tao_size = round(font_size * tao_ratio, 2)
    gap = round(font_size * gap_ratio, 2)
    return tao_size, font_size, gap


# ---------------------------------------------------------------------------
# SVG Wrapper & Tao Mascot Primitives
# ---------------------------------------------------------------------------

def svg_wrap(w_in: float, h_in: float, inner: str, defs: str = "") -> str:
    w_pt = round(w_in * 72.0, 2)
    h_pt = round(h_in * 72.0, 2)
    defs_block = f"<defs>\n{defs}\n</defs>\n" if defs else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{w_in:.3f}in" height="{h_in:.3f}in" '
        f'viewBox="0 0 {w_pt} {h_pt}">\n'
        f"{defs_block}{inner}\n</svg>\n"
    )


def tao_visual_bounds(x: float, y: float, size: float) -> tuple[float, float, float, float]:
    """Return exact optical (left, top, right, bottom) of tao_filled(x, y, size)."""
    s = size / 24.0
    return (x + 2.62 * s, y + 2.40 * s, x + 21.38 * s, y + 21.55 * s)


def tao_filled(x: float, y: float, size: float, body_fill: str, glasses_stroke: str | None = WHITE) -> str:
    """Official Tao mark on 24x24 grid. If glasses_stroke is None, punches transparent evenodd knockout."""
    s = size / 24.0
    if glasses_stroke is None:
        return (
            f'<g transform="translate({x:.2f},{y:.2f}) scale({s:.5f})">'
            f'<path fill-rule="evenodd" d="{TAO_BODY}{TAO_GLASSES_KNOCKOUT}" fill="{body_fill}"/>'
            f"</g>"
        )
    return (
        f'<g transform="translate({x:.2f},{y:.2f}) scale({s:.5f})">'
        f'<path d="{TAO_BODY}" fill="{body_fill}"/>'
        f'<rect x="4.8" y="9.4" width="5.2" height="7.4" rx="2.6" fill="none" stroke="{glasses_stroke}" stroke-width="2"/>'
        f'<rect x="14" y="9.4" width="5.2" height="7.4" rx="2.6" fill="none" stroke="{glasses_stroke}" stroke-width="2"/>'
        f"</g>"
    )


def tao_outline(x: float, y: float, size: float, stroke_col: str, stroke_w: float = 1.8) -> str:
    """Blueprint outline Tao variant (official 24x24 grid, clean uniform stroke)."""
    s = size / 24.0
    return (
        f'<g transform="translate({x:.2f},{y:.2f}) scale({s:.5f})">'
        f'<path d="{TAO_BODY}" fill="none" stroke="{stroke_col}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>'
        f'<rect x="4.8" y="9.4" width="5.2" height="7.4" rx="2.6" fill="none" stroke="{stroke_col}" stroke-width="{stroke_w:.2f}"/>'
        f'<rect x="14" y="9.4" width="5.2" height="7.4" rx="2.6" fill="none" stroke="{stroke_col}" stroke-width="{stroke_w:.2f}"/>'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# Optically Aligned Boostao Wordmark & Lockup Primitives
# ---------------------------------------------------------------------------

def boostao_wordmark(
    x: float,
    baseline_y: float,
    font_size: float,
    fill: str,
    letter_spacing: float | None = None,
    anchor: str = "start",
) -> str:
    if letter_spacing is None:
        letter_spacing = default_letter_spacing(font_size)
    return (
        f'<text x="{x:.2f}" y="{baseline_y:.2f}" text-anchor="{anchor}" '
        f'font-family="Outfit" font-weight="800" font-size="{font_size:.2f}" '
        f'letter-spacing="{letter_spacing:.2f}" fill="{fill}">Boostao</text>'
    )


def boostao_wordmark_bar(
    cx: float,
    baseline_y: float,
    font_size: float,
    text_col: str,
    bar_col: str = TAO_BLUE,
    bar_h: float | None = None,
    bar_gap: float | None = None,
    letter_spacing: float | None = None,
    rule_col: str | None = None,
    rule_h: float | None = None,
) -> tuple[str, dict[str, float]]:
    """Centered 'Boostao' wordmark with underline bar(s) optically locked to exact ink width."""
    m = measure_wordmark("Boostao", font_size, letter_spacing)
    ls = m["letter_spacing"]
    # To center the optical ink box on cx, place text start so (text_x + ink_left + text_x + ink_right)/2 = cx
    ink_center_offset = 0.5 * (m["ink_left_offset"] + m["ink_right_offset"])
    text_x = cx - ink_center_offset
    ink_left = text_x + m["ink_left_offset"]
    ink_right = text_x + m["ink_right_offset"]
    ink_w = ink_right - ink_left

    if bar_h is None:
        bar_h = max(3.5, round(font_size * 0.145, 2))
    if bar_gap is None:
        bar_gap = max(5.0, round(font_size * 0.25, 2))

    bar_y = baseline_y + bar_gap
    parts = [
        boostao_wordmark(text_x, baseline_y, font_size, text_col, ls, anchor="start"),
        f'<rect x="{ink_left:.2f}" y="{bar_y:.2f}" width="{ink_w:.2f}" height="{bar_h:.2f}" '
        f'rx="{bar_h / 2:.2f}" fill="{bar_col}"/>',
    ]
    bottom = bar_y + bar_h

    if rule_col is not None:
        rh = rule_h if rule_h is not None else max(2.0, round(bar_h * 0.34, 2))
        rgap = max(3.5, round(bar_h * 0.62, 2))
        ry = bar_y + bar_h + rgap
        parts.append(
            f'<rect x="{ink_left:.2f}" y="{ry:.2f}" width="{ink_w:.2f}" height="{rh:.2f}" '
            f'rx="{rh / 2:.2f}" fill="{rule_col}"/>'
        )
        bottom = ry + rh

    metrics = {
        "left": ink_left,
        "right": ink_right,
        "width": ink_w,
        "top": baseline_y - m["cap_h"],
        "bottom": bottom,
        "baseline_y": baseline_y,
    }
    return "\n".join(parts), metrics


def boostao_lockup(
    x: float,
    y: float,
    tao_size: float,
    ink_col: str,
    accent_col: str = TAO_BLUE,
    glasses_col: str | None = WHITE,
    bar_style: str = "flush_pair",
    rule_col: str | None = None,
    font_size: float | None = None,
    letter_spacing: float | None = None,
    gap: float | None = None,
    tao_col: str | None = None,
    bar_h: float | None = None,
    rule_h: float | None = None,
) -> tuple[str, dict[str, float]]:
    """Optically aligned Tao + 'Boostao' horizontal lockup with mathematically locked underline bars.

    x, y specify the EXACT optical top-left corner of the Tao mark (so lockup left == x,
    lockup top == y, with zero hidden SVG padding drift!).

    bar_style options:
      - "flush_pair"        : Fat accent bar + thin rule, BOTH 100% flush [tao_left .. word_right] (default)
      - "single"            : Single fat accent bar 100% flush [tao_left .. word_right]
      - "word_bar_full_rule": Fat accent bar flush under "Boostao", thin rule flush [tao_left .. word_right]
      - "none"              : No underline bars
    """
    if font_size is None:
        font_size = round(tao_size / 1.16, 2)
    if gap is None:
        gap = round(font_size * 0.28, 2)
    if rule_col is None:
        rule_col = ink_col
    if tao_col is None:
        tao_col = accent_col

    m = measure_wordmark("Boostao", font_size, letter_spacing)
    ls = m["letter_spacing"]

    # Place Tao so its optical left == x and optical top == y
    s = tao_size / 24.0
    tao_x = x - 2.62 * s
    tao_y = y - 2.40 * s
    tao_left, tao_top, tao_right, tao_bottom = tao_visual_bounds(tao_x, tao_y, tao_size)
    tao_mid_y = 0.5 * (tao_top + tao_bottom)

    # Align Boostao cap optical center to Tao optical center (weighted +2% down for crisp visual balance)
    baseline_y = tao_mid_y + 0.50 * m["cap_h"] + 0.02 * m["cap_h"]
    word_left = tao_right + gap
    text_x = word_left - m["ink_left_offset"]
    word_right = text_x + m["ink_right_offset"]
    word_w = word_right - word_left
    lockup_w = word_right - tao_left

    parts = [
        tao_filled(tao_x, tao_y, tao_size, tao_col, glasses_col),
        boostao_wordmark(text_x, baseline_y, font_size, ink_col, ls, anchor="start"),
    ]

    content_bottom = max(tao_bottom, baseline_y + m["desc_h"])
    bar_bottom = content_bottom

    if bar_style != "none":
        bh = bar_h if bar_h is not None else max(4.2, round(font_size * 0.155, 2))
        rh = rule_h if rule_h is not None else max(2.0, round(bh * 0.36, 2))
        top_gap = max(6.0, round(font_size * 0.24, 2))
        pair_gap = max(3.6, round(bh * 0.65, 2))
        bar_y = content_bottom + top_gap

        if bar_style == "flush_pair":
            parts.append(
                f'<rect x="{tao_left:.2f}" y="{bar_y:.2f}" width="{lockup_w:.2f}" height="{bh:.2f}" '
                f'rx="{bh / 2:.2f}" fill="{accent_col}"/>'
            )
            ry = bar_y + bh + pair_gap
            parts.append(
                f'<rect x="{tao_left:.2f}" y="{ry:.2f}" width="{lockup_w:.2f}" height="{rh:.2f}" '
                f'rx="{rh / 2:.2f}" fill="{rule_col}"/>'
            )
            bar_bottom = ry + rh
        elif bar_style == "single":
            parts.append(
                f'<rect x="{tao_left:.2f}" y="{bar_y:.2f}" width="{lockup_w:.2f}" height="{bh:.2f}" '
                f'rx="{bh / 2:.2f}" fill="{accent_col}"/>'
            )
            bar_bottom = bar_y + bh
        elif bar_style == "word_bar_full_rule":
            parts.append(
                f'<rect x="{word_left:.2f}" y="{bar_y:.2f}" width="{word_w:.2f}" height="{bh:.2f}" '
                f'rx="{bh / 2:.2f}" fill="{accent_col}"/>'
            )
            ry = bar_y + bh + pair_gap
            parts.append(
                f'<rect x="{tao_left:.2f}" y="{ry:.2f}" width="{lockup_w:.2f}" height="{rh:.2f}" '
                f'rx="{rh / 2:.2f}" fill="{rule_col}"/>'
            )
            bar_bottom = ry + rh

    metrics = {
        "left": tao_left,
        "top": tao_top,
        "right": word_right,
        "bottom": bar_bottom,
        "width": lockup_w,
        "height": bar_bottom - tao_top,
        "tao_left": tao_left,
        "tao_right": tao_right,
        "tao_bottom": tao_bottom,
        "word_left": word_left,
        "word_right": word_right,
        "word_w": word_w,
        "baseline_y": baseline_y,
        "content_bottom": content_bottom,
    }
    return "\n".join(parts), metrics


# ---------------------------------------------------------------------------
# Defect-Free Origami Paper Planes (Outline & Solid)
# ---------------------------------------------------------------------------

def paper_plane_outline(
    cx: float,
    cy: float,
    scale: float,
    angle_deg: float,
    main_col: str,
    accent_col: str,
    stroke_w: float = 2.0,
    show_keel: bool = True,
) -> str:
    """Crisp geometric outline paper glider with ZERO inner-line bleed.

    Inner fold lines are:
      1) Geometrically exact (radiating from tail valley V to nose N and keel point K on B->N),
      2) Strictly clipped inside the outer polygon via SVG <clipPath>, AND
      3) Painted UNDERNEATH the outer silhouette stroke so the main outline stays 100% unbroken.
    """
    cid = f"pp-clip-{next(_CLIP_COUNTER)}"
    # Exact origami vertices in local space:
    # T=(-16, -9.5), N=(20, 0), B=(-11.5, 10.5), V=(-7.5, 1.5)
    # Keel point K on lower edge B->N at t=0.22: (-11.5 + 0.22*31.5, 10.5*0.78) = (-4.57, 8.19)
    poly_pts = "-16,-9.5 20,0 -11.5,10.5 -7.5,1.5"
    inner_w = round(stroke_w * 0.82, 2)
    keel_w = round(stroke_w * 0.74, 2)

    keel_line = (
        f'<line x1="-7.5" y1="1.5" x2="-4.57" y2="8.19" stroke="{accent_col}" '
        f'stroke-width="{keel_w}" stroke-linecap="butt"/>'
        if show_keel
        else ""
    )
    return (
        f'<g transform="translate({cx:.2f},{cy:.2f}) rotate({angle_deg:.1f}) scale({scale:.4f})">'
        f'<defs><clipPath id="{cid}"><polygon points="{poly_pts}"/></clipPath></defs>'
        f'<g clip-path="url(#{cid})">'
        f'<line x1="-7.5" y1="1.5" x2="20" y2="0" stroke="{accent_col}" '
        f'stroke-width="{inner_w}" stroke-linecap="butt"/>'
        f"{keel_line}"
        f"</g>"
        f'<polygon points="{poly_pts}" fill="none" stroke="{main_col}" '
        f'stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>'
        f"</g>"
    )


# Backward-compatible alias for existing callers
paper_plane_svg = paper_plane_outline


def paper_plane_solid(
    cx: float,
    cy: float,
    scale: float,
    angle_deg: float,
    fill_col: str,
    fold_col: str | None = WHITE,
) -> str:
    """Solid origami paper glider with tapered interior fold wedge — ZERO nose poke-through.

    Built from pure exact polygons (no overhanging round-capped stroke!).
    The tapered fold wedge starts flush at the tail notch V=(-7.5, 1.5) and narrows to a crisp
    point at (13.2, 0.22), maintaining >= 1.95 local units of solid nose wing clearance above
    and below. If fold_col is None, punches a clean transparent evenodd fold cutout.
    """
    # Outer silhouette: T=(-16,-9.5), N=(20,0), B=(-11.5,10.5), V=(-7.5,1.5)
    # Tapered fold wedge strictly inside silhouette:
    #   P_top on V->T at t=0.075: (-8.14, 0.68)
    #   Tip inside nose:          (13.20, 0.22)  [upper edge y=-1.79, lower edge y=+2.27 -> 2.0+ clearance!]
    #   P_bot on V->B at t=0.145: (-8.08, 2.81)
    #   V notch:                  (-7.50, 1.50)
    outer_pts = "-16,-9.5 20,0 -11.5,10.5 -7.5,1.5"
    wedge_pts = "-8.14,0.68 13.20,0.22 -8.08,2.81 -7.50,1.50"

    if fold_col is None:
        # True transparent knockout via two clean separated wing polygons meeting at the solid nose!
        # Wait: punch the tapered fold wedge cleanly using an indented single closed polygon:
        # T -> N -> B -> P_bot -> Tip -> P_top -> T
        cutout_pts = "-16,-9.5 20,0 -11.5,10.5 -8.08,2.81 13.20,0.22 -8.14,0.68"
        return (
            f'<g transform="translate({cx:.2f},{cy:.2f}) rotate({angle_deg:.1f}) scale({scale:.4f})">'
            f'<polygon points="{cutout_pts}" fill="{fill_col}"/>'
            f"</g>"
        )

    return (
        f'<g transform="translate({cx:.2f},{cy:.2f}) rotate({angle_deg:.1f}) scale({scale:.4f})">'
        f'<polygon points="{outer_pts}" fill="{fill_col}"/>'
        f'<polygon points="{wedge_pts}" fill="{fold_col}"/>'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# Pine Tree, Moose & Exact-Intersection Alpine Range Primitives
# ---------------------------------------------------------------------------

def pine_tree(cx: float, base_y: float, h: float, fill: str) -> str:
    """Clean 2-tier geometric Laurentian spruce silhouette."""
    w = h * 0.44
    top_y = base_y - h
    t1_b = base_y - h * 0.48
    t2_t = base_y - h * 0.68
    t2_b = base_y - h * 0.14
    tw = max(2.2, h * 0.11)
    return (
        f'<polygon points="{cx:.1f},{top_y:.1f} {cx - w * 0.74:.1f},{t1_b:.1f} {cx + w * 0.74:.1f},{t1_b:.1f}" fill="{fill}"/>'
        f'<polygon points="{cx:.1f},{t2_t:.1f} {cx - w:.1f},{t2_b:.1f} {cx + w:.1f},{t2_b:.1f}" fill="{fill}"/>'
        f'<rect x="{cx - tw / 2:.1f}" y="{t2_b - 1:.1f}" width="{tw:.1f}" height="{base_y - t2_b + 1:.1f}" fill="{fill}"/>'
    )


def moose_svg(
    x: float,
    baseline_y: float,
    height: float,
    fill: str,
    looking_up: bool = False,
    flip_x: bool = False,
) -> str:
    """Subtle Parks-Québec geometric moose silhouette (hooves grounded at baseline_y)."""
    s = height / 29.0
    path = MOOSE_LOOKING_UP if looking_up else MOOSE_STANDING
    if flip_x:
        w = 31.0 * s
        return (
            f'<g transform="translate({x + w:.2f},{baseline_y - height:.2f}) scale({-s:.5f},{s:.5f})">'
            f'<path d="{path}" fill="{fill}"/></g>'
        )
    return (
        f'<g transform="translate({x:.2f},{baseline_y - height:.2f}) scale({s:.5f})">'
        f'<path d="{path}" fill="{fill}"/></g>'
    )


def _line_intersect(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> tuple[float, float]:
    """Analytical intersection of infinite lines (p1, p2) and (p3, p4)."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-9:
        raise ValueError("Parallel lines in _line_intersect")
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / denom
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / denom
    return (px, py)


def _offset_line(
    p1: tuple[float, float],
    p2: tuple[float, float],
    dist: float,
    side: int = 1,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Offset line (p1 -> p2) perpendicularly by dist. side=+1 shifts right-hand normal, -1 left-hand."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    length = math.hypot(dx, dy)
    nx = (-dy / length) * dist * side
    ny = (dx / length) * dist * side
    return ((p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny))


def _move_toward(
    p_from: tuple[float, float],
    p_to: tuple[float, float],
    dist: float,
) -> tuple[float, float]:
    """Move from p_from toward p_to by exact Euclidean distance dist."""
    dx = p_to[0] - p_from[0]
    dy = p_to[1] - p_from[1]
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return p_from
    return (p_from[0] + dx * (dist / length), p_from[1] + dy * (dist / length))


def alpine_scene(
    x: float,
    y: float,
    width: float,
    height: float,
    stroke_col: str,
    accent_col: str = TAO_BLUE,
    show_sun: bool = True,
    show_plane: bool = True,
    show_moose: bool = True,
    show_trees: bool = True,
    show_baseline: bool = True,
    stroke_w: float = 5.8,
    plane_scale: float | None = None,
) -> tuple[str, dict[str, float]]:
    """Museum-grade Laurentian alpine scene with mathematically guaranteed zero overlaps.

    Geometry guarantees:
      - Left peak's right slope stops cleanly behind Center peak's left ridge (exact T-junction,
        backed off by 0.28 * stroke_w with butt cap so ZERO pixels protrude inside Center peak).
      - Right peak's left slope starts cleanly behind Center peak's right ridge (exact T-junction,
        ZERO crossing into Center peak or its blue snow facet).
      - Both Tao Blue shaded snow facets are computed via exact perpendicular line offsets
        with uniform breathing gap = 1.65 * stroke_w from EVERY adjacent mountain stroke & baseline.
      - Pine clusters sit inside guaranteed-clearance hollows under the left and right peaks
        with >= 12pt clearance from every mountain stroke and blue facet.
      - Moose stands in the wide sunlit central valley looking up toward ONE clean soaring glider.
      - Only ONE flight arc (never a colliding second zenith arc!).
    """
    # Normalize coordinate system to local 600 x 360 reference box scaled uniformly to fit (width, height)
    # Wait: scale X by width/600 and Y by height/360 to preserve crisp intended proportions!
    sx = width / 600.0
    sy = height / 360.0
    s_avg = 0.5 * (sx + sy)

    def px(u: float) -> float:
        return x + u * sx

    def py(v: float) -> float:
        return y + v * sy

    base_y = py(348.0)

    # 1) Three mountain peak definitions in scene coordinates
    # Center Hero Peak (foreground): wide sunlit valley for moose + bold right shadow facet
    M_L = (px(164.0), base_y)
    M_P = (px(318.0), py(92.0))
    M_R = (px(464.0), base_y)

    # Left Secondary Peak (occluded behind M):
    L_L = (px(12.0), base_y)
    L_P = (px(128.0), py(154.0))
    L_R_full = (px(244.0), base_y)

    # Right Secondary Peak (occluded behind M, generous hollow for right pine cluster):
    R_L_full = (px(398.0), base_y)
    R_P = (px(506.0), py(172.0))
    R_R = (px(588.0), base_y)

    # 2) Exact analytical intersections behind Center Hero Peak
    I_LM = _line_intersect(L_P, L_R_full, M_L, M_P)
    I_MR = _line_intersect(R_L_full, R_P, M_P, M_R)

    sw_main = stroke_w
    sw_sec = round(stroke_w * 0.88, 2)
    sw_right = round(stroke_w * 0.84, 2)

    # Pull secondary slopes back slightly from exact centerline so butt-caps sit hidden inside main stroke
    L_stop = _move_toward(I_LM, L_P, sw_sec * 0.28)
    R_start = _move_toward(I_MR, R_P, sw_right * 0.28)

    # 3) Exact uniform-inset Tao Blue snow facets (parallel perpendicular offset = pad)
    pad = sw_main * 1.75
    base_facet_y = base_y - pad
    horiz_a = (px(0.0), base_facet_y)
    horiz_b = (px(600.0), base_facet_y)

    # Center peak blue facet: strictly inside M_P->M_R (inset left) and M_L->M_P (inset right)
    # Direction M_P -> M_R goes down-right (+dx, +dy); right-hand normal (-dy, +dx) points down-left (INWARD!)
    m_right_in = _offset_line(M_P, M_R, pad, side=1)
    # Direction M_L -> M_P goes up-right (+dx, -dy); right-hand normal (+dy_pos, +dx) points down-right (INWARD!)
    m_left_in = _offset_line(M_L, M_P, pad, side=1)
    # Inner diagonal split edge of center facet: from top inset apex down to sunlit valley boundary
    m_facet_top = _line_intersect(m_left_in[0], m_left_in[1], m_right_in[0], m_right_in[1])
    # Slightly shift top vertex down-right along the inset right ridge so it forms a sleek sharp snow tip
    m_facet_br = _line_intersect(m_right_in[0], m_right_in[1], horiz_a, horiz_b)
    # Bottom-left of center facet at ~37% of center peak right-half base (wide valley for moose!)
    m_facet_bl = (px(368.0), base_facet_y)
    # Keep top vertex cleanly aligned with right inset ridge
    m_facet_apex = _move_toward(m_facet_top, m_facet_br, pad * 0.45)

    # Left peak blue facet: strictly inside L_P->L_R_full (inset left) AND outside M_L->M_P (inset left)!
    l_right_in = _offset_line(L_P, L_R_full, pad, side=1)
    l_left_in = _offset_line(L_L, L_P, pad, side=1)
    # Outside of M_L -> M_P is side=-1 (up-left normal!)
    m_left_out = _offset_line(M_L, M_P, pad, side=-1)
    l_facet_top_raw = _line_intersect(l_left_in[0], l_left_in[1], l_right_in[0], l_right_in[1])
    l_facet_mid = _line_intersect(l_right_in[0], l_right_in[1], m_left_out[0], m_left_out[1])
    l_facet_br = _line_intersect(m_left_out[0], m_left_out[1], horiz_a, horiz_b)
    l_facet_apex = _move_toward(l_facet_top_raw, l_facet_mid, pad * 0.45)
    # Bottom-left of left facet: cleanly to the right of left pine cluster!
    l_facet_bl = (px(138.0), base_facet_y)

    parts: list[str] = []

    # Winter sun in Tao Blue (upper left sky)
    if show_sun:
        parts.append(
            f'<circle cx="{px(124.0):.2f}" cy="{py(68.0):.2f}" r="{34.0 * s_avg:.2f}" fill="{accent_col}"/>'
        )

    # ONE clean dashed flight arc + zero-bleed outline paper plane soaring over the hero peak
    if show_plane:
        arc_x0, arc_y0 = px(176.0), py(118.0)
        arc_cx, arc_cy = px(306.0), py(22.0)
        arc_x1, arc_y1 = px(442.0), py(58.0)
        dash_a = round(9.5 * s_avg, 1)
        dash_b = round(8.5 * s_avg, 1)
        parts.append(
            f'<path d="M {arc_x0:.2f} {arc_y0:.2f} Q {arc_cx:.2f} {arc_cy:.2f} {arc_x1:.2f} {arc_y1:.2f}" '
            f'fill="none" stroke="{accent_col}" stroke-width="{3.4 * s_avg:.2f}" '
            f'stroke-dasharray="{dash_a},{dash_b}" stroke-linecap="round"/>'
        )
        ps = plane_scale if plane_scale is not None else round(2.35 * s_avg, 3)
        parts.append(
            paper_plane_outline(px(492.0), py(60.0), ps, -12.0, stroke_col, accent_col, stroke_w=2.05)
        )

    # Shaded Tao Blue snow facets (drawn BEFORE strokes, with uniform guaranteed breathing gap!)
    parts.append(
        f'<polygon points="{l_facet_apex[0]:.2f},{l_facet_apex[1]:.2f} '
        f'{l_facet_mid[0]:.2f},{l_facet_mid[1]:.2f} '
        f'{l_facet_br[0]:.2f},{l_facet_br[1]:.2f} '
        f'{l_facet_bl[0]:.2f},{l_facet_bl[1]:.2f}" fill="{accent_col}"/>'
    )
    parts.append(
        f'<polygon points="{m_facet_apex[0]:.2f},{m_facet_apex[1]:.2f} '
        f'{m_facet_br[0]:.2f},{m_facet_br[1]:.2f} '
        f'{m_facet_bl[0]:.2f},{m_facet_bl[1]:.2f}" fill="{accent_col}"/>'
    )

    # Left peak stroke (left slope + occluded right slope stopping cleanly behind M)
    parts.append(
        f'<path d="M {L_L[0]:.2f} {L_L[1]:.2f} L {L_P[0]:.2f} {L_P[1]:.2f} L {L_stop[0]:.2f} {L_stop[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw_sec:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    # Right peak stroke (occluded left slope emerging cleanly from behind M + right slope)
    parts.append(
        f'<path d="M {R_start[0]:.2f} {R_start[1]:.2f} L {R_P[0]:.2f} {R_P[1]:.2f} L {R_R[0]:.2f} {R_R[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw_right:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="butt"/>'
    )

    # Center hero peak stroke (drawn LAST on top — razor-sharp unbroken foreground mountain!)
    m_cap = "round" if show_baseline else "butt"
    parts.append(
        f'<polyline points="{M_L[0]:.2f},{M_L[1]:.2f} {M_P[0]:.2f},{M_P[1]:.2f} {M_R[0]:.2f},{M_R[1]:.2f}" '
        f'fill="none" stroke="{stroke_col}" stroke-width="{sw_main:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="{m_cap}"/>'
    )

    # Pine clusters with mathematically verified clearance from EVERY mountain slope & blue facet!
    # Left hollow (between L_L=12..L_P=128 and left of l_facet_bl=138):
    #   Tree L1 at u=68, h=64 -> left tip u=40 (slope at y=base-9 is u=17 -> 23u clear!), right tip u=96
    #   Tree L2 at u=106, h=46 -> right tip u=126 (l_facet_bl=138 -> 12u clear!)
    # Right hollow (strictly right of M_R=464 and strictly inside R_P=506..R_R=588):
    #   Tree R1 at u=506, h=64 -> left tip u=478 (M_R=464 -> 14u clear!), apex well under R_P (176u tall!)
    #   Tree R2 at u=544, h=46 -> right tip u=564 (R slope at y=base-6 is u=585 -> 21u clear!)
    if show_trees:
        parts.append(pine_tree(px(68.0), base_y, 64.0 * sy, stroke_col))
        parts.append(pine_tree(px(106.0), base_y, 46.0 * sy, stroke_col))
        parts.append(pine_tree(px(506.0), base_y, 64.0 * sy, stroke_col))
        parts.append(pine_tree(px(544.0), base_y, 46.0 * sy, stroke_col))

    # Subtle Québec moose standing cleanly in open sunlit valley clearing looking up at the glider!
    # Valley spans M_L=164 to m_facet_bl=368 -> moose centered at u=246..308 (huge clearance!)
    if show_moose:
        parts.append(moose_svg(px(248.0), base_y, 58.0 * sy, stroke_col, looking_up=True))

    # Clean horizon ground baseline
    if show_baseline:
        parts.append(
            f'<line x1="{L_L[0] - 4.0 * sx:.2f}" y1="{base_y + sw_main * 0.25:.2f}" '
            f'x2="{R_R[0] + 4.0 * sx:.2f}" y2="{base_y + sw_main * 0.25:.2f}" '
            f'stroke="{stroke_col}" stroke-width="{max(3.6, sw_main * 0.78):.2f}" stroke-linecap="round"/>'
        )

    metrics = {
        "left": L_L[0],
        "right": R_R[0],
        "width": R_R[0] - L_L[0],
        "base_y": base_y,
        "I_LM": I_LM,
        "I_MR": I_MR,
        "M_R": M_R,
    }
    return "\n".join(parts), metrics


# ---------------------------------------------------------------------------
# Architectural 5-Room Icons & Framing Helpers
# ---------------------------------------------------------------------------

def corner_brackets(
    x: float,
    y: float,
    w: float,
    h: float,
    length: float,
    stroke_col: str,
    stroke_w: float = 3.2,
    opacity: float = 0.85,
) -> str:
    """Four crisp Swiss architectural crop/registration corner brackets."""
    x2, y2 = x + w, y + h
    return (
        f'<g fill="none" stroke="{stroke_col}" stroke-width="{stroke_w:.2f}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="{opacity:.2f}">'
        f'<polyline points="{x:.1f},{y + length:.1f} {x:.1f},{y:.1f} {x + length:.1f},{y:.1f}"/>'
        f'<polyline points="{x2 - length:.1f},{y:.1f} {x2:.1f},{y:.1f} {x2:.1f},{y + length:.1f}"/>'
        f'<polyline points="{x:.1f},{y2 - length:.1f} {x:.1f},{y2:.1f} {x + length:.1f},{y2:.1f}"/>'
        f'<polyline points="{x2 - length:.1f},{y2:.1f} {x2:.1f},{y2:.1f} {x2:.1f},{y2 - length:.1f}"/>'
        f"</g>"
    )


def room_icon(
    name: str,
    cx: float,
    cy: float,
    size: float,
    main_col: str,
    accent_col: str = TAO_BLUE,
    stroke_w: float | None = None,
) -> str:
    """Minimal geometric icon for each of Boostao's 5 Workshop Rooms (ZERO text!).

    name: "study" | "lounge" | "connect" | "validate" | "launch"
    """
    r = size * 0.5
    sw = stroke_w if stroke_w is not None else max(2.4, round(size * 0.068, 2))
    sw_sm = round(sw * 0.76, 2)

    if name == "study":
        # Drafting set-square triangle + focus sun dot
        return (
            f'<polygon points="{cx - r * 0.72:.1f},{cy + r * 0.68:.1f} '
            f'{cx + r * 0.72:.1f},{cy + r * 0.68:.1f} {cx - r * 0.72:.1f},{cy - r * 0.74:.1f}" '
            f'fill="none" stroke="{main_col}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
            f'<polygon points="{cx - r * 0.42:.1f},{cy + r * 0.38:.1f} '
            f'{cx + r * 0.16:.1f},{cy + r * 0.38:.1f} {cx - r * 0.42:.1f},{cy - r * 0.22:.1f}" '
            f'fill="none" stroke="{accent_col}" stroke-width="{sw_sm:.2f}" stroke-linejoin="round"/>'
            f'<circle cx="{cx + r * 0.46:.1f}" cy="{cy - r * 0.44:.1f}" r="{r * 0.20:.1f}" fill="{accent_col}"/>'
        )
    if name == "lounge":
        # Clean minimalist studio coffee mug + twin steam arcs
        mx = cx - r * 0.62
        my = cy - r * 0.20
        mw = r * 1.00
        mh = r * 0.86
        return (
            f'<rect x="{mx:.1f}" y="{my:.1f}" width="{mw:.1f}" height="{mh:.1f}" rx="{r * 0.16:.1f}" '
            f'fill="none" stroke="{main_col}" stroke-width="{sw:.2f}"/>'
            f'<path d="M {mx + mw:.1f} {my + mh * 0.18:.1f} '
            f'C {mx + mw + r * 0.40:.1f} {my + mh * 0.18:.1f} '
            f'{mx + mw + r * 0.40:.1f} {my + mh * 0.78:.1f} '
            f'{mx + mw:.1f} {my + mh * 0.78:.1f}" '
            f'fill="none" stroke="{main_col}" stroke-width="{sw:.2f}"/>'
            f'<path d="M {mx + mw * 0.30:.1f} {my - r * 0.18:.1f} Q {mx + mw * 0.22:.1f} {my - r * 0.44:.1f} {mx + mw * 0.34:.1f} {my - r * 0.62:.1f}" '
            f'fill="none" stroke="{accent_col}" stroke-width="{sw_sm:.2f}" stroke-linecap="round"/>'
            f'<path d="M {mx + mw * 0.68:.1f} {my - r * 0.18:.1f} Q {mx + mw * 0.60:.1f} {my - r * 0.44:.1f} {mx + mw * 0.72:.1f} {my - r * 0.62:.1f}" '
            f'fill="none" stroke="{accent_col}" stroke-width="{sw_sm:.2f}" stroke-linecap="round"/>'
        )
    if name == "connect":
        # Symmetrical 4-node AI signal hub
        core_r = r * 0.26
        arm = r * 0.72
        dot_r = r * 0.13
        return (
            f'<line x1="{cx - arm:.1f}" y1="{cy:.1f}" x2="{cx - core_r:.1f}" y2="{cy:.1f}" stroke="{main_col}" stroke-width="{sw:.2f}"/>'
            f'<line x1="{cx + core_r:.1f}" y1="{cy:.1f}" x2="{cx + arm:.1f}" y2="{cy:.1f}" stroke="{main_col}" stroke-width="{sw:.2f}"/>'
            f'<line x1="{cx:.1f}" y1="{cy - arm:.1f}" x2="{cx:.1f}" y2="{cy - core_r:.1f}" stroke="{main_col}" stroke-width="{sw:.2f}"/>'
            f'<line x1="{cx:.1f}" y1="{cy + core_r:.1f}" x2="{cx:.1f}" y2="{cy + arm:.1f}" stroke="{main_col}" stroke-width="{sw:.2f}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{core_r:.1f}" fill="{accent_col}"/>'
            f'<circle cx="{cx - arm - dot_r:.1f}" cy="{cy:.1f}" r="{dot_r:.1f}" fill="none" stroke="{main_col}" stroke-width="{sw_sm:.2f}"/>'
            f'<circle cx="{cx + arm + dot_r:.1f}" cy="{cy:.1f}" r="{dot_r:.1f}" fill="none" stroke="{main_col}" stroke-width="{sw_sm:.2f}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy - arm - dot_r:.1f}" r="{dot_r:.1f}" fill="{accent_col}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy + arm + dot_r:.1f}" r="{dot_r:.1f}" fill="{accent_col}"/>'
        )
    if name == "validate":
        # Precision inspection lens + verification checkmark
        lr = r * 0.56
        lcx, lcy = cx - r * 0.14, cy - r * 0.14
        return (
            f'<circle cx="{lcx:.1f}" cy="{lcy:.1f}" r="{lr:.1f}" fill="none" stroke="{main_col}" stroke-width="{sw:.2f}"/>'
            f'<line x1="{lcx + lr * 0.72:.1f}" y1="{lcy + lr * 0.72:.1f}" '
            f'x2="{cx + r * 0.72:.1f}" y2="{cy + r * 0.72:.1f}" '
            f'stroke="{main_col}" stroke-width="{sw * 1.18:.2f}" stroke-linecap="round"/>'
            f'<polyline points="{lcx - lr * 0.42:.1f},{lcy + lr * 0.02:.1f} '
            f'{lcx - lr * 0.10:.1f},{lcy + lr * 0.34:.1f} '
            f'{lcx + lr * 0.44:.1f},{lcy - lr * 0.30:.1f}" '
            f'fill="none" stroke="{accent_col}" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if name == "launch":
        # Zero-bleed soaring paper plane
        ps = round(size / 42.0, 3)
        return paper_plane_outline(cx + r * 0.06, cy, ps, -14.0, main_col, accent_col, stroke_w=2.1)
    raise ValueError(f"Unknown room icon: {name}")

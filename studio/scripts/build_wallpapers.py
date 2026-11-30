#!/usr/bin/env python3
"""
Boostao Digital Studio — Parallel 4K/5K Wallpaper & QA Proof Builder.

Usage:
  python3 studio/scripts/build_wallpapers.py --qa         # Fast visual QA contact sheets (all 8 worlds x 5 themes + mobile)
  python3 studio/scripts/build_wallpapers.py              # Full 200-image 4K/5K/Laptop/Tablet/Mobile matrix + WebP previews
  python3 studio/scripts/build_wallpapers.py --only 01 08 # Build specific world numbers
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from palette import (
    CHARCOAL,
    CREAM,
    FONTS_DIR,
    FORMAT_ORDER,
    FORMATS,
    OUT_DIR,
    PROOFS_DIR,
    TAO_BLUE,
    THEME_ORDER,
    THEMES,
    WEB_DIR,
    ensure_fonts,
)
from worlds import WORLDS, WORLDS_BY_ID


def _render_job(args: tuple[str, str, str, int, int, str, str | None, int]) -> tuple[str, int]:
    world_id, theme_id, fmt_id, w, h, out_path_s, webp_path_s, webp_w = args
    world = WORLDS_BY_ID[world_id]
    theme = THEMES[theme_id]
    im = world["render"](w, h, theme)
    out_path = Path(out_path_s)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, format="PNG", compress_level=6)
    size_bytes = out_path.stat().st_size

    if webp_path_s:
        wp = Path(webp_path_s)
        wp.parent.mkdir(parents=True, exist_ok=True)
        aspect = h / float(w)
        wh = max(1, int(round(webp_w * aspect)))
        prev = im.resize((webp_w, wh), Image.Resampling.LANCZOS)
        prev.save(wp, format="WEBP", quality=86, method=5)
    return (out_path_s, size_bytes)


def _tile(job: tuple[str, str, int, int]) -> tuple[str, str, Image.Image]:
    wid, tid, w, h = job
    return (wid, tid, WORLDS_BY_ID[wid]["render"](w, h, THEMES[tid]))


def _pil_font(fname: str, size: int) -> ImageFont.FreeTypeFont:
    ensure_fonts()
    return ImageFont.truetype(str(FONTS_DIR / fname), size)


def build_qa_plates(world_ids: list[str]) -> list[Path]:
    """Generate fast high-visibility visual QA contact sheets:
      1) qa-desktop-matrix.png: 8 worlds x 5 themes (40 desktop frames in one crisp proof grid!)
      2) qa-mobile-hero.png:    8 worlds in mobile portrait layout (showing lock-screen clock zone!)
      3) qa-ultrawide-hero.png: 8 worlds in 21:9 ultrawide hero themes
    """
    ensure_fonts()
    PROOFS_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    # 1. Desktop 8x5 full theme matrix (640x360 per tile -> 3400 x 3300 crisp sheet)
    tw, th = 560, 315
    pad = 18
    header_h = 84
    label_h = 34
    cols = len(THEME_ORDER)
    rows = len(world_ids)
    sheet_w = pad + cols * (tw + pad)
    sheet_h = header_h + pad + rows * (th + label_h + pad)

    jobs = [(wid, tid, tw, th) for wid in world_ids for tid in THEME_ORDER]
    rendered: dict[tuple[str, str], Image.Image] = {}
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        for wid, tid, im in ex.map(_tile, jobs):
            rendered[(wid, tid)] = im

    sheet = Image.new("RGB", (sheet_w, sheet_h), (14, 17, 22))
    draw = ImageDraw.Draw(sheet)
    f_title = _pil_font("Outfit-ExtraBold.ttf", 34)
    f_sub = _pil_font("DMMono-Medium.ttf", 16)
    f_lbl = _pil_font("DMMono-Regular.ttf", 14)

    draw.text((pad, 20), "BOOSTAO DIGITAL STUDIO — SERIES 01 VISUAL QA MATRIX (8 WORLDS × 5 THEMES)", font=f_title, fill=(242, 239, 233))
    for ci, tid in enumerate(THEME_ORDER):
        tx = pad + ci * (tw + pad)
        draw.text((tx, 62), f"{THEMES[tid]['name_en'].upper()} ({THEMES[tid]['swatch']})", font=f_sub, fill=(124, 227, 255))

    for ri, wid in enumerate(world_ids):
        wobj = WORLDS_BY_ID[wid]
        ty = header_h + pad + ri * (th + label_h + pad)
        for ci, tid in enumerate(THEME_ORDER):
            tx = pad + ci * (tw + pad)
            sheet.paste(rendered[(wid, tid)], (tx, ty))
            draw.rectangle([tx, ty, tx + tw - 1, ty + th - 1], outline=(55, 68, 82), width=1)
            draw.text((tx + 4, ty + th + 8), f"{wobj['num']} · {wobj['name_en']} · {THEMES[tid]['name_en']}", font=f_lbl, fill=(210, 220, 230))

    p_matrix = PROOFS_DIR / "qa-desktop-matrix.png"
    sheet.save(p_matrix, format="PNG")

    # 2. Mobile Portrait QA plate (all 8 worlds in hero theme with simulated lock-screen clock overlay!)
    mw, mh = 360, 780
    m_jobs = [(wid, WORLDS_BY_ID[wid]["hero_theme"], mw, mh) for wid in world_ids]
    m_rendered: dict[str, Image.Image] = {}
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        for wid, _, im in ex.map(_tile, m_jobs):
            m_rendered[wid] = im

    m_cols = 4
    m_rows = (len(world_ids) + m_cols - 1) // m_cols
    ms_w = pad + m_cols * (mw + pad)
    ms_h = header_h + pad + m_rows * (mh + label_h + pad)
    msheet = Image.new("RGB", (ms_w, ms_h), (14, 17, 22))
    mdraw = ImageDraw.Draw(msheet)
    mdraw.text((pad, 22), "SERIES 01 — MOBILE PORTRAIT QA (9:19.5 + CLOCK ZONE CHECK)", font=f_title, fill=(242, 239, 233))
    f_clock = _pil_font("Outfit-Bold.ttf", 64)
    f_date = _pil_font("Outfit-Medium.ttf", 16)

    for idx, wid in enumerate(world_ids):
        r, c = divmod(idx, m_cols)
        tx = pad + c * (mw + pad)
        ty = header_h + pad + r * (mh + label_h + pad)
        wobj = WORLDS_BY_ID[wid]
        t_mode = THEMES[wobj["hero_theme"]]["mode"]
        msheet.paste(m_rendered[wid], (tx, ty))
        # Draw subtle simulated iOS lock-screen clock to verify readability & top safe zone!
        clk_col = (18, 17, 16) if t_mode in ("light", "vivid") else (242, 239, 233)
        mdraw.text((tx + mw // 2, ty + 74), "MON NOV 30", font=f_date, fill=clk_col, anchor="mm")
        mdraw.text((tx + mw // 2, ty + 124), "09:41", font=f_clock, fill=clk_col, anchor="mm")
        # Simulated home bar (white on dark ledge in World 08 Signal too)
        bar_col = (242, 239, 233) if (wid == "08-tao-peeking" and wobj["hero_theme"] == "signal") else clk_col
        mdraw.rounded_rectangle([tx + mw // 2 - 58, ty + mh - 18, tx + mw // 2 + 58, ty + mh - 12], radius=3, fill=bar_col)
        mdraw.rectangle([tx, ty, tx + mw - 1, ty + mh - 1], outline=(70, 85, 100), width=1)
        f_mlbl = _pil_font("DMMono-Regular.ttf", 12)
        mdraw.text((tx + 4, ty + mh + 9), f"{wobj['num']} · {wobj['name_en']} ({THEMES[wobj['hero_theme']]['name_en']})", font=f_mlbl, fill=(210, 220, 230))

    p_mobile = PROOFS_DIR / "qa-mobile-hero.png"
    msheet.save(p_mobile, format="PNG")

    print(f"✓ QA plates built in {time.time() - t0:.1f}s:")
    print(f"  - {p_matrix}")
    print(f"  - {p_mobile}")
    return [p_matrix, p_mobile]


def build_full_matrix(world_ids: list[str], formats: list[str], themes: list[str]) -> dict:
    """Render full lossless 4K/5K/Laptop/Tablet/Mobile PNGs + crisp WebP previews for boostao.ca/studio."""
    ensure_fonts()
    t0 = time.time()
    jobs = []
    manifest_items = []

    for wid in world_ids:
        for tid in themes:
            for fid in formats:
                fmeta = FORMATS[fid]
                out_rel = f"wallpapers/{wid}/{wid}_{tid}_{fid}.png"
                out_path = OUT_DIR / out_rel

                # Generate WebP previews for gallery display:
                # - Desktop 16:9 (1200w) for ALL 40 world x theme combos
                # - Mobile 9:19.5 (540w) for ALL 40 world x theme combos
                # - Ultrawide 21:9 (1280w) for hero theme of each world (device switcher preview)
                webp_path = None
                webp_w = 1200
                if fid == "desktop-4k":
                    webp_path = str(WEB_DIR / "previews" / "desktop" / f"{wid}_{tid}.webp")
                    webp_w = 1120
                elif fid == "mobile":
                    webp_path = str(WEB_DIR / "previews" / "mobile" / f"{wid}_{tid}.webp")
                    webp_w = 480
                elif fid == "ultrawide-5k" and tid == WORLDS_BY_ID[wid]["hero_theme"]:
                    webp_path = str(WEB_DIR / "previews" / "ultrawide" / f"{wid}_{tid}.webp")
                    webp_w = 1280

                jobs.append((wid, tid, fid, fmeta["w"], fmeta["h"], str(out_path), webp_path, webp_w))

    print(f"Rendering {len(jobs)} full-resolution wallpapers across {min(8, os.cpu_count() or 4)} workers...")
    total_bytes = 0
    done = 0
    sizes: dict[str, int] = {}
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        for out_path_s, sz in ex.map(_render_job, jobs):
            done += 1
            total_bytes += sz
            rel = str(Path(out_path_s).relative_to(OUT_DIR))
            sizes[rel] = sz
            if done % 20 == 0 or done == len(jobs):
                print(f"  [{done:>3}/{len(jobs)}] {total_bytes / (1024 * 1024):.1f} MB rendered ({time.time() - t0:.1f}s)")

    return sizes


def write_wallpapers_manifest() -> Path:
    """Write studio/web/wallpapers-manifest.json from generated PNGs, WebPs, and HEICs."""
    wp_dir = OUT_DIR / "wallpapers"
    heic_dir = OUT_DIR / "heic"

    themes_meta = [
        {
            "id": tid,
            "name_en": THEMES[tid]["name_en"],
            "name_fr": THEMES[tid]["name_fr"],
            "pairing": THEMES[tid]["pairing"],
            "mode": THEMES[tid]["mode"],
            "swatch": THEMES[tid]["swatch"],
            "swatch_accent": THEMES[tid]["swatch_accent"],
            "ink": THEMES[tid]["ink"],
            "tao_body": THEMES[tid]["tao_body"],
        }
        for tid in THEME_ORDER
    ]

    formats_meta = [
        {
            "id": fid,
            "w": FORMATS[fid]["w"],
            "h": FORMATS[fid]["h"],
            "ratio": FORMATS[fid]["ratio"],
            "layout": FORMATS[fid]["layout"],
            "label_en": FORMATS[fid]["label_en"],
            "label_fr": FORMATS[fid]["label_fr"],
            "res": FORMATS[fid]["res"],
        }
        for fid in FORMAT_ORDER
    ]

    total_png_count = 0
    total_png_bytes = 0
    total_heic_count = 0
    total_heic_bytes = 0
    total_webp_count = 0
    total_webp_bytes = 0

    worlds_out = []
    for w in WORLDS:
        wid = w["id"]
        previews: dict[str, dict[str, str]] = {"desktop": {}, "mobile": {}, "ultrawide": {}}
        files_map: dict[str, dict[str, dict]] = {}

        for tid in THEME_ORDER:
            for kind in ("desktop", "mobile", "ultrawide"):
                wp = WEB_DIR / "previews" / kind / f"{wid}_{tid}.webp"
                if wp.is_file():
                    previews[kind][tid] = f"./web/previews/{kind}/{wid}_{tid}.webp"
                    total_webp_count += 1
                    total_webp_bytes += wp.stat().st_size

            files_map[tid] = {}
            for fid in FORMAT_ORDER:
                png = wp_dir / wid / f"{wid}_{tid}_{fid}.png"
                if png.is_file():
                    sz = png.stat().st_size
                    total_png_count += 1
                    total_png_bytes += sz
                    files_map[tid][fid] = {
                        "filename": png.name,
                        "rel_path": f"out/wallpapers/{wid}/{png.name}",
                        "bytes": sz,
                    }

        heic_list = []
        for pair_id, light_t, dark_t, label_en, label_fr in [
            ("cream-midnight", "cream", "midnight", "Daylight Cream ↔ Midnight", "Crème Jour ↔ Minuit"),
            ("sky-blueprint", "sky", "blueprint", "Daylight Sky ↔ Blueprint", "Ciel Jour ↔ Bleu Plan"),
        ]:
            hp = heic_dir / f"{wid}_{pair_id}.heic"
            if hp.is_file():
                sz = hp.stat().st_size
                total_heic_count += 1
                total_heic_bytes += sz
                heic_list.append(
                    {
                        "pair": pair_id,
                        "light_theme": light_t,
                        "dark_theme": dark_t,
                        "label_en": label_en,
                        "label_fr": label_fr,
                        "filename": hp.name,
                        "rel_path": f"out/heic/{hp.name}",
                        "bytes": sz,
                    }
                )

        worlds_out.append(
            {
                "id": wid,
                "num": w["num"],
                "category": w["category"],
                "name_en": w["name_en"],
                "name_fr": w["name_fr"],
                "tag_en": w["tag_en"],
                "tag_fr": w["tag_fr"],
                "desc_en": w["desc_en"],
                "desc_fr": w["desc_fr"],
                "hero_theme": w["hero_theme"],
                "previews": previews,
                "files": files_map,
                "heic": heic_list,
            }
        )

    manifest = {
        "series": "01",
        "counts": {
            "worlds": len(worlds_out),
            "themes": len(themes_meta),
            "formats": len(formats_meta),
            "png_files": total_png_count,
            "heic_files": total_heic_count,
            "webp_previews": total_webp_count,
        },
        "bytes": {
            "png_total": total_png_bytes,
            "heic_total": total_heic_bytes,
            "webp_total": total_webp_bytes,
        },
        "themes": themes_meta,
        "formats": formats_meta,
        "worlds": worlds_out,
    }

    WEB_DIR.mkdir(parents=True, exist_ok=True)
    out_json = WEB_DIR / "wallpapers-manifest.json"
    out_json.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"✓ Wrote {out_json} ({total_png_count} PNGs, {total_heic_count} HEICs, "
        f"{total_webp_count} WebP previews = {total_webp_bytes / (1024 * 1024):.2f} MB)"
    )
    return out_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Boostao Digital Studio — Wallpaper Builder")
    parser.add_argument("--qa", action="store_true", help="Build fast visual QA contact sheets only")
    parser.add_argument("--manifest-only", action="store_true", help="Regenerate studio/web/wallpapers-manifest.json only")
    parser.add_argument("--only", nargs="+", help="Filter worlds by number prefix (e.g. 01 03 08)")
    parser.add_argument("--themes", nargs="+", choices=THEME_ORDER, default=THEME_ORDER)
    parser.add_argument("--formats", nargs="+", choices=FORMAT_ORDER, default=FORMAT_ORDER)
    args = parser.parse_args()

    if args.manifest_only:
        write_wallpapers_manifest()
        return

    if args.only:
        prefixes = {p.zfill(2) for p in args.only}
        world_ids = [w["id"] for w in WORLDS if w["num"] in prefixes]
    else:
        world_ids = [w["id"] for w in WORLDS]

    if args.qa:
        build_qa_plates(world_ids)
    else:
        build_qa_plates(world_ids)
        build_full_matrix(world_ids, args.formats, args.themes)
        write_wallpapers_manifest()


if __name__ == "__main__":
    main()

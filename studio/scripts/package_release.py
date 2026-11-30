#!/usr/bin/env python3
"""
Boostao Digital Studio — Release Packager & Unified Web Manifest Builder.

Packages generated high-resolution assets from studio/out/, studio/stickers/,
and studio/themes/ into curated ZIP archives + individual macOS Dynamic .heic
files + SHA256SUMS.txt in studio/dist/, and merges all worker manifests into:
  - studio/web/studio-manifest.json
  - studio/web/studio-manifest.js  (window.BOOSTAO_STUDIO_MANIFEST = ...)

Usage:
  python3 studio/scripts/package_release.py
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from palette import (  # noqa: E402
    DIST_DIR,
    FORMAT_ORDER,
    FORMATS,
    OUT_DIR,
    STUDIO_DIR,
    THEME_ORDER,
    THEMES,
    WEB_DIR,
)
from worlds import WORLDS, WORLDS_BY_ID  # noqa: E402

STICKERS_DIR = STUDIO_DIR / "stickers"
THEMES_DIR = STUDIO_DIR / "themes"

RELEASE_TAG = os.environ.get("BOOSTAO_STUDIO_TAG", "studio-v1")
RELEASE_REPO = os.environ.get("BOOSTAO_REPO", "Boostao/boostao")
RELEASE_BASE_URL = f"https://github.com/{RELEASE_REPO}/releases/download/{RELEASE_TAG}"

# Fixed timestamp inside ZIP entries for clean deterministic packaging
ZIP_FIXED_DATE = (2026, 11, 30, 12, 0, 0)


def fmt_bytes(n: int) -> str:
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} KB"
    if n < 1024 * 1024 * 1024:
        return f"{n / (1024 * 1024):.1f} MB"
    return f"{n / (1024 * 1024 * 1024):.2f} GB"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_zip(dest: Path, entries: list[tuple[Path, str]]) -> dict | None:
    """Create a deterministic ZIP bundle from (source_path, arcname) pairs."""
    valid = [(src, arc) for src, arc in entries if src.is_file()]
    if not valid:
        return None
    valid.sort(key=lambda pair: pair[1])
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for src, arc in valid:
            # PNGs and HEICs are already compressed; store if already compressed format?
            # Actually ZIP_DEFLATED level 6 compresses SVGs/JSON/TOML/PDFs nicely and
            # adds negligible overhead on PNGs while ensuring universal unzip compatibility.
            zinfo = zipfile.ZipInfo(filename=arc, date_time=ZIP_FIXED_DATE)
            zinfo.compress_type = (
                zipfile.ZIP_STORED
                if src.suffix.lower() in {".png", ".heic", ".webp", ".jpg", ".jpeg"}
                else zipfile.ZIP_DEFLATED
            )
            zinfo.external_attr = 0o644 << 16
            zf.writestr(zinfo, src.read_bytes())
    sz = dest.stat().st_size
    return {
        "filename": dest.name,
        "count": len(valid),
        "bytes": sz,
        "size_human": fmt_bytes(sz),
        "release_url": f"{RELEASE_BASE_URL}/{dest.name}",
        "local_url": f"./dist/{dest.name}",
    }


def load_json_if_exists(path: Path) -> dict | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"Warning: could not parse {path}: {exc}", file=sys.stderr)
        return None


def normalize_web_rel(path_str: str | None) -> str | None:
    """Normalize a manifest path to be relative to studio/ (e.g. ./web/...)."""
    if not path_str:
        return None
    s = str(path_str).replace("\\", "/").lstrip("/")
    if s.startswith("studio/"):
        s = s[len("studio/") :]
    if s.startswith("./"):
        s = s[2:]
    if s.startswith("companions/") or s.startswith("previews/"):
        return f"./web/{s}"
    return f"./{s}"


def build_wallpapers_section(wp_raw: dict | None) -> tuple[dict, list[dict]]:
    """Build normalized wallpapers manifest + package wallpaper & HEIC ZIP bundles."""
    wp_dir = OUT_DIR / "wallpapers"
    heic_dir = OUT_DIR / "heic"

    raw_worlds_by_id: dict[str, dict] = {}
    if wp_raw and isinstance(wp_raw.get("worlds"), list):
        for w in wp_raw["worlds"]:
            if isinstance(w, dict) and w.get("id"):
                raw_worlds_by_id[w["id"]] = w

    themes_meta = []
    for tid in THEME_ORDER:
        t = THEMES[tid]
        themes_meta.append(
            {
                "id": tid,
                "name_en": t["name_en"],
                "name_fr": t["name_fr"],
                "pairing": t["pairing"],
                "mode": t["mode"],
                "swatch": t["swatch"],
                "swatch_accent": t["swatch_accent"],
                "ink": t["ink"],
                "tao_body": t["tao_body"],
            }
        )

    formats_meta = []
    for fid in FORMAT_ORDER:
        f = FORMATS[fid]
        formats_meta.append(
            {
                "id": fid,
                "w": f["w"],
                "h": f["h"],
                "ratio": f["ratio"],
                "layout": f["layout"],
                "label_en": f["label_en"],
                "label_fr": f["label_fr"],
                "res": f["res"],
            }
        )

    worlds_out = []
    all_png_files: list[tuple[str, str, str, Path]] = []
    all_heic_files: list[tuple[str, str, Path]] = []

    for w in WORLDS:
        wid = w["id"]
        rw = raw_worlds_by_id.get(wid, {})
        previews: dict[str, dict[str, str]] = {"desktop": {}, "mobile": {}, "ultrawide": {}}
        files_map: dict[str, dict[str, dict]] = {}

        for tid in THEME_ORDER:
            # Preview paths on disk
            for kind in ("desktop", "mobile", "ultrawide"):
                p_webp = WEB_DIR / "previews" / kind / f"{wid}_{tid}.webp"
                if p_webp.is_file():
                    previews[kind][tid] = f"./web/previews/{kind}/{wid}_{tid}.webp"

            files_map[tid] = {}
            for fid in FORMAT_ORDER:
                png_path = wp_dir / wid / f"{wid}_{tid}_{fid}.png"
                if png_path.is_file():
                    sz = png_path.stat().st_size
                    all_png_files.append((wid, tid, fid, png_path))
                    files_map[tid][fid] = {
                        "filename": png_path.name,
                        "local_url": f"./out/wallpapers/{wid}/{png_path.name}",
                        "bytes": sz,
                        "size_human": fmt_bytes(sz),
                    }

        # Dynamic HEIC bundles for this world
        heic_list = []
        for pair_id, label_en, label_fr in [
            ("cream-midnight", "Daylight Cream ↔ Midnight", "Crème Jour ↔ Minuit"),
            ("sky-blueprint", "Daylight Sky ↔ Blueprint", "Ciel Jour ↔ Bleu Plan"),
        ]:
            hpath = heic_dir / f"{wid}_{pair_id}.heic"
            if hpath.is_file():
                sz = hpath.stat().st_size
                all_heic_files.append((wid, pair_id, hpath))
                # Copy individual .heic into studio/dist/ for direct GitHub Release download
                dst_heic = DIST_DIR / hpath.name
                dst_heic.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(hpath, dst_heic)
                heic_list.append(
                    {
                        "pair": pair_id,
                        "label_en": label_en,
                        "label_fr": label_fr,
                        "filename": hpath.name,
                        "bytes": sz,
                        "size_human": fmt_bytes(sz),
                        "release_url": f"{RELEASE_BASE_URL}/{hpath.name}",
                        "local_url": f"./dist/{hpath.name}",
                    }
                )

        # Package per-world ZIP bundle
        world_entries: list[tuple[Path, str]] = []
        for _wid, tid, fid, p in all_png_files:
            if _wid == wid:
                world_entries.append((p, f"{wid}/{tid}/{p.name}"))
        for _wid, _pair, hp in all_heic_files:
            if _wid == wid:
                world_entries.append((hp, f"{wid}/macos-dynamic-heic/{hp.name}"))
        world_zip = write_zip(DIST_DIR / f"boostao-world-{wid}.zip", world_entries)

        worlds_out.append(
            {
                "id": wid,
                "num": w["num"],
                "category": w["category"],
                "name_en": rw.get("name_en", w["name_en"]),
                "name_fr": rw.get("name_fr", w["name_fr"]),
                "tag_en": rw.get("tag_en", w["tag_en"]),
                "tag_fr": rw.get("tag_fr", w["tag_fr"]),
                "desc_en": rw.get("desc_en", w["desc_en"]),
                "desc_fr": rw.get("desc_fr", w["desc_fr"]),
                "hero_theme": rw.get("hero_theme", w["hero_theme"]),
                "previews": previews,
                "files": files_map,
                "heic": heic_list,
                "world_pack": world_zip,
            }
        )

    # Curated One-Click Wallpaper Packs
    curated_packs: list[dict] = []

    # 1. Per-theme 4K desktop packs (5 ZIPs)
    theme_4k_packs: dict[str, dict] = {}
    for tid in THEME_ORDER:
        t = THEMES[tid]
        entries = [
            (p, f"boostao-4k-{tid}/{p.name}")
            for wid, _tid, fid, p in all_png_files
            if _tid == tid and fid == "desktop-4k"
        ]
        info = write_zip(DIST_DIR / f"boostao-wallpapers-4k-{tid}.zip", entries)
        if info:
            pack_obj = {
                "id": f"4k-{tid}",
                "kind": "theme-4k",
                "theme": tid,
                "title_en": f"All {t['name_en']} 4K",
                "title_fr": f"Tous {t['name_fr']} 4K",
                "desc_en": f"All 8 worlds in 3840×2160 4K ({t['name_en']}).",
                "desc_fr": f"Les 8 univers en 4K 3840×2160 ({t['name_fr']}).",
                **info,
            }
            theme_4k_packs[tid] = pack_obj
            curated_packs.append(pack_obj)

    # 2. Full Skeena BEC Pack (Worlds 01 & 02 across all themes, formats & HEICs)
    skeena_entries: list[tuple[Path, str]] = [
        (p, f"skeena-bec/{wid}/{tid}/{p.name}")
        for wid, tid, fid, p in all_png_files
        if WORLDS_BY_ID[wid]["category"] == "bc-bec"
    ] + [
        (hp, f"skeena-bec/macos-dynamic-heic/{hp.name}")
        for wid, _pair, hp in all_heic_files
        if WORLDS_BY_ID[wid]["category"] == "bc-bec"
    ]
    skeena_info = write_zip(DIST_DIR / "boostao-pack-skeena-bec.zip", skeena_entries)
    if skeena_info:
        curated_packs.append(
            {
                "id": "skeena-bec",
                "kind": "region",
                "title_en": "Full Skeena BEC Pack",
                "title_fr": "Pack Complet Skeena BEC",
                "desc_en": "Skeena Transect & Seven Sisters Mist — all 5 themes, 5 formats & 4 macOS Dynamic .heic.",
                "desc_fr": "Transect Skeena et Brume des Sept Sœurs — 5 thèmes, 5 formats et 4 .heic macOS.",
                **skeena_info,
            }
        )

    # 3. Per-format complete packs (Desktop 4K, Ultrawide 5K, Laptop, iPad, Mobile)
    format_packs: dict[str, dict] = {}
    fmt_titles = {
        "desktop-4k": ("Desktop 4K Complete Pack", "Pack Complet Bureau 4K"),
        "ultrawide-5k": ("Ultrawide 5K Complete Pack", "Pack Complet Ultra-large 5K"),
        "laptop-16x10": ("Laptop 16:10 Complete Pack", "Pack Complet Portable 16:10"),
        "tablet-ipad": ("iPad / Tablet Complete Pack", "Pack Complet iPad / Tablette"),
        "mobile": ("Mobile Complete Pack", "Pack Complet Mobile"),
    }
    for fid in FORMAT_ORDER:
        f = FORMATS[fid]
        entries = [
            (p, f"boostao-{fid}/{tid}/{p.name}")
            for wid, tid, _fid, p in all_png_files
            if _fid == fid
        ]
        info = write_zip(DIST_DIR / f"boostao-wallpapers-{fid}-all.zip", entries)
        if info:
            ten, tfr = fmt_titles[fid]
            pack_obj = {
                "id": f"format-{fid}",
                "kind": "format",
                "format": fid,
                "title_en": ten,
                "title_fr": tfr,
                "desc_en": f"All 40 {f['res']} PNGs ({f['ratio']}).",
                "desc_fr": f"Les 40 PNG en {f['res']} ({f['ratio']}).",
                **info,
            }
            format_packs[fid] = pack_obj
            curated_packs.append(pack_obj)

    # 4. macOS Dynamic .heic Pack (all 16 HEICs)
    heic_entries = [(hp, f"boostao-macos-dynamic-heic/{hp.name}") for _w, _p, hp in all_heic_files]
    heic_info = write_zip(DIST_DIR / "boostao-macos-dynamic-heic-pack.zip", heic_entries)
    if heic_info:
        curated_packs.append(
            {
                "id": "macos-heic",
                "kind": "heic",
                "title_en": "macOS Dynamic .heic Pack",
                "title_fr": "Pack macOS Dynamique .heic",
                "desc_en": "All 16 Auto Light/Dark .heic wallpapers (Cream↔Midnight & Sky↔Blueprint).",
                "desc_fr": "Les 16 fonds dynamiques macOS Clair/Sombre (Crème↔Minuit & Ciel↔Bleu Plan).",
                **heic_info,
            }
        )

    section = {
        "themes": themes_meta,
        "formats": formats_meta,
        "worlds": worlds_out,
        "packs": curated_packs,
        "theme_4k_packs": theme_4k_packs,
        "format_packs": format_packs,
        "counts": {
            "worlds": len(worlds_out),
            "themes": len(THEME_ORDER),
            "formats": len(FORMAT_ORDER),
            "images": len(all_png_files),
            "heic": len(all_heic_files),
        },
    }
    return section, curated_packs


def _discover_preview_url(web_subdir: str, candidates: list[str]) -> str | None:
    base = WEB_DIR / web_subdir
    if not base.is_dir():
        return None
    for cand in candidates:
        p = base / cand
        if p.is_file():
            return f"./web/{web_subdir}/{cand}"
    return None


def build_companions_sections(comp_raw: dict | None) -> dict:
    """Normalize & package Backdrops, Social Kit, Stickers, and Posters."""
    comp_raw = comp_raw or {}

    # ------------------------------------------------------------------
    # 1. Video Call Backdrops
    # ------------------------------------------------------------------
    backdrops_dir = OUT_DIR / "backdrops"
    raw_backdrops = comp_raw.get("backdrops")
    if isinstance(raw_backdrops, dict):
        raw_bd_items = raw_backdrops.get("items") or raw_backdrops.get("backdrops") or []
    elif isinstance(raw_backdrops, list):
        raw_bd_items = raw_backdrops
    else:
        raw_bd_items = []

    bd_all_entries: list[tuple[Path, str]] = []
    bd_1080_entries: list[tuple[Path, str]] = []
    bd_4k_entries: list[tuple[Path, str]] = []
    if backdrops_dir.is_dir():
        for p in sorted(backdrops_dir.rglob("*.png")):
            rel = p.relative_to(backdrops_dir).as_posix()
            bd_all_entries.append((p, f"boostao-video-backdrops/{rel}"))
            if "1080" in p.name.lower():
                bd_1080_entries.append((p, f"boostao-video-backdrops-1080p/{rel}"))
            if "4k" in p.name.lower() or "2160" in p.name.lower():
                bd_4k_entries.append((p, f"boostao-video-backdrops-4k/{rel}"))

    bd_pack_all = write_zip(DIST_DIR / "boostao-video-backdrops-all.zip", bd_all_entries)
    bd_pack_1080 = write_zip(DIST_DIR / "boostao-video-backdrops-1080p.zip", bd_1080_entries)
    bd_pack_4k = write_zip(DIST_DIR / "boostao-video-backdrops-4k.zip", bd_4k_entries)

    backdrops_items = []
    for item in raw_bd_items:
        if not isinstance(item, dict):
            continue
        bid = item.get("id") or item.get("slug") or ""
        preview = normalize_web_rel(item.get("preview") or item.get("preview_webp") or item.get("webp"))
        if not preview and bid:
            preview = _discover_preview_url("companions/backdrops", [f"{bid}.webp", f"{bid}_1080p.webp"])

        # Normalize variant downloads
        variants: dict[str, dict] = {}
        raw_files = item.get("files") or item.get("variants") or {}
        if isinstance(raw_files, dict):
            for k, v in raw_files.items():
                rel_p = (v.get("file") or v.get("path")) if isinstance(v, dict) else str(v)
                local_path = None
                if rel_p:
                    cand = OUT_DIR / rel_p.lstrip("./")
                    if not cand.is_file():
                        cand = OUT_DIR / "backdrops" / Path(rel_p).name
                    if not cand.is_file():
                        cand = STUDIO_DIR / rel_p.lstrip("./")
                    if cand.is_file():
                        local_path = cand
                if local_path:
                    sz = local_path.stat().st_size
                    rel_out = local_path.relative_to(OUT_DIR).as_posix()
                    variants[k] = {
                        "filename": local_path.name,
                        "local_url": f"./out/{rel_out}",
                        "bytes": sz,
                        "size_human": fmt_bytes(sz),
                    }
        # Fallback scan by bid prefix if variants empty
        if not variants and bid and backdrops_dir.is_dir():
            for p in sorted(backdrops_dir.rglob(f"*{bid}*.png")):
                name_l = p.name.lower()
                orient = "mirrored" if "mirror" in name_l else "standard"
                res = "4k" if ("4k" in name_l or "2160" in name_l) else "1080p"
                key = f"{res}_{orient}"
                sz = p.stat().st_size
                rel_out = p.relative_to(OUT_DIR).as_posix()
                variants[key] = {
                    "filename": p.name,
                    "local_url": f"./out/{rel_out}",
                    "bytes": sz,
                    "size_human": fmt_bytes(sz),
                }

        # Package per-backdrop mini ZIP so individual backdrop downloads work cleanly on GitHub Releases!
        item_zip_entries = []
        if bid and backdrops_dir.is_dir():
            for p in sorted(backdrops_dir.rglob(f"*{bid}*.png")):
                item_zip_entries.append((p, f"{bid}/{p.name}"))
        item_pack = write_zip(DIST_DIR / f"boostao-backdrop-{bid}.zip", item_zip_entries) if bid else None

        backdrops_items.append(
            {
                "id": bid,
                "name_en": item.get("name_en") or item.get("title_en") or bid,
                "name_fr": item.get("name_fr") or item.get("title_fr") or item.get("name_en") or bid,
                "desc_en": item.get("desc_en") or "",
                "desc_fr": item.get("desc_fr") or item.get("desc_en") or "",
                "theme": item.get("theme") or "midnight",
                "world": item.get("world") or "",
                "preview": preview,
                "variants": variants,
                "pack": item_pack,
            }
        )

    # ------------------------------------------------------------------
    # 2. Social & Dev Profile Kit
    # ------------------------------------------------------------------
    social_dir = OUT_DIR / "social"
    social_all_entries: list[tuple[Path, str]] = []
    if social_dir.is_dir():
        for p in sorted(social_dir.rglob("*.png")):
            rel = p.relative_to(social_dir).as_posix()
            social_all_entries.append((p, f"boostao-social-profile-kit/{rel}"))
    social_pack_all = write_zip(DIST_DIR / "boostao-social-profile-kit.zip", social_all_entries)

    raw_social = comp_raw.get("social") or {}
    social_by_theme: dict[str, dict] = {}
    for tid in THEME_ORDER:
        t_entries: list[tuple[Path, str]] = []
        assets: dict[str, dict] = {}

        # Gather PNG files matching this theme
        if social_dir.is_dir():
            for p in sorted(social_dir.rglob("*.png")):
                parts_l = p.as_posix().lower()
                if f"/{tid}/" in parts_l or f"_{tid}" in p.stem.lower() or p.stem.lower().startswith(f"{tid}_") or p.stem.lower().endswith(f"-{tid}"):
                    t_entries.append((p, f"boostao-social-{tid}/{p.name}"))
                    nl = p.as_posix().lower()
                    slot = None
                    if "linkedin" in nl:
                        slot = "linkedin"
                    elif "github" in nl:
                        slot = "github"
                    elif "x-bluesky" in nl or "twitter" in nl or "bluesky" in nl or "header_" in nl:
                        slot = "x_bluesky"
                    elif "avatar" in nl:
                        slot = "avatar"
                    if slot:
                        sz = p.stat().st_size
                        rel_out = p.relative_to(OUT_DIR).as_posix()
                        assets[slot] = {
                            "filename": p.name,
                            "local_url": f"./out/{rel_out}",
                            "bytes": sz,
                            "size_human": fmt_bytes(sz),
                        }

        # Discover WebP previews in studio/web/companions/social/
        social_web_dir = WEB_DIR / "companions" / "social"
        if social_web_dir.is_dir():
            for wp in sorted(social_web_dir.rglob("*.webp")):
                nl = wp.as_posix().lower()
                if tid in nl:
                    slot = None
                    if "linkedin" in nl:
                        slot = "linkedin"
                    elif "github" in nl:
                        slot = "github"
                    elif "x" in wp.stem.lower().replace("pixel", "") and ("bluesky" in nl or "twitter" in nl or "header" in nl or f"{tid}_x" in nl or f"x_{tid}" in nl or f"-x-" in nl or wp.stem.lower().startswith("x-") or wp.stem.lower().endswith("-x")):
                        slot = "x_bluesky"
                    elif "avatar" in nl:
                        slot = "avatar"
                    if slot:
                        rel_w = wp.relative_to(STUDIO_DIR).as_posix()
                        assets.setdefault(slot, {})["preview"] = f"./{rel_w}"

        # Also merge any explicit preview paths from companions-manifest.json
        raw_t = None
        if isinstance(raw_social, dict):
            if isinstance(raw_social.get("themes"), dict):
                raw_t = raw_social["themes"].get(tid)
            elif isinstance(raw_social.get(tid), dict):
                raw_t = raw_social.get(tid)
            elif isinstance(raw_social.get("items"), list):
                for entry in raw_social["items"]:
                    if isinstance(entry, dict) and entry.get("theme") == tid:
                        k = entry.get("format") or entry.get("kind") or entry.get("type") or entry.get("platform") or ""
                        slot = "x_bluesky" if ("x" in k.lower() or "bluesky" in k.lower()) else k.lower()
                        if slot in ("linkedin", "github", "x_bluesky", "avatar"):
                            assets.setdefault(slot, {})
                            if entry.get("preview") or entry.get("webp"):
                                assets[slot]["preview"] = normalize_web_rel(entry.get("preview") or entry.get("webp"))
        if isinstance(raw_t, dict):
            for k, v in raw_t.items():
                slot = "x_bluesky" if ("x" in k.lower() or "bluesky" in k.lower()) else k.lower()
                if slot in ("linkedin", "github", "x_bluesky", "avatar") and isinstance(v, dict):
                    assets.setdefault(slot, {})
                    if v.get("preview") or v.get("webp"):
                        assets[slot]["preview"] = normalize_web_rel(v.get("preview") or v.get("webp"))

        t_pack = write_zip(DIST_DIR / f"boostao-social-kit-{tid}.zip", t_entries)
        social_by_theme[tid] = {
            "theme": tid,
            "assets": assets,
            "pack": t_pack,
        }

    # ------------------------------------------------------------------
    # 3. Reaction & Sticker Pack (tracked in studio/stickers/)
    # ------------------------------------------------------------------
    raw_stickers = comp_raw.get("stickers")
    raw_st_by_id: dict[str, dict] = {}
    if isinstance(raw_stickers, dict):
        st_list = raw_stickers.get("items") or raw_stickers.get("stickers") or []
    elif isinstance(raw_stickers, list):
        st_list = raw_stickers
    else:
        st_list = []
    for s in st_list:
        if isinstance(s, dict):
            sid = s.get("id") or s.get("slug") or ""
            if sid:
                raw_st_by_id[sid] = s

    sticker_items = []
    sticker_zip_entries: list[tuple[Path, str]] = []
    if STICKERS_DIR.is_dir():
        # Collect unique stems from PNG / SVG in studio/stickers/ (including png/ svg/ subfolders if used)
        by_stem: dict[str, dict[str, Path]] = {}
        for p in sorted(STICKERS_DIR.rglob("*")):
            if not p.is_file():
                continue
            ext = p.suffix.lower()
            if ext not in (".png", ".svg"):
                continue
            stem = p.stem
            by_stem.setdefault(stem, {})[ext.lstrip(".")] = p
            rel = p.relative_to(STICKERS_DIR).as_posix()
            sticker_zip_entries.append((p, f"boostao-stickers/{rel}"))

        # Order using manifest order first, then remaining alphabetical
        ordered_ids = [s for s in raw_st_by_id.keys() if s in by_stem] + [
            s for s in sorted(by_stem.keys()) if s not in raw_st_by_id
        ]
        for sid in ordered_ids:
            files = by_stem[sid]
            meta = raw_st_by_id.get(sid, {})
            png_p = files.get("png")
            svg_p = files.get("svg")
            label_default = sid.replace("-", " ").title()
            sticker_items.append(
                {
                    "id": sid,
                    "code": meta.get("code") or f":{sid}:",
                    "name_en": meta.get("name_en") or meta.get("label_en") or label_default,
                    "name_fr": meta.get("name_fr") or meta.get("label_fr") or meta.get("name_en") or label_default,
                    "desc_en": meta.get("desc_en") or "",
                    "desc_fr": meta.get("desc_fr") or meta.get("desc_en") or "",
                    "png_url": f"./{png_p.relative_to(STUDIO_DIR).as_posix()}" if png_p else None,
                    "svg_url": f"./{svg_p.relative_to(STUDIO_DIR).as_posix()}" if svg_p else None,
                    "png_bytes": png_p.stat().st_size if png_p else 0,
                    "svg_bytes": svg_p.stat().st_size if svg_p else 0,
                    "png_size": fmt_bytes(png_p.stat().st_size) if png_p else "",
                    "svg_size": fmt_bytes(svg_p.stat().st_size) if svg_p else "",
                }
            )

    stickers_pack = write_zip(DIST_DIR / "boostao-stickers-pack.zip", sticker_zip_entries)

    # ------------------------------------------------------------------
    # 4. Printable Studio Posters
    # ------------------------------------------------------------------
    posters_dir = OUT_DIR / "posters"
    raw_posters = comp_raw.get("posters")
    if isinstance(raw_posters, dict):
        raw_p_items = raw_posters.get("items") or raw_posters.get("posters") or []
    elif isinstance(raw_posters, list):
        raw_p_items = raw_posters
    else:
        raw_p_items = []

    poster_all_entries: list[tuple[Path, str]] = []
    if posters_dir.is_dir():
        for p in sorted(posters_dir.rglob("*")):
            if p.is_file() and p.suffix.lower() in (".png", ".pdf"):
                rel = p.relative_to(posters_dir).as_posix()
                poster_all_entries.append((p, f"boostao-studio-posters/{rel}"))
    posters_pack_all = write_zip(DIST_DIR / "boostao-posters-pack.zip", poster_all_entries)

    poster_items = []
    for item in raw_p_items:
        if not isinstance(item, dict):
            continue
        pid = item.get("id") or item.get("slug") or ""
        preview = normalize_web_rel(item.get("preview") or item.get("preview_webp") or item.get("webp"))
        if not preview and pid:
            preview = _discover_preview_url("companions/posters", [f"{pid}.webp", f"{pid}_18x24.webp"])

        formats_dl: dict[str, dict] = {}
        item_entries: list[tuple[Path, str]] = []
        if pid and posters_dir.is_dir():
            for p in sorted(posters_dir.rglob(f"*{pid}*")):
                if not p.is_file() or p.suffix.lower() not in (".png", ".pdf"):
                    continue
                item_entries.append((p, f"{pid}/{p.name}"))
                nl = p.name.lower()
                ext = p.suffix.lower().lstrip(".")
                size_key = "a3" if "a3" in nl else "18x24"
                key = f"{size_key}_{ext}"
                sz = p.stat().st_size
                rel_out = p.relative_to(OUT_DIR).as_posix()
                formats_dl[key] = {
                    "filename": p.name,
                    "local_url": f"./out/{rel_out}",
                    "bytes": sz,
                    "size_human": fmt_bytes(sz),
                }

        item_pack = write_zip(DIST_DIR / f"boostao-poster-{pid}.zip", item_entries) if pid else None
        poster_items.append(
            {
                "id": pid,
                "name_en": item.get("name_en") or item.get("title_en") or pid,
                "name_fr": item.get("name_fr") or item.get("title_fr") or item.get("name_en") or pid,
                "desc_en": item.get("desc_en") or "",
                "desc_fr": item.get("desc_fr") or item.get("desc_en") or "",
                "theme": item.get("theme") or "blueprint",
                "preview": preview,
                "files": formats_dl,
                "pack": item_pack,
            }
        )

    return {
        "backdrops": {
            "items": backdrops_items,
            "packs": {
                "all": bd_pack_all,
                "1080p": bd_pack_1080,
                "4k": bd_pack_4k,
            },
            "count": len(backdrops_items),
            "file_count": len(bd_all_entries),
        },
        "social": {
            "by_theme": social_by_theme,
            "pack": social_pack_all,
            "file_count": len(social_all_entries),
        },
        "stickers": {
            "items": sticker_items,
            "pack": stickers_pack,
            "count": len(sticker_items),
        },
        "posters": {
            "items": poster_items,
            "pack": posters_pack_all,
            "count": len(poster_items),
            "file_count": len(poster_all_entries),
        },
    }


def build_dev_themes_section(dev_raw: dict | None) -> dict:
    """Normalize & package Boostao Developer Theme Pack (studio/themes/)."""
    entries: list[tuple[Path, str]] = []
    if THEMES_DIR.is_dir():
        for p in sorted(THEMES_DIR.rglob("*")):
            if p.is_file() and not p.name.startswith("."):
                rel = p.relative_to(THEMES_DIR).as_posix()
                entries.append((p, f"boostao-dev-themes/{rel}"))
    themes_pack = write_zip(DIST_DIR / "boostao-dev-themes-pack.zip", entries)

    return {
        "manifest": dev_raw or {},
        "pack": themes_pack,
        "file_count": len(entries),
    }


def write_checksums() -> list[dict]:
    """Generate studio/dist/SHA256SUMS.txt covering every .zip and .heic artifact."""
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    artifacts = sorted(
        [
            p
            for p in DIST_DIR.iterdir()
            if p.is_file() and p.suffix.lower() in (".zip", ".heic")
        ],
        key=lambda p: p.name,
    )
    lines = []
    records = []
    for p in artifacts:
        digest = sha256_file(p)
        sz = p.stat().st_size
        lines.append(f"{digest}  {p.name}")
        records.append(
            {
                "filename": p.name,
                "sha256": digest,
                "bytes": sz,
                "size_human": fmt_bytes(sz),
                "release_url": f"{RELEASE_BASE_URL}/{p.name}",
                "local_url": f"./dist/{p.name}",
            }
        )
    (DIST_DIR / "SHA256SUMS.txt").write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return records


def main() -> None:
    t0 = time.time()
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    WEB_DIR.mkdir(parents=True, exist_ok=True)

    # Clean stale artifacts in studio/dist/ so SHA256SUMS.txt only lists current build
    for old in list(DIST_DIR.iterdir()):
        if old.is_file() and (old.suffix.lower() in (".zip", ".heic") or old.name == "SHA256SUMS.txt"):
            old.unlink()

    wp_raw = load_json_if_exists(WEB_DIR / "wallpapers-manifest.json")
    comp_raw = load_json_if_exists(WEB_DIR / "companions-manifest.json")
    dev_raw = load_json_if_exists(THEMES_DIR / "manifest.json")

    wallpapers_sec, _ = build_wallpapers_section(wp_raw)
    companions_sec = build_companions_sections(comp_raw)
    dev_themes_sec = build_dev_themes_section(dev_raw)

    dist_records = write_checksums()
    total_dist_bytes = sum(r["bytes"] for r in dist_records)

    total_assets = (
        wallpapers_sec["counts"]["images"]
        + wallpapers_sec["counts"]["heic"]
        + companions_sec["backdrops"]["file_count"]
        + companions_sec["social"]["file_count"]
        + companions_sec["stickers"]["count"] * 2
        + companions_sec["posters"]["file_count"]
        + max(0, dev_themes_sec["file_count"] - 2)  # exclude README & manifest.json from app theme count
    )

    unified = {
        "schema_version": 1,
        "series": "Series 01",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "release": {
            "repo": RELEASE_REPO,
            "tag": RELEASE_TAG,
            "base_url": RELEASE_BASE_URL,
            "checksums_url": f"{RELEASE_BASE_URL}/SHA256SUMS.txt",
            "local_checksums_url": "./dist/SHA256SUMS.txt",
            "artifact_count": len(dist_records),
            "total_bytes": total_dist_bytes,
            "total_size_human": fmt_bytes(total_dist_bytes),
        },
        "stats": {
            "collections": 6,
            "worlds": wallpapers_sec["counts"]["worlds"],
            "themes": wallpapers_sec["counts"]["themes"],
            "wallpapers": wallpapers_sec["counts"]["images"],
            "heic": wallpapers_sec["counts"]["heic"],
            "backdrops": companions_sec["backdrops"]["count"],
            "backdrop_files": companions_sec["backdrops"]["file_count"],
            "social_files": companions_sec["social"]["file_count"],
            "stickers": companions_sec["stickers"]["count"],
            "posters": companions_sec["posters"]["count"],
            "poster_files": companions_sec["posters"]["file_count"],
            "dev_theme_apps": 5,
            "dev_theme_palettes": 3,
            "total_assets": total_assets,
            "release_bundles": len([r for r in dist_records if r["filename"].endswith(".zip")]),
        },
        "wallpapers": wallpapers_sec,
        "backdrops": companions_sec["backdrops"],
        "social": companions_sec["social"],
        "stickers": companions_sec["stickers"],
        "posters": companions_sec["posters"],
        "dev_themes": dev_themes_sec,
        "dist_artifacts": dist_records,
    }

    json_path = WEB_DIR / "studio-manifest.json"
    js_path = WEB_DIR / "studio-manifest.js"
    payload = json.dumps(unified, indent=2, ensure_ascii=False)
    json_path.write_text(payload + "\n", encoding="utf-8")
    js_path.write_text(
        "// Auto-generated by studio/scripts/package_release.py — do not edit manually.\n"
        f"window.BOOSTAO_STUDIO_MANIFEST = {payload};\n",
        encoding="utf-8",
    )

    print(f"✓ Packaged Boostao Digital Studio release in {time.time() - t0:.1f}s:")
    print(f"  - Release artifacts : {len(dist_records)} files ({fmt_bytes(total_dist_bytes)}) in {DIST_DIR}")
    print(f"  - SHA256SUMS.txt    : {DIST_DIR / 'SHA256SUMS.txt'}")
    print(f"  - Unified manifest  : {json_path}")
    print(f"  - Browser manifest  : {js_path}")
    print(f"  - Asset summary     : {unified['stats']}")


if __name__ == "__main__":
    main()

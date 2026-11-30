#!/usr/bin/env python3
"""
Boostao Digital Studio — macOS Dynamic Desktop (.heic) Auto Light/Dark Builder.

Pairs high-resolution 4K desktop PNGs into genuine macOS Appearance-Dynamic HEIC bundles:
  - {wid}_cream-midnight.heic  (Light: Daylight Cream [0] <-> Dark: Midnight [1])
  - {wid}_sky-blueprint.heic   (Light: Daylight Sky   [0] <-> Dark: Blueprint [1])

Embeds authentic Apple `apple_desktop:apr` XMP metadata containing a base64-encoded
binary plist `{l: 0, d: 1}` so macOS Wallpaper Settings switches automatically with
System Appearance (Light <-> Dark).

Usage:
  uv run --python 3.12 --with pillow-heif --with pillow python studio/scripts/build_heic.py
"""
from __future__ import annotations

import base64
import plistlib
import re
import sys
import time
from pathlib import Path

from PIL import Image
import pillow_heif

SCRIPTS_DIR = Path(__file__).resolve().parent
STUDIO_DIR = SCRIPTS_DIR.parent
OUT_DIR = STUDIO_DIR / "out"
WP_DIR = OUT_DIR / "wallpapers"
HEIC_DIR = OUT_DIR / "heic"

WORLD_IDS = [
    "01-skeena-transect",
    "02-seven-sisters-mist",
    "03-laurentian-clearing",
    "04-paper-glider-ascent",
    "05-tao-drafting-plate",
    "06-neon-vault",
    "07-topographic-caustics",
    "08-tao-peeking",
]

PAIRS = [
    ("cream-midnight", "cream", "midnight"),
    ("sky-blueprint", "sky", "blueprint"),
]


def build_apple_apr_xmp(light_idx: int = 0, dark_idx: int = 1) -> bytes:
    """Create standard macOS Appearance Dynamic Desktop XMP packet with binary plist."""
    plist_bin = plistlib.dumps({"l": light_idx, "d": dark_idx}, fmt=plistlib.FMT_BINARY)
    b64 = base64.b64encode(plist_bin).decode("ascii")
    xmp = (
        '<?xpacket begin="" id="W5M0MpCehiHzreSzNTczkc9d"?>\n'
        '<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="XMP Core 6.0.0">\n'
        '  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">\n'
        '    <rdf:Description rdf:about=""\n'
        '      xmlns:apple_desktop="http://ns.apple.com/namespace/1.0/"\n'
        f'      apple_desktop:apr="{b64}"/>\n'
        "  </rdf:RDF>\n"
        "</x:xmpmeta>\n"
        '<?xpacket end="w"?>'
    )
    return xmp.encode("utf-8")


def verify_heic(path: Path, expected_size: tuple[int, int]) -> None:
    """Verify the HEIC bundle contains 2 decodable images and valid apple_desktop:apr plist."""
    hf = pillow_heif.open_heif(path)
    if len(hf) != 2:
        raise AssertionError(f"{path.name}: expected 2 images, got {len(hf)}")
    for idx in range(2):
        im = hf[idx].to_pillow()
        if im.size != expected_size:
            raise AssertionError(f"{path.name} frame {idx}: expected {expected_size}, got {im.size}")

    xmp_raw = hf.info.get("xmp")
    if not xmp_raw:
        raise AssertionError(f"{path.name}: missing XMP metadata")
    xmp_str = xmp_raw.decode("utf-8", errors="replace") if isinstance(xmp_raw, (bytes, bytearray)) else str(xmp_raw)
    m = re.search(r'apple_desktop:apr="([^"]+)"', xmp_str)
    if not m:
        raise AssertionError(f"{path.name}: apple_desktop:apr attribute not found in XMP")
    decoded = plistlib.loads(base64.b64decode(m.group(1)))
    if decoded != {"l": 0, "d": 1}:
        raise AssertionError(f"{path.name}: unexpected apr plist payload: {decoded!r}")


def main() -> None:
    pillow_heif.register_heif_opener()
    HEIC_DIR.mkdir(parents=True, exist_ok=True)
    xmp_bytes = build_apple_apr_xmp(light_idx=0, dark_idx=1)

    t0 = time.time()
    total_bytes = 0
    built = 0

    for wid in WORLD_IDS:
        for pair_id, light_theme, dark_theme in PAIRS:
            light_path = WP_DIR / wid / f"{wid}_{light_theme}_desktop-4k.png"
            dark_path = WP_DIR / wid / f"{wid}_{dark_theme}_desktop-4k.png"
            if not light_path.is_file():
                sys.exit(f"Missing light source PNG: {light_path}")
            if not dark_path.is_file():
                sys.exit(f"Missing dark source PNG: {dark_path}")

            out_path = HEIC_DIR / f"{wid}_{pair_id}.heic"
            with Image.open(light_path) as im_l, Image.open(dark_path) as im_d:
                rgb_l = im_l.convert("RGB")
                rgb_d = im_d.convert("RGB")
                expected_size = rgb_l.size
                rgb_l.save(
                    out_path,
                    format="HEIF",
                    save_all=True,
                    append_images=[rgb_d],
                    quality=90,
                    xmp=xmp_bytes,
                )

            verify_heic(out_path, expected_size)
            sz = out_path.stat().st_size
            total_bytes += sz
            built += 1
            print(f"  [{built:>2}/16] {out_path.name} ({sz / 1024:.0f} KB) ✓ verified 2 frames + apple_desktop:apr")

    print(
        f"✓ Built & verified {built} macOS Auto Light/Dark HEIC bundles "
        f"({total_bytes / (1024 * 1024):.2f} MB total) in {time.time() - t0:.1f}s -> {HEIC_DIR}"
    )


if __name__ == "__main__":
    main()

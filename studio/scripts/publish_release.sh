#!/usr/bin/env bash
# ==============================================================================
# Boostao Digital Studio · Series 01 — GitHub Release Publisher (studio-v1)
#
# Uploads all packaged ZIP bundles, individual macOS Dynamic .heic files, and
# SHA256SUMS.txt from studio/dist/ to GitHub Releases.
#
# Usage:
#   bash studio/scripts/publish_release.sh --dry-run   # Preview assets & command
#   bash studio/scripts/publish_release.sh             # Create GitHub Release
#
# Prerequisites:
#   1. Run `python3 studio/scripts/package_release.py` first.
#   2. Authenticate GitHub CLI (`gh auth status`).
# ==============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STUDIO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
DIST_DIR="${STUDIO_DIR}/dist"

REPO="${BOOSTAO_REPO:-Boostao/boostao}"
TAG="${BOOSTAO_STUDIO_TAG:-studio-v1}"
TITLE="${BOOSTAO_STUDIO_TITLE:-Boostao Digital Studio · Series 01}"
DRY_RUN=false

for arg in "$@"; do
  case "$arg" in
    --dry-run|-n)
      DRY_RUN=true
      ;;
    --tag=*)
      TAG="${arg#*=}"
      ;;
    --repo=*)
      REPO="${arg#*=}"
      ;;
    -h|--help)
      sed -n '2,15p' "$0"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 2
      ;;
  esac
done

if [[ ! -d "${DIST_DIR}" ]]; then
  echo "Error: ${DIST_DIR} does not exist. Run: python3 studio/scripts/package_release.py" >&2
  exit 1
fi

if [[ ! -f "${DIST_DIR}/SHA256SUMS.txt" ]]; then
  echo "Error: ${DIST_DIR}/SHA256SUMS.txt missing. Run: python3 studio/scripts/package_release.py" >&2
  exit 1
fi

mapfile -t ASSETS < <(find "${DIST_DIR}" -maxdepth 1 -type f \( -name '*.zip' -o -name '*.heic' -o -name 'SHA256SUMS.txt' \) | sort)

if [[ ${#ASSETS[@]} -eq 0 ]]; then
  echo "Error: No release assets found in ${DIST_DIR}" >&2
  exit 1
fi

TOTAL_SIZE="$(du -sh "${DIST_DIR}" | awk '{print $1}')"
echo "Repository : ${REPO}"
echo "Tag        : ${TAG}"
echo "Title      : ${TITLE}"
echo "Assets     : ${#ASSETS[@]} files (${TOTAL_SIZE} total in studio/dist/)"

NOTES=$(cat <<'EOF'
# Boostao Digital Studio · Series 01

Official 4K/5K digital assets from Tao's Workshop — browse and preview interactively at **[boostao.ca/studio/](https://boostao.ca/studio/)**.

## Included Bundles
- **Wallpapers (8 Worlds × 5 Official Themes × 5 Formats)**: 4K Desktop (`3840×2160`), 5K Ultrawide (`5120×2160`), Laptop (`3840×2400`), iPad (`2732×2048`), and Mobile Vertical (`1440×3120`) — packaged by world, by theme, and by device format.
- **macOS Auto Light/Dark Dynamic `.heic` (16 files)**: Individual `.heic` downloads + `boostao-macos-dynamic-heic-pack.zip` (`Cream↔Midnight` and `Sky↔Blueprint` pairings with native `apple_desktop:apr` metadata).
- **Video Call Backdrops**: Teams / Meet / Zoom depth-blurred backgrounds in 1080p & 4K (Standard & Mirrored).
- **Social & Dev Profile Kit**: LinkedIn, GitHub, X/Bluesky banners & circular-safe Tao avatars across all 5 themes.
- **Reaction & Sticker Pack**: 12 transparent 512×512 PNG + SVG stickers for Slack, Teams, and Discord.
- **Developer Theme Pack**: Boostao Midnight, Blueprint, and Daylight Cream themes for VS Code, Ghostty, Warp, Alacritty, and Kitty.
- **Printable Studio Posters**: 4 gallery posters in 18×24″ & A3 300-DPI PNG + outlined 0-font print PDFs.

Verify downloads against `SHA256SUMS.txt`:
```bash
sha256sum -c --ignore-missing SHA256SUMS.txt
```
EOF
)

if [[ "${DRY_RUN}" == "true" ]]; then
  echo ""
  echo "[DRY RUN] Assets that would be uploaded:"
  for f in "${ASSETS[@]}"; do
    printf '  - %s (%s)\n' "$(basename "$f")" "$(du -h "$f" | awk '{print $1}')"
  done
  echo ""
  echo "[DRY RUN] Command:"
  echo "  gh release create \"${TAG}\" --repo \"${REPO}\" --title \"${TITLE}\" --notes <release-notes> ${#ASSETS[@]} assets..."
  exit 0
fi

if ! command -v gh >/dev/null 2>&1; then
  echo "Error: GitHub CLI (gh) is not installed." >&2
  exit 1
fi

gh auth status >/dev/null

if gh release view "${TAG}" --repo "${REPO}" >/dev/null 2>&1; then
  echo "Release ${TAG} already exists on ${REPO}; uploading/clobbering assets..."
  gh release upload "${TAG}" --repo "${REPO}" --clobber "${ASSETS[@]}"
else
  gh release create "${TAG}" \
    --repo "${REPO}" \
    --title "${TITLE}" \
    --notes "${NOTES}" \
    "${ASSETS[@]}"
fi

echo "✓ Published ${#ASSETS[@]} assets to https://github.com/${REPO}/releases/tag/${TAG}"

# Boostao Developer Theme Pack · Pack de thèmes développeur Boostao

Official colour themes crafted from the [Boostao visual identity](https://boostao.ca/studio/#themes) — **Midnight**, **Blueprint**, and **Daylight Cream** — for **VS Code**, **Ghostty**, **Warp**, **Alacritty**, and **Kitty**.

Thèmes officiels issus de l'identité visuelle **Boostao** — **Minuit**, **Bleu Plan** et **Crème Jour** — pour **VS Code**, **Ghostty**, **Warp**, **Alacritty** et **Kitty**.

---

## Palettes & WCAG 2.1 Verification

Every primary text, UI chrome, and syntax token passes **WCAG 2.1 AA (≥ 4.5:1)** on its ground.

| Theme | Mode | Ground | Foreground | Signal | Text Contrast | Min Syntax Contrast |
| --- | --- | --- | --- | --- | --- | --- |
| **Boostao Midnight** | `dark` | `#05080F` | `#F2EFE9` | `#11AEED` | **17.46:1** (AAA) | **5.75:1** (AA+) |
| **Boostao Blueprint** | `dark` | `#092338` | `#E8FAFF` | `#7CE3FF` | **14.93:1** (AAA) | **6.58:1** (AA+) |
| **Boostao Daylight Cream** | `light` | `#F2EFE9` | `#121110` | `#11AEED` | **16.44:1** (AAA) | **4.53:1** (AA+) |

---

## Installation · Guide d'installation

### 1. VS Code (`vscode/`)

**Local install / Installation locale (macOS & Linux):**

```bash
mkdir -p ~/.vscode/extensions/boostao-themes
cp -R vscode/* ~/.vscode/extensions/boostao-themes/
```

Then reload VS Code (`Cmd/Ctrl + Shift + P` → **Preferences: Color Theme** → choose **Boostao Midnight**, **Boostao Blueprint**, or **Boostao Daylight Cream**).

*Package as `.vsix` (optional):* `cd vscode && npx @vscode/vsce package`

---

### 2. Ghostty (`ghostty/`)

```bash
mkdir -p ~/.config/ghostty/themes
cp ghostty/boostao-* ~/.config/ghostty/themes/
```

Add to `~/.config/ghostty/config`:

```ini
theme = boostao-midnight
# or: boostao-blueprint | boostao-daylight-cream
# Auto light/dark (macOS/Linux):
# theme = dark:boostao-midnight,light:boostao-daylight-cream
```

---

### 3. Warp (`warp/`)

```bash
mkdir -p ~/.warp/themes
cp warp/boostao_*.yaml ~/.warp/themes/
```

*(Windows: copy into `%AppData%\warp\Warp\data\themes\`)*

Open Warp → **Settings → Appearance → Themes** and pick **Boostao Midnight**, **Boostao Blueprint**, or **Boostao Daylight Cream**.

---

### 4. Alacritty (`alacritty/`)

```bash
mkdir -p ~/.config/alacritty/themes
cp alacritty/boostao-*.toml ~/.config/alacritty/themes/
```

Import in `~/.config/alacritty/alacritty.toml`:

```toml
[general]
import = ["~/.config/alacritty/themes/boostao-midnight.toml"]
# or: boostao-blueprint.toml | boostao-daylight-cream.toml
```

---

### 5. Kitty (`kitty/`)

```bash
mkdir -p ~/.config/kitty/themes
cp kitty/boostao-*.conf ~/.config/kitty/themes/
```

Include in `~/.config/kitty/kitty.conf`:

```conf
include themes/boostao-midnight.conf
# or: themes/boostao-blueprint.conf | themes/boostao-daylight-cream.conf
```

---

## Regenerating & Validating

All files in this folder are deterministically built and validated (JSON / TOML / YAML / Ghostty / Kitty syntax + WCAG contrast checks) by:

```bash
python3 studio/scripts/build_dev_themes.py
```

*Boostao · Tao's Workshop · Québec — Français & English · [boostao.ca/studio/#themes](https://boostao.ca/studio/#themes)*

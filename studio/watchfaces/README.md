# Boostao Smart Watchfaces (Garmin Connect IQ & Amazfit Zepp OS)

Native Boostao watchface pack built for **Garmin Forerunner 965** (454×454 AMOLED), **Garmin Forerunner 955 / 955 Solar** (260×260 MIP), and **Amazfit Bip 6** (390×450 squircle AMOLED) — crafted on Boostao's visual identity (`Outfit ExtraBold` numerals, `#000000` AMOLED pitch black, `#F2EFE9` Sunlit Cream, and `#11AEED` Tao Blue).

Compiled binaries and `SHA256SUMS.txt` are distributed via GitHub Releases at **[`studio-watchfaces-v1`](https://github.com/Boostao/boostao/releases/tag/studio-watchfaces-v1)**.

## Included Styles — Garmin Connect IQ (`fr965` & `fr955`)

All styles are bundled into one `.prg` file and switchable directly on the watch (**Watch Face → Customize → Boostao Face**):

1. **Tao Glasses Clock** *(Pop-Art)* — Full-face pure-black Tao on glowing Tao Blue where his twin glasses lenses display the hours and minutes.
2. **Giant Tao Peeking** *(Pop-Art · Auto Day/Night)* — Oversized Tao peeking up from 6 o'clock with Auto Day (`Tao Blue` on `#000000`) / Auto Night (92% black Stealth Outline), greeting `O ^` wink on wake, and intermittent `— —` blink loop.
3. **Liquid Gradient & Hollow Outline** *(Default)* — Monumental solid Cream hours paired with pixel-smooth Ice-to-Prussian gradient (or antialiased Hollow Outline) minutes and a 64 px Dark Tao medallion.
4. **Orbital Horizon** *(Animated)* — Glowing 3D wireframe Laurentian contour ridge breathing beneath floating digital time, drifting paper glider, and recessed dark-glass telemetry pill.
5. **Turbine Radar** *(Animated)* — 24-blade kinetic step-goal turbine bezel with a live sweeping `Tao Blue` radar beam tracking seconds and framed aviation cockpit readout.
6. **Night Arch Portal** *(Animated)* — Cropped dark alpine arch portal alive on your wrist with pulsing winter-sun corona, Laurentian peaks, boreal pines, and drifting paper glider.
7. **Dark Tao Chrono** *(Classic)* — Precision Swiss 60-tick chapter ring, Dark Tao medallion at 12 o'clock, `Outfit ExtraBold` digital time, and dual BPM & Steps chronograph sub-dials.
8. **Stacked Runner** *(Classic)* — Oversized stacked hours and minutes beside a vertical `Tao Blue` architectural spine and live telemetry column.
9. **Alpine Minimal** *(Classic)* — Clean Laurentian twin peaks framed by boreal pine silhouettes, winter moon, origami paper glider, and three bottom runner metrics.
10. **Cockpit Telemetry** *(Classic)* — Dual side-gauges (Battery left · Steps right), top date pill, hairline-framed digital time, and 6 o'clock Dark Tao hallmark.

## Included Styles — Amazfit Bip 6 (`Zepp OS .zab`)

4 native 390×450 squircle AMOLED styles (tap the watchface background to cycle live):

1. **Dark Tao Chrono**
2. **Stacked Runner**
3. **Alpine Minimal**
4. **Cockpit Telemetry**

## Downloads (`studio-watchfaces-v1`)

| Watch Model | Platform & Display | Release Download |
|---|---|---|
| **Garmin Forerunner 965** | Connect IQ · 454×454 AMOLED (+ low-burn AOD) | [`BoostaoWatch-fr965.prg`](https://github.com/Boostao/boostao/releases/download/studio-watchfaces-v1/BoostaoWatch-fr965.prg) |
| **Garmin Forerunner 955 / 955 Solar** | Connect IQ · 260×260 MIP (always-crisp) | [`BoostaoWatch-fr955.prg`](https://github.com/Boostao/boostao/releases/download/studio-watchfaces-v1/BoostaoWatch-fr955.prg) |
| **Amazfit Bip 6** | Zepp OS · 390×450 Squircle AMOLED (+ low-burn AOD) | [`BoostaoWatch-bip6.zab`](https://github.com/Boostao/boostao/releases/download/studio-watchfaces-v1/BoostaoWatch-bip6.zab) |
| **Checksums** | SHA-256 integrity verification | [`SHA256SUMS.txt`](https://github.com/Boostao/boostao/releases/download/studio-watchfaces-v1/SHA256SUMS.txt) |

## How to Install — Garmin Forerunner 965 / 955 (USB)

1. Download `BoostaoWatch-fr965.prg` or `BoostaoWatch-fr955.prg` from [`studio-watchfaces-v1`](https://github.com/Boostao/boostao/releases/tag/studio-watchfaces-v1) (and verify against `SHA256SUMS.txt`).
2. Connect your watch via USB (**OpenMTP** on macOS or **File Explorer** on Windows) and copy the `.prg` file into `GARMIN/APPS/`.
3. Hold **UP/MENU → Watch Face → Boostao Watch**.
4. Switch styles anytime on the watch: **Watch Face → Customize → Boostao Face**.

## How to Install — Amazfit Bip 6 (Bluetooth · Zepp App)

1. Download `BoostaoWatch-bip6.zab` onto your phone from [`studio-watchfaces-v1`](https://github.com/Boostao/boostao/releases/tag/studio-watchfaces-v1).
2. Open the **Zepp** app → **Profile → Settings → About** and tap the **Zepp logo 7 times** to unlock **Developer Mode**.
3. Go to **Profile → Amazfit Bip 6 → Developer Mode → Mini Program → Install Local Package** (or open `.zab` via Zepp Developer / AmazFaces) and select `BoostaoWatch-bip6.zab` to push over Bluetooth.
4. Tap the watchface background on your Bip 6 to cycle through all 4 Boostao styles live.

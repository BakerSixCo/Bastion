# `app-icon-1`: BASTION's app icon (owner 12-01: "it can work in an icon for the app")

BASTION has no icon at all (lint `MissingApplicationIcon`): Android shows the default robot in Settings → Apps,
Recents, the share sheet and on ordinary installs' launchers. Lane B, PC only (no Gradle, no adb: Claude builds and
checks it on the S24+ and emulator).

## Standard method (follow it; say so in the report where you depart)

- Android **adaptive icon**: https://developer.android.com/develop/ui/views/launch/icon_design_adaptive
  - Two layers, each 108 × 108 dp. Android masks the outer edge (circle, squircle, rounded square, depending on the
    phone) and may move the layers for effects. Keep the whole mark inside the central **66 dp** safe zone.
  - A **monochrome** layer for Android 13+ themed icons (one colour, alpha only).
  - minSdk is 29, so `mipmap-anydpi-v26` covers every phone: **no PNG mipmaps**.
- Material icon guidance: one simple, bold silhouette readable at 48 px, **no text or letters**, no fine detail,
  no thin strokes (≥ 4 dp at 108 dp scale), front-facing, flat.

## Design brief

- BASTION: an offline field terminal (Backcountry AI & Situational Terminal for Information & Off-grid Networking).
  A *bastion* is the angled point of a star fort. Ideas that fit: a bastion/fortification outline, a shield, a
  topographic contour, a mesh of three linked nodes, a compass point. One idea, or two that merge into one shape.
- Colours from `android/app/src/main/java/com/bastion/terminal/ui/Theme.kt`: dark green `#264D08`, light green
  `#9CCC65`, off-white `#F7F9F2`, near-black `#0E120F`. Must read in both light and dark launchers (contrast ≥ 3:1
  between the mark and its background).
- **Never** imitate a brand, a product logo, a military unit insignia, a government seal or a real fort's plan. Original
  work only, released under the repo's GPL-3.0.
- An image model may help you sketch concepts, but the shipped icon is **hand-written vector paths** (crisp at every
  size, no licence questions about generated pixels).

## Deliverables (one commit on `chatgpt/app-icon-1`)

1. `docs/design/icon/`: **three concepts** as plain SVG (108 × 108 viewBox, safe-zone circle drawn on a separate
   guide layer you can delete), and a short `README.md`: the idea behind each, which one you implemented and why.
2. The chosen one as Android resources:
   - `android/app/src/main/res/drawable/ic_launcher_foreground.xml` (vector, `viewportWidth/Height` 108)
   - `android/app/src/main/res/drawable/ic_launcher_monochrome.xml` (same shape, one colour)
   - `android/app/src/main/res/values/ic_launcher_background.xml` (`<color name="ic_launcher_background">`)
   - `android/app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml` and `ic_launcher_round.xml`
     (`<adaptive-icon>` with background, foreground, monochrome)
3. `AndroidManifest.xml`: `android:icon="@mipmap/ic_launcher"` and `android:roundIcon="@mipmap/ic_launcher_round"`
   on `<application>` only (the `HomeAlias` activity-alias inherits it; do not change the alias otherwise).
4. Remove the `MissingApplicationIcon` entry from `android/app/lint-baseline.xml`.
5. A JVM test `android/app/src/test/java/com/bastion/terminal/ui/AppIconTest.kt`: the manifest names both icons;
   both adaptive-icon files have background, foreground and monochrome; every path in the foreground fits the 66 dp
   safe zone (parse the `pathData` numbers and check they lie within the central 66 dp circle's bounding box at least);
   no `<text>` anywhere in the icon files.

Report (`docs/chatgpt-tasks/app-icon-1-report.md`, short): the three concepts, the pick, what you could not check
(you cannot see it on a phone: Claude does that, labelled "tested on Galaxy S24+"). Claude shows the owner the three
concepts; the owner may pick another, so keep all three as clean SVGs.

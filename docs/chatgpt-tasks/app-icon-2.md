# `app-icon-2`: an S-tier BASTION icon (owner 12-01: "S-tier and next level for a badass icon")

`app-icon-1` (the field-patch shield) is merged and seen on the Galaxy S24+
(`docs/design/icon/s24-app-info-v1.png`). The shield works; the terminal inside reads as a lowercase "d". The owner
wants a real design pass, not a patch. Lane B, PC only; Claude builds it and checks it on the phone.

## What "S-tier" means here (the bar the report must show it clears)

1. **Reads in one glance at 24, 48 and 96 px**, on light and dark wallpapers, in a circle, squircle and rounded-square
   mask, and as a one-colour themed icon (Android 13+). Squint test: blurred to 8 px it is still a distinct shape.
2. **One idea, owned.** It says "field terminal you trust when nothing else works": a fortified point (a bastion is the
   angled point of a star fort), off-grid, navigation, mesh. Pick one strong silhouette; at most one secondary motif.
3. **No letters, no words, no numerals**, nothing that reads as a letter (the "d" lesson: test each concept for letter
   readings at 48 px and say how).
4. **Original and clean of others' marks:** no brand, product logo, military unit insignia, rank, government seal,
   weapon, skull, or a real fort's plan. Released under the repo's GPL-3.0.
5. **Built like a platform icon:** Android adaptive icon (108 dp layers, mark inside the 66 dp safe zone), with
   depth: the **background layer is a design, not a flat colour** (e.g. a subtle topographic contour or star-fort
   facet pattern in the theme's greens) and the foreground is the emblem, so launchers' parallax and masks look
   intentional. Vector only (VectorDrawable paths; gradients allowed). No raster images.
6. **A family, not one file:** the same mark as (a) the launcher icon, (b) the monochrome themed icon, (c) a
   **24 dp status-bar notification icon** (white silhouette on transparent, Android's rule: no colour, no background;
   BastionService uses a stock Android icon today), and (d) a 512 px PNG for documents and the kit.

## Method

- **Explore wide first:** at least **6 directions** (e.g. star-fort bastion point, shield + compass rose, topo ridge
  inside a fort outline, three mesh nodes forming a fort point, a north-pointing bastion arrow, a beacon/lantern on a
  rampart). You may use ChatGPT's image generation **for concept sketches only**; the shipped art is hand-written
  vector paths (crisp at every size, no licence questions about generated pixels).
- **Shortlist 3**, each as clean SVG plus a preview sheet PNG (`docs/design/icon/sheet-<name>.png`): 24/48/96/192 px,
  three masks, light and dark wallpaper, themed monochrome, the notification icon at 24 px, and an 8 px blur.
- **Ask the owner to pick** (they review the sheets with you in ChatGPT). Record the pick and the owner's words in the
  report. Do not implement before the pick.
- Colours from `ui/Theme.kt`: dark green `#264D08`, light green `#9CCC65`, off-white `#F7F9F2`, near-black `#0E120F`;
  one accent allowed if it earns its place (e.g. a signal amber), with contrast ≥ 3:1 against its neighbour.

## Deliverables (branch `chatgpt/app-icon-2`, one commit per step)

1. `docs/design/icon/`: the 6 directions (SVG or sketch), the 3 shortlisted SVGs and their preview sheets, `README.md`.
2. After the owner's pick: `res/drawable/ic_launcher_foreground.xml`, `ic_launcher_background.xml` (a vector, replacing
   the flat colour), `ic_launcher_monochrome.xml`, `res/drawable/ic_stat_bastion.xml` (24 dp), the two
   `res/mipmap-anydpi/` adaptive icons (no `-v26`: minSdk is 29, lint `ObsoleteSdkInt`), and
   `docs/design/icon/bastion-512.png`.
3. `BastionService`: `.setSmallIcon(R.drawable.ic_stat_bastion)`.
4. `AppIconTest` extended: background is a vector; the notification icon is one colour (white) with no background;
   every layer's geometry inside the safe zone; no `<text>`.
5. Report `app-icon-2-report.md`: the 6, the 3, the owner's pick in their words, how the letter reading and the 8 px
   blur were checked. Claude then checks it on the S24+ (launcher, app info, notification shade, themed icons).

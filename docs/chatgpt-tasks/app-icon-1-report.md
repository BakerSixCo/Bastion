# BASTION app icon

Drew three original SVG concepts in [the icon directory](../design/icon/README.md): Fort point, Contour and Trail compass. Implemented Fort point for its broad silhouette and legible inset. The same polygon geometry drives the full-color and monochrome layers. Both launcher resources are adaptive icons, and the manifest points to both. Removed the corresponding lint-baseline entry.

- **PC structural checks passed.** Python parsed the XML and SVG, verified manifest and layer references, absence of text elements, matching foreground and monochrome geometry, and circle containment for all three concepts. Fort point's farthest vertex is 31 dp from center, within the 33 dp radius. The mark's contrast against its background is 9.21:1. Contour and Trail compass each measured 10.11:1.
- **JVM test authored.** `AppIconTest` checks manifest wiring, adaptive layers, safe-zone geometry and absence of text in the Android icon resources. JVM execution, Android resource compilation, lint and rendering on the Galaxy S24+ or emulator remain unverified.

## Field patch revision

The owner requested a rugged field-patch direction after reviewing the concepts. The implemented launcher mark now uses a shield patch around a handheld field terminal. The original three SVGs remain available in the design directory. Python verified that both Android layers and the new SVG use identical polygon geometry, with a maximum radius of 31.8 dp. The foreground and background retain the measured 9.21:1 contrast. A PC preview was inspected at 48 px. JVM execution and Android rendering remain pending.

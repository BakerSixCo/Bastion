# BASTION launcher design review

Explored Mesh beacon, Night outpost, Terrain relay, Wayfinder, Watchfire and Signal lens. Shortlisted the first three. Mesh beacon carries forward the owner's preference for the mountain and mesh-node concept. Night outpost emphasizes the name and Terrain relay emphasizes navigation.

Made review sheets for 24, 48, 96 and 192 px in circle, squircle and rounded-square masks on light and dark backgrounds. Each sheet also shows a themed and notification study and an 8 px Gaussian-blurred downsample enlarged for inspection. Checked all six designs at 48 px for enclosed letter shapes and joining strokes. Replaced Terrain relay's initial M-like ridge with a single curved pass. Signal lens has an O-like inner ring and was left off the shortlist. Mesh beacon's triangle retains visible corner nodes and no crossbar. Night outpost reads as a closed fort emblem. At 8 px the shortlisted marks read as a triangular loop, a pointed lozenge and a rounded loop, respectively.

**PC verified.** Parsed all six SVGs and checked that every foreground endpoint and cubic control point stays within the 33 dp-radius circle. Rendered the preview sheets and inspected them in the session. Native Android rendering and the launcher and notification implementation are pending the owner's choice.

## Owner's direction and implementation

The owner asked for “meshed nodes above and around the maointisn” and “a radio signal coming from the top of the mountain or signals between the nodes”. This refines the Mesh beacon shortlist into **Summit Relay**. The hand-drawn Android vector keeps the faceted mountain and adds an open network, two summit radio waves and a layered green adaptive background. The themed icon uses white versions of the same paths with fewer details. The 24 dp notification uses only the peak and summit signal. BastionService points to that notification resource. The 512 px PNG is rendered from the final vector artwork.

**PC verification.** Parsed the Android XML and SVG. Checked adaptive references, the maximum 32.25 dp foreground radius, monochrome path membership, white inset notification geometry, full-bleed background viewport and the dimensions of the 512 px export. The launcher preview was inspected at 48 px; the mountain and waves read independently and there was no enclosed letter shape. The background artwork uses the full 108 dp layer intentionally. Android resource compilation, JVM execution and the Galaxy S24+ launcher, themed and notification checks remain pending.

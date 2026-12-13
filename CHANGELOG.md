# Changelog

## 0.2.0 (2026-12-13)

Restructured into a domain package with a CubeSat subpackage.

- **Moved:** the CubeSat modules now live in `cadbuildr.space.cubesat`
  (`cds`, `structure`, `deployers`, `modules`, `checks`, `interfaces`,
  `catalog`; `cubesat.py` is now `cubesat/satellite.py`). Import from
  `cadbuildr.space.cubesat`: `from cadbuildr.space.cubesat import CubeSat`.
- **Moved:** PC/104 (`PC104Board`, `PC104Stack`, `BOARD`, `HEADER`...) is now
  `cadbuildr.electronics.pc104` (cadbuildr-electronics 0.5.0, now a
  dependency at `>=0.5.0`); `cadbuildr.space.cubesat` re-exports
  `PC104Board` and `PC104Stack`. Their library ids are now
  `electronics.pc104:<Class>`.
- **Deprecated, removed in 0.3.0:** the old paths `cadbuildr.space.<module>`
  and the top-level names (`from cadbuildr.space import CubeSat`) still work
  with a `DeprecationWarning`.
- **Private:** `set_name` and `cadbuildr.space.hardware` are no longer public
  (name parts with `obj.name = StringParameter(value=...)`).
- README rewritten for users; the maintainer card is in `PACKAGE.md`. The
  Hub hero is a landscape image; the vendor BOM showcase groups repeated parts
  ("4× EnduroSat 3U Solar Panel").
- **Removed:** the `examples` extra. The vendor catalogs depend on this
  package, so install the ones `examples/cubesat_3u.py` uses directly.
- Requires `cadbuildr-foundation>=0.4.1,<0.5.0`.

## 0.1.5 (2026-12-12)

- `width_mm`, `depth_mm` and `height_mm` now use the same definition as
  `cadbuildr-stdlib`, so both libraries can be imported together.
- README and skill: install from the GitHub tag.

## 0.1.4 (2026-12-10)

Detail round: what a CubeSat engineer expects to see, still within the CDS
envelope.

- Rail ends: CDS separation-spring plungers at the +Z feet and deployment
  switch plungers at the -Z feet (`RailPlunger`, 17-4PH, in 2 mm bores).
- Body panels: cells with cropped corners, a silver-plated Kovar busbar and
  interconnect tabs per cell (`CellInterconnects`); antenna housings show
  their four stowage doors.
- Stack modules and box modules carry milled side pockets.
  `StackModule(aperture=, barrel_height=)` draws an optical payload: lens
  barrel with mount flange and a fused-silica front element.
  `FacePanel(aperture=)` cuts a square camera opening through an end panel.
  `StackModule(cells=3)` draws a battery pack: 18650 cells in blind bores
  of a cell cradle, nickel strips across their ends in end pockets, and a
  window onto the cells on each side.
- Deployer: milled wall pockets between 12 mm ribs; stainless hinge leaves
  and latch hardware flush in their recesses;
  `CubeSatDeployer(door_open=)` swings the door open for a view (the
  published envelope holds when shut). The main spring is drawn as its
  solid coil envelope (a bored tube read as an open hole). The generic 3U example shows it
  open with a camera payload.
- Hub showcase: `[tool.cadbuildr.hub]` lists the CDS fit report, the mass
  budget, the vendor-built 3U BOM and Prototype renders under `showcase/`
  (`examples/make_showcase.py` regenerates the reports).

## 0.1.3 (2026-12-10)

Quality rework: real fasteners, no floating or clashing parts, and a part
tree that reads like the product.

- Fasteners everywhere, from stdlib: the PC/104 stack is four DIN 976 M3
  rods screwed into the -Z end frame, aluminium spacers, DIN 433 washers
  and ISO 4032 nuts; end frames held to the rails by ISO 7045 M3 x 10; body
  and end panels by ISO 7045 M2 x 6 into tapped frame holes; daughter
  modules on M2 hex standoffs (`PC104Board(carry=...)`).
- No floating or clashing parts: stack-through headers fill the board
  pitch with a socket for the next board's pin tails (a slot in the PCB);
  stack modules carry pin tails and stack flush; body panels sit between
  the rails with 0.2 mm fit (`face_panel_size` 82.6 mm for a 3U); end
  panels (`face="pz"`) on the +Z frame; deployer guide rails back onto the
  walls / dividers, pusher plate on a main spring, door with hinge knuckles; the
  cutaway drops the +Y (camera-side) wall.
- Part tree reads like the product: `<PN> NOUN, MODIFIER` names
  (`set_name`), named materials (Al 7075-T6 hard anodised rails, Al 6061-T6
  frames, FR-4, PBT headers, 17-7PH springs...), one sub-assembly per end
  frame, stack level, tie rod, panel mount and standoff kit. Catalog items
  compose their template in place and bill as one bought line.
- `CubeSatStructure`, `BoxModule`, `FacePanel` are assemblies now (were
  parts); body panels carry 40 x 80 mm cell tiles crosswise.
- `outline_only()` builds stack modules as their published body (V1
  outline checks).
- `PC104Stack`: a module taller than one standoff is spanned by the tie
  rods; the next level clears this one's components with its underside.
- Catalog colours for the `radios` and `cells` families.
- Solar-cell spec keys (`efficiency_pct`, `area_cm2`, `voc_v`, `isc_a`,
  `vmp_v`, `imp_a`) and the `cell` form factor; `FacePanel` accepts
  thicknesses down to 0.1 mm (bare cells).
- Space vendor catalogs now include `cadbuildr-vendor-nanoavionics`,
  `-azurspace`, `-exolaunch` and `-aacclyde`.

## 0.1.2 (2026-12-10)

- Library dependencies are version ranges.
- README gains the Summary / Tags / Status / Guidelines / Dependencies
  sections; code formatted with black.

## 0.1.1 (2026-12-10)

- Installable from its git tag.

## 0.1.0 (2026-12-10)

- CDS Rev 14.1 sizes 1U-12U, rails, protrusion, mass and CG limits.
- PC/104 board, header and stack templates; CubeSat structure (rail/tab).
- Deployer template with slot grid and the rails/slot mate rule.
- Stack, box and face-panel templates and `CatalogItem` for vendor catalogs.
- CDS fit checks as a foundation Report; space spec keys for catalogs.

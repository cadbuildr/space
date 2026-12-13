# cadbuildr-space

## Summary

Space as code for CADbuildr: the CubeSat standards modelled once, so vendor
catalogs and designs plug into the same interfaces and the same checks.

- **CubeSat Design Specification (CDS Rev 14.1)**: 1U, 1.5U, 2U, 3U, 6U and
  12U envelopes, rails (8.5 mm, 1 mm edge radius), 6.5 mm protrusion zone,
  mass and centre-of-gravity limits (`cds.SIZES`, `cds.RAIL`).
- **PC/104**: board outline 3.550 x 3.775 in with the asymmetric hole
  pattern, 15.24 mm stack pitch, CubeSat Kit stack-through headers
  (`PC104Board`, `PC104Stack` on stdlib hex standoffs).
- **Structures and deployers**: `CubeSatStructure` (rail or tab style),
  `CubeSatDeployer` with a slot grid; the `CubeSatRails` / `DeployerSlot`
  mate rule checks style, footprint and length.
- **Templates for catalogued hardware**: `StackModule`, `BoxModule`,
  `FacePanel` and `CatalogItem`, the base of the `cadbuildr-vendor-*` space
  catalogs (EnduroSat, GomSpace, ISISPACE).
- **Fit checks**: `CubeSat.fit_report()` returns a foundation `Report`:
  rail clearance, stack height, mass budget, CG, and the deployer fit.

```python
from cadbuildr.foundation import Assembly, show
from cadbuildr.space import CubeSat, CubeSatDeployer, PC104Board

sat = CubeSat("3U")
sat.stack([PC104Board(top_height=11, label="EPS"), PC104Board(label="OBC")])
pod = CubeSatDeployer(outer=(130, 130, 414), slot_size="3U")
launch = Assembly()
launch.ground(pod, at=(0, 0, 0))
launch.connect(sat.interface("rails"), pod.interface("slot_0"))
print(sat.fit_report(deployer=pod).data["passed"])
show(launch)
```

Examples: `examples/generic_3u.py` (standard only) and
`examples/cubesat_3u.py`, a 3U from vendor parts (EnduroSat structure, EPS
and solar panels, GomSpace magnetorquer, OBC and UHF radio, an ISISPACE
antenna, loaded into an ISISPACE QuadPack) with its BOM and product links.
That example needs the `examples` extra.

Every value comes from a public source listed in `SOURCES.md`, the source
URLs are in each module's `SOURCES`, and whatever is drawn without a
published value is in that module's `APPROXIMATED`.

Space spec keys (`band`, `form_factor`, `cubesat_u`, `battery_capacity_wh`,
`payload_mass_max_kg`, ...) are registered into the stdlib catalog
vocabulary on import (`cadbuildr.space.specs`).

## Install

```bash
pip install "cadbuildr-space @ git+https://github.com/cadbuildr/space.git@v0.1.5"
```

The `examples` extra adds the EnduroSat, GomSpace and ISISPACE catalogs used
by `examples/cubesat_3u.py`.

## Tags

cad, python, library, space, cubesat, cds, pc104, deployer, satellite, smallsat, fit-check

## Status

yellow

## Guidelines

- The standards are modelled once here; vendor catalogs
  (`cadbuildr-vendor-*`) build on `CatalogItem` and the templates, never
  re-draw a PC/104 board, a structure or a deployer.
- Every value carries a public source (`SOURCES` per module,
  `SOURCES.md`); a value drawn without one goes in that module's
  `APPROXIMATED`. A wrong dimension is worse than a missing one.
- Checks report through foundation `Report` issues with stable `space.*`
  codes; never silently clamp a value to make a check pass.
- Reuse stdlib (standoffs, catalogs) and electronics (header interfaces);
  add new spec keys in `cadbuildr.space.specs`, not in stdlib.

## Dependencies

### Upstream

- `cadbuildr-foundation`: parts, assemblies, interfaces, reports.
- `cadbuildr-stdlib`: hex standoffs, catalog framework.
- `cadbuildr-electronics`: header pin/socket interfaces.

### Downstream

- `cadbuildr-vendor-endurosat`, `cadbuildr-vendor-gomspace`,
  `cadbuildr-vendor-isispace`, `cadbuildr-vendor-nanoavionics`,
  `cadbuildr-vendor-azurspace`, `cadbuildr-vendor-exolaunch`,
  `cadbuildr-vendor-aacclyde` (space vendor catalogs).

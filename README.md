# cadbuildr-space

Design CubeSats as Python code: CDS 1U–12U structures, PC/104 stacks, panels and deployers, checked against the CubeSat Design Specification.

![A 3U CubeSat built with cadbuildr-space: closed, panels off, and loaded in a deployer](preview.png)

## Install

```bash
pip install "cadbuildr-space @ git+https://github.com/cadbuildr/space.git@v0.2.0"
```

The repository is private to the CADbuildr organisation; ask a member for access.
It pulls `cadbuildr-foundation`, `cadbuildr-stdlib` and `cadbuildr-electronics`.

## Example

```python
from cadbuildr.foundation import Assembly, show
from cadbuildr.space.cubesat import CubeSat, CubeSatDeployer, PC104Board

sat = CubeSat("3U")
sat.stack([PC104Board(top_height=11, label="EPS"), PC104Board(label="OBC")])
pod = CubeSatDeployer(outer=(130, 130, 414), slot_size="3U")

launch = Assembly()
launch.ground(pod, at=(0, 0, 0))
launch.connect(sat.interface("rails"), pod.interface("slot_0"))

print(sat.fit_report(deployer=pod).data["passed"])  # True
show(launch)
```

## What's included

- **`cadbuildr.space.cubesat`**: everything for a CubeSat.
  - `CubeSat`: the satellite. Stack boards with `stack([...])`, mount panels with `mount(...)`, and check it with `fit_report()` (rail clearance, stack height, mass, centre of gravity, deployer fit).
  - `CubeSatStructure`: rail or tab style, 1U, 1.5U, 2U, 3U, 6U and 12U, from the CDS Rev 14.1 envelopes (`SIZES`, `size("6U")`).
  - `CubeSatDeployer`: a deployer with a slot grid. The `CubeSatRails` / `DeployerSlot` mate checks style, footprint and length.
  - `StackModule`, `BoxModule`, `FacePanel` and `CatalogItem`: templates for avionics, batteries, payloads and solar panels. The space vendor catalogs build on them.
  - `PC104Board` and `PC104Stack`, re-exported from `cadbuildr.electronics.pc104`.
- **`cadbuildr.space.specs`**: spec keys for space parts (`band`, `form_factor`, `cubesat_u`, `battery_capacity_wh`...), registered into the stdlib catalog vocabulary on import.

## Learn more

- API reference and usage rules: [`SKILL.md`](SKILL.md)
- [`examples/generic_3u.py`](examples/generic_3u.py): a complete 3U from the standard alone (EPS, battery, OBC and radio, ADCS, optical payload, solar panels, antenna, deployer).
- [`examples/cubesat_3u.py`](examples/cubesat_3u.py): the same 3U from real vendor parts, with its bill of materials (needs the EnduroSat, GomSpace and ISISPACE vendor catalogs: `cadbuildr-vendor-endurosat`, `cadbuildr-vendor-gomspace`, `cadbuildr-vendor-isispace`).
- Vendor catalogs:
  - [EnduroSat](https://hub.cadbuildr.com/projects/cadbuildr/vendor-endurosat)
  - [GomSpace](https://hub.cadbuildr.com/projects/cadbuildr/vendor-gomspace)
  - [ISISPACE](https://hub.cadbuildr.com/projects/cadbuildr/vendor-isispace)
  - [NanoAvionics](https://hub.cadbuildr.com/projects/cadbuildr/vendor-nanoavionics)
  - [AZUR SPACE](https://hub.cadbuildr.com/projects/cadbuildr/vendor-azurspace)
  - [Exolaunch](https://hub.cadbuildr.com/projects/cadbuildr/vendor-exolaunch)
  - [AAC Clyde Space](https://hub.cadbuildr.com/projects/cadbuildr/vendor-aacclyde)

## Sources and limits

Every dimension comes from a public document listed in [`SOURCES.md`](SOURCES.md).
Anything drawn without a published value is listed in the `APPROXIMATED` table of its module (for example the rail L-angle wall, the header position and how panels fit).
Masses in the examples are design allocations, and the centre of gravity is an estimate from each item's bounding-box centre.

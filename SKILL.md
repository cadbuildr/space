---
name: cadbuildr-space
description: CubeSat design as CADbuildr code (cadbuildr.space.cubesat): CDS 1U-12U structures, PC/104 board stacks, face panels, deployers (rail or tab) and the CDS fit checks (rail clearance, stack height, mass budget, centre of gravity, deployer fit). Use when a design is a CubeSat or smallsat, needs a PC/104 stack, or must load into a CubeSat deployer; pair with the cadbuildr-vendor-* space catalogs for real parts.
---

# CubeSats (`cadbuildr-space`, `cadbuildr.space.cubesat`)

```python
from cadbuildr.foundation import Assembly, show
from cadbuildr.space.cubesat import (CubeSat, CubeSatDeployer, CubeSatStructure,
                                     PC104Board, StackModule, BoxModule, FacePanel,
                                     face_panel_size, size)

sat = CubeSat("3U")                        # or structure=from_sku("endurosat:STRUCTURE-3U")
obc = BoxModule(65, 40, 7, label="OBC", mass_kg=0.03)
st = sat.stack([PC104Board(top_height=11, label="EPS"),
                StackModule(height=24, label="battery", mass_kg=0.35),
                PC104Board(top_height=0, label="OBC carrier", carry=[(obc, (0, -8))])])
sat.mount(FacePanel(*face_panel_size("3U"), 1.6, style="cells", mass_kg=0.15), face="px")
sat.mount(FacePanel(98, 98, 7, notch=9, style="antenna"), face="pz")   # +Z end
report = sat.fit_report()                  # attached to the satellite
```

- Import from `cadbuildr.space.cubesat` (its `__all__` is the API). PC/104
  lives in `cadbuildr.electronics.pc104`; `PC104Board` / `PC104Stack` are
  re-exported here. The 0.1.x paths (`cadbuildr.space.CubeSat`,
  `cadbuildr.space.cds`, `cadbuildr.space.pc104`...) warn and go in 0.3.0.
  Don't use `set_name` (private): set `obj.name = StringParameter(value=...)`.
- Satellite frame: origin at the -Z rail ends, +Z along the length,
  `sat.structure.envelope` = (X, Y, Z) mm, `stack_zone` = free Z range,
  `columns` = 1U column centres.
- Everything is held by real fasteners (stdlib parts, named `<PN> NOUN,
  MODIFIER`): the stack is four M3 threaded rods screwed into the -Z end
  frame with aluminium spacers, washer + nut on top; end frames are M3
  screwed to the rails; a daughter module (`carry=[(module, (x, y))]` on a
  `PC104Board`) stands on four M2 standoffs; stack modules sit flush on
  each other (the housing spaces the stack).
- `mount(panel, face="px"|"nx"|"py"|"ny")`: a body panel between the
  rails (its width at most the rail gap, `face_panel_size` gives it),
  screwed with M2 x 6 into both end frames; it must span them (a short
  panel raises). `face="pz"`: an end panel on the +Z frame, four M2 x 6
  into the frame rim (a panel with no rim under its corners raises). Other
  items: `mount(item, at=(x, y, z))` in the satellite frame.
- Mass comes from `item.mass_kg` or the item's `__bom__()["mass_kg"]`;
  items without one are a `space.mass_unknown` warning, not an error.
- Deployer: `asm.connect(sat.interface("rails"), pod.interface("slot_0"))`;
  a wrong footprint, style or length raises. Then
  `sat.fit_report(deployer=pod)`. `cutaway=True` drops the +Y wall and
  `door_open=105` swings the door open, for pictures (the envelope holds
  only when shut).
- Optical payload: `StackModule(height=150, aperture=50, barrel_height=32)`
  (lens barrel + front element on the housing top, last stack level) and
  `FacePanel(..., style="antenna", aperture=54)` for the opening it looks
  through. `StackModule(height=24, cells=3)`: a battery pack of 18650
  cells. Rail feet carry CDS separation-spring and deployment-switch
  plungers automatically.
- Quality bar: the examples pass the core design rubrics (standard level,
  >= 0.70, no blocker) and the assembly lint with no error
  (`tests/test_design_bar.py`); keep new templates there.
- `outline_only()`: build stack modules as their published body (no pin
  tails, no mounting ears), for outline checks.
- Error codes: `space.cds.protrusion` (> 6.5 mm off a long face),
  `space.cds.protrusion_z`, `space.cds.minus_z`, `space.board_in_rail`,
  `space.stack_height`, `space.stack_collision`, `space.cds.mass`,
  `space.cds.cg`, `space.deployer.protrusion`, `space.deployer.length`.
- `SIZES` / `size("6U")` (`cadbuildr.space.cubesat.cds`): published envelope, mass and CG limits;
  `APPROXIMATED` in each module lists what is drawn without a published
  value (rail L-angle wall, end-frame inset, header position, panel fit,
  tie-rod clamping).

## Install

From its GitHub tag (PyPI release to come):

```toml
dependencies = [
  "cadbuildr-space @ git+https://github.com/cadbuildr/space.git@v0.2.0",
]
```

Vendor catalogs install the same way from `github.com/cadbuildr/vendor-<name>`.

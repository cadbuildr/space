# Agent Guide for `cadbuildr-space`

Design CubeSats as Python code: CDS 1U–12U structures, PC/104 stacks, panels and deployers, checked against the CubeSat Design Specification.

## Working in This Library

- Read [`SKILL.md`](SKILL.md) first for domain conventions, coordinate frames, mating interfaces, and usage recipes.
- **Package modules**: `cadbuildr/space/`.
- **Shared interfaces & reuse**: Expose vendor-neutral base classes, anchor coordinate frames (`+Z` outward face normal), and typed `Interface` / `@mate_rule` contracts so `vendor-*` catalogs and downstream CAD projects can subclass or mate parts without duplicating geometry. Reuse fasteners, bearings, bolt circles, and catalog primitives from `cadbuildr-stdlib`.
- **Part registration**: Register public parts with `@part(...)` so the CADbuildr Hub catalog indexes categories, parameters, and examples.
- **Documentation & hygiene**: Describe what the library provides and how to use it in the present tense. Never write changelog, migration, or genealogy notes or internal platform tooling references into descriptions, READMEs, skills, or docstrings.
- **Verification**: Run `uv run pytest` (or `python -m unittest`) and verify example `show()` views build cleanly without geometric interference before pushing or tagging a release.

## Package rules

- The standards are modelled once here; vendor catalogs
  (`cadbuildr-vendor-*`) build on `CatalogItem` and the templates, never
  re-draw a PC/104 board, a structure or a deployer.
- Domain package with focused subpackages (`cadbuildr.space.cubesat`, later
  `smallsat`/`launch`); general standards live in their home library
  (PC/104 is `cadbuildr.electronics.pc104`).
- Public API = `__all__` of `cadbuildr.space.cubesat`; helpers (`_geom`,
  `_hardware`, `set_name`) stay private. The 0.1.x import paths are shims
  until 0.3.0.
- Every value carries a public source (`SOURCES` per module,
  `SOURCES.md`); a value drawn without one goes in that module's
  `APPROXIMATED`. A wrong dimension is worse than a missing one.
- Checks report through foundation `Report` issues with stable `space.*`
  codes; never silently clamp a value to make a check pass.
- Reuse stdlib (standoffs, catalogs) and electronics (header interfaces);
  add new spec keys in `cadbuildr.space.specs`, not in stdlib.

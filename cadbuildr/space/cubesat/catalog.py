"""Base for space vendor catalog parts (``cadbuildr-vendor-*``).

A vendor family class subclasses :class:`CatalogItem`, sets ``VENDOR``,
``PUBLISHED`` (its generated SKU table) and ``KIND``, and is decorated with
``@assembly(id="vendors.<vendor>:<Class>")``. Every SKU then builds from the
shared templates of this library, so the geometry and the interfaces
(stack pitch, PC/104 holes, deployer slots, face panels) are modelled once:

======== ======================================== ===========================
KIND     template                                 published fields used
======== ======================================== ===========================
pc104    :class:`~.pc104.PC104Board`              ``height_mm`` (else approx.)
stack    :class:`~.modules.StackModule`           ``width/depth/height_mm``
box      :class:`~.modules.BoxModule`             ``width/depth/height_mm``
panel    :class:`~.modules.FacePanel`             ``width/depth/height_mm``
structure :class:`~.structure.CubeSatStructure`   ``cubesat_u`` + length
deployer :class:`~.deployers.CubeSatDeployer`     outer box + slot layout
======== ======================================== ===========================

The template is composed straight into the catalog item (no wrapper
level), the item is named ``<SKU> <NOUN>, <VENDOR>`` and its BOM line is
one bought line (``explode=False``, ``procurement="buy"``).

A ``PUBLISHED`` row is ``{"family", "model", "kind", "url", "specs",
"geometry", ...}``: ``specs`` are typed catalog specs, ``geometry`` the
template arguments (each either published, or listed by the vendor's
``dims.APPROXIMATED``). ``mass_upper_kg`` (when the vendor publishes only
"< N g") is used by the mass budget as a conservative value and never as
the catalog mass.
"""

from __future__ import annotations

from typing import Any, Dict, Mapping

from cadbuildr.foundation import Assembly

__all__ = ["CatalogItem", "KINDS"]

KINDS = ("pc104", "stack", "box", "panel", "structure", "deployer")

COLORS = {
    "eps": "#3a3f47",
    "battery": "#2f4f3a",
    "radio": "#5a3d2b",
    "radios": "#5a3d2b",
    "obc": "#2b3d5a",
    "adcs": "#4a2b5a",
    "antenna": "#d6ab4c",
    "antennas": "#d6ab4c",
    "solar-panel": "#1d2f5c",
    "solar": "#1d2f5c",
    "cells": "#1d2f5c",
}

#: Tree noun per catalog family (the ``NOUN`` of ``<SKU> <NOUN>, <VENDOR>``).
NOUNS = {
    "eps": "POWER SYSTEM",
    "battery": "BATTERY",
    "batteries": "BATTERY",
    "radio": "RADIO",
    "radios": "RADIO",
    "obc": "COMPUTER",
    "adcs": "ATTITUDE CONTROL",
    "antenna": "ANTENNA",
    "antennas": "ANTENNA",
    "solar-panel": "SOLAR PANEL",
    "solar": "SOLAR PANEL",
    "panels": "PANEL",
    "cells": "SOLAR CELL",
    "structures": "STRUCTURE",
    "deployers": "DEPLOYER",
    "payloads": "PAYLOAD",
    "boards": "BOARD",
    "modules": "MODULE",
    "stack": "MODULE",
}


def panel_style(family: str, sku: str, geometry: Mapping[str, Any]) -> str:
    """Which face-panel drawing a catalog row gets."""
    up = sku.upper()
    if family == "cells":
        return "cell"
    if "SOLAR" in up or family in ("solar", "solar-panel") or "TSP" in up:
        return "cells"
    if "PATCH" in up or geometry.get("disc"):
        return "patch"
    if family in ("antenna", "antennas") or "ANT" in up:
        return "antenna"
    return "plain"


class CatalogItem(Assembly):
    """One catalogued SKU built from the shared space templates."""

    VENDOR: str = ""
    PUBLISHED: Mapping[str, Dict[str, Any]] = {}
    KIND: str = ""

    def _build(self, sku: str, **display: Any) -> None:
        """Build ``sku``; ``display`` options (e.g. a deployer's ``cutaway``)
        go to the template and change no published value."""
        from .._geom import part_number, set_name

        if sku not in self.PUBLISHED:
            raise KeyError(
                f"{sku!r} is not in the {self.VENDOR} catalog; "
                f"SKUs: {sorted(self.PUBLISHED)}"
            )
        p = self.PUBLISHED[sku]
        g = {**p.get("geometry", {}), **display}
        kind = p.get("kind", self.KIND)
        # a row's own colour, else its family's, else the template default
        color = g.pop("color", COLORS.get(p["family"]))
        if color is not None and kind not in ("structure", "deployer"):
            g["color"] = color
        label = f"{p['model']}"
        pn = part_number(sku)
        if kind == "pc104":
            from cadbuildr.electronics.pc104 import compose_board

            compose_board(self, label=label, pn=pn, **g)
        elif kind == "stack":
            from .modules import compose_stack_module

            compose_stack_module(self, label=label, pn=pn, **g)
        elif kind == "box":
            from .modules import compose_box_module

            compose_box_module(self, label=label, pn=pn, **g)
        elif kind == "panel":
            from .modules import compose_face_panel

            g.setdefault("style", panel_style(p["family"], sku, g))
            compose_face_panel(self, label=label, pn=pn, **g)
        elif kind == "structure":
            from .structure import compose_structure

            compose_structure(self, label=label, pn=pn, **g)
        elif kind == "deployer":
            from .deployers import compose_deployer

            compose_deployer(self, label=label, pn=pn, **g)
        else:
            raise ValueError(f"{self.VENDOR}:{sku}: unknown kind {kind!r} ({KINDS})")
        self.inner = self
        self.sku = sku
        self.label = label
        self.kind = kind
        noun = NOUNS.get(p["family"], "MODULE")
        if kind == "structure":
            noun = "STRUCTURE"
        elif kind == "deployer":
            noun = "DEPLOYER"
        set_name(self, pn, noun, self.VENDOR)
        if p.get("mass_upper_kg") is not None:
            #: conservative mass for budgets (the vendor publishes "< N g")
            self.mass_kg = float(p["mass_upper_kg"])

    def __bom__(self) -> Dict[str, Any]:
        from cadbuildr.stdlib.catalogs import bom_for, lookup

        out = dict(bom_for(lookup(f"{self.VENDOR}:{self.sku}")))
        out.setdefault("procurement", "buy")
        # one bought line: the parts inside are the vendor's, not ours
        out["explode"] = False
        return out

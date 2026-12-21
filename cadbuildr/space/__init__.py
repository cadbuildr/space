"""cadbuildr-space: space hardware as CADbuildr code.

* :mod:`cadbuildr.space.cubesat`: CubeSats (CDS 1U-12U structures,
  deployers, stack modules and face panels, the CDS fit checks).
* :mod:`cadbuildr.space.specs`: the spec keys space vendor catalogs share
  (registered into the stdlib catalog vocabulary on import).

PC/104 boards and stacks are in :mod:`cadbuildr.electronics.pc104`.

The names that used to be importable from ``cadbuildr.space`` (``CubeSat``,
``PC104Board``...) still work in 0.2.x with a ``DeprecationWarning``; import
them from :mod:`cadbuildr.space.cubesat`. They go in 0.3.0.
"""

from __future__ import annotations

import importlib
import warnings
from typing import Any

from . import specs  # noqa: F401 - registers the space spec keys
from .cubesat.interfaces import (
    CubeSatRails,
    DeployerSlot,
    PC104Header,
    PC104Stack as PC104StackInterface,
    PanelFace,
    PayloadBase,
    PayloadMount,
    SolarPanelMount,
)

__version__ = "0.2.0"

__all__ = [
    "CubeSatRails",
    "DeployerSlot",
    "PC104Header",
    "PC104StackInterface",
    "PanelFace",
    "PayloadBase",
    "PayloadMount",
    "SolarPanelMount",
    "cubesat",
    "specs",
]

#: Old top-level names (0.1.x) -> module that now holds them. Removed in 0.3.0.
_MOVED = {
    **{
        name: "cadbuildr.space.cubesat"
        for name in (
            "BoxModule CatalogItem CubeSat CubeSatDeployer CubeSatRails CubeSatSize "
            "CubeSatStructure DeployerSlot FacePanel PROTRUSION_MAX RAIL SIZES "
            "StackModule face_panel_size fit_report mass_of outline_only size"
        ).split()
    },
    **{
        name: "cadbuildr.electronics.pc104"
        for name in ("BOARD", "HEADER", "PC104Board", "PC104Stack")
    },
}


def __getattr__(name: str) -> Any:
    if name == "cubesat":
        return importlib.import_module("cadbuildr.space.cubesat")
    if name == "set_name":
        warnings.warn(
            "cadbuildr.space.set_name is private since 0.2.0 and goes in 0.3.0; "
            "name parts with obj.name = StringParameter(value=...)",
            DeprecationWarning,
            stacklevel=2,
        )
        from ._geom import set_name

        return set_name
    target = _MOVED.get(name)
    if target is None:
        raise AttributeError(f"module 'cadbuildr.space' has no attribute {name!r}")
    warnings.warn(
        f"cadbuildr.space.{name} moved to {target}.{name} in 0.2.0; the old name "
        "goes in 0.3.0",
        DeprecationWarning,
        stacklevel=2,
    )
    return getattr(importlib.import_module(target), name)

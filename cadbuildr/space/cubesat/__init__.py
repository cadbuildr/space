"""CubeSats: the Cal Poly CubeSat Design Specification (CDS Rev 14.1),
structures, deployers, the templates vendor catalogs build on, and the CDS
fit checks.

* :mod:`.cds`: envelopes 1U ... 12U, rails, protrusions, mass and CG limits.
* :mod:`.structure`: :class:`CubeSatStructure`, rail or tab style, any size.
* :mod:`.deployers`: :class:`CubeSatDeployer` and the published allowances.
* :mod:`.satellite` + :mod:`.checks`: :class:`CubeSat`, an assembly that
  runs the fit checks (rail clearance, stack height, mass, CG, deployer fit).
* :mod:`.modules` + :mod:`.catalog`: :class:`StackModule`,
  :class:`BoxModule`, :class:`FacePanel` and :class:`CatalogItem`, the base of
  the ``cadbuildr-vendor-*`` space catalogs.
* :mod:`.interfaces`: the :class:`CubeSatRails` / :class:`DeployerSlot` mate.

PC/104 boards and stacks live in :mod:`cadbuildr.electronics.pc104` (a
general board standard); :class:`PC104Board` and :class:`PC104Stack` are
re-exported here because every CubeSat stack uses them.
"""

from __future__ import annotations

from cadbuildr.electronics.pc104 import PC104Board, PC104Stack

from .. import specs  # noqa: F401 - registers the space spec keys
from .catalog import CatalogItem
from .cds import PROTRUSION_MAX, RAIL, SIZES, CubeSatSize, size
from .checks import fit_report
from .deployers import CubeSatDeployer
from . import interfaces
from .interfaces import (
    CubeSatRails,
    DeployerSlot,
    PC104Header,
    PC104Stack as PC104StackInterface,
    PanelFace,
    PayloadBase,
    PayloadMount,
    SolarPanelMount,
)
from .modules import BoxModule, FacePanel, StackModule, face_panel_size, outline_only
from .satellite import CubeSat, mass_of
from .structure import CubeSatStructure

__all__ = [
    "BoxModule",
    "CatalogItem",
    "CubeSat",
    "CubeSatDeployer",
    "CubeSatRails",
    "CubeSatSize",
    "CubeSatStructure",
    "DeployerSlot",
    "FacePanel",
    "PC104Board",
    "PC104Header",
    "PC104Stack",
    "PC104StackInterface",
    "PROTRUSION_MAX",
    "PanelFace",
    "PayloadBase",
    "PayloadMount",
    "RAIL",
    "SIZES",
    "SolarPanelMount",
    "StackModule",
    "face_panel_size",
    "fit_report",
    "interfaces",
    "mass_of",
    "outline_only",
    "size",
]

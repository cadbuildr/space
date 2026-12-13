"""cadbuildr-space: the open CubeSat interfaces, modelled once.

* :mod:`~cadbuildr.space.cds`: the Cal Poly CubeSat Design Specification
  (Rev 14.1): envelopes 1U ... 12U, rails, protrusions, mass and CG limits.
* :mod:`~cadbuildr.space.pc104`: the PC/104 board outline and holes, the
  CubeSat Kit H1/H2 bus headers, :class:`PC104Board` and :class:`PC104Stack`.
* :mod:`~cadbuildr.space.structure`: :class:`CubeSatStructure`, a CDS
  structure for any size with deployer / stack / face interfaces.
* :mod:`~cadbuildr.space.deployers`: :class:`CubeSatDeployer` (rail or tab
  style) and the published deployer allowances.
* :mod:`~cadbuildr.space.cubesat` + :mod:`~cadbuildr.space.checks`:
  :class:`CubeSat`, an assembly that runs the CDS fit checks.
* :mod:`~cadbuildr.space.modules` + :mod:`~cadbuildr.space.catalog`: the
  templates vendor catalogs build on (stack module, daughter module, face
  panel) and :class:`CatalogItem`, their base class.
* :mod:`~cadbuildr.space.specs`: the spec keys space vendor catalogs share.

Vendor catalogs (``cadbuildr-vendor-endurosat``, ``-gomspace``,
``-isispace``...) build their parts on these templates and interfaces.
"""

from __future__ import annotations

from . import specs  # noqa: F401 - registers the space spec keys
from .cds import PROTRUSION_MAX, RAIL, SIZES, CubeSatSize, size
from .checks import fit_report
from .cubesat import CubeSat, mass_of
from .deployers import CubeSatDeployer
from .catalog import CatalogItem
from ._geom import set_name
from .interfaces import CubeSatRails, DeployerSlot
from .modules import BoxModule, FacePanel, StackModule, face_panel_size, outline_only
from .pc104 import BOARD, HEADER, PC104Board, PC104Stack
from .structure import CubeSatStructure

__version__ = "0.1.5"

__all__ = [
    "set_name",
    "BOARD",
    "BoxModule",
    "CatalogItem",
    "FacePanel",
    "StackModule",
    "face_panel_size",
    "outline_only",
    "CubeSat",
    "CubeSatDeployer",
    "CubeSatRails",
    "CubeSatSize",
    "CubeSatStructure",
    "DeployerSlot",
    "HEADER",
    "PC104Board",
    "PC104Stack",
    "PROTRUSION_MAX",
    "RAIL",
    "SIZES",
    "fit_report",
    "mass_of",
    "size",
]

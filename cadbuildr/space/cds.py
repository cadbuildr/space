"""CubeSat Design Specification (CDS): the published numbers, one table.

Sources:

* ``CDS_1U_3U``: Cal Poly, *CubeSat Design Specification* Rev. 14.1 (2022),
  sections 3.1–3.3 and figures 3–5 (1U, 1.5U, 2U, 3U, 3U+).
* ``CDS_6U``: Cal Poly, *6U CubeSat Design Specification* Rev. 1.0 (2018),
  superseded by Rev. 14.1 (which covers 6U and 12U); kept for its history
  (it allowed 10 mm protrusions, Rev. 14.1 allows 6.5 mm on every size).

Every table value carries the source key it was read from (``source``).
:data:`APPROXIMATED` lists anything the geometry draws that the CDS does
not fix (frame thickness, rib spacing), so a user knows what to check
against their own structure vendor.

Frame used by every part in :mod:`cadbuildr.space`: the satellite's
geometric centre is on the Z axis; ``z = 0`` is the -Z rail end plane and
the satellite extends to ``z = height`` (+Z, the deployer door side). The
four rails run along Z at the corners of the ``width_x`` x ``width_y``
envelope.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

__all__ = [
    "APPROXIMATED",
    "CDS_1U_3U",
    "CDS_6U",
    "CubeSatSize",
    "PROTRUSION_MAX",
    "RAIL",
    "SIZES",
    "SOURCES",
    "STANDOFF_PROTRUSION",
    "TUNA_CAN",
    "size",
]

CDS_1U_3U = "https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf"
CDS_6U = (
    "https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/6U_CDS_2018-06-07_rev_1.0.pdf"
)

SOURCES: Dict[str, str] = {
    "cds-14.1": CDS_1U_3U,
    "cds-6u-1.0": CDS_6U,
}


@dataclass(frozen=True)
class RailSpec:
    """The deployer-contact rails (CDS 3.2)."""

    #: minimum rail width (CDS 14.1 2.2.5), mm
    width: float = 8.5
    #: minimum radius on the rail edges, mm
    edge_radius: float = 1.0
    #: minimum rail-end (standoff) contact face, mm x mm
    end_face: float = 6.5
    #: fraction of the rail length that must be in contact with the deployer
    contact_ratio: float = 0.75
    #: rail surface: hard anodised aluminium, roughness Ra (µm) max
    roughness_ra_um: float = 1.6
    source: str = "cds-14.1"


RAIL = RailSpec()

#: Components may not stick out more than this from the rail planes, on
#: the four long faces and +Z (CDS 14.1 2.2.3, the "yellow" faces), mm.
PROTRUSION_MAX = 6.5


@dataclass(frozen=True)
class CubeSatSize:
    """One CubeSat size: envelope (rail to rail), mass and CG limits."""

    id: str
    #: volume in U (1U = one 10 cm cell)
    u: float
    width_x: float
    width_y: float
    height: float
    #: maximum mass, kg (CDS "typical maximum"; heavier is evaluated per mission)
    mass_max_kg: float
    #: centre of gravity: max offset from the geometric centre, mm (x, y, z)
    cg_max: Tuple[float, float, float]
    #: tolerance on every envelope dimension (title block ".X +/- 0.1")
    tol: float = 0.1
    source: str = "cds-14.1"

    @property
    def envelope(self) -> Tuple[float, float, float]:
        return (self.width_x, self.width_y, self.height)

    @property
    def cells(self) -> Tuple[int, int]:
        """Number of 1U columns along X and Y (1 x 1, 2 x 1, 2 x 2)."""
        return (2 if self.width_x > 150 else 1, 2 if self.width_y > 150 else 1)


#: Sizes the CDS defines: envelope from CDS Rev 14.1 figures (rail-to-rail),
#: mass and CG from its tables 1 and 2 (p. 13). 3U+ was withdrawn in Rev 14
#: (replaced by the -Z "tuna can", :data:`TUNA_CAN`).
SIZES: Dict[str, CubeSatSize] = {
    s.id: s
    for s in (
        CubeSatSize("1U", 1, 100.0, 100.0, 113.5, 2.00, (20, 20, 20)),
        CubeSatSize("1.5U", 1.5, 100.0, 100.0, 170.2, 3.00, (20, 20, 30)),
        CubeSatSize("2U", 2, 100.0, 100.0, 227.0, 4.00, (20, 20, 45)),
        CubeSatSize("3U", 3, 100.0, 100.0, 340.5, 6.00, (20, 20, 70)),
        CubeSatSize("6U", 6, 226.3, 100.0, 366.0, 12.00, (45, 20, 70)),
        CubeSatSize("12U", 12, 226.3, 226.3, 366.0, 24.00, (45, 45, 70)),
    )
}

#: The optional -Z "tuna can" volume (CDS 14.1 figure): a cylinder of this
#: diameter and maximum length, centred on each 1U column (mm).
TUNA_CAN = {"diameter": 64.0, "length_max": 36.0, "source": "cds-14.1"}

#: Rail standoff (rail end) protrusion beyond the body at +/-Z (mm).
STANDOFF_PROTRUSION = (0.5, 7.0)

#: What the generic CDS structure draws that the CDS does not fix.
APPROXIMATED: Dict[str, str] = {
    "rails": "rails drawn as 8.5 mm L-angles with a 1.5 mm wall (the CDS fixes "
    "the outer width and edge radius only)",
    "end_frames": "end frames drawn as 3 mm plates with a 76 mm square window, "
    "their outer face 7 mm in from the rail ends (vendor structures differ)",
    "ribs": "one 3 mm rib frame per 1U boundary (vendor structures differ)",
    "stack_rods": "the PC/104 stack sits on the -Z end frame; the first board "
    "is 8 mm above it (vendor structures differ: check your structure's ICD)",
}


def size(name: str) -> CubeSatSize:
    """The :class:`CubeSatSize` for ``"1U"``, ``"3U"``, ``"6U"``..."""
    key = str(name).strip().upper().replace(" ", "")
    try:
        return SIZES[key]
    except KeyError:
        raise KeyError(
            f"unknown CubeSat size {name!r}; CDS sizes: {sorted(SIZES)}"
        ) from None

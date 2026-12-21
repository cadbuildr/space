"""A generic CDS CubeSat structure: four rails and two end frames, screwed.

Built from :mod:`cadbuildr.space.cubesat.cds` for any size (1U ... 12U). It is the
*standard's* structure: the rail envelope, rail width and edge radius, and
standoff contact faces are the CDS's. Wall thicknesses and frame layout are
not fixed by the CDS and are listed in :data:`cadbuildr.space.cubesat.cds.APPROXIMATED`.
Vendor structures (``cadbuildr-vendor-*``) reuse this template with their
published envelope and mass.

Frame (:mod:`cadbuildr.space.cubesat.cds`): ``z = 0`` is the -Z rail end plane, the
structure runs to ``z = height``, the envelope is centred on the Z axis.

Parts: four corner rails (Al 7075-T6, hard anodised: CDS 3.2.x rail
material and finish), two end frames (Al 6061-T6) sitting in the rails'
L-angles on their solid end blocks, and eight ISO 7045 M3 x 10 screws
(one per rail end, through the frame into a tapped hole in the block).
The -Z frame carries the tapped M3 holes the PC/104 tie rods screw into;
body panels screw into the end-frame rims (radial M2 holes drilled when a
panel is mounted).

Anchors / interfaces (on the -Z end frame):

* ``rails``: :class:`~cadbuildr.space.cubesat.interfaces.CubeSatRails` at (0, 0, 0),
  +Z out of the satellite (down): what a deployer slot takes;
* ``stack_base``: top face of the -Z end frame, +Z up: a PC/104 stack's
  standoffs stand here (one per 1U column, the column centres in
  :attr:`CubeSatStructure.columns`);
* ``face_px`` / ``face_nx`` / ``face_py`` / ``face_ny``: the rail planes of
  the four long faces (+Z out of the satellite, +X along the length), where
  body-mounted panels go;
* ``face_pz``: the +Z rail end plane (+Z out).
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from cadbuildr.foundation import Assembly, Part, make_anchor
from cadbuildr.foundation.interfaces import PlaneFace
from cadbuildr.foundation.library import OneOf

from . import cds
from . import _hardware as hardware
from .._geom import box, cyl, hole, paint, rbox, set_name, xhole, yhole
from .._library import assembly, part
from .interfaces import (
    CubeSatRails,
    PC104Stack as PC104StackInterface,
    PayloadMount,
    SolarPanelMount,
)
from cadbuildr.electronics.pc104 import BOARD

__all__ = [
    "CubeSatStructure",
    "EndFrame",
    "FRAME",
    "RAIL_WALL",
    "Rail",
    "compose_structure",
]

#: L-angle rail wall thickness (not in the CDS: see cds.APPROXIMATED).
RAIL_WALL = 1.5
#: End frames: plate thickness, inset of the outer face from the rail end,
#: window side (not in the CDS: see cds.APPROXIMATED).
FRAME = {"t": 6.0, "inset": 7.0, "window": 76.0}
#: Frame-to-rail screws: inset of the screw axis from the envelope corner.
CORNER_SCREW = 4.5
TAP_M3 = 2.5
TAP_M2 = 1.6
CLEAR_M3 = 3.4

ALUMINIUM = "#b9bec6"
ANODISED = "#5b6470"


#: plunger in a rail end: CDS separation springs (+Z ends) and deployment
#: switches (-Z ends) sit inside the rail, flush with its end face
PLUNGER_BORE = 3.4
PLUNGER_D = 3.0
PLUNGER_DEPTH = 2.0


@part(
    category="Space/Structures",
    name="Rail-end plunger",
    description="A separation-spring or deployment-switch plunger seated in a rail end bore, flush with the end face.",
)
class RailPlunger(Part):
    def __init__(self, depth: float = PLUNGER_DEPTH):
        cyl(self, 0.0, 0.0, PLUNGER_D, 0.0, depth)
        cyl(self, 0.0, 0.0, PLUNGER_D - 1.2, depth - 0.3, depth + 0.01, cut=True)
        paint(self, "#c0c4ca", material="17-4PH stainless steel")


@part(
    category="Space/CubeSat",
    name="CubeSat rail",
    standard="Cal Poly CubeSat Design Specification Rev 14.1",
    description="One CDS corner rail: 8.5 mm square with the 1 mm edge radius, solid standoff blocks at both ends and an L-angle between, tapped M3 in each end block for the frame screw.",
)
class Rail(Part):
    """A corner rail in its own frame: outer corner towards +X +Y, rail
    centre on the Z axis, z = 0 the -Z rail end."""

    def __init__(
        self,
        length: float = 340.5,
        inset: float = 7.0,
        frame_t: float = 6.0,
        bore_top: bool = False,
        bore_bottom: bool = False,
    ):
        r, wall = cds.RAIL.width, RAIL_WALL
        rbox(self, 0.0, 0.0, r, r, cds.RAIL.edge_radius, 0.0, length)
        # L profile between the solid ends: open towards the inside corner,
        # where the end-frame corners nest and the PC/104 board corners pass
        c = r - wall
        off = r / 2 - wall - c / 2
        box(self, off, off, c + 0.01, c + 0.01, inset, length - inset, cut=True)
        # tapped M3 for the frame screws (axis at CORNER_SCREW from the corner)
        sx = r / 2 - CORNER_SCREW
        screw_len = 10.0
        hole(self, sx, sx, TAP_M3, inset + frame_t - screw_len - 0.5, inset)
        hole(
            self,
            sx,
            sx,
            TAP_M3,
            length - inset,
            length - inset - frame_t + screw_len + 0.5,
        )
        # plunger bores in the rail end faces (separation spring / switch)
        if bore_top:
            cyl(
                self,
                0.0,
                0.0,
                PLUNGER_BORE,
                length - PLUNGER_DEPTH,
                length + 0.01,
                cut=True,
            )
        if bore_bottom:
            cyl(self, 0.0, 0.0, PLUNGER_BORE, -0.01, PLUNGER_DEPTH, cut=True)
        paint(self, ANODISED, material="Al 7075-T6, hard anodised")
        self.length = float(length)


@part(
    category="Space/CubeSat",
    name="CubeSat end frame",
    description="An end frame between the four rails: one window per 1U column, tapped M3 for the PC/104 tie rods, clearance holes for the rail screws.",
)
class EndFrame(Part):
    def __init__(self, size: str = "3U", t: float = 6.0):
        s = cds.size(size)
        W, D = s.width_x, s.width_y
        wall = RAIL_WALL
        box(self, 0.0, 0.0, W - 2 * wall, D - 2 * wall, 0.0, t)
        for x, y in _columns(s):
            box(self, x, y, FRAME["window"], FRAME["window"], 0.0, t, cut=True)
            for hx, hy in BOARD.holes:
                hole(self, x + hx, y + hy, TAP_M3, 0.0, t)
        for sx in (-1, 1):
            for sy in (-1, 1):
                hole(
                    self,
                    sx * (W / 2 - CORNER_SCREW),
                    sy * (D / 2 - CORNER_SCREW),
                    CLEAR_M3,
                    0.0,
                    t,
                )
        paint(self, ALUMINIUM, material="Al 6061-T6")
        self.t = float(t)
        self.half = ((W - 2 * wall) / 2, (D - 2 * wall) / 2)

    def drill_radial(
        self, face: str, along: float, z: float, depth: float, d: float
    ) -> None:
        """A radial hole into the rim from ``face`` (``px``/``nx``/``py``/
        ``ny``) at ``along`` (y for X faces, x for Y faces), frame height ``z``."""
        hx, hy = self.half
        if face in ("px", "nx"):
            x1 = hx if face == "px" else -hx
            x0 = x1 - depth if face == "px" else x1 + depth
            xhole(self, along, z, d, x0, x1)
        else:
            y1 = hy if face == "py" else -hy
            y0 = y1 - depth if face == "py" else y1 + depth
            yhole(self, along, z, d, y0, y1)


def _columns(s: cds.CubeSatSize) -> List[Tuple[float, float]]:
    nx, ny = s.cells
    px, py = s.width_x / nx, s.width_y / ny
    return [
        ((i - (nx - 1) / 2) * px, (j - (ny - 1) / 2) * py)
        for i in range(nx)
        for j in range(ny)
    ]


_CORNERS = (((1, 1), 0.0), ((-1, 1), 90.0), ((-1, -1), 180.0), ((1, -1), 270.0))


def compose_structure(
    asm: Any,
    size: str = "3U",
    style: str = "rail",
    label: str = "CDS CubeSat structure",
    height: Optional[float] = None,
    mass_kg: Optional[float] = None,
    pn: str = "SPC-1000",
) -> None:
    s = cds.size(size)
    W, D, H = s.envelope
    if height is not None:
        if float(height) > H + s.tol:
            raise ValueError(
                f"CubeSatStructure: {height} mm is longer than the CDS {s.id} "
                f"envelope ({H} mm)"
            )
        H = float(height)
    r = cds.RAIL.width
    ft, fin = FRAME["t"], FRAME["inset"]
    for k, ((sx, sy), rot) in enumerate(_CORNERS):
        # CDS: separation springs on two diagonal +Z rail ends, deployment
        # switches on the other two rails' -Z ends
        spring_end, switch_end = k % 2 == 0, k % 2 == 1
        rail = Rail(H, fin, ft, bore_top=spring_end, bore_bottom=switch_end)
        set_name(rail, f"{pn}-01", "RAIL", "CORNER")
        x, y = sx * (W / 2 - r / 2), sy * (D / 2 - r / 2)
        asm.ground(rail, at=(x, y, 0.0), rot_deg=(0.0, 0.0, rot))
        plunger = RailPlunger()
        if spring_end:
            set_name(plunger, f"{pn}-03", "SPRING", "SEPARATION, PLUNGER")
            asm.ground(plunger, at=(x, y, H - PLUNGER_DEPTH))
        else:
            set_name(plunger, f"{pn}-04", "SWITCH", "DEPLOYMENT, PLUNGER")
            asm.ground(plunger, at=(x, y, PLUNGER_DEPTH), rot_deg=(180.0, 0.0, 0.0))
    # one sub-assembly per end frame, with the four M3 screws that hold it
    # to the rails
    lo = EndFrame(s.id, ft)
    hi = EndFrame(s.id, ft)
    groups = []
    for f, z, end, down in (
        (lo, fin, "-Z END", True),
        (hi, H - fin - ft, "+Z END", False),
    ):
        set_name(f, f"{pn}-02", "FRAME", "END")
        g = Assembly()
        set_name(g, f"{pn}-1{len(groups)}", "FRAME ASSEMBLY", end)
        g.ground(f, at=(0.0, 0.0, z))
        seat = z + ft if down else z
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * (W / 2 - CORNER_SCREW), sy * (D / 2 - CORNER_SCREW)
                hardware.screw(g, "M3", 10, (x, y, seat), down=down)
        groups.append(g)
    _interfaces(groups[0], lo, s, style, H, fin)
    for g in groups:
        asm.ground(g, at=(0.0, 0.0, 0.0))
    for name in _FACE_NAMES + _TYPED_INTERFACE_NAMES:
        asm.expose(groups[0].interface(name), name)
    asm.size = s.id
    asm.spec = s
    asm.envelope = (W, D, H)
    if mass_kg is not None:
        asm.mass_kg = float(mass_kg)
    asm.style = style
    asm.label = label
    asm.columns = _columns(s)
    asm.frames = (lo, hi)
    #: z range a stack may use: top of the -Z frame .. under the +Z frame's
    #: screw heads
    asm.stack_zone = (fin + ft, H - fin - ft - 3.0)
    asm.inner_half = (W / 2 - RAIL_WALL, D / 2 - RAIL_WALL)
    asm.frame_z = (fin, H - fin - ft)
    asm.frame_t = ft
    asm.structure = asm


_FACE_NAMES = (
    "rails",
    "stack_base",
    "face_px",
    "face_nx",
    "face_py",
    "face_ny",
    "face_pz",
)

_TYPED_INTERFACE_NAMES = (
    "pc104_stack",
    "payload_mount",
    "solar_mount_px",
    "solar_mount_nx",
    "solar_mount_py",
    "solar_mount_ny",
)


def _interfaces(
    asm: Any, frame: Part, s: cds.CubeSatSize, style: str, H: float, fin: float
) -> None:
    """Anchors on the -Z frame (its local z = 0 is the global ``fin``)."""
    W, D = s.width_x, s.width_y
    frame.add_interface(
        CubeSatRails(size=s.id, style=style),
        frame.add_anchor(make_anchor("rails", (0.0, 0.0, -fin), z_down=True)),
    )
    frame.add_interface(
        PlaneFace(name="stack_base"),
        frame.add_anchor(make_anchor("stack_base", (0.0, 0.0, FRAME["t"]))),
    )
    frame.add_interface(
        PC104StackInterface(pitch=2.54, pins=104),
        frame.add_anchor(make_anchor("pc104_stack", (0.0, 0.0, FRAME["t"]))),
    )
    frame.add_interface(
        PayloadMount(size=s.id),
        frame.add_anchor(make_anchor("payload_mount", (0.0, 0.0, FRAME["t"]))),
    )
    faces = {
        "face_px": ((W / 2, 0.0, H / 2 - fin), (1.0, 0.0, 0.0)),
        "face_nx": ((-W / 2, 0.0, H / 2 - fin), (-1.0, 0.0, 0.0)),
        "face_py": ((0.0, D / 2, H / 2 - fin), (0.0, 1.0, 0.0)),
        "face_ny": ((0.0, -D / 2, H / 2 - fin), (0.0, -1.0, 0.0)),
    }
    for name, (pos, normal) in faces.items():
        frame.add_interface(
            PlaneFace(name=name),
            frame.add_anchor(
                make_anchor(name, pos, z_axis=normal, x_axis=(0.0, 0.0, 1.0))
            ),
        )
        mount_name = name.replace("face_", "solar_mount_")
        frame.add_interface(
            SolarPanelMount(size=s.id, face=name),
            frame.add_anchor(
                make_anchor(mount_name, pos, z_axis=normal, x_axis=(0.0, 0.0, 1.0))
            ),
        )
    frame.add_interface(
        PlaneFace(name="face_pz"),
        frame.add_anchor(make_anchor("face_pz", (0.0, 0.0, H - fin))),
    )
    for name in _FACE_NAMES + _TYPED_INTERFACE_NAMES:
        asm.expose(frame.interface(name), name)


@assembly(
    category="Space/CubeSat",
    name="CubeSat structure (CDS)",
    standard="Cal Poly CubeSat Design Specification Rev 14.1",
    description="A CDS CubeSat structure for any size: four hard-anodised Al 7075 corner rails (8.5 mm, 1 mm edge radius) and two Al 6061 end frames held by M3 screws, with the deployer, stack and face interfaces.",
    configurations={s: dict(size=s) for s in ("1U", "2U", "3U", "6U", "12U")},
    example={"size": "3U"},
)
class CubeSatStructure(Assembly):
    """A CDS CubeSat structure.

    Args:
        size: CDS size (``1U``, ``1.5U``, ``2U``, ``3U``, ``6U``, ``12U``).
        style: deployer interface style (``rail`` here; tab-style
            structures come from the dispenser vendor's ICD).
        label: BOM designation of a generic structure.
        height: a vendor structure's published length, when shorter than
            the CDS envelope (e.g. a 6U at 340.5 mm).
        mass_kg: published mass (vendor structures).
    """

    def __init__(
        self,
        size: OneOf[list(cds.SIZES)] = "3U",
        style: str = "rail",
        label: str = "CDS CubeSat structure",
        height: Optional[float] = None,
        mass_kg: Optional[float] = None,
        pn: str = "SPC-1000",
    ):
        compose_structure(self, size, style, label, height, mass_kg, pn)
        set_name(self, pn, "STRUCTURE", f"CUBESAT {self.size}")

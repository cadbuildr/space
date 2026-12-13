"""CubeSat deployers (dispensers): envelope templates and their slots.

The *interface* rules here are the public ones:

* rail style (Cal Poly P-POD, ISISPACE ISIPOD / QuadPack, Nanoracks NRCSD,
  Exolaunch EXOpod): the CubeSat's four CDS rails slide on the deployer's
  guide rails and its -Z rail ends sit on a spring pusher plate;
* tab style (Planetary Systems Corp. CSD, payload spec 2002367): two tabs
  along the bottom edges are clamped instead of rails.

:class:`CubeSatDeployer` draws a deployer from published outer dimensions
plus its slot layout. The outer box and slot capacity come from the vendor
(``cadbuildr-vendor-*`` packages pass them in); what no vendor publishes
(the internal layout: pusher position, slot pitch, wall thickness) is
listed in :data:`APPROXIMATED`. Parts: the housing (base and four walls),
dividers between slots, per slot a set of guide rails backed onto the
walls / dividers, a pusher plate on its main spring, and the door (closed,
in the cutaway view too, where the +Y wall is
also left out).

Deployer frame: the outer box is centred on the Z axis, ``z = 0`` is its
base (pusher end), the door is at ``z = outer_z``. Each slot carries a
:class:`~cadbuildr.space.cubesat.interfaces.DeployerSlot` ``slot_<i>`` at the centre
of its pusher plate, +Z into the slot (towards the door).

Published protrusion allowances per deployer family are in
:data:`PROTRUSION` (rail plane to the outermost point, mm).
"""

from __future__ import annotations

import math

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from cadbuildr.foundation import Assembly, Part, make_anchor
from cadbuildr.foundation.library import OneOf

from . import cds
from .._geom import box, cyl, paint, set_name
from .._library import assembly, part
from .interfaces import STYLES, DeployerSlot

__all__ = [
    "APPROXIMATED",
    "CubeSatDeployer",
    "DeployerShell",
    "GuideRails",
    "PusherPlate",
    "PROTRUSION",
    "SOURCES",
    "TAB",
]

SOURCES: Dict[str, str] = {
    "nrcsd-idd": "https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/Nanoracks-CubeSat-Deployer-NRCSD-IDD.pdf",
    "exopod": "https://www.exolaunch.com/documents/EXOpod_User_Manual_September_2022.pdf",
    "exopod-nova": "https://www.exolaunch.com/documents/EXOpod_Nova_User_Manual_June_2024.pdf",
    "psc-2002367": "https://www.rocketlabusa.com/assets/Uploads/PSC/Rocket%20Lab%20PSC%20-%202002367F%20Payload%20Spec%20for%203U%206U%2012U.pdf",
    "ppod-mk3": "https://static1.squarespace.com/static/5418c831e4b0fa4ecac1bacd/t/5806854d6b8f5b8eb57b83bd/1476822350599/P-POD_MkIIIRevE_UserGuide_CPPPODUG-1.0-1_Rev1.pdf",
}

#: Side protrusion allowed beyond the rail planes, by deployer family (mm).
#: CDS 14.1: 6.5 on the long faces. EXOpod Nova: 25 (1U-8U), 39.5 (12U/16U).
PROTRUSION: Dict[str, Dict[str, Any]] = {
    "cds": {"side": cds.PROTRUSION_MAX, "source": "cds-14.1"},
    "exopod-nova": {"side": 25.0, "side_12u": 39.5, "source": "exopod-nova"},
}

#: PSC CSD tab (payload spec 2002367F, figure 5-2 / table 3-1).
TAB: Dict[str, Any] = {
    "thickness": (2.95, 3.05),
    "width": {"3U": 113.0, "6U": 239.0, "12U": 239.0},
    "length": (361.0, 366.0),
    "load_limit_n": 3559.0,
    "source": "psc-2002367",
}

APPROXIMATED: Dict[str, str] = {
    "walls": "housing walls, base and door drawn as 4 mm aluminium plates on the "
    "published outer box (internal structure not published)",
    "pusher": "pusher plates placed so the slot's usable length ends 2 mm under the "
    "door, each on one main spring drawn as its 40 mm coil envelope",
    "slots": "slots laid out on an even grid inside the outer box, 3 mm dividers "
    "between them (slot pitch not published)",
    "guide_rails": "guide rails drawn as L-blocks cupping each CubeSat rail corner "
    "with 0.3 mm clearance, backed onto the walls / dividers",
    "door": "door hinged along its +X edge (hinge leaves and latch drawn as 1 mm recesses), shown shut",
}

SHELL_GREY = "#a7b1bf"
STEEL = "#c0c4ca"
#: width of the ribs left between the wall pockets
RIB = 12.0
RAIL_STEEL = "#5b6470"
PUSHER = "#6f7b8a"
SPRING = "#6e7681"
DIVIDER_T = 3.0
CLEARANCE = 0.3


@part(
    category="Space/Deployers",
    name="Deployer housing",
    description="Base plate and four walls of a deployer box on its published outer dimensions (the +Y wall left out in the cutaway view).",
)
class DeployerShell(Part):
    """Base and walls (the door is its own part)."""

    def __init__(
        self,
        outer_x: float = 130.0,
        outer_y: float = 130.0,
        outer_z: float = 414.0,
        wall: float = 4.0,
        cutaway: bool = False,
    ):
        X, Y, Z, w = outer_x, outer_y, outer_z, wall
        box(self, 0.0, 0.0, X, Y, 0.0, w)  # base
        for sx in (-1, 1):
            box(self, sx * (X / 2 - w / 2), 0.0, w, Y, w, Z)
        for sy in (-1,) if cutaway else (-1, 1):
            box(self, 0.0, sy * (Y / 2 - w / 2), X - 2 * w, w, w, Z)
        # milled lightening pockets, 1 mm deep, between stiffening ribs
        n = max(1, int(Z // 120))
        pitch = (Z - 2 * RIB) / n
        for k in range(n):
            z0 = RIB + k * pitch + RIB / 2
            z1 = RIB + (k + 1) * pitch - RIB / 2
            for sx in (-1, 1):
                box(self, sx * X / 2, 0.0, 2.0, Y - 2 * RIB, z0, z1, cut=True)
            for sy in (-1,) if cutaway else (-1, 1):
                box(self, 0.0, sy * Y / 2, X - 2 * RIB, 2.0, z0, z1, cut=True)
        # 1 mm recesses on the wall tops: fixed hinge leaves (+X), latch (-X)
        d = Y - 2 * w
        for k in (-1, 0, 1):
            box(
                self,
                X / 2 - w / 2,
                k * d / 3,
                w + 0.02,
                d / 6,
                Z - 1.0,
                Z + 0.01,
                cut=True,
            )
        box(self, -X / 2 + w / 2, 0.0, w + 0.02, d / 4, Z - 1.0, Z + 0.01, cut=True)
        paint(self, SHELL_GREY, material="Al 6061-T6, clear anodised")


@part(
    category="Space/Deployers",
    name="Deployer door hardware",
    description="Hinge leaves and latch keeper on the door (stainless, flush in their 1 mm recesses).",
)
class DoorHardware(Part):
    def __init__(
        self, outer_x: float = 130.0, outer_y: float = 130.0, wall: float = 4.0
    ):
        w_in = outer_x - 2 * wall
        d = outer_y - 2 * wall
        for k in (-1, 0, 1):
            box(self, -4.0, k * d / 3, 8.0, d / 6, wall - 1.0, wall)
        box(self, -w_in + 5.0, 0.0, 10.0, d / 4, wall - 1.0, wall)
        paint(self, STEEL, material="Stainless steel 17-4PH")


@part(
    category="Space/Deployers",
    name="Deployer frame hardware",
    description="The fixed hinge leaves (+X wall top) and the latch body (-X wall top), stainless, flush in their 1 mm recesses.",
)
class FrameHardware(Part):
    def __init__(
        self, outer_x: float = 130.0, outer_y: float = 130.0, wall: float = 4.0
    ):
        X, d, w = outer_x, outer_y - 2 * wall, wall
        for k in (-1, 0, 1):
            box(self, X / 2 - w / 2, k * d / 3, w, d / 6, -1.0, 0.0)
        box(self, -X / 2 + w / 2, 0.0, w, d / 4, -1.0, 0.0)
        paint(self, STEEL, material="Stainless steel 17-4PH")


@part(
    category="Space/Deployers",
    name="Deployer door",
    description="The deployer door plate between the walls (hinged along its +X edge).",
)
class DeployerDoor(Part):
    def __init__(
        self, outer_x: float = 130.0, outer_y: float = 130.0, wall: float = 4.0
    ):
        # door frame: hinge edge on the local Y axis at x = 0, plate towards -X
        w_in = outer_x - 2 * wall
        d = outer_y - 2 * wall
        box(self, -w_in / 2, 0.0, w_in, d, 0.0, wall)
        # hinge-leaf recesses on the hinge edge, a latch recess on the free
        # edge: 1 mm deep, so the door stays inside the published envelope
        for k in (-1, 0, 1):
            box(self, -4.0, k * d / 3, 8.0, d / 6, wall - 1.0, wall, cut=True)
        box(self, -w_in + 5.0, 0.0, 10.0, d / 4, wall - 1.0, wall, cut=True)
        paint(self, SHELL_GREY, material="Al 6061-T6, clear anodised")


@part(
    category="Space/Deployers",
    name="Deployer dividers",
    description="The plates between the slots of a multi-slot deployer, base to door.",
)
class DeployerDividers(Part):
    def __init__(
        self,
        xs: Sequence[float],
        ys: Sequence[float],
        span: Tuple[float, float],
        z0: float,
        z1: float,
        t: float = DIVIDER_T,
    ):
        hx, hy = span
        for x in xs:
            box(self, x, 0.0, t, 2 * hy, z0, z1)
        for y in ys:
            box(self, 0.0, y, 2 * hx, t, z0, z1)
        paint(self, SHELL_GREY, material="Al 6061-T6, clear anodised")


@part(
    category="Space/Deployers",
    name="Deployer guide rails",
    description="The four guide rails of one slot: L-blocks cupping the CubeSat rail corners, backed onto the slot walls (slot frame).",
)
class GuideRails(Part):
    """One slot's rails (slot frame: centred, z from the base top up).

    ``cell`` is the slot's clear half-size (x, y) between its walls /
    dividers; each rail fills the corner between the CubeSat rail and the
    cell corner, leaving ``CLEARANCE`` to the CubeSat rail faces.
    """

    def __init__(
        self,
        size: OneOf[list(cds.SIZES)] = "3U",
        length: float = 340.5,
        cell: Tuple[float, float] = (61.0, 61.0),
        style: str = "rail",
    ):
        s = cds.size(size)
        W, D = s.width_x, s.width_y
        r, c = cds.RAIL.width, CLEARANCE
        cx, cy = cell
        for sx in (-1, 1):
            for sy in (-1, 1):
                if style == "rail":
                    # beside the rail face normal to X ...
                    x0, x1 = W / 2 + c, cx
                    y0, y1 = D / 2 - r, cy
                    box(
                        self,
                        sx * (x0 + x1) / 2,
                        sy * (y0 + y1) / 2,
                        x1 - x0,
                        y1 - y0,
                        0.0,
                        length,
                    )
                    # ... and beside the rail face normal to Y
                    x0, x1 = W / 2 - r, W / 2 + c
                    y0, y1 = D / 2 + c, cy
                    box(
                        self,
                        sx * (x0 + x1) / 2,
                        sy * (y0 + y1) / 2,
                        x1 - x0,
                        y1 - y0,
                        0.0,
                        length,
                    )
                else:  # tab style: clamp bars along the X edges at the bottom
                    x0, x1 = W / 2 + c, cx
                    box(
                        self,
                        sx * (x0 + x1) / 2,
                        -D / 2 + 3.0,
                        x1 - x0,
                        6.0,
                        0.0,
                        length,
                    )
        paint(self, RAIL_STEEL, material="Al 7075-T6, hard anodised")


@part(
    category="Space/Deployers",
    name="Deployer pusher plate",
    description="Spring pusher plate of one deployer slot (slot frame: top face z = 0).",
)
class PusherPlate(Part):
    def __init__(self, size: OneOf[list(cds.SIZES)] = "3U", t: float = 4.0):
        s = cds.size(size)
        box(
            self,
            0.0,
            0.0,
            s.width_x - 2 * CLEARANCE,
            s.width_y - 2 * CLEARANCE,
            -t,
            0.0,
        )
        paint(self, PUSHER, material="Al 6061-T6, hard anodised")


@part(
    category="Space/Deployers",
    name="Deployer main spring",
    description="The main spring under a pusher plate, drawn as its solid coil envelope.",
)
class MainSpring(Part):
    def __init__(self, length: float = 20.0, od: float = 40.0, wire: float = 2.0):
        # drawn solid: its coil envelope (a bored tube reads as an open hole)
        cyl(self, 0.0, 0.0, od, 0.0, length)
        paint(self, SPRING, material="17-7PH stainless steel")


@dataclass(frozen=True)
class Slot:
    """One deployer slot: CDS size, usable length, centre (deployer XY)."""

    size: str
    length: float
    x: float
    y: float


def compose_deployer(
    asm: Any,
    outer: Tuple[float, float, float] = (130.0, 130.0, 414.0),
    slot_size: str = "3U",
    slot_length: Optional[float] = None,
    grid: Tuple[int, int] = (1, 1),
    style: str = "rail",
    protrusion: float = cds.PROTRUSION_MAX,
    label: str = "CubeSat deployer",
    cutaway: bool = False,
    pn: str = "SPC-2000",
    door_open: float = 0.0,
) -> None:
    if style not in STYLES:
        raise ValueError(f"deployer style {style!r}: choose from {STYLES}")
    s = cds.size(slot_size)
    X, Y, Z = (float(v) for v in outer)
    length = float(slot_length or s.height)
    wall, door_gap, plate_t = 4.0, 2.0, 4.0
    pusher_z = Z - wall - door_gap - length
    nx, ny = grid
    inner_x, inner_y = X - 2 * wall, Y - 2 * wall
    # equal cells between the walls and the dividers
    cx = (inner_x - (nx - 1) * DIVIDER_T) / nx
    cy = (inner_y - (ny - 1) * DIVIDER_T) / ny
    px, py = cx + DIVIDER_T, cy + DIVIDER_T  # slot pitch
    cell = (cx / 2, cy / 2)  # clear half-size of one cell
    need = (s.width_x / 2 + protrusion, s.width_y / 2 + protrusion)
    if (
        pusher_z < wall + plate_t + 5.0
        or need[0] > cell[0] + 1e-6
        or need[1] > cell[1] + 1e-6
    ):
        raise ValueError(
            f"{label}: {nx} x {ny} {s.id} slots of {length} mm (with "
            f"{protrusion} mm protrusions) do not fit a {X} x {Y} x {Z} box"
        )
    shell = DeployerShell(X, Y, Z, wall, cutaway)
    set_name(shell, f"{pn}-01", "HOUSING")
    asm.ground(shell, at=(0.0, 0.0, 0.0))
    fixed = FrameHardware(X, Y, wall)
    set_name(fixed, f"{pn}-07", "HINGE", "FRAME LEAVES AND LATCH")
    asm.ground(fixed, at=(0.0, 0.0, Z))
    hinge = Assembly()
    set_name(hinge, f"{pn}-20", "DOOR", "HINGED")
    door = DeployerDoor(X, Y, wall)
    set_name(door, f"{pn}-02", "DOOR")
    hinge.ground(door, at=(0.0, 0.0, 0.0))
    hw = DoorHardware(X, Y, wall)
    set_name(hw, f"{pn}-08", "HINGE", "DOOR LEAVES AND KEEPER")
    hinge.ground(hw, at=(0.0, 0.0, 0.0))
    # shut and latched (door_open = 0), or swung open about the hinge line
    # (x = X/2 - wall, z = Z) by ``door_open`` degrees, for a view
    a = math.radians(float(door_open))
    asm.ground(
        hinge,
        at=(X / 2 - wall - wall * math.sin(a), 0.0, Z - wall * math.cos(a)),
        rot_deg=(0.0, float(door_open), 0.0),
    )
    if nx > 1 or ny > 1:
        xs = [-inner_x / 2 + i * px - DIVIDER_T / 2 for i in range(1, nx)]
        ys = [-inner_y / 2 + j * py - DIVIDER_T / 2 for j in range(1, ny)]
        div = DeployerDividers(xs, ys, (inner_x / 2, inner_y / 2), wall, Z - wall)
        set_name(div, f"{pn}-03", "DIVIDER", "SLOT")
        asm.ground(div, at=(0.0, 0.0, 0.0))
    slots: List[Slot] = []
    for j in range(ny):
        for i in range(nx):
            x = (i - (nx - 1) / 2) * px
            y = (j - (ny - 1) / 2) * py
            slots.append(Slot(s.id, length, x, y))
    for k, sl in enumerate(slots):
        unit = Assembly()
        set_name(unit, f"{pn}-1{k}", "SLOT", f"POSITION {k + 1}")
        rails = GuideRails(s.id, Z - 2 * wall, cell, style)
        set_name(rails, f"{pn}-04", "RAIL", "GUIDE")
        unit.ground(rails, at=(0.0, 0.0, wall))
        plate = PusherPlate(s.id, plate_t)
        set_name(plate, f"{pn}-05", "PLATE", "PUSHER")
        plate.add_interface(
            DeployerSlot(size=s.id, style=style, length=length),
            plate.add_anchor(make_anchor(f"slot_{k}", (0.0, 0.0, 0.0))),
        )
        unit.ground(plate, at=(0.0, 0.0, pusher_z))
        spring = MainSpring(pusher_z - plate_t - wall)
        set_name(spring, f"{pn}-06", "SPRING", "MAIN")
        unit.ground(spring, at=(0.0, 0.0, wall))
        unit.expose(plate.interface(f"slot_{k}"), f"slot_{k}")
        asm.ground(unit, at=(sl.x, sl.y, 0.0))
        asm.expose(unit.interface(f"slot_{k}"), f"slot_{k}")
    asm.outer = (X, Y, Z)
    asm.slots = slots
    asm.pusher_z = pusher_z
    asm.style = style
    asm.protrusion = float(protrusion)
    asm.label = label


@assembly(
    category="Space/Deployers",
    name="CubeSat deployer",
    standard="CDS rail / PSC tab interface",
    description="A CubeSat deployer from its published outer box and slot layout: housing, door, dividers, per-slot guide rails, pusher plate and main spring, DeployerSlot interfaces.",
    configurations={
        "3U single (P-POD class)": dict(
            outer=(130.0, 130.0, 414.0), slot_size="3U", grid=(1, 1)
        ),
        "4 x 3U (2 x 2)": dict(
            outer=(272.0, 273.0, 434.4), slot_size="3U", grid=(2, 2)
        ),
    },
)
class CubeSatDeployer(Assembly):
    """A deployer box with a grid of identical slots.

    Args:
        outer: published closed outer box (x, y, z), mm.
        slot_size: largest CDS size a slot takes.
        slot_length: usable slot length (default: the CDS length of
            ``slot_size``).
        grid: slots along X and Y.
        style: ``rail`` or ``tab``.
        protrusion: side protrusion allowed beyond the rail planes (mm).
        label: BOM designation of a generic deployer.
        cutaway: the +Y wall left out (to show what is loaded).
        door_open: door swung open about its hinge, degrees (0: shut and
            latched; the published envelope holds only when shut).
    """

    def __init__(
        self,
        outer: Tuple[float, float, float] = (130.0, 130.0, 414.0),
        slot_size: OneOf[list(cds.SIZES)] = "3U",
        slot_length: Optional[float] = None,
        grid: Tuple[int, int] = (1, 1),
        style: str = "rail",
        protrusion: float = cds.PROTRUSION_MAX,
        label: str = "CubeSat deployer",
        cutaway: bool = False,
        pn: str = "SPC-2000",
        door_open: float = 0.0,
    ):
        compose_deployer(
            self,
            outer,
            slot_size,
            slot_length,
            grid,
            style,
            protrusion,
            label,
            cutaway,
            pn,
            door_open,
        )
        set_name(self, pn, "DEPLOYER", label)

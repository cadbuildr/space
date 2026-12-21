"""Shared templates for catalogued space hardware (built once, used by every
vendor catalog).

* :class:`StackModule`: a module on the PC/104 hole pattern whose published
  outline is a block (EPS, battery packs, magnetorquer boards, reaction
  wheel sets). It goes in a :class:`~cadbuildr.electronics.pc104.PC104Stack` like
  a board: ``pitch`` is its height plus a gap.
* :class:`BoxModule`: a daughter module of published L x W x H (radio and
  OBC modules that plug onto a carrier / motherboard).
* :class:`FacePanel`: a panel of published (or CDS-derived) length x width x
  thickness mounted on a satellite face (body solar panels, patch antennas,
  antenna deployers). Panel frame: back face z = 0, outward +Z, length
  along X.

Each template keeps the dimensions it was given; a vendor catalog passes
its published numbers and lists anything else in its ``dims.APPROXIMATED``.
What the templates add inside a published outline (a module's base PCB
and housing, a daughter module's shield, a panel's cell layout) is listed
in :data:`APPROXIMATED`.
"""

from __future__ import annotations

from contextlib import contextmanager

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from cadbuildr.foundation import Assembly, Part, make_anchor
from cadbuildr.foundation.interfaces import PlaneFace
from cadbuildr.foundation.library import Num, OneOf

from .._geom import box, cyl, hole, material_for, paint, poly, set_name, xcyl
from .._library import assembly, part
from .interfaces import (
    PC104Header,
    PC104Stack as PC104StackInterface,
    PanelFace,
    PayloadBase,
)
from cadbuildr.electronics.pc104 import (
    BOARD,
    DAUGHTER_HOLE_INSET,
    HEADER,
    M2_CLEARANCE,
    PCB_GREEN,
    daughter_holes,
)

__all__ = [
    "APPROXIMATED",
    "BoxModule",
    "FacePanel",
    "PANEL_STYLES",
    "StackModule",
    "face_panel_size",
    "outline_only",
]

DARK = "#8a94a3"
SOLAR_BLUE = "#1d2f5c"
ANTENNA_GOLD = "#d6ab4c"
CELL_BLUE = "#1d2f5c"
GLASS = "#9fb8c9"
COPPER = "#b87333"
SILVER = "#d3d7dc"
#: corner crop of a 40 x 80 mm triple-junction cell (cut from a round wafer)
CELL_CROP = 5.0
ANTENNA_WHITE = "#d9d9d6"

#: Tie-rod clearance bore through a stack module's housing (M3, ISO 273
#: medium): the housing itself spaces the stack, no spacer inside it.
COLUMN_BORE = 3.4

APPROXIMATED: Dict[str, str] = {
    "stack_module": "a stack module is drawn as a 1.6 mm FR-4 base board of its "
    "published outline on the PC/104 holes (ears where a hole falls outside the "
    "outline) plus a housing filling the rest of the published height, with "
    "M3 clearance bores for the tie rods (the housing spaces the stack) and socket pockets over H1/H2",
    "box_module": "a daughter module is drawn as a 1.6 mm FR-4 board of its "
    "published outline with four M2 holes 3 mm in from the corners plus a "
    "shield filling the rest of the published height, inset from the edges",
    "panel_fit": "CDS-derived body panels are the rail gap less 0.2 mm fit clearance "
    "each side (no vendor publishes the panel-to-rail fit)",
    "panel_cells": "body solar panels: cell layout not published; drawn as 40 x "
    "80 mm cells (the common 3G30 size) on an FR-4 substrate, margins 6 mm",
    "panel_antenna": "antenna panels: drawn as a base plate (a third of the "
    "thickness, at most 1.6 mm) and a housing inset 6 mm from its edges",
    "cell": "a cell/CIC is drawn as the cell and a coverglass (a quarter of the "
    "published thickness)",
}


def _faces(p: Any, h: float, part_: Any = None) -> None:
    target = part_ if part_ is not None else p
    target.add_interface(
        PlaneFace(name="bottom"),
        target.add_anchor(make_anchor("bottom", (0.0, 0.0, 0.0), z_down=True)),
    )
    target.add_interface(
        PlaneFace(name="top"), target.add_anchor(make_anchor("top", (0.0, 0.0, h)))
    )


def _inside(x: float, y: float, w: float, d: float, margin: float) -> bool:
    return abs(x) + margin < w / 2 and abs(y) + margin < d / 2


# ---------------------------------------------------------------- stack module
@part(
    category="Space/Modules",
    name="Stack module base board",
    description="The FR-4 base board of a stack module: its published outline on the PC/104 holes, with ears where a hole falls outside it.",
)
class StackModuleBase(Part):
    def __init__(
        self,
        width: float = 90.17,
        depth: float = 95.89,
        t: float = 1.6,
        mount_features: bool = True,
    ):
        box(self, 0.0, 0.0, width, depth, 0.0, t)
        for x, y in BOARD.holes:
            if not _inside(x, y, width, depth, 3.5):
                if not mount_features:
                    continue
                # an ear reaching the hole from the outline
                cx = max(-width / 2, min(width / 2, x))
                cy = max(-depth / 2, min(depth / 2, y))
                x0, x1 = min(x - 3.5, cx), max(x + 3.5, cx)
                y0, y1 = min(y - 3.5, cy), max(y + 3.5, cy)
                box(self, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, 0.0, t)
            hole(self, x, y, BOARD.hole_d, 0.0, t)
        # H1/H2 pin tails: they plug into the sockets of the board below
        h = HEADER
        for x, y in h.centres if mount_features else ():
            # the pin field, clipped to the outline where a header row runs
            # past the module's edge
            x0 = max(x - (h.length - 1.6) / 2, -width / 2)
            x1 = min(x + (h.length - 1.6) / 2, width / 2)
            y0 = max(y - (h.width - 0.6) / 2, -depth / 2)
            y1 = min(y + (h.width - 0.6) / 2, depth / 2)
            if x1 - x0 > 1.0 and y1 - y0 > 1.0:
                box(self, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, -h.tail, 0.0)
        paint(self, PCB_GREEN, material="FR-4")


@part(
    category="Space/Modules",
    name="Stack module housing",
    description="The housing of a stack module: the published outline above its base board, bored for the tie rods, with H1/H2 socket pockets on top.",
)
class StackModuleBody(Part):
    def __init__(
        self,
        width: float = 90.17,
        depth: float = 95.89,
        height: float = 20.0,
        color: str = DARK,
        cells: int = 0,
    ):
        box(self, 0.0, 0.0, width, depth, 0.0, height)
        if cells:
            _cell_cradle(self, width, depth, height, cells)
        for x, y in BOARD.holes:
            if _inside(x, y, width, depth, -COLUMN_BORE / 2):
                cyl(self, x, y, COLUMN_BORE, -0.01, height + 0.01, cut=True)
        h = HEADER
        pocket = min(h.tail + 0.4, height - 0.5)
        if pocket > 0.5:
            for x, y in h.centres:
                # a pocket at the housing edge opens to the side: fine, the
                # tails of the board above still have their room
                box(
                    self,
                    x,
                    y,
                    h.length - 1.6,
                    h.width - 0.6,
                    height - pocket,
                    height + 0.01,
                    cut=True,
                )
        if not cells:
            _side_pockets(self, width, depth, height, margin=14.0)
        paint(self, color, material=material_for("Al 6061-T6", color))
        _faces(self, height)


#: 18650 Li-ion cell (diameter, length), mm; bore clearance and the pitch
CELL_18650 = (18.4, 65.0)
CELL_BORE = 18.8
CELL_PITCH = 20.5
NICKEL_T = 0.3
#: centre of the cell rows: shifted to -Y, clear of the stack-through
#: header band along the +Y edge and of the tie-rod bores
CELL_ROW_Y = -4.0


def _cell_rows(depth: float, n: int) -> List[float]:
    return [CELL_ROW_Y + (k - (n - 1) / 2) * CELL_PITCH for k in range(n)]


def _cell_cradle(p: Any, w: float, d: float, h: float, n: int) -> None:
    """Bores for ``n`` 18650 cells along X, pockets at both ends for the
    nickel strips, and a window on each Y face onto the outer cells."""
    dc, lc = CELL_18650
    zc = h / 2
    if (
        dc + 2.0 > h
        or max(abs(y) for y in _cell_rows(d, n)) + CELL_BORE / 2 > d / 2 - 14.0
    ):
        raise ValueError(f"{n} 18650 cells do not fit a {w} x {d} x {h} housing")
    ys = _cell_rows(d, n)
    for y in ys:
        xcyl(p, y, zc, CELL_BORE, -lc / 2 - 0.01, lc / 2 + 0.01, cut=True)
    # end pockets, cell end to housing face, a little taller than a cell:
    # the cell ends and the strip welded across them show
    span = (n - 1) * CELL_PITCH + CELL_BORE
    pz = min(CELL_BORE + 1.0, h - 2.0)
    for sx in (-1, 1):
        x0 = lc / 2
        box(
            p,
            sx * (w / 2 + x0) / 2,
            CELL_ROW_Y,
            w / 2 - x0 + 0.02,
            span,
            zc - pz / 2,
            zc + pz / 2,
            cut=True,
        )
    for sy in (-1, 1):
        y_out = max(ys) if sy > 0 else min(ys)
        box(
            p,
            0.0,
            sy * d / 2,
            lc - 10.0,
            2 * (d / 2 - abs(y_out) - 4.0),
            zc - 6.0,
            zc + 6.0,
            cut=True,
        )


@part(
    category="Space/Modules",
    name="18650 cell",
    description="A cylindrical 18650 Li-ion cell lying along X.",
)
class Cell18650(Part):
    def __init__(self):
        dc, lc = CELL_18650
        xcyl(self, 0.0, 0.0, dc, -lc / 2, lc / 2)
        paint(self, SOLAR_BLUE, material="Li-ion 18650 cell, PVC sleeve")


@part(
    category="Space/Modules",
    name="Cell strip",
    description="The nickel strip welded across the cell ends of a battery pack.",
)
class CellStrip(Part):
    def __init__(self, span: float = 60.0, height: float = 10.0):
        box(self, NICKEL_T / 2, 0.0, NICKEL_T, span, -height / 2, height / 2)
        paint(self, SILVER, material="Nickel 201 strip")


def _side_pockets(
    p: Any, w: float, d: float, h: float, margin: float, depth: float = 0.8
) -> None:
    """Lightening pockets milled into the four side walls of a housing, one
    per 40 mm of height, ``margin`` clear of the corners and 3 mm of the
    top and bottom."""
    if h < 10.0:
        return
    n = max(1, int((h - 6.0) // 40.0) + 1)
    pitch = (h - 6.0) / n
    for k in range(n):
        z0, z1 = 3.0 + k * pitch + (1.5 if k else 0.0), 3.0 + (k + 1) * pitch - (
            1.5 if k < n - 1 else 0.0
        )
        for sx in (-1, 1):
            box(p, sx * w / 2, 0.0, 2 * depth, d - 2 * margin, z0, z1, cut=True)
        for sy in (-1, 1):
            box(p, 0.0, sy * d / 2, w - 2 * margin, 2 * depth, z0, z1, cut=True)


LENS_RIM = 5.0
LENS_BLACK = "#24272c"


@part(
    category="Space/Modules",
    name="Lens barrel",
    description="An optical payload's lens barrel: a mount flange on the housing top and a focus section that carries the front element.",
)
class LensBarrel(Part):
    def __init__(self, d: float = 50.0, h: float = 40.0):
        # mount flange section, then a slimmer focus section; front element seat
        cyl(self, 0.0, 0.0, d + 6.0, 0.0, h * 0.25)
        cyl(self, 0.0, 0.0, d, h * 0.25, h)
        paint(self, LENS_BLACK, material="Al 6061-T6, black anodised")


@part(
    category="Space/Modules",
    name="Lens front element",
    description="The front element seated in a lens barrel.",
)
class Lens(Part):
    def __init__(self, d: float = 44.0, t: float = 2.0):
        cyl(self, 0.0, 0.0, d, 0.0, t)
        paint(self, GLASS, material="Fused silica, AR coated")


def compose_stack_module(
    asm: Any,
    width: float = 90.17,
    depth: float = 95.89,
    height: float = 20.0,
    gap: float = 0.0,
    color: str = DARK,
    label: str = "stack module",
    mass_kg: Optional[float] = None,
    pn: str = "SPC-1300",
    aperture: float = 0.0,
    barrel_height: float = 40.0,
    cells: int = 0,
) -> None:
    t = BOARD.thickness
    base = StackModuleBase(width, depth, t, _MOUNT_FEATURES[-1])
    set_name(base, f"{pn}-01", "PCB", "BASE")
    asm.ground(base, at=(0.0, 0.0, 0.0))
    body = StackModuleBody(width, depth, height - t, color, cells)
    set_name(body, f"{pn}-02", "HOUSING", "CELL CRADLE" if cells else "")
    asm.ground(body, at=(0.0, 0.0, t))
    if cells:
        zc = t + (height - t) / 2
        ys = _cell_rows(depth, cells)
        for k, y in enumerate(ys):
            c = Cell18650()
            set_name(c, f"{pn}-05", "CELL", "LI-ION 18650")
            asm.ground(c, at=(0.0, y, zc))
        span = (cells - 1) * CELL_PITCH + 12.0
        y_mid = CELL_ROW_Y
        for sx in (-1, 1):
            st = CellStrip(span, 8.0)
            set_name(st, f"{pn}-06", "STRIP", "NICKEL")
            # strip frame: back face x = 0 against the cell ends
            asm.ground(
                st,
                at=(sx * CELL_18650[1] / 2, y_mid, zc),
                rot_deg=(0.0, 0.0, 0.0 if sx > 0 else 180.0),
            )
    asm.expose(body.interface("top"), "top")
    base.add_interface(
        PC104Header(pitch=2.54, pins=104),
        base.add_anchor(make_anchor("pc104_header", (0.0, 0.0, 0.0), z_down=True)),
    )
    asm.expose(base.interface("pc104_header"), "pc104_header")
    body.add_interface(
        PC104StackInterface(pitch=2.54, pins=104),
        body.add_anchor(make_anchor("pc104_stack", (0.0, 0.0, height - t))),
    )
    asm.expose(body.interface("pc104_stack"), "pc104_stack")
    overall = float(height)
    if aperture:
        # an optical payload: lens barrel on the housing's top face, the
        # stack's last level (the next board would sit on the barrel)
        barrel = LensBarrel(float(aperture), float(barrel_height))
        set_name(barrel, f"{pn}-03", "BARREL", "LENS")
        asm.ground(barrel, at=(0.0, 0.0, float(height)))
        lens = Lens(float(aperture) - 2 * LENS_RIM)
        set_name(lens, f"{pn}-04", "LENS", "FRONT ELEMENT")
        asm.ground(lens, at=(0.0, 0.0, float(height) + float(barrel_height)))
        overall += float(barrel_height) + 2.0  # front element
    asm.width, asm.depth, asm.height = float(width), float(depth), float(height)
    asm.overall_top = overall
    asm.column_top = float(height)  # the housing carries the stack load
    asm.pitch = max(BOARD.pitch, float(height) + float(gap))
    asm.label = label
    if mass_kg is not None:
        asm.mass_kg = float(mass_kg)


@assembly(
    category="Space/Modules",
    name="Stack module",
    standard="PC/104 hole pattern",
    description="A stacked module (EPS, battery, magnetorquer...) of published outline on the PC/104 hole pattern: base board and housing, stackable on the tie rods of a PC104Stack.",
    configurations={
        "Battery pack 93 x 86 x 41": dict(width=93.0, depth=86.0, height=41.0),
        "Magnetorquer board 90.5 x 96.9 x 17.2": dict(
            width=90.5, depth=96.9, height=17.2
        ),
    },
)
class StackModule(Assembly):
    """A module on the PC/104 hole pattern.

    Args:
        width / depth / height: published outline (X, Y, Z), mm; the module
            bottom is z = 0.
        gap: clearance to the next board up (pitch = height + gap, at least
            the standard 15.24 mm). Default 0: the next board's base sits on
            this housing, which spaces and clamps the stack.
        color: housing colour.
        label: stack level / BOM name.
        mass_kg: explicit mass (a vendor part publishes it through ``__bom__``).
        aperture: an optical payload's lens barrel diameter on the top face
            (0: none), mm; ``barrel_height`` its length above the housing.
        cells: a battery pack of this many 18650 cells lying along X in the
            housing, nickel strips across their ends (0: a closed housing).
    """

    def __init__(
        self,
        width: Num(min=10, max=120, step=0.1) = 90.17,
        depth: Num(min=10, max=120, step=0.1) = 95.89,
        height: Num(min=2, max=120, step=0.1) = 20.0,
        gap: float = 0.0,
        color: str = DARK,
        label: str = "stack module",
        mass_kg: Optional[float] = None,
        pn: str = "SPC-1300",
        aperture: float = 0.0,
        barrel_height: float = 40.0,
        cells: int = 0,
    ):
        compose_stack_module(
            self,
            width,
            depth,
            height,
            gap,
            color,
            label,
            mass_kg,
            pn,
            aperture,
            barrel_height,
            cells,
        )
        set_name(self, pn, "MODULE", label)


# ------------------------------------------------------------------ box module
@part(
    category="Space/Modules",
    name="Daughter module board",
    description="The FR-4 board of a daughter module: its published outline with four M2 mounting holes 3 mm in from the corners.",
)
class BoxModuleBoard(Part):
    def __init__(self, length: float = 65.0, width: float = 40.0, t: float = 1.6):
        box(self, 0.0, 0.0, length, width, 0.0, t)
        for x, y in daughter_holes((length, width, t), (0.0, 0.0)):
            hole(self, x, y, M2_CLEARANCE, 0.0, t)
        paint(self, PCB_GREEN, material="FR-4")


@part(
    category="Space/Modules",
    name="Daughter module shield",
    description="The shield / housing of a daughter module above its board, inset from the edges so the corner screws stay free.",
)
class BoxModuleShield(Part):
    def __init__(
        self,
        length: float,
        width: float,
        height: float,
        inset: float,
        color: str = DARK,
    ):
        box(self, 0.0, 0.0, length - 2 * inset, width - 2 * inset, 0.0, height)
        _side_pockets(
            self, length - 2 * inset, width - 2 * inset, height, margin=6.0, depth=0.5
        )
        paint(self, color, material=material_for("Al 6061-T6", color))


def compose_box_module(
    asm: Any,
    length: float = 65.0,
    width: float = 40.0,
    height: float = 6.5,
    color: str = DARK,
    label: str = "module",
    mass_kg: Optional[float] = None,
    pn: str = "SPC-1400",
) -> None:
    t = min(BOARD.thickness, float(height) / 2)
    brd = BoxModuleBoard(length, width, t)
    set_name(brd, f"{pn}-01", "PCB")
    asm.ground(brd, at=(0.0, 0.0, 0.0))
    # leave the corner screw heads free (M2 head 4 mm across)
    inset = min(DAUGHTER_HOLE_INSET + 2.5, min(length, width) / 4)
    sh = BoxModuleShield(length, width, float(height) - t, inset, color)
    set_name(sh, f"{pn}-02", "SHIELD")
    asm.ground(sh, at=(0.0, 0.0, t))
    brd.add_interface(
        PayloadBase(),
        brd.add_anchor(make_anchor("payload_base", (0.0, 0.0, 0.0), z_down=True)),
    )
    asm.expose(brd.interface("payload_base"), "payload_base")
    asm.label = label
    asm.size = (float(length), float(width), float(height))
    asm.board_thickness = t
    if mass_kg is not None:
        asm.mass_kg = float(mass_kg)


@assembly(
    category="Space/Modules",
    name="Box module",
    description="A daughter module of published length x width x height (radio, OBC): board with four M2 mounting holes and a shield, bottom face z = 0. Goes on a carrier board (PC104Board carry=...).",
    configurations={"65 x 40 x 6.5": dict(length=65.0, width=40.0, height=6.5)},
)
class BoxModule(Assembly):
    """A daughter module: board + shield of the published outline.

    Args:
        length / width / height: published outline (X, Y, Z), mm.
        color: shield colour.
        label: BOM name.
        mass_kg: explicit mass.
    """

    def __init__(
        self,
        length: Num(min=1, max=250, step=0.1) = 65.0,
        width: Num(min=1, max=250, step=0.1) = 40.0,
        height: Num(min=0.5, max=120, step=0.1) = 6.5,
        color: str = DARK,
        label: str = "module",
        mass_kg: Optional[float] = None,
        pn: str = "SPC-1400",
    ):
        compose_box_module(self, length, width, height, color, label, mass_kg, pn)
        set_name(self, pn, "MODULE", label)


#: Inside :func:`outline_only`, stack modules draw their published body
#: alone (no pin tails, no mounting ears).
_MOUNT_FEATURES = [True]


@contextmanager
def outline_only():
    """Build stack modules as their published body alone: no H1/H2 pin
    tails under the base, no mounting ears out to PC/104 holes that lie
    outside the outline. The vendor V1 outline checks build inside it::

        with outline_only():
            ext = component_extents(from_sku("gomspace:NANOPOWER-BPX"))
    """
    _MOUNT_FEATURES.append(False)
    try:
        yield
    finally:
        _MOUNT_FEATURES.pop()


# ------------------------------------------------------------------ face panel
def face_panel_size(sat_size: str, face: str = "x") -> tuple:
    """CDS-derived body-panel outline for a satellite face: the face length
    between the rail standoffs x the width between the rails less a
    0.2 mm fit clearance each side (:data:`PANEL_FIT`), mm."""
    from . import cds

    s = cds.size(sat_size)
    inset = 7.0  # the rail standoff zone at each end (cds.APPROXIMATED)
    across = s.width_y if face == "x" else s.width_x
    return (s.height - 2 * inset, across - 2 * cds.RAIL.width - 2 * PANEL_FIT)


#: Fit clearance of a body panel to each rail (mm): a CDS-derived panel
#: is the rail gap less this on both sides.
PANEL_FIT = 0.2

PANEL_STYLES = ("cells", "antenna", "patch", "cell", "plain")


@part(
    category="Space/Modules",
    name="Panel substrate",
    description="The substrate / base plate of a face panel, with optional corner notches (end-face panels between the rails).",
)
class PanelSubstrate(Part):
    def __init__(
        self,
        length: float,
        width: float,
        t: float,
        disc: bool = False,
        notch: float = 0.0,
        color: str = PCB_GREEN,
        material: str = "FR-4",
        aperture: float = 0.0,
    ):
        if disc:
            cyl(self, 0.0, 0.0, length, 0.0, t)
        else:
            box(self, 0.0, 0.0, length, width, 0.0, t)
            if notch > 0:
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        box(
                            self,
                            sx * (length - notch) / 2,
                            sy * (width - notch) / 2,
                            notch + 0.02,
                            notch + 0.02,
                            -0.01,
                            t + 0.01,
                            cut=True,
                        )
        if aperture > 0:  # square camera cut-out
            box(self, 0.0, 0.0, aperture, aperture, -0.01, t + 0.01, cut=True)
        paint(self, color, material=material)
        self.t = float(t)

    def drill(self, points: Sequence[Tuple[float, float]], d: float) -> None:
        for x, y in points:
            hole(self, x, y, d, 0.0, self.t)


@part(
    category="Space/Modules",
    name="Panel face layer",
    description="What sits on a panel substrate: solar cells, a radiating patch or an antenna housing.",
)
class PanelLayer(Part):
    def __init__(
        self,
        rects: Sequence[Tuple[float, float, float, float]],
        t: float,
        color: str,
        material: str,
        disc: Optional[float] = None,
        crop: float = 0.0,
        doors: bool = False,
        aperture: float = 0.0,
    ):
        if disc:
            cyl(self, 0.0, 0.0, disc, 0.0, t)
        for cx, cy, w, d in rects:
            if crop > 0:
                poly(self, _cropped(cx, cy, w, d, crop), 0.0, t)
            else:
                box(self, cx, cy, w, d, 0.0, t)
        if doors and rects and t > 1.0:
            # four stowage doors: a cross of 1 mm gaps, 0.6 mm deep
            cx, cy, w, d = rects[0]
            box(self, cx, cy, 1.0, d + 0.02, t - 0.6, t + 0.01, cut=True)
            box(self, cx, cy, w + 0.02, 1.0, t - 0.6, t + 0.01, cut=True)
        if aperture > 0:  # square camera cut-out
            box(self, 0.0, 0.0, aperture, aperture, -0.01, t + 0.01, cut=True)
        paint(self, color, material=material)


def _cropped(cx: float, cy: float, w: float, d: float, c: float):
    """A w x d cell outline with its two -X corners cropped by ``c``."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    return [(x0 + c, y0), (x1, y0), (x1, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


@part(
    category="Space/Modules",
    name="Cell interconnects",
    description="The busbar along each cell's +X edge and the tabs that link it to the next cell of the string.",
)
class CellInterconnects(Part):
    def __init__(
        self,
        rects: Sequence[Tuple[float, float, float, float]],
        t: float = 0.05,
        gap: float = 1.0,
    ):
        xs = sorted({round(r[0], 3) for r in rects})
        for cx, cy, w, d in rects:
            box(self, cx + w / 2 - 1.5, cy, 1.2, d - 4.0, 0.0, t)
            if round(cx, 3) != xs[-1]:  # tabs over the gap to the next cell
                for k in (-1, 0, 1):
                    box(
                        self,
                        cx + w / 2 + gap / 2 - 0.5,
                        cy + k * d / 3,
                        3.0 + gap,
                        2.0,
                        0.0,
                        t,
                    )
        paint(self, SILVER, material="Silver-plated Kovar")


def _cell_tiles(L: float, W: float, margin: float = 1.0, gap: float = 1.0):
    """40 x 80 mm cells (long side along X) filling L x W inside ``margin``."""
    best: List[Tuple[float, float, float, float]] = []
    for cl, cw in ((80.0, 40.0), (40.0, 80.0)):
        nx = int((L - 2 * margin + gap) // (cl + gap))
        ny = int((W - 2 * margin + gap) // (cw + gap))
        if nx * ny * cl * cw > sum(r[2] * r[3] for r in best):
            best = []
            for i in range(nx):
                for j in range(ny):
                    cx = (i - (nx - 1) / 2) * (cl + gap)
                    cy = (j - (ny - 1) / 2) * (cw + gap)
                    best.append((cx, cy, cl, cw))
    return best


def compose_face_panel(
    asm: Any,
    length: float = 326.5,
    width: float = 83.0,
    thickness: float = 1.6,
    disc: bool = False,
    notch: float = 0.0,
    color: str = SOLAR_BLUE,
    label: str = "panel",
    mass_kg: Optional[float] = None,
    style: str = "plain",
    pn: str = "SPC-1500",
    aperture: float = 0.0,
) -> None:
    if style not in PANEL_STYLES:
        raise ValueError(f"panel style {style!r}: choose from {PANEL_STYLES}")
    L, W, T = float(length), float(width), float(thickness)
    layer = links = None
    if style == "cell":
        # the cell (Ge / GaInP / GaAs) and its coverglass
        t_cell = T * 0.75
        sub = PanelSubstrate(
            L, W, t_cell, disc, notch, color, "GaInP/GaAs/Ge triple-junction cell"
        )
        set_name(sub, f"{pn}-01", "CELL")
        layer = PanelLayer(
            [(0.0, 0.0, L, W)], T - t_cell, GLASS, "CMG coverglass, ceria doped"
        )
        set_name(layer, f"{pn}-02", "COVERGLASS")
        z_layer = t_cell
    elif style == "cells":
        t_cells = min(0.3, T / 3)
        sub = PanelSubstrate(L, W, T - t_cells, disc, notch, PCB_GREEN, "FR-4")
        set_name(sub, f"{pn}-01", "SUBSTRATE")
        tiles = _cell_tiles(L, W)
        if tiles:
            layer = PanelLayer(
                tiles,
                t_cells,
                color,
                "GaInP/GaAs/Ge triple-junction cells, CMG coverglass",
                crop=min(CELL_CROP, min(tiles[0][2], tiles[0][3]) / 6),
            )
            set_name(layer, f"{pn}-02", "CELL ARRAY")
            links = CellInterconnects(tiles)
            set_name(links, f"{pn}-03", "INTERCONNECT", "CELL STRING")
        z_layer = T - t_cells
    elif style == "patch":
        t_base = max(0.5, T - 0.2) if T > 0.7 else T / 2
        sub = PanelSubstrate(
            L, W, t_base, disc, notch, ANTENNA_WHITE, "PTFE ceramic laminate"
        )
        set_name(sub, f"{pn}-01", "SUBSTRATE")
        side = (L if disc else min(L, W)) * 0.55
        layer = (
            PanelLayer([], T - t_base, COPPER, "Copper, gold plated", disc=side)
            if disc
            else PanelLayer(
                [(0.0, 0.0, side, side)], T - t_base, COPPER, "Copper, gold plated"
            )
        )
        set_name(layer, f"{pn}-02", "PATCH", "RADIATING")
        z_layer = t_base
    elif style == "antenna":
        if color == SOLAR_BLUE:  # the default is for cells; housings are gold
            color = ANTENNA_GOLD
        t_base = min(1.6, T / 3)
        sub = PanelSubstrate(L, W, t_base, disc, notch, PCB_GREEN, "FR-4", aperture)
        set_name(sub, f"{pn}-01", "BASE PLATE")
        inset = min(6.0, min(L, W) / 5)
        if notch:
            inset = max(inset, notch + 0.5)  # clear of the rail-end notches
        layer = PanelLayer(
            [(0.0, 0.0, L - 2 * inset, W - 2 * inset)] if not disc else [],
            T - t_base,
            color,
            material_for("Al 6061-T6", color),
            disc=(L - 2 * inset) if disc else None,
            doors=not disc,
            aperture=aperture,
        )
        set_name(layer, f"{pn}-02", "HOUSING", "ANTENNA")
        z_layer = t_base
    else:  # plain
        sub = PanelSubstrate(
            L, W, T, disc, notch, color, material_for("Al 6061-T6", color)
        )
        set_name(sub, f"{pn}-01", "PANEL")
        z_layer = T
    asm.ground(sub, at=(0.0, 0.0, 0.0))
    if layer is not None:
        asm.ground(layer, at=(0.0, 0.0, z_layer))

    if links is not None:
        asm.ground(links, at=(0.0, 0.0, T))
    sub.add_interface(
        PlaneFace(name="back"),
        sub.add_anchor(make_anchor("back", (0.0, 0.0, 0.0), z_down=True)),
    )
    asm.expose(sub.interface("back"), "back")
    sub.add_interface(
        PanelFace(style=style),
        sub.add_anchor(make_anchor("panel_face", (0.0, 0.0, 0.0), z_down=True)),
    )
    asm.expose(sub.interface("panel_face"), "panel_face")
    asm.substrate = sub
    asm.mount_thickness = sub.t  # what a screw head seats on
    asm.style = style
    asm.label = label
    asm.notch = float(notch)
    asm.disc = bool(disc)
    asm.size = (L, W, T)
    if mass_kg is not None:
        asm.mass_kg = float(mass_kg)


@assembly(
    category="Space/Modules",
    name="Face panel",
    description="A panel on a satellite face (solar panel, patch antenna, antenna deployer): substrate plus cells / patch / housing, length along X, width along Y, back face z = 0, outward +Z.",
    configurations={
        "3U body solar panel": dict(
            length=326.5, width=82.6, thickness=1.6, style="cells"
        ),
        "S-band patch": dict(
            length=80.0, width=80.0, thickness=5.0, disc=True, style="patch"
        ),
    },
)
class FacePanel(Assembly):
    """A face-mounted panel.

    Args:
        length / width / thickness: outline (X, Y, Z), mm.
        disc: a disc of diameter ``length`` instead of a rectangle.
        notch: square corner cut-outs of this side (an end-face panel that
            sits between the four rails), mm.
        color: colour of the cells / housing.
        label: BOM name.
        mass_kg: explicit mass.
        style: ``cells`` (body solar panel), ``antenna``, ``patch``,
            ``cell`` (one cell / CIC) or ``plain``.
        aperture: a centred square cut-out (a camera looking out through an
            ``antenna`` panel), side in mm; 0 for none.
    """

    def __init__(
        self,
        length: Num(min=5, max=1000, step=0.1) = 326.5,
        width: Num(min=5, max=1000, step=0.1) = 83.0,
        thickness: Num(min=0.1, max=60, step=0.01) = 1.6,
        disc: bool = False,
        notch: float = 0.0,
        color: str = SOLAR_BLUE,
        label: str = "panel",
        mass_kg: Optional[float] = None,
        style: OneOf[list(PANEL_STYLES)] = "cells",
        pn: str = "SPC-1500",
        aperture: float = 0.0,
    ):
        compose_face_panel(
            self,
            length,
            width,
            thickness,
            disc,
            notch,
            color,
            label,
            mass_kg,
            style,
            pn,
            aperture,
        )
        set_name(self, pn, "PANEL", label)

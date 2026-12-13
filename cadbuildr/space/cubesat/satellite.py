"""A CubeSat assembly that knows its standard: place parts, then check fit.

:class:`CubeSat` grounds a structure, records every item placed in it
(position, orientation, mass from the item's BOM data) and runs the CDS
fit checks (:mod:`cadbuildr.space.cubesat.checks`): rail clearance (nothing beyond
the 6.5 mm protrusion zone, boards clear of the rail walls), stack height
(the PC/104 stack fits between the end frames), mass budget (CDS maximum
for the size) and centre of gravity (CDS limits per axis).

    sat = CubeSat("3U")
    sat.stack([eps, obc, radio])                 # PC/104 boards bottom-up
    sat.mount(panel, face="px")                  # body panel, screwed to the end frames
    sat.mount(antenna, face="pz")                # end-face panel on the +Z frame
    report = sat.fit_report()                    # attached to sat.check()

Loading into a deployer is a plain foundation ``connect`` between the
satellite's ``rails`` and a deployer's ``slot_<i>``; the mate rule checks
the style, the footprint and the length, and :func:`checks.deployer_fit`
checks the protrusions against that deployer.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

import math

import numpy as np

from cadbuildr.foundation import Assembly
from cadbuildr.foundation.library import OneOf

from . import cds
from . import _hardware as hardware
from .._geom import hole, set_name
from .._library import assembly
from cadbuildr.electronics.pc104 import PC104Stack
from .structure import CubeSatStructure

__all__ = ["CubeSat", "Placed", "mass_of"]


def mass_of(item: Any) -> Optional[float]:
    """Mass (kg) an item publishes through its BOM data (``__bom__``), an
    explicit ``mass_kg`` attribute, or the sum over a stack's boards."""
    explicit = getattr(item, "mass_kg", None)
    if isinstance(explicit, (int, float)):
        return float(explicit)
    bom = getattr(item, "__bom__", None)
    if callable(bom):
        try:
            m = bom().get("mass_kg")
        except Exception:  # noqa: BLE001 - a broken BOM hook is "unknown"
            m = None
        if m is not None:
            return float(m)
    return None


@dataclass
class Placed:
    """One item placed in a :class:`CubeSat` (satellite frame)."""

    item: Any
    name: str
    rotation: np.ndarray
    translation: np.ndarray
    role: str  # "structure" | "internal" | "external"
    mass_kg: Optional[float]
    children: List["Placed"] = field(default_factory=list)

    def box(self) -> Optional[Tuple[np.ndarray, np.ndarray]]:
        """Axis-aligned world box of the item (satellite frame)."""
        from cadbuildr.foundation import component_extents

        ext = component_extents(self.item)
        if ext.lo is None:
            return None
        lo, hi = np.asarray(ext.lo), np.asarray(ext.hi)
        corners = np.array(
            [
                [x, y, z]
                for x in (lo[0], hi[0])
                for y in (lo[1], hi[1])
                for z in (lo[2], hi[2])
            ]
        )
        world = corners @ self.rotation.T + self.translation
        return world.min(axis=0), world.max(axis=0)


def _rotation(z_axis: Optional[Sequence[float]], x_axis: Optional[Sequence[float]]):
    if z_axis is None:
        return np.eye(3)
    z = np.asarray(z_axis, float)
    z /= np.linalg.norm(z)
    x = np.asarray(x_axis if x_axis is not None else (1.0, 0.0, 0.0), float)
    x = x - z * float(x @ z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return np.column_stack([x, y, z])


_FACES = {
    "px": ((1.0, 0.0, 0.0), 0),
    "nx": ((-1.0, 0.0, 0.0), 0),
    "py": ((0.0, 1.0, 0.0), 1),
    "ny": ((0.0, -1.0, 0.0), 1),
}


@assembly(
    category="Space/CubeSat",
    name="CubeSat",
    standard="Cal Poly CubeSat Design Specification Rev 14.1",
    description="A CubeSat assembly: CDS structure, a PC/104 stack and body-mounted parts, with the CDS fit checks (rail clearance, stack height, mass budget, centre of gravity).",
    configurations={s: dict(size=s) for s in ("1U", "2U", "3U", "6U")},
)
class CubeSat(Assembly):
    """A CubeSat: structure + placed items + CDS fit checks.

    Args:
        size: CDS size, when no ``structure`` is given.
        structure: a structure part (a vendor's, or :class:`CubeSatStructure`).
    """

    def __init__(
        self,
        size: OneOf[list(cds.SIZES)] = "3U",
        structure: Any = None,
        pn: str = "SPC-0001",
        mission: str = "",
    ):
        structure = structure if structure is not None else CubeSatStructure(size)
        frame = getattr(structure, "structure", structure)
        self.ground(structure, at=(0.0, 0.0, 0.0))
        self.structure = frame
        self.spec: cds.CubeSatSize = frame.spec
        self.placed: List[Placed] = [
            Placed(
                structure,
                getattr(structure, "label", "structure"),
                np.eye(3),
                np.zeros(3),
                "structure",
                mass_of(structure),
            )
        ]
        self.stacks: List[Tuple[PC104Stack, float]] = []
        self.expose(structure.interface("rails"), "rails")
        self._pn = pn
        set_name(self, pn, "CUBESAT", self.spec.id, *([mission] if mission else []))

    # ------------------------------------------------------------------ place
    def mount(
        self,
        item: Any,
        at: Sequence[float] = (0.0, 0.0, 0.0),
        *,
        face: Optional[str] = None,
        z_axis: Optional[Sequence[float]] = None,
        x_axis: Optional[Sequence[float]] = None,
        role: str = "internal",
        name: Optional[str] = None,
    ) -> Any:
        """Place ``item`` in the satellite frame.

        ``face="px"|"nx"|"py"|"ny"`` mounts a panel-like item (its +Z out of
        the satellite, its +X along the satellite's length) on that long
        face's rail plane, centred on the length; ``at`` then offsets it
        (``at[2]`` along the outward normal). Face mounts are ``external``.
        """
        if face == "pz":
            return self._mount_end(item, at, name)
        if face is not None:
            try:
                normal, axis = _FACES[face]
            except KeyError:
                raise ValueError(
                    f"face {face!r}: choose from {sorted(_FACES) + ['pz']}"
                ) from None
            if hasattr(item, "substrate"):
                return self._mount_panel(item, face, normal, axis, at, name)
            env = self.structure.envelope
            half = env[axis] / 2
            n = np.asarray(normal)
            pos = n * (half + float(at[2])) + np.array([0, 0, env[2] / 2])
            pos = pos + np.array([0.0, 0.0, float(at[0])])
            z_axis, x_axis = tuple(normal), (0.0, 0.0, 1.0)
            at = tuple(float(v) for v in pos)
            role = "external"
        if z_axis is not None:
            self.ground(
                item,
                at=tuple(at),
                z_axis=tuple(z_axis),
                x_axis=tuple(x_axis or (1.0, 0.0, 0.0)),
            )
        else:
            self.ground(item, at=tuple(at))
        rec = Placed(
            item,
            name or getattr(item, "label", type(item).__name__),
            _rotation(z_axis, x_axis),
            np.asarray(at, float),
            role,
            mass_of(item),
        )
        self.placed.append(rec)
        return item

    def _record(
        self, item: Any, name: Optional[str], rot: np.ndarray, at, role: str
    ) -> Any:
        rec = Placed(
            item,
            name or getattr(item, "label", type(item).__name__),
            rot,
            np.asarray(at, float),
            role,
            mass_of(item),
        )
        self.placed.append(rec)
        return item

    def _mount_panel(self, panel: Any, face: str, normal, axis: int, at, name) -> Any:
        """A body panel between the rails, its back on the rail walls' inner
        plane, screwed (ISO 7045 M2 x 6) into both end-frame rims."""
        st = self.structure
        W, D, H = st.envelope
        across = (D, W)[axis]  # width of the face the panel lies on
        gap = across - 2 * cds.RAIL.width
        L, Wp, T = panel.size
        if Wp > gap + 0.5:
            raise ValueError(
                f"{getattr(panel, 'label', 'panel')}: {Wp} mm wide, the face has "
                f"{gap:.1f} mm between the rails; a wider panel goes on the rails "
                "(not modelled) or on an end face"
            )
        ih = st.inner_half[axis]
        zc = H / 2 + float(at[0])
        n = np.asarray(normal, float)
        pos = n * ih + np.array([0.0, 0.0, zc])
        m = self._mount_group(face)
        m.ground(
            panel,
            at=tuple(float(v) for v in pos),
            z_axis=tuple(normal),
            x_axis=(0.0, 0.0, 1.0),
        )
        rot = _rotation(normal, (0.0, 0.0, 1.0))
        # local y of the panel in satellite coordinates (see _rotation)
        ly = rot[:, 1]
        mt = float(panel.mount_thickness)
        along_off = Wp / 2 - 10.0 if Wp > 30 else 0.0
        alongs = (-along_off, along_off) if along_off > 0 else (0.0,)
        drilled = []
        for frame, fz in zip(st.frames, st.frame_z):
            z_mid = fz + st.frame_t / 2
            if not (zc - L / 2 + 2.5 <= z_mid <= zc + L / 2 - 2.5):
                continue
            for a in alongs:
                # a point in the face plane: `a` along the face's width axis
                if axis == 0:
                    gy, gx = a, None
                else:
                    gx, gy = a, None
                world = np.array(
                    [
                        gx if gx is not None else n[0] * ih,
                        gy if gy is not None else n[1] * ih,
                        z_mid,
                    ]
                )
                local = rot.T @ (world - pos)
                drilled.append((float(local[0]), float(local[1])))
                frame.drill_radial(face, a, st.frame_t / 2, 8.0, 1.6)
                seat = world + n * mt
                ax = "xyz"[int(np.argmax(np.abs(n)))]
                hardware.screw(
                    m,
                    "M2",
                    hardware.M2_SCREW_LENGTH,
                    tuple(seat),
                    down=bool(n.max() > 0.5),
                    axis=ax,
                )
        if not drilled:
            raise ValueError(
                f"{getattr(panel, 'label', 'panel')}: no end frame behind it to screw into "
                "(body panels span the frames at both ends)"
            )
        panel.substrate.drill(drilled, 2.2)
        self.ground(m, at=(0.0, 0.0, 0.0))
        return self._record(panel, name, rot, pos, "external")

    def _mount_group(self, face: str) -> Assembly:
        """A sub-assembly for one mounted panel and its screws."""
        m = Assembly()
        k = sum(1 for p in self.placed if p.role == "external")
        set_name(m, f"{self._pn}-2{k}", "PANEL ASSEMBLY", face.upper())
        return m

    def _mount_end(self, panel: Any, at, name) -> Any:
        """An end-face panel on the +Z frame between the rails, four M2 x 6
        screws into the frame top."""
        st = self.structure
        W, D, H = st.envelope
        frame = st.frames[1]
        z = st.frame_z[1] + st.frame_t
        pos = np.array([float(at[0]), float(at[1]), z])
        rot = np.eye(3)
        if not hasattr(panel, "substrate"):
            self.ground(panel, at=tuple(pos))
            return self._record(panel, name, rot, pos, "external")
        m = self._mount_group("pz")
        m.ground(panel, at=tuple(pos))
        L, Wp, T = panel.size
        notch = float(getattr(panel, "notch", 0.0))
        hx, hy = frame.half
        mt = float(panel.mount_thickness)
        if getattr(panel, "disc", False):
            r = L / 2 - 3.0
            pts = [
                (r * math.cos(t), r * math.sin(t))
                for t in (
                    math.pi / 4,
                    3 * math.pi / 4,
                    5 * math.pi / 4,
                    7 * math.pi / 4,
                )
            ]
        else:
            px = L / 2 - max(notch, 0.0) - 3.0 if notch else L / 2 - 4.0
            py = min(Wp / 2 - 2.2, hy - 2.2) if notch else Wp / 2 - 4.0
            pts = [(sx * px, sy * py) for sx in (-1, 1) for sy in (-1, 1)]
        ok = []
        for lx, ly in pts:
            gx, gy = lx + pos[0], ly + pos[1]
            in_window = any(
                abs(gx - cx) < 38.0 + 2.5 and abs(gy - cy) < 38.0 + 2.5
                for cx, cy in st.columns
            )
            if abs(gx) <= hx - 1.0 and abs(gy) <= hy - 1.0 and not in_window:
                ok.append((lx, ly, gx, gy))
        if len(ok) < 2:
            raise ValueError(
                f"{getattr(panel, 'label', 'panel')}: no frame rim under its corners to screw into"
            )
        for lx, ly, gx, gy in ok:
            hole(frame, gx, gy, 1.6, st.frame_t - 5.0, st.frame_t)
            hardware.screw(m, "M2", hardware.M2_SCREW_LENGTH, (gx, gy, z + mt))
        panel.substrate.drill([(lx, ly) for lx, ly, _, _ in ok], 2.2)
        self.ground(m, at=(0.0, 0.0, 0.0))
        return self._record(panel, name, rot, pos, "external")

    def stack(
        self,
        boards: Sequence[Any],
        base_gap: float = 8.0,
        column: int = 0,
    ) -> PC104Stack:
        """Stack PC/104 boards bottom-up on the -Z end frame of one 1U column."""
        st = PC104Stack(boards, base_gap=base_gap, base_plate=self.structure.frame_t)
        x, y = self.structure.columns[column]
        z0 = self.structure.stack_zone[0]
        self.ground(st, at=(x, y, z0))
        rec = Placed(
            st,
            f"PC/104 stack {column}",
            np.eye(3),
            np.array([x, y, z0]),
            "internal",
            None,
        )
        from cadbuildr.electronics.pc104 import BOARD, DAUGHTER_STANDOFF

        for lv in st.levels:
            rec.children.append(
                Placed(
                    lv.board,
                    lv.name,
                    np.eye(3),
                    np.array([x, y, z0 + lv.z_bottom]),
                    "internal",
                    mass_of(lv.board),
                )
            )
            # daughter modules on a carrier board count as their own items
            spots = getattr(lv.board, "carried_at", [])
            for k, item in enumerate(getattr(lv.board, "carried", ())):
                dx, dy = spots[k] if k < len(spots) else (0.0, 0.0)
                rec.children.append(
                    Placed(
                        item,
                        getattr(item, "label", type(item).__name__),
                        np.eye(3),
                        np.array(
                            [
                                x + dx,
                                y + dy,
                                z0 + lv.z_bottom + BOARD.thickness + DAUGHTER_STANDOFF,
                            ]
                        ),
                        "internal",
                        mass_of(item),
                    )
                )
        self.placed.append(rec)
        self.stacks.append((st, z0))
        return st

    # ----------------------------------------------------------------- report
    def items(self) -> List[Placed]:
        """Every massed item: stacks are expanded into their boards."""
        out: List[Placed] = []
        for p in self.placed:
            out.extend(p.children if p.children else [p])
        return out

    def fit_report(
        self, *, deployer: Any = None, attach: bool = True, margin: float = 0.0
    ) -> Any:
        """Run every CDS fit check (plus the deployer fit when ``deployer`` is
        given); returns (and attaches) a foundation Report."""
        from . import checks

        return checks.fit_report(
            self, deployer=deployer, attach=attach, mass_margin=margin
        )

    def bom_rows(self) -> List[Dict[str, Any]]:
        """BOM rows (``__bom__`` data) of every catalog item in the satellite."""
        rows = []
        for p in self.items():
            bom = getattr(p.item, "__bom__", None)
            if callable(bom):
                rows.append(bom())
        return rows

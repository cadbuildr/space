"""Fasteners used by the space templates: stdlib catalogue parts, named
``<PN> <NOUN>, <MODIFIER>`` so the tree reads like the bill of materials.

Only three screw kinds are used across a satellite (the DFA "few fastener
kinds" rule): M3 threaded rod (the PC/104 tie rods), ISO 7045 M3 x 10 pan
head screws (end frames to rails) and ISO 7045 M2 x 6 pan head screws
(panels and daughter modules). Nuts and washers follow from them.

Every helper returns the part already placed: ``place(asm, part, at,
down=True)`` grounds a screw so its head seats at ``at`` and its shank
runs along -Z (``down=False``: along +Z, head below).
"""

from __future__ import annotations

from typing import Any, Sequence

from .._geom import set_name

__all__ = [
    "M2_SCREW_LENGTH",
    "nut",
    "screw",
    "washer",
]

#: The one M2 screw length used (panels <= 2.5 mm, daughter modules).
M2_SCREW_LENGTH = 6


def _rx180() -> tuple:
    return (180.0, 0.0, 0.0)


def screw(
    asm: Any,
    size: str,
    length: float,
    at: Sequence[float],
    down: bool = True,
    axis: str = "z",
) -> Any:
    """An ISO 7045 pan head screw whose head seats at ``at``.

    ``down=True``: the shank runs from the seat along -``axis`` (driven in
    from the + side); ``down=False``: along +``axis``. ``axis`` is ``x``,
    ``y`` or ``z``.
    """
    from cadbuildr.stdlib.fasteners.screws_and_bolts.pan_head_screws_part import (
        PanHeadScrew,
    )

    s = PanHeadScrew(size=size, length=int(length), with_thread=False)
    set_name(s, f"ISO7045-{size}X{int(length)}", "SCREW", "PAN HEAD")
    x, y, z = (float(v) for v in at)
    L = float(int(length))
    # stdlib frame: tip at z = 0, head seat at z = L, head above
    if axis == "z":
        if down:
            asm.ground(s, at=(x, y, z - L))
        else:
            asm.ground(s, at=(x, y, z + L), rot_deg=_rx180())
    elif axis == "x":
        # +Z of the screw -> +X (head towards +X) when driven along -X
        if down:
            asm.ground(s, at=(x - L, y, z), rot_deg=(0.0, 90.0, 0.0))
        else:
            asm.ground(s, at=(x + L, y, z), rot_deg=(0.0, -90.0, 0.0))
    elif axis == "y":
        if down:
            asm.ground(s, at=(x, y - L, z), rot_deg=(-90.0, 0.0, 0.0))
        else:
            asm.ground(s, at=(x, y + L, z), rot_deg=(90.0, 0.0, 0.0))
    else:
        raise ValueError(f"screw axis {axis!r}: x, y or z")
    return s


def nut(asm: Any, size: str, z_bottom: float, x: float, y: float) -> Any:
    """An ISO 4032 hex nut from ``z_bottom`` upwards."""
    from cadbuildr.stdlib.fasteners.nuts.iso_nuts_part import ISO4032Nut

    n = ISO4032Nut(size=size, with_thread=False)
    set_name(n, f"ISO4032-{size}", "NUT", "HEX")
    asm.ground(n, at=(x, y, z_bottom))
    return n


def washer(asm: Any, size: str, z_bottom: float, x: float, y: float) -> Any:
    """A DIN 125 flat washer from ``z_bottom`` upwards."""
    from cadbuildr.stdlib.fasteners.washers.din125_part import DIN125Washer

    w = DIN125Washer(size=size)
    set_name(w, f"DIN125-{size}", "WASHER", "FLAT")
    asm.ground(w, at=(x, y, z_bottom))
    return w

"""Space interfaces and their mate rules.

* ``CubeSatRails(size, style)`` sits on a satellite at the centre of its -Z
  rail end plane, +Z pointing out of the satellite (``z_down``): the face
  that the deployer's pusher plate (rail style) or the tab stops (tab
  style) push on.
* ``DeployerSlot(size, style, length)`` sits on a deployer at the centre of
  a slot's back (pusher) plate, +Z into the slot. ``size`` is the largest
  CDS size the slot takes, ``length`` is its usable length (mm).

``DeployerSlot`` <-> ``CubeSatRails`` is rigid, face to face. The rule
refuses a rail satellite in a tab dispenser (and the reverse), a footprint
that does not match, and a satellite longer than the slot.

The PC/104 stack connectors (H1/H2) reuse the electronics vocabulary:
:class:`cadbuildr.electronics.interfaces.HeaderPins` /
:class:`~cadbuildr.electronics.interfaces.HeaderSocket` (2 rows x 26, 2.54
pitch). The board mounting holes are plain foundation holes.
"""

from __future__ import annotations

from cadbuildr.foundation.interfaces import Interface, mate_rule

from .cds import SIZES

__all__ = ["CubeSatRails", "DeployerSlot", "STYLES"]

#: Deployer interface styles: four corner rails (CDS / P-POD, ISIPOD,
#: NRCSD, EXOpod) or two tabs along the -X/+X bottom edges (PSC CSD).
STYLES = ("rail", "tab")


class CubeSatRails(Interface):
    """A satellite's -Z rail end plane, +Z out of the satellite."""

    PARAMS = ("size", "style")
    ROLE = "male"


class DeployerSlot(Interface):
    """A deployer slot's pusher plate, +Z into the slot."""

    PARAMS = ("size", "style", "length")
    ROLE = "female"


@mate_rule(DeployerSlot, CubeSatRails)
def satellite_in_slot(slot, sat, ctx):
    """A CubeSat loaded into a deployer slot (rails on the pusher plate)."""
    if slot.style and sat.style:
        ctx.require(
            str(slot.style) == str(sat.style),
            f"a {sat.style}-style CubeSat cannot load into a {slot.style}-style "
            "dispenser",
        )
    s_slot, s_sat = SIZES.get(str(slot.size)), SIZES.get(str(sat.size))
    if s_slot is not None and s_sat is not None:
        ctx.require(
            (s_slot.width_x, s_slot.width_y) == (s_sat.width_x, s_sat.width_y),
            f"a {sat.size} footprint ({s_sat.width_x} x {s_sat.width_y} mm) does "
            f"not match a {slot.size} slot ({s_slot.width_x} x {s_slot.width_y} mm)",
        )
        if slot.length is not None:
            ctx.require(
                float(slot.length) + 1e-6 >= s_sat.height,
                f"a {sat.size} CubeSat ({s_sat.height} mm) is longer than the "
                f"slot ({slot.length} mm)",
            )
    return None

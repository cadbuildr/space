"""Space interfaces and their mate rules.

* ``CubeSatRails(size, style)`` sits on a satellite at the centre of its -Z
  rail end plane, +Z pointing out of the satellite (``z_down``): the face
  that the deployer's pusher plate (rail style) or the tab stops (tab
  style) push on.
* ``DeployerSlot(size, style, length)`` sits on a deployer at the centre of
  a slot's back (pusher) plate, +Z into the slot. ``size`` is the largest
  CDS size the slot takes, ``length`` is its usable length (mm).
* ``PC104Stack(pitch, pins)`` (stack receptacle / bus seat, +Z up) <->
  ``PC104Header(pitch, pins)`` (module / board pin header, +Z down): rigid,
  matching ``pitch`` and ``pins``.
* ``SolarPanelMount(size, face)`` (satellite face mount, +Z outward) <->
  ``PanelFace(size, style)`` (back face of a body-mounted solar or antenna
  panel, +Z into the satellite): rigid, matching ``size``.
* ``PayloadMount(size, pattern)`` (internal payload deck / bay, +Z up) <->
  ``PayloadBase(size, pattern)`` (payload module mounting face, +Z down):
  rigid, matching ``size`` and ``pattern``.

``DeployerSlot`` <-> ``CubeSatRails`` is rigid, face to face. The rule
refuses a rail satellite in a tab dispenser (and the reverse), a footprint
that does not match, and a satellite longer than the slot.
"""

from __future__ import annotations

from cadbuildr.foundation.interfaces import Interface, mate_rule

from .cds import SIZES

__all__ = [
    "CubeSatRails",
    "DeployerSlot",
    "PC104Header",
    "PC104Stack",
    "PanelFace",
    "PayloadBase",
    "PayloadMount",
    "STYLES",
    "SolarPanelMount",
]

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


class PC104Stack(Interface):
    """PC/104 stack bus seat or receptacle (+Z up the stack)."""

    PARAMS = ("pitch", "pins")
    ROLE = "female"


class PC104Header(Interface):
    """PC/104 board or module header pins (+Z down into the stack)."""

    PARAMS = ("pitch", "pins")
    ROLE = "male"


class SolarPanelMount(Interface):
    """Satellite exterior face prepared for a body-mounted panel (+Z outward)."""

    PARAMS = ("size", "face")
    ROLE = "female"


class PanelFace(Interface):
    """Back mounting face of a body solar or antenna panel (+Z into satellite)."""

    PARAMS = ("size", "style")
    ROLE = "male"


class PayloadMount(Interface):
    """Internal payload deck or bay mounting seat (+Z toward the payload)."""

    PARAMS = ("size", "pattern")
    ROLE = "female"


class PayloadBase(Interface):
    """Bottom mounting face of a payload or box module (+Z down)."""

    PARAMS = ("size", "pattern")
    ROLE = "male"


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


@mate_rule(PC104Stack, PC104Header, equal=["pitch", "pins"])
def pc104_header_in_stack(stack, header, ctx):
    """A PC/104 board or stack module plugged into a matching PC/104 stack."""
    return None


@mate_rule(SolarPanelMount, PanelFace, equal=["size"])
def panel_on_solar_mount(mount, panel, ctx):
    """A solar or antenna face panel mounted on a matching CubeSat face."""
    return None


@mate_rule(PayloadMount, PayloadBase, equal=["size", "pattern"])
def payload_on_mount(mount, base, ctx):
    """A payload module bolted onto a matching satellite payload deck."""
    return None

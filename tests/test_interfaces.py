"""Tests for cadbuildr.space typed Interface subclasses and @mate_rule contracts."""

import pytest

from cadbuildr.foundation import Assembly, Extrusion, Part, Point, Rectangle, Sketch, make_anchor
from cadbuildr.foundation.interfaces import IncompatibleInterfaces, find_rule
import cadbuildr.space as space
from cadbuildr.space.cubesat import (
    BoxModule,
    CubeSatStructure,
    FacePanel,
    PC104Header,
    PC104Stack as PC104StackAssembly,
    PC104StackInterface,
    PanelFace,
    PayloadBase,
    PayloadMount,
    SolarPanelMount,
    StackModule,
)
from cadbuildr.space.cubesat.interfaces import PC104Stack as PC104StackIface


def _dummy_part(iface, anchor_name: str, z_axis=(0, 0, 1)) -> Part:
    p = Part()
    sk = Sketch(p.xy())
    p.add_operation(Extrusion(Rectangle.from_center_and_sides(Point(sk, 0, 0), 10, 10), 2))
    p.add_interface(iface, make_anchor(anchor_name, (0, 0, 0), z_axis=z_axis))
    return p


def test_exports_and_rules_registered():
    assert space.PC104StackInterface is PC104StackIface
    assert PC104StackInterface is PC104StackIface
    assert PC104StackAssembly is not PC104StackIface
    assert space.PC104Header is PC104Header
    assert space.SolarPanelMount is SolarPanelMount
    assert space.PanelFace is PanelFace
    assert space.PayloadMount is PayloadMount
    assert space.PayloadBase is PayloadBase

    assert find_rule("DeployerSlot", "CubeSatRails") is not None
    assert find_rule("PC104Stack", "PC104Header") is not None
    assert find_rule("SolarPanelMount", "PanelFace") is not None
    assert find_rule("PayloadMount", "PayloadBase") is not None


def test_pc104_stack_to_header_matching_and_mismatch():
    struct = CubeSatStructure("3U")
    mod = StackModule(height=15.0)

    asm = Assembly()
    asm.ground(struct)
    asm.connect(mod.interface("pc104_header"), struct.interface("pc104_stack"))
    assert len(asm.joints) == 1
    assert type(asm.joints[0]).__name__ == "RigidJoint"

    # Second module stacks onto first module's top pc104_stack
    mod2 = StackModule(height=12.0)
    asm.connect(mod2.interface("pc104_header"), mod.interface("pc104_stack"))
    assert len(asm.joints) == 2

    # Wrong pitch/pins rejected
    bad_hdr = _dummy_part(PC104Header(pitch=2.0, pins=104), "hdr", z_axis=(0, 0, -1))
    asm_bad = Assembly()
    asm_bad.ground(struct)
    with pytest.raises(IncompatibleInterfaces):
        asm_bad.connect(bad_hdr.interface("hdr"), struct.interface("pc104_stack"))


def test_solar_panel_mount_to_panel_face():
    struct = CubeSatStructure("3U")
    panel = FacePanel(326.5, 82.6, 1.6, style="cells")

    asm = Assembly()
    asm.ground(struct)
    asm.connect(panel.interface("panel_face"), struct.interface("solar_mount_px"))
    assert len(asm.joints) == 1
    assert type(asm.joints[0]).__name__ == "RigidJoint"

    # Size mismatch rejected
    panel_1u = _dummy_part(PanelFace(size="1U", style="cells"), "panel_face", z_axis=(0, 0, -1))
    asm_bad = Assembly()
    asm_bad.ground(struct)
    with pytest.raises(IncompatibleInterfaces):
        asm_bad.connect(panel_1u.interface("panel_face"), struct.interface("solar_mount_px"))


def test_payload_mount_to_payload_base():
    struct = CubeSatStructure("3U")
    payload = BoxModule(60.0, 60.0, 40.0)

    asm = Assembly()
    asm.ground(struct)
    asm.connect(payload.interface("payload_base"), struct.interface("payload_mount"))
    assert len(asm.joints) == 1
    assert type(asm.joints[0]).__name__ == "RigidJoint"

    # Mismatched size rejected
    payload_6u = _dummy_part(PayloadBase(size="6U"), "payload_base", z_axis=(0, 0, -1))
    asm_bad = Assembly()
    asm_bad.ground(struct)
    with pytest.raises(IncompatibleInterfaces):
        asm_bad.connect(payload_6u.interface("payload_base"), struct.interface("payload_mount"))

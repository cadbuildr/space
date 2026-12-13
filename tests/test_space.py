"""cadbuildr-space: CDS sizes, templates, fit checks and the deployer mate."""

import pytest
from cadbuildr.foundation import Assembly

from cadbuildr.electronics.pc104 import BOARD
from cadbuildr.space.cubesat import (
    SIZES,
    BoxModule,
    CubeSat,
    CubeSatDeployer,
    CubeSatStructure,
    FacePanel,
    PC104Board,
    StackModule,
    face_panel_size,
    fit_report,
    size,
)


def codes(report):
    return {i["code"] for i in report.issues if i["severity"] == "error"}


# ------------------------------------------------------------------ standard
def test_cds_sizes_match_rev_14_1():
    assert [SIZES[s].height for s in ("1U", "1.5U", "2U", "3U")] == [
        113.5,
        170.2,
        227.0,
        340.5,
    ]
    assert (size("6U").width_x, size("6U").width_y, size("6U").height) == (
        226.3,
        100.0,
        366.0,
    )
    assert (size("12U").width_x, size("12U").width_y) == (226.3, 226.3)
    assert [SIZES[s].mass_max_kg for s in ("1U", "3U", "6U", "12U")] == [
        2.0,
        6.0,
        12.0,
        24.0,
    ]


def test_pc104_board_is_the_published_outline():
    assert round(BOARD.width_x, 3) == round(3.550 * 25.4, 3)
    assert round(BOARD.length_y, 3) == round(3.775 * 25.4, 3)
    assert len(BOARD.holes) == 4


def test_face_panel_size_is_cds_derived():
    assert face_panel_size("3U") == (326.5, 82.6)


@pytest.mark.parametrize("s", ["1U", "2U", "3U", "6U", "12U"])
def test_structure_builds_at_cds_envelope(s):
    st = CubeSatStructure(s)
    spec = size(s)
    assert st.envelope == (spec.width_x, spec.width_y, spec.height)
    st.show_dag() if hasattr(st, "show_dag") else st.to_dag()


def test_structure_longer_than_cds_raises():
    with pytest.raises(ValueError):
        CubeSatStructure("3U", height=350.0)


# ---------------------------------------------------------------- fit checks
def _sat():
    """A balanced 3U: structure, a two-board stack at the bottom and a
    payload block high up (keeps the CG within the CDS 7 cm)."""
    sat = CubeSat("3U", structure=CubeSatStructure("3U", mass_kg=0.3))
    eps = PC104Board(top_height=10, label="EPS")
    eps.mass_kg = 0.3
    sat.stack([eps, StackModule(height=17.2, mass_kg=0.18)])
    sat.mount(BoxModule(60, 60, 40, mass_kg=0.5), at=(0, 0, 250), name="payload")
    return sat


def test_nominal_3u_passes():
    sat = _sat()
    for face in ("px", "nx"):
        sat.mount(FacePanel(326.5, 83.0, 1.6, mass_kg=0.15), face=face)
    r = sat.fit_report()
    assert r.data["passed"], r.issues
    assert r.data["mass_budget"]["total_kg"] == pytest.approx(1.58)


def test_over_mass_fails():
    sat = _sat()
    sat.mount(BoxModule(40, 40, 40, mass_kg=6.0), at=(0, 0, 150))
    assert "space.cds.mass" in codes(sat.fit_report())


def test_protrusion_over_6_5_mm_fails():
    """A 9 mm body panel sits 1.5 mm below the rail plane: 7.5 mm out."""
    sat = _sat()
    sat.mount(FacePanel(326.5, 83.0, 9.0, mass_kg=0.05), face="px")
    assert "space.cds.protrusion" in codes(sat.fit_report())


def test_short_body_panel_needs_a_frame_behind_it():
    sat = _sat()
    with pytest.raises(ValueError, match="no end frame"):
        sat.mount(FacePanel(100, 50, 2.0), face="px")


def test_panel_wider_than_the_rail_gap_raises():
    sat = _sat()
    with pytest.raises(ValueError, match="between the rails"):
        sat.mount(FacePanel(326.5, 90.0, 2.0), face="py")


def test_stack_taller_than_the_frame_fails():
    sat = CubeSat("1U")
    sat.stack([StackModule(height=35.0, mass_kg=0.1) for _ in range(3)])
    assert "space.stack_height" in codes(sat.fit_report())


def test_module_taller_than_one_standoff_stacks():
    """A 51.2 mm module (a reaction wheel set) is spanned by chained standoffs."""
    sat = CubeSat("3U")
    st = sat.stack([StackModule(height=51.2, mass_kg=0.665), PC104Board(label="top")])
    assert st.levels[1].z_bottom >= 51.2
    assert "space.stack_height" not in codes(sat.fit_report())


def test_cg_off_centre_fails():
    sat = CubeSat("3U", structure=CubeSatStructure("3U", mass_kg=0.3))
    sat.stack([StackModule(height=40.0, mass_kg=1.5)])
    assert "space.cds.cg" in codes(sat.fit_report())


def test_unknown_mass_is_a_warning_not_an_error():
    sat = CubeSat("1U")
    sat.stack([PC104Board(label="no mass")])
    r = fit_report(sat, attach=False)
    assert r.data["passed"]
    assert any(i["code"] == "space.mass_unknown" for i in r.issues)


# ------------------------------------------------------------------ deployer
def test_3u_loads_into_a_3u_slot():
    sat = _sat()
    pod = CubeSatDeployer(outer=(130.0, 130.0, 414.0), slot_size="3U")
    a = Assembly()
    a.ground(pod, at=(0, 0, 0))
    a.connect(sat.interface("rails"), pod.interface("slot_0"))
    assert fit_report(sat, deployer=pod, attach=False).data["passed"]


def test_3u_does_not_load_into_a_6u_slot():
    sat = _sat()
    pod = CubeSatDeployer(
        outer=(272.0, 156.7, 432.4), slot_size="6U", slot_length=366.0
    )
    a = Assembly()
    a.ground(pod, at=(0, 0, 0))
    with pytest.raises(Exception, match="footprint"):
        a.connect(sat.interface("rails"), pod.interface("slot_0"))


def test_deployer_too_small_raises():
    with pytest.raises(ValueError):
        CubeSatDeployer(outer=(130.0, 130.0, 300.0), slot_size="3U")


def test_cutaway_keeps_the_slots():
    pod = CubeSatDeployer(
        outer=(272.0, 273.0, 434.4), slot_length=366.0, grid=(2, 2), cutaway=True
    )
    assert len(pod.slots) == 4


def test_hub_example_runs(monkeypatch):
    """The Hub example ([tool.cadbuildr.library].example) builds and passes."""
    import pathlib
    import runpy

    import cadbuildr.foundation

    shown = []
    monkeypatch.setattr(
        cadbuildr.foundation, "show", lambda obj, *a, **k: shown.append(obj)
    )
    ns = runpy.run_path(
        str(pathlib.Path(__file__).parents[1] / "examples" / "generic_3u.py")
    )
    assert shown and ns["report"].data["passed"]


def test_vendor_3u_example_passes_and_bills(monkeypatch):
    """examples/cubesat_3u.py (needs the `examples` extra): the vendor-built
    3U passes every check in the QuadPack and every BOM line links its page."""
    for mod in ("endurosat", "gomspace", "isispace"):
        pytest.importorskip(f"cadbuildr.vendors.{mod}")
    import pathlib
    import runpy

    ns = runpy.run_path(
        str(pathlib.Path(__file__).parents[1] / "examples" / "cubesat_3u.py"),
        run_name="example",
    )
    mission, sat, pod, report = ns["build"]()
    assert report.data["passed"], report.issues
    assert report.data["mass_budget"]["unknown_mass"] == []
    rows = sat.bom_rows()
    assert len(rows) == 11
    assert all(r["vendors"][0]["url"].startswith("https://") for r in rows)
    assert "| ISISPACE VHF/UHF Antenna for 1U-3U |" in ns["bom_table"](sat)

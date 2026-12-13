"""The shipped examples meet the CADbuildr design bar: design score at least
0.70 with no blocker, and no assembly lint error. Skipped when the optional
design graders are not installed."""

import pathlib
import runpy

import pytest

EXAMPLES = pathlib.Path(__file__).parents[1] / "examples"


def _shown(monkeypatch, name):
    import cadbuildr.foundation

    shown = []
    monkeypatch.setattr(
        cadbuildr.foundation, "show", lambda obj, *a, **k: shown.append(obj)
    )
    runpy.run_path(str(EXAMPLES / name), run_name="__main__")
    return shown[-1]


@pytest.mark.parametrize("name", ["generic_3u.py", "cubesat_3u.py"])
def test_example_meets_the_design_bar(monkeypatch, name):
    pytest.importorskip("castiron")
    rubrics = pytest.importorskip("cadbuildr.design_rubrics")
    structure = pytest.importorskip("cadbuildr.motion.structure")
    if name == "cubesat_3u.py":
        for mod in ("endurosat", "gomspace", "isispace"):
            pytest.importorskip(f"cadbuildr.vendors.{mod}")
    top = _shown(monkeypatch, name)

    errors = [f for f in structure.lint_assembly(top) if f.severity == "error"]
    assert not errors, errors

    plan = rubrics.compose_spec(
        rubrics.load_library(),
        {"context": {"level": "standard"}, "pass": 0.7, "judged": "off"},
    )
    report = rubrics.evaluate(plan, rubrics.DesignEvidence.from_foundation(top))
    assert not report.blockers, report.to_text()
    assert report.score >= 0.70, report.to_text()

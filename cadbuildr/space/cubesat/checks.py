"""CDS fit checks for a :class:`~cadbuildr.space.cubesat.CubeSat`.

Each check returns ``(data, issues)``: numbers for a table and foundation
check issues (``severity``: ``error`` breaks the standard, ``warning`` is a
gap in the data). :func:`fit_report` runs them all into one foundation
``Report``.

* :func:`rail_clearance`: every item stays inside the rail envelope plus
  the CDS 6.5 mm protrusion zone on the long faces and +Z; PC/104 boards
  stay clear of the rail walls.
* :func:`stack_height`: every PC/104 stack fits between the end frames.
* :func:`mass_budget`: catalogue masses add up to at most the CDS maximum
  for the size (unknown masses are listed, not guessed).
* :func:`centre_of_gravity`: mass-weighted centre of the item boxes within
  the CDS limits (each item's mass at its box centre: an estimate, flagged).
* :func:`deployer_fit`: the satellite's envelope with its protrusions fits
  the protrusion allowance of the deployer it is loaded into.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from cadbuildr.foundation.checks import Report, issue

from . import cds

__all__ = [
    "centre_of_gravity",
    "deployer_fit",
    "fit_report",
    "mass_budget",
    "rail_clearance",
    "stack_height",
]

Result = Tuple[Dict[str, Any], List[Dict[str, Any]]]
EPS = 1e-6


def rail_clearance(sat: Any) -> Result:
    W, D, H = sat.structure.envelope
    lim = cds.PROTRUSION_MAX
    worst = {"side_protrusion_mm": 0.0, "pz_protrusion_mm": 0.0}
    issues: List[Dict[str, Any]] = []
    for p in sat.placed:
        if p.role == "structure":
            continue
        bb = p.box()
        if bb is None:
            issues.append(
                issue(
                    "warning",
                    "space.unbounded",
                    f"{p.name}: no geometry to check",
                    [p.name],
                )
            )
            continue
        lo, hi = bb
        side = max(hi[0] - W / 2, -W / 2 - lo[0], hi[1] - D / 2, -D / 2 - lo[1])
        pz = hi[2] - H
        worst["side_protrusion_mm"] = max(worst["side_protrusion_mm"], round(side, 3))
        worst["pz_protrusion_mm"] = max(worst["pz_protrusion_mm"], round(pz, 3))
        if side > lim + EPS:
            issues.append(
                issue(
                    "error",
                    "space.cds.protrusion",
                    f"{p.name} sticks out {side:.2f} mm beyond the rail plane "
                    f"(CDS 2.2.3 allows {lim} mm)",
                    [p.name],
                    fix="move it inwards or use a thinner part",
                )
            )
        if pz > lim + EPS:
            issues.append(
                issue(
                    "error",
                    "space.cds.protrusion_z",
                    f"{p.name} sticks out {pz:.2f} mm beyond the +Z rail ends "
                    f"(CDS 2.2.3 allows {lim} mm)",
                    [p.name],
                )
            )
        if lo[2] < -EPS:
            issues.append(
                issue(
                    "error",
                    "space.cds.minus_z",
                    f"{p.name} reaches {(-lo[2]):.2f} mm below the -Z rail ends "
                    "(only the CDS tuna can may)",
                    [p.name],
                )
            )
    # PC/104 boards against the rail walls
    from cadbuildr.electronics.pc104 import BOARD

    ix, iy = sat.structure.inner_half
    clear = min(ix - BOARD.width_x / 2, iy - BOARD.length_y / 2)
    worst["board_to_rail_wall_mm"] = round(clear, 3)
    for st, _ in sat.stacks:
        if clear < 0:
            issues.append(
                issue(
                    "error",
                    "space.board_in_rail",
                    f"PC/104 boards overlap the rail walls by {-clear:.2f} mm",
                    [lv.name for lv in st.levels],
                )
            )
    return worst, issues


def stack_height(sat: Any) -> Result:
    z0, z1 = sat.structure.stack_zone
    data: Dict[str, Any] = {"available_mm": round(z1 - z0, 2), "stacks": []}
    issues: List[Dict[str, Any]] = []
    for i, (st, base) in enumerate(sat.stacks):
        top = base + st.height
        data["stacks"].append(
            {
                "boards": [lv.name for lv in st.levels],
                "height_mm": round(st.height, 2),
                "margin_mm": round(z1 - top, 2),
            }
        )
        if top > z1 + EPS:
            issues.append(
                issue(
                    "error",
                    "space.stack_height",
                    f"stack {i} is {st.height:.1f} mm tall and ends {top - z1:.1f} mm "
                    f"past the +Z end frame (room: {z1 - z0:.1f} mm)",
                    [lv.name for lv in st.levels],
                    fix="drop a board, or use a longer structure",
                )
            )
        for lo, hi in zip(st.levels, st.levels[1:]):
            gap = hi.z_bottom - lo.z_top
            if gap < -EPS:
                issues.append(
                    issue(
                        "error",
                        "space.stack_collision",
                        f"{lo.name} ({lo.z_top - lo.z_bottom:.1f} mm tall) reaches "
                        f"{-gap:.1f} mm into {hi.name}: raise its pitch",
                        [lo.name, hi.name],
                    )
                )
    return data, issues


def mass_budget(sat: Any, margin: float = 0.0) -> Result:
    s = sat.spec
    known, unknown = 0.0, []
    rows = []
    for p in sat.items():
        if p.mass_kg is None:
            unknown.append(p.name)
        else:
            known += p.mass_kg
            rows.append({"item": p.name, "mass_kg": round(p.mass_kg, 4)})
    limit = s.mass_max_kg * (1.0 - margin)
    data = {
        "total_kg": round(known, 4),
        "limit_kg": s.mass_max_kg,
        "margin_kg": round(limit - known, 4),
        "items": rows,
        "unknown_mass": unknown,
    }
    issues: List[Dict[str, Any]] = []
    if known > limit + EPS:
        issues.append(
            issue(
                "error",
                "space.cds.mass",
                f"{known:.3f} kg is over the {s.id} limit of {s.mass_max_kg} kg"
                + (f" minus a {margin:.0%} margin" if margin else ""),
            )
        )
    if unknown:
        issues.append(
            issue(
                "warning",
                "space.mass_unknown",
                f"no published mass for {len(unknown)} item(s): {', '.join(unknown)}",
                unknown,
            )
        )
    return data, issues


def centre_of_gravity(sat: Any) -> Result:
    s = sat.spec
    total, moment = 0.0, np.zeros(3)
    for p in sat.items():
        if p.mass_kg is None:
            continue
        bb = p.box()
        if bb is None:
            continue
        centre = (bb[0] + bb[1]) / 2
        total += p.mass_kg
        moment += p.mass_kg * centre
    if total <= 0:
        return {"cg_mm": None}, [
            issue("warning", "space.cg_unknown", "no item with a mass: no CG")
        ]
    cg = moment / total
    geo = np.array([0.0, 0.0, sat.structure.envelope[2] / 2])
    off = cg - geo
    data = {
        "cg_mm": [round(v, 1) for v in cg],
        "offset_mm": [round(v, 1) for v in off],
        "limit_mm": list(s.cg_max),
        "method": "mass of each item at its bounding-box centre (estimate)",
    }
    issues = []
    for axis, o, lim in zip("XYZ", off, s.cg_max):
        if abs(o) > lim + EPS:
            issues.append(
                issue(
                    "error",
                    "space.cds.cg",
                    f"CG is {o:+.1f} mm off centre in {axis} (CDS limit {lim} mm)",
                )
            )
    return data, issues


def deployer_fit(sat: Any, deployer: Any) -> Result:
    """The satellite's side protrusions against the deployer's allowance
    and its length against the slot (the mate rule checks footprint/style)."""
    data, _ = rail_clearance(sat)
    allow = float(getattr(deployer, "protrusion", cds.PROTRUSION_MAX))
    issues = []
    if data["side_protrusion_mm"] > allow + EPS:
        issues.append(
            issue(
                "error",
                "space.deployer.protrusion",
                f"side protrusion {data['side_protrusion_mm']} mm is over the "
                f"{getattr(deployer, 'label', 'deployer')} allowance ({allow} mm)",
            )
        )
    lengths = [sl.length for sl in getattr(deployer, "slots", [])]
    need = sat.structure.envelope[2] + max(0.0, data["pz_protrusion_mm"])
    if lengths and max(lengths) + EPS < need:
        issues.append(
            issue(
                "error",
                "space.deployer.length",
                f"needs {need:.1f} mm of slot, the longest slot is {max(lengths)} mm",
            )
        )
    return {"allowance_mm": allow, "needs_length_mm": round(need, 2), **data}, issues


def fit_report(
    sat: Any,
    *,
    deployer: Any = None,
    attach: bool = True,
    mass_margin: float = 0.0,
) -> Report:
    """All checks in one ``Report`` (``data`` keyed by check)."""
    report = Report(title=f"{sat.spec.id} CubeSat fit (CDS Rev 14.1)")
    checks = {
        "rail_clearance": rail_clearance(sat),
        "stack_height": stack_height(sat),
        "mass_budget": mass_budget(sat, mass_margin),
        "centre_of_gravity": centre_of_gravity(sat),
    }
    if deployer is not None:
        checks["deployer_fit"] = deployer_fit(sat, deployer)
    for key, (data, issues) in checks.items():
        report.data[key] = data
        report.issues.extend(issues)
    report.data["passed"] = not any(i["severity"] == "error" for i in report.issues)
    if attach:
        report.attach(sat)
    return report

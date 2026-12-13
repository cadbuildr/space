"""Regenerate the Hub showcase files under ``showcase/`` (listed in
``[tool.cadbuildr.hub]`` of pyproject.toml).

    python examples/make_showcase.py

Writes the CDS fit report and the mass budget of the generic 3U
(``examples/generic_3u.py``), and the bill of materials of the vendor-built
3U (``examples/cubesat_3u.py``, needs the ``examples`` extra). The renders in
``showcase/renders/`` are Prototype viewer captures and are not regenerated
here.
"""

from __future__ import annotations

import csv
import pathlib
import runpy

import cadbuildr.foundation

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "showcase"


def _run(name: str, **kw):
    cadbuildr.foundation.show = lambda *a, **k: None  # build only
    return runpy.run_path(str(HERE / name), **kw)


def fit_report_md(data: dict) -> str:
    rc, sh = data["rail_clearance"], data["stack_height"]
    mb, cg, dep = data["mass_budget"], data["centre_of_gravity"], data["deployer_fit"]
    ok = lambda b: "pass" if b else "FAIL"  # noqa: E731
    lines = [
        "# Generic 3U: CDS fit report",
        "",
        f"Overall: **{ok(data['passed'])}** against the CubeSat Design Specification"
        " (CDS rev. 14.1), checked by `sat.fit_report(deployer=pod)`.",
        "",
        "| Check | Value | Limit | Result |",
        "|---|---|---|---|",
        f"| Side protrusion past the rail plane | {rc['side_protrusion_mm']} mm "
        f"| {dep['allowance_mm']} mm | {ok(rc['side_protrusion_mm'] <= dep['allowance_mm'])} |",
        f"| +Z protrusion | {rc['pz_protrusion_mm']} mm | {dep['allowance_mm']} mm "
        f"| {ok(rc['pz_protrusion_mm'] <= dep['allowance_mm'])} |",
        f"| Board edge to rail wall | {rc['board_to_rail_wall_mm']} mm | > 0 mm "
        f"| {ok(rc['board_to_rail_wall_mm'] > 0)} |",
    ]
    for st in sh["stacks"]:
        lines.append(
            f"| PC/104 stack height ({len(st['boards'])} levels) | {st['height_mm']} mm "
            f"| {sh['available_mm']} mm | {ok(st['margin_mm'] >= 0)} |"
        )
    lines += [
        f"| Mass | {mb['total_kg']} kg | {mb['limit_kg']} kg | {ok(mb['margin_kg'] >= 0)} |",
    ]
    for axis, off, lim in zip("XYZ", cg["offset_mm"], cg["limit_mm"]):
        lines.append(
            f"| Centre of gravity, {axis} offset | {off} mm | ±{lim} mm "
            f"| {ok(abs(off) <= lim)} |"
        )
    lines += [
        f"| Deployer slot length | {dep['needs_length_mm']} mm needed | 3U slot | pass |",
        "",
        f"Centre of gravity method: {cg['method']}.",
        "",
        "Stack, bottom-up: " + ", ".join(sh["stacks"][0]["boards"]) + ".",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    data = _run("generic_3u.py")["report"].data
    (OUT / "fit_report.md").write_text(fit_report_md(data))
    with open(OUT / "mass_budget.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "mass (kg)"])
        for it in data["mass_budget"]["items"]:
            w.writerow([it["item"], it["mass_kg"]])
        w.writerow(["total", data["mass_budget"]["total_kg"]])
        w.writerow(["CDS limit (3U)", data["mass_budget"]["limit_kg"]])

    ns = _run("cubesat_3u.py", run_name="example")
    _, sat, _, _ = ns["build"]()
    # one row per part number: repeated parts are grouped with a quantity
    rows: dict = {}
    for p in sat.items():
        hook = getattr(p.item, "__bom__", None)
        if not callable(hook):
            continue
        row = hook()
        v = row["vendors"][0]
        mass = row.get("mass_kg") if row.get("mass_kg") is not None else p.mass_kg
        key = (v["vendor"], row["part_number"])
        if key in rows:
            rows[key]["qty"] += 1
        else:
            rows[key] = {"qty": 1, "part": row["designation"], "vendor": v["vendor"],
                         "pn": row["part_number"], "mass": mass, "url": v["url"]}  # fmt: skip
    with open(OUT / "vendor_3u_bom.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["qty", "part", "vendor", "part number", "unit mass (kg)", "mass (kg)", "link"])
        for r in rows.values():
            total = round(r["mass"] * r["qty"], 4) if r["mass"] is not None else None
            label = f"{r['qty']}× {r['part']}" if r["qty"] > 1 else r["part"]
            w.writerow([r["qty"], label, r["vendor"], r["pn"], r["mass"], total, r["url"]])
    print("wrote", *sorted(x.name for x in OUT.iterdir()))


if __name__ == "__main__":
    main()

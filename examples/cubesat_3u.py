"""A 3U CubeSat from catalogued parts, checked against the CDS and loaded
into a deployer.

"Design a 3U CubeSat with an EnduroSat EPS, a GomSpace radio and an ISIS
deployer":

* EnduroSat 3U structure, EnduroSat EPS I Plus and four EnduroSat 3U body
  solar panels;
* a PC/104 stack on four M3 tie rods, bottom-up: GomSpace NanoTorque
  GST-600 magnetorquer board, EnduroSat EPS I Plus, GomSpace NanoPower BPX
  battery, NanoMind A3200 OBC and NanoCom AX100 UHF radio modules on two
  carrier boards (M2 standoffs), and a payload allocation in the top unit;
* the four body panels screwed to the end frames, the ISISPACE VHF/UHF
  deployable antenna screwed to the +Z frame;
* loaded into slot 0 of an ISISPACE QuadPack (4 x 3UXL, door open).

Run it: the viewer shows the QuadPack with the satellite in slot 0, the fit
report is attached to the satellite (rail clearance, stack height, mass
budget, centre of gravity, deployer fit) and the BOM prints with the vendor
product links.
"""

from cadbuildr.foundation import Assembly, StringParameter, show
from cadbuildr.stdlib.catalogs import from_sku

import cadbuildr.vendors.endurosat  # noqa: F401 - registers the catalogs
import cadbuildr.vendors.gomspace  # noqa: F401
import cadbuildr.vendors.isispace  # noqa: F401
from cadbuildr.space.cubesat import CubeSat, PC104Board, StackModule

#: Design allocations for our own parts (no vendor data): a bare carrier
#: PCB and the payload volume in the top unit.
CARRIER_MASS_KG = 0.05
PAYLOAD_MASS_KG = 0.9


def carrier(label: str, pn: str, module) -> PC104Board:
    """A carrier board with a daughter module on M2 standoffs, clear of
    the header strip (+Y)."""
    board = PC104Board(top_height=0.0, label=label, pn=pn, carry=[(module, (0.0, -8.0))])
    board.mass_kg = CARRIER_MASS_KG
    return board


def build():
    sat = CubeSat("3U", structure=from_sku("endurosat:STRUCTURE-3U"), mission="EXAMPLE")

    # PC/104 stack, bottom-up, on four M3 tie rods
    sat.stack(
        [
            from_sku("gomspace:NANOTORQUE-GST-600-MK2"),
            from_sku("endurosat:EPS-I-PLUS"),
            from_sku("gomspace:NANOPOWER-BPX"),
            carrier("OBC carrier", "SPC-1102", from_sku("gomspace:NANOMIND-A3200")),
            carrier("radio carrier", "SPC-1103", from_sku("gomspace:NANOCOM-AX100")),
            StackModule(
                height=140.0, label="payload", mass_kg=PAYLOAD_MASS_KG, pn="SPC-1303"
            ),
        ]
    )

    # body solar panels on the four long faces, screwed to both end frames
    for face in ("px", "nx", "py", "ny"):
        sat.mount(from_sku("endurosat:SOLAR-PANEL-3U"), face=face, name=f"solar {face}")

    # deployable VHF/UHF antenna on the +Z end frame (between the rail ends)
    sat.mount(from_sku("isispace:VHF-UHF-ANTENNA-1U-3U"), face="pz")

    # load into the QuadPack: rails -> slot 0 (the mate rule checks style,
    # footprint and length)
    pod = from_sku("isispace:QUADPACK-12UXL", cutaway=True)  # door open, front wall off
    mission = Assembly()
    mission.name = StringParameter(value="SPC-0000 LAUNCH CONFIGURATION, EXAMPLE 3U")
    mission.ground(pod, at=(0.0, 0.0, 0.0))
    mission.connect(sat.interface("rails"), pod.interface("slot_3"))  # the front slot of the 2 x 2 grid

    report = sat.fit_report(deployer=pod)
    return mission, sat, pod, report


def bom_table(sat) -> str:
    """Markdown BOM: one line per catalogued item, with the vendor link and
    the mass the budget used (``<=`` marks a vendor's "< N g" upper bound)."""
    lines = ["| part | part number | mass (kg) | link |", "|---|---|---|---|"]
    for p in sat.items():
        hook = getattr(p.item, "__bom__", None)
        if not callable(hook):
            continue
        row = hook()
        v = row["vendors"][0]
        mass = (
            p.mass_kg
            if row.get("mass_kg") is None and p.mass_kg is not None
            else row.get("mass_kg")
        )
        upper = "<= " if row.get("mass_kg") is None and mass is not None else ""
        lines.append(
            f"| {row['designation']} | {row['part_number']} | {upper}{mass} | {v['url']} |"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    mission, sat, pod, report = build()
    print("fit report passed:", report.data["passed"])
    for i in report.issues:
        print(f"  {i['severity']}: {i['message']}")
    print(
        "mass:",
        report.data["mass_budget"]["total_kg"],
        "kg of",
        report.data["mass_budget"]["limit_kg"],
    )
    print(bom_table(sat))
    show(mission)

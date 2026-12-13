"""A generic 3U CubeSat from the standard alone (no vendor catalog).

CDS structure (rails, end frames, M3 screws); a PC/104 stack on four M3
tie rods: EPS board, battery module, OBC and radio daughter modules on
carrier boards, an ADCS board and a payload allocation; four body solar
panels screwed to the end frames; a UHF antenna on the +Z frame; loaded
into a generic 3U deployer (door open). Every mass is a design
allocation. ``cubesat_3u.py`` builds the same from vendor parts.
"""

from cadbuildr.foundation import Assembly, StringParameter, show

from cadbuildr.space.cubesat import (
    BoxModule,
    CubeSat,
    CubeSatDeployer,
    CubeSatStructure,
    FacePanel,
    PC104Board,
    StackModule,
    face_panel_size,
)


def board(label: str, top: float, mass: float, pn: str, **kw) -> PC104Board:
    b = PC104Board(top_height=top, label=label, pn=pn, **kw)
    b.mass_kg = mass  # design allocation
    return b


sat = CubeSat("3U", structure=CubeSatStructure("3U", mass_kg=0.3), mission="GENERIC")
obc = BoxModule(65.0, 40.0, 7.0, label="OBC", mass_kg=0.03, pn="SPC-1401")
radio = BoxModule(65.0, 40.0, 6.5, label="UHF radio", mass_kg=0.03, pn="SPC-1402")
sat.stack(
    [
        board("EPS", 11.0, 0.15, "SPC-1101"),
        StackModule(height=24.0, label="battery", mass_kg=0.35, pn="SPC-1301", cells=3),
        board("OBC carrier", 0.0, 0.05, "SPC-1102", carry=[(obc, (0.0, -8.0))]),
        board("radio carrier", 0.0, 0.05, "SPC-1103", carry=[(radio, (0.0, -8.0))]),
        StackModule(height=20.0, label="ADCS", mass_kg=0.25, pn="SPC-1302"),
        StackModule(
            height=150.0,
            label="payload",
            mass_kg=0.9,
            pn="SPC-1303",
            aperture=50.0,
            barrel_height=32.0,
        ),  # camera payload
    ]
)
length, width = face_panel_size("3U")
for face in ("px", "nx", "py", "ny"):
    p = FacePanel(
        length,
        width,
        1.6,
        mass_kg=0.15,
        style="cells",
        label="body solar panel",
        pn="SPC-1501",
    )
    sat.mount(p, face=face, name=f"solar {face}")
ant = FacePanel(
    98.0,
    98.0,
    7.0,
    notch=9.0,
    style="antenna",
    label="UHF antenna",
    mass_kg=0.09,
    pn="SPC-1502",
    aperture=54.0,
)  # the camera looks out through it
sat.mount(ant, face="pz")

pod = CubeSatDeployer(
    outer=(130.0, 130.0, 414.0), slot_size="3U", cutaway=True, door_open=105.0
)  # door swung open for the view
launch = Assembly()
launch.name = StringParameter(value="SPC-0000 LAUNCH CONFIGURATION, GENERIC 3U")
launch.ground(pod, at=(0.0, 0.0, 0.0))
launch.connect(sat.interface("rails"), pod.interface("slot_0"))
report = sat.fit_report(deployer=pod)
print("passed:", report.data["passed"], [i["message"] for i in report.issues])
show(launch)

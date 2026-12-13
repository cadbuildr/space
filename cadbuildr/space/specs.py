"""Space spec vocabulary for vendor catalogs (:mod:`cadbuildr.stdlib.catalogs`).

The stdlib catalog framework only accepts spec keys listed in
``SPEC_FIELDS``. The keys space vendors publish (battery energy, radio band
and power, CubeSat size...) are domain vocabulary, so this domain library
owns them: importing :mod:`cadbuildr.space` registers them once, and every
space vendor catalog uses the same keys, which makes ``select`` work across
vendors::

    select("band==UHF", "mass_kg<=0.2")
    select("battery_capacity_wh>=40", vendor="isispace")

Keys already in stdlib (``mass_kg``, ``voltage_v``, ``rated_power_w``,
``bus``) keep their stdlib meaning; ``rated_power_w`` is an EPS's rated
output power.
"""

from __future__ import annotations

from typing import Dict, Tuple

from cadbuildr.stdlib.catalogs.core import SPEC_FIELDS, SpecField

__all__ = ["BANDS", "FORM_FACTORS", "SPACE_SPEC_FIELDS", "register"]

#: Canonical radio bands (``band`` spec, a list: a VHF/UHF antenna is both).
BANDS: Tuple[str, ...] = ("VHF", "UHF", "L", "S", "C", "X", "Ku", "K", "Ka")
#: Canonical form factors (``form_factor`` spec).
FORM_FACTORS: Tuple[str, ...] = (
    "PC/104",
    "module",
    "panel",
    "patch",
    "structure",
    "deployer",
    "cell",
)

SPACE_SPEC_FIELDS: Dict[str, SpecField] = {
    f.key: f
    for f in (
        SpecField("form_factor", "", "text", "mechanical form factor", FORM_FACTORS),
        SpecField(
            "cubesat_u", "U", "number", "CubeSat size the part is made for, in U"
        ),
        SpecField("width_mm", "mm", "number", "overall width, along X"),
        SpecField("depth_mm", "mm", "number", "overall depth, along Y (front to back)"),
        SpecField("height_mm", "mm", "number", "overall height / thickness, along Z"),
        SpecField("battery_capacity_wh", "Wh", "number", "battery energy"),
        SpecField(
            "power_consumption_w", "W", "number", "typical / nominal consumption"
        ),
        SpecField("band", "", "list", "radio bands, e.g. ['UHF']", BANDS),
        SpecField("frequency_min_mhz", "MHz", "number", "lowest operating frequency"),
        SpecField("frequency_max_mhz", "MHz", "number", "highest operating frequency"),
        SpecField("tx_power_w", "W", "number", "RF output power"),
        SpecField("data_rate_kbps", "kbit/s", "number", "highest data rate"),
        SpecField("temp_min_c", "°C", "number", "lowest operating temperature"),
        SpecField("temp_max_c", "°C", "number", "highest operating temperature"),
        SpecField("payload_mass_max_kg", "kg", "number", "deployer: heaviest payload"),
        SpecField("efficiency_pct", "%", "number", "solar cell: BOL efficiency (AM0)"),
        SpecField("area_cm2", "cm²", "number", "solar cell: active / cell area"),
        SpecField("voc_v", "V", "number", "solar cell: BOL open-circuit voltage"),
        SpecField("isc_a", "A", "number", "solar cell: BOL short-circuit current"),
        SpecField("vmp_v", "V", "number", "solar cell: BOL max-power voltage"),
        SpecField("imp_a", "A", "number", "solar cell: BOL max-power current"),
    )
}


def register() -> None:
    """Add the space keys to the stdlib vocabulary (idempotent)."""
    for key, field in SPACE_SPEC_FIELDS.items():
        have = SPEC_FIELDS.get(key)
        if have is not None and have != field:
            raise RuntimeError(
                f"spec {key!r} is already defined differently in stdlib: {have}"
            )
        SPEC_FIELDS[key] = field


register()

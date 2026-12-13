"""Moved to :mod:`cadbuildr.electronics.pc104` in cadbuildr-space 0.2.0
(cadbuildr-electronics 0.5.0). This shim goes in 0.3.0."""

import warnings

from cadbuildr.electronics.pc104 import *  # noqa: F401,F403
from cadbuildr.electronics.pc104 import __all__  # noqa: F401

warnings.warn(
    "cadbuildr.space.pc104 moved to cadbuildr.electronics.pc104; the old path goes in 0.3.0",
    DeprecationWarning,
    stacklevel=2,
)

"""Private since cadbuildr-space 0.2.0 (fasteners now come from
cadbuildr-stdlib directly). This shim goes in 0.3.0."""

import warnings

from .cubesat._hardware import *  # noqa: F401,F403
from .cubesat._hardware import __all__  # noqa: F401

warnings.warn(
    "cadbuildr.space.hardware is private since 0.2.0; use cadbuildr.stdlib fasteners",
    DeprecationWarning,
    stacklevel=2,
)

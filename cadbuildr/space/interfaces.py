"""Moved to :mod:`cadbuildr.space.cubesat.interfaces` in cadbuildr-space 0.2.0.
This shim goes in 0.3.0."""

import warnings

from .cubesat.interfaces import *  # noqa: F401,F403
from .cubesat.interfaces import __all__  # noqa: F401

warnings.warn(
    "cadbuildr.space.interfaces moved to cadbuildr.space.cubesat.interfaces; the old path goes in 0.3.0",
    DeprecationWarning,
    stacklevel=2,
)

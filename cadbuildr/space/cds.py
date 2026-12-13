"""Moved to :mod:`cadbuildr.space.cubesat.cds` in cadbuildr-space 0.2.0.
This shim goes in 0.3.0."""

import warnings

from .cubesat.cds import *  # noqa: F401,F403
from .cubesat.cds import __all__  # noqa: F401

warnings.warn(
    "cadbuildr.space.cds moved to cadbuildr.space.cubesat.cds; the old path goes in 0.3.0",
    DeprecationWarning,
    stacklevel=2,
)

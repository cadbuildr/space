"""Moved to :mod:`cadbuildr.space.cubesat.checks` in cadbuildr-space 0.2.0.
This shim goes in 0.3.0."""

import warnings

from .cubesat.checks import *  # noqa: F401,F403
from .cubesat.checks import __all__  # noqa: F401

warnings.warn(
    "cadbuildr.space.checks moved to cadbuildr.space.cubesat.checks; the old path goes in 0.3.0",
    DeprecationWarning,
    stacklevel=2,
)

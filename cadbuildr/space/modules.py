"""Moved to :mod:`cadbuildr.space.cubesat.modules` in cadbuildr-space 0.2.0.
This shim goes in 0.3.0."""

import warnings

from .cubesat.modules import *  # noqa: F401,F403
from .cubesat.modules import __all__  # noqa: F401

warnings.warn(
    "cadbuildr.space.modules moved to cadbuildr.space.cubesat.modules; the old path goes in 0.3.0",
    DeprecationWarning,
    stacklevel=2,
)

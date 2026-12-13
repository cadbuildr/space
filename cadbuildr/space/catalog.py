"""Moved to :mod:`cadbuildr.space.cubesat.catalog` in cadbuildr-space 0.2.0.
This shim goes in 0.3.0."""

import warnings

from .cubesat.catalog import *  # noqa: F401,F403
from .cubesat.catalog import __all__  # noqa: F401

warnings.warn(
    "cadbuildr.space.catalog moved to cadbuildr.space.cubesat.catalog; the old path goes in 0.3.0",
    DeprecationWarning,
    stacklevel=2,
)

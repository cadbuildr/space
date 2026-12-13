"""Moved to :mod:`cadbuildr.space.cubesat.structure` in cadbuildr-space 0.2.0.
This shim goes in 0.3.0."""

import warnings

from .cubesat.structure import *  # noqa: F401,F403
from .cubesat.structure import __all__  # noqa: F401

warnings.warn(
    "cadbuildr.space.structure moved to cadbuildr.space.cubesat.structure; the old path goes in 0.3.0",
    DeprecationWarning,
    stacklevel=2,
)

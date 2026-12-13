"""``part`` / ``assembly`` with explicit library ids ``space:<ClassName>``.

The id is the same in an installed wheel (where the ``cadbuildr.libraries``
entry point would derive it), a Bazel test tree and a web-archive load.
"""

from __future__ import annotations

from typing import Any

from cadbuildr.foundation.library import assembly as _assembly
from cadbuildr.foundation.library import part as _part

LIBRARY = "space"


def _scoped(decorator: Any) -> Any:
    def wrapper(_cls: Any = None, **kwargs: Any) -> Any:
        def apply(cls: Any) -> Any:
            kwargs.setdefault("id", f"{LIBRARY}:{cls.__name__}")
            return decorator(**kwargs)(cls)

        return apply(_cls) if _cls is not None else apply

    return wrapper


part = _scoped(_part)
assembly = _scoped(_assembly)

from __future__ import annotations

from typing import Any


def omit_none(payload: dict[str, Any]) -> dict[str, Any]:
    """Return a payload without fields whose value is ``None``."""
    return {key: value for key, value in payload.items() if value is not None}

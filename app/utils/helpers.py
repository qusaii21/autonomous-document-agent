"""
Small shared helpers that don't belong to any single module.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def to_json_safe(obj: Any) -> Any:
    """
    Recursively convert an object into something json.dumps can handle,
    falling back to str() for anything unrecognized (e.g. enums, Paths).
    """
    if isinstance(obj, dict):
        return {k: to_json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_json_safe(v) for v in obj]
    if isinstance(obj, Path):
        return str(obj)
    if hasattr(obj, "value") and not isinstance(obj, (str, int, float, bool)):
        return obj.value
    return obj


def pretty_json(obj: Any) -> str:
    """Return a nicely indented JSON string for logging/debugging."""
    return json.dumps(to_json_safe(obj), indent=2, default=str)

"""
Date Tool: small, independent helper for timestamp and filename generation.

Kept separate from generic utils so it reads clearly as one of the
agent's orchestrated "tools" rather than a grab-bag helper.
"""

from datetime import datetime, timezone


def now_utc() -> datetime:
    """Return the current UTC datetime."""
    return datetime.now(timezone.utc)


def timestamp_for_filename() -> str:
    """Return a filesystem-safe timestamp, e.g. 20260708_143012."""
    return now_utc().strftime("%Y%m%d_%H%M%S")


def human_readable_timestamp() -> str:
    """Return a human-friendly timestamp for display in documents/footers."""
    return now_utc().strftime("%B %d, %Y at %H:%M UTC")

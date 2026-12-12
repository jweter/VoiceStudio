"""Coarse warning tier for the full-render duration cap, for the Singing workspace.

Classifies the percentage from ``full_render_cap_usage_percent``
(services/singing_render_progress.py) so a UI can warn before generation
without duplicating the thresholds.
"""

from __future__ import annotations

import math

NEAR_LIMIT_PERCENT = 90.0
AT_LIMIT_PERCENT = 100.0


def full_render_cap_usage_status(usage_percent: object) -> str:
    """Return ``within_limit``, ``near_limit`` or ``at_limit`` for a usage percentage.

    A negative percentage counts as ``0.0``. NaN, infinite or non-numeric
    input returns ``within_limit`` as the safe default. Never raises.
    """
    try:
        value = float(usage_percent)
    except (TypeError, ValueError, OverflowError):
        return "within_limit"
    if not math.isfinite(value):
        return "within_limit"
    value = max(value, 0.0)
    if value >= AT_LIMIT_PERCENT:
        return "at_limit"
    if value >= NEAR_LIMIT_PERCENT:
        return "near_limit"
    return "within_limit"

"""UTC time parsing and propagation time grids."""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import List


def parse_utc(iso_string: str) -> datetime:
    """Parse an ISO-8601 UTC timestamp; accepts trailing 'Z'."""
    s = iso_string.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt


def make_time_grid(
    start_time_utc: datetime,
    duration_hours: float,
    step_seconds: int,
) -> List[datetime]:
    """Inclusive start; steps of `step_seconds` until the span is covered."""
    if step_seconds <= 0:
        raise ValueError("step_seconds must be positive")
    if duration_hours < 0:
        raise ValueError("duration_hours must be non-negative")

    start = start_time_utc.astimezone(timezone.utc)
    total_seconds = duration_hours * 3600.0
    n_steps = int(math.floor(total_seconds / step_seconds)) + 1
    out: List[datetime] = []
    for i in range(n_steps):
        out.append(start + timedelta(seconds=i * step_seconds))
    return out

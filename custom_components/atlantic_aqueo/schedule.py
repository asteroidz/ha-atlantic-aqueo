"""Decode the heater's permitted time windows, independently of target modes."""

import json


def day_slots(raw):
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except (ValueError, RecursionError):
            return None
    if not isinstance(raw, list) or len(raw) > 96:
        return None
    slots = []
    for pair in raw:
        if (
            not isinstance(pair, list)
            or len(pair) != 2
            or not all(type(v) is int for v in pair)
        ):
            return None
        start, end = pair
        if start == end == 0:
            continue
        if not 0 <= start < end <= 1440:
            return None
        slots.append([start, end])
    merged = []
    for start, end in sorted(slots):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def schedule(caps):
    if 230 not in caps and not any(i in caps for i in range(245, 252)):
        return {}
    return {
        "schedule_mode": {"0": "continuous", "1": "custom", "2": "off_peak"}.get(
            str(caps.get(230)), "unknown"
        ),
        "weekly_slots": [day_slots(caps.get(i)) for i in range(245, 252)],
    }

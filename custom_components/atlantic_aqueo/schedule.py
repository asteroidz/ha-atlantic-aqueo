"""Decode the heater's permitted time windows, independently of target modes."""

import itertools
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


def editable(caps):
    """Only enable the protocol profile verified on the 200 L."""
    return all(
        str(caps.get(k)) == v
        for k, v in {230: "1", 244: "3", 307: "480", 330: "15", 332: "15"}.items()
    )


def encode_day(slots):
    if not isinstance(slots, list) or not 1 <= len(slots) <= 3:
        raise ValueError("Il faut entre une et trois plages.")
    for pair in slots:
        if (
            not isinstance(pair, list)
            or len(pair) != 2
            or not all(type(v) is int and v % 15 == 0 for v in pair)
            or not 0 <= pair[0] < pair[1] <= 1440
        ):
            raise ValueError(
                "Plage incorrecte. Utilise des quarts d’heure entre 00:00 et 24:00."
            )
    ordered = sorted(slots)
    if any(a[1] > b[0] for a, b in itertools.pairwise(ordered)):
        raise ValueError("Les plages se chevauchent.")
    if sum(end - start for start, end in ordered) < 480:
        raise ValueError("Minimum de 8 h par jour.")
    merged = day_slots(ordered)
    return json.dumps(merged + [[0, 0]] * (3 - len(merged)), separators=(",", ":"))

"""Estimates for a 200 L cylinder. Missing data never imply zero consumption."""

from .api import number

KWH_PER_DEGREE = 200 * 1.163 / 1000


def temperature(caps, key):
    t = number(caps.get(key))
    return t if t is not None and 0 <= t <= 100 else None


def mean(caps):
    probes = [temperature(caps, k) for k in (264, 265, 266)]
    return None if None in probes else sum(probes) / 3


def watts(caps):
    p = number(caps.get(278))
    return p if p is not None and 0 <= p <= 3500 else None


def heating(caps):
    p = watts(caps)
    return None if p is None else p >= 100


def stored(caps):
    cold, avg = temperature(caps, 280), mean(caps)
    if avg is not None and cold is not None:
        return max(0, avg - cold) * KWH_PER_DEGREE
    return None


def minutes(caps):
    target, avg = temperature(caps, 231), mean(caps)
    if target is not None and avg is not None and heating(caps):
        return round(max(0, target - avg) * KWH_PER_DEGREE * 60000 / watts(caps))
    return None


def increment(previous_watts, seconds):
    # Left rectangle. Ignore outages and long intervals between polls.
    if previous_watts is None or not 0 < seconds <= 300:
        return 0
    return previous_watts * seconds / 3600000

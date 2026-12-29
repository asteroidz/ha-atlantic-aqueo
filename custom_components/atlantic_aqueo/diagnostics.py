"""Export only scheduling fields from the selected heater's latest poll."""

import math

from .const import MODEL_ID

SCHEDULE_IDS = (87, 230, *range(236, 252), 307, 329, 330, 331, 332, 333, 105012)
MASKED = "**REDACTED**"


def schedule_value(value, depth=0):
    """Preserve scalar slot encodings. Suppress arbitrary nested object metadata."""
    if depth > 4:
        return MASKED
    if value is None or isinstance(value, (bool, int)):
        return value
    if isinstance(value, float) and math.isfinite(value):
        return value
    if (
        isinstance(value, str)
        and len(value) <= 4096
        and "@" not in value
        and "://" not in value
        and "bearer " not in value.lower()
        and "password" not in value.lower()
        and "token" not in value.lower()
    ):
        return value
    if isinstance(value, list) and len(value) <= 128:
        return [schedule_value(v, depth + 1) for v in value]
    if isinstance(value, dict):
        return {
            k: schedule_value(v, depth + 1)
            for k, v in value.items()
            if k
            in {
                "start",
                "end",
                "startTime",
                "endTime",
                "slots",
                "value",
                "duration",
                "temperature",
                "time",
                "mode",
                "enabled",
            }
        }
    return MASKED


async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    tank = coordinator.data
    return {
        "model_id": MODEL_ID,
        "online": tank.online,
        "poll_ok": coordinator.last_update_success,
        "capability_ids": sorted(tank.caps),
        "allow_control": coordinator.control,
        "schedule_raw": {
            str(k): schedule_value(tank.caps[k]) for k in SCHEDULE_IDS if k in tank.caps
        },
    }

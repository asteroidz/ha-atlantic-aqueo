"""Never expose setup data, serial numbers, credentials, or raw values."""


async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    tank = coordinator.data
    return {
        "model_id": 391,
        "online": tank.online,
        "poll_ok": coordinator.last_update_success,
        "capability_ids": sorted(tank.caps),
        "allow_control": coordinator.control,
    }

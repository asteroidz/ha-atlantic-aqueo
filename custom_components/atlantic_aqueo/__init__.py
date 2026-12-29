"""Atlantic Aquéo for Home Assistant."""

from pathlib import Path

import voluptuous as vol
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import EVENT_COMPONENT_LOADED, Platform
from homeassistant.core import callback
from homeassistant.helpers.service import async_register_platform_entity_service

from .const import DOMAIN
from .coordinator import Coordinator

URL = "/atlantic_aqueo/atlantic-aqueo-card.js"


async def async_setup(hass, config):
    """Serve the bundled module once per HA process."""
    async_register_platform_entity_service(
        hass,
        DOMAIN,
        "set_day_schedule",
        entity_domain="water_heater",
        schema={
            vol.Required("day"): vol.All(int, vol.Range(min=1, max=7)),
            vol.Required("slots"): list,
            vol.Required("expected"): list,
        },
        func="async_set_day_schedule",
    )
    if not hasattr(hass, "http"):
        return True
    path = Path(__file__).parent / "frontend" / "atlantic-aqueo-card.js"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(URL, str(path), False)]
    )

    @callback
    def register():
        from homeassistant.components.frontend import add_extra_js_url

        add_extra_js_url(hass, URL + "?v=0.6.0")

    @callback
    def on_load(event):
        if event.data.get("component") == "frontend":
            remove()
            register()

    if "frontend" in hass.config.components:
        register()
    else:
        remove = hass.bus.async_listen(EVENT_COMPONENT_LOADED, on_load)
    return True


PLATFORMS = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SELECT,
    Platform.SWITCH,
    Platform.WATER_HEATER,
]


async def async_setup_entry(hass, entry):
    coordinator = Coordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS[:-1])
    await hass.config_entries.async_forward_entry_setups(entry, [Platform.WATER_HEATER])
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

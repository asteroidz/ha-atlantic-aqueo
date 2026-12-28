"""Opt-in device-scoped Boost."""

from homeassistant.components.switch import SwitchEntity

from .api import flag
from .coordinator import Entity


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    if c.control and 165 in c.data.caps:
        async_add_entities([Boost(c, "boost", "mdi:rocket-launch-outline")])


class Boost(Entity, SwitchEntity):
    @property
    def available(self):
        return super().available and self.coordinator.data.accepts(165, "1")

    @property
    def is_on(self):
        return flag(self.coordinator.data.caps.get(165))

    async def async_turn_on(self, **kwargs):
        await self.coordinator.send(165, "1")

    async def async_turn_off(self, **kwargs):
        await self.coordinator.send(165, "0")

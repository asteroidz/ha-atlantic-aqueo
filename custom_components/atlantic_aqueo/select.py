"""Choose an Aquéo-only mode."""

from homeassistant.components.select import SelectEntity

from .api import number
from .const import MODES
from .coordinator import Entity


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    if c.control and 87 in c.data.caps and len(c.data.modes) > 1:
        async_add_entities([Program(c, "program", "mdi:calendar-clock")])


class Program(Entity, SelectEntity):
    @property
    def options(self):
        return list(self.coordinator.data.modes.values())

    @property
    def current_option(self):
        return self.coordinator.data.modes.get(
            number(self.coordinator.data.caps.get(87))
        )

    @property
    def available(self):
        return (
            super().available
            and self.current_option is not None
            and len(self.options) > 1
        )

    async def async_select_option(self, option):
        if option not in self.options:
            raise ValueError(option)
        await self.coordinator.send(
            87, next(str(k) for k, v in MODES.items() if v == option)
        )

"""Heating, off-peak and boost feedback."""

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)

from .api import flag
from .coordinator import Entity
from .estimates import heating

STATUS = {
    256: ("heating", "mdi:fire", BinarySensorDeviceClass.HEAT),
    283: ("offpeak", "mdi:clock-outline", None),
    165: ("boosting", "mdi:rocket-launch-outline", None),
}


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    if 256 not in c.data.caps and 278 in c.data.caps:
        async_add_entities(
            [Indicator(c, 278, "heating", "mdi:fire", BinarySensorDeviceClass.HEAT)]
        )
    async_add_entities(
        Indicator(c, k, *row) for k, row in STATUS.items() if k in c.data.caps
    )


class Indicator(Entity, BinarySensorEntity):
    def __init__(self, c, cap, key, icon, kind):
        super().__init__(c, key, icon)
        self.cap = cap
        self._attr_device_class = kind

    @property
    def is_on(self):
        if self.cap == 278:
            return heating(self.coordinator.data.caps)
        return flag(self.coordinator.data.caps.get(self.cap))

"""Measurements reported by this particular tank."""

from homeassistant.components.sensor import SensorDeviceClass as DC
from homeassistant.components.sensor import SensorEntity
from homeassistant.components.sensor import SensorStateClass as SC
from homeassistant.const import EntityCategory

from .api import number
from .const import MODES
from .coordinator import Entity

SENSORS = {
    231: ("target", "°C", DC.TEMPERATURE, "mdi:thermometer-check"),
    264: ("bottom", "°C", DC.TEMPERATURE, "mdi:thermometer-low"),
    265: ("middle", "°C", DC.TEMPERATURE, "mdi:thermometer"),
    266: ("top", "°C", DC.TEMPERATURE, "mdi:thermometer-high"),
    267: ("average", "°C", DC.TEMPERATURE, "mdi:water-thermometer"),
    280: ("cold", "°C", DC.TEMPERATURE, "mdi:snowflake"),
    268: ("v40", "L", DC.VOLUME_STORAGE, "mdi:water-plus"),
    270: ("v40_max", "L", DC.VOLUME_STORAGE, "mdi:water-outline"),
    271: ("reserve", "%", None, "mdi:water-percent"),
    293: ("showers", None, None, "mdi:shower-head"),
    278: ("power", "W", DC.POWER, "mdi:flash"),
    179: ("wifi", "dB", DC.SIGNAL_STRENGTH, "mdi:wifi"),
    87: ("mode", None, DC.ENUM, "mdi:calendar-clock"),
}
# Avoid exposing duplicate counters or switching their sources mid-series.
ENERGY = (298, 45, 60, 46)


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    entities = [Reading(c, k, row) for k, row in SENSORS.items() if k in c.data.caps]
    for k in ENERGY:
        if k in c.data.caps:
            entities.append(
                Reading(c, k, ("energy", "kWh", DC.ENERGY, "mdi:lightning-bolt"))
            )
            break
    async_add_entities(entities)


class Reading(Entity, SensorEntity):
    def __init__(self, c, cap, row):
        key, unit, kind, icon = row
        super().__init__(c, key, icon)
        self.cap = cap
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = kind
        if kind == DC.ENUM:
            self._attr_options = list(MODES.values())
        elif kind == DC.ENERGY:
            self._attr_unique_id += f"_{cap}"
            self._attr_state_class = SC.TOTAL_INCREASING
        else:
            self._attr_state_class = SC.MEASUREMENT
        if cap in (179, 270):
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self):
        val = number(self.coordinator.data.caps.get(self.cap))
        if val is None:
            return None
        if self.cap == 87:
            return MODES.get(val)
        if self.device_class == DC.TEMPERATURE and not 0 <= val <= 100:
            return None
        if self.cap == 271 and not 0 <= val <= 100:
            return None
        if self.cap != 179 and val < 0:
            return None
        if self.cap in ENERGY:
            return val / 1000
        return val

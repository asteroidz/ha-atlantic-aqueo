"""Measurements reported by this particular tank."""

import time

from homeassistant.components.sensor import RestoreSensor, SensorEntity
from homeassistant.components.sensor import SensorDeviceClass as DC
from homeassistant.components.sensor import SensorStateClass as SC
from homeassistant.const import EntityCategory
from homeassistant.core import callback
from homeassistant.util import dt as dt_util

from .api import number
from .const import MODES
from .coordinator import Entity
from .estimates import increment, mean, minutes, stored, watts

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
    if 278 in c.data.caps:
        entities.append(Meter(c, "estimated_energy", "mdi:counter"))
        entities.extend(
            [
                Daily(c, "daily_energy", "mdi:flash"),
                Daily(c, "daily_minutes", "mdi:timer-outline"),
            ]
        )
    if 59 in c.data.caps:
        entities.append(
            Reading(c, 59, ("atlantic_counter", "kWh", DC.ENERGY, "mdi:counter"))
        )
    if {264, 265, 266} <= c.data.caps.keys():
        entities.append(
            Estimate(c, "probe_mean", "mdi:thermometer", "°C", DC.TEMPERATURE, mean)
        )
        if 280 in c.data.caps:
            entities.append(
                Estimate(
                    c, "stored", "mdi:water-boiler", "kWh", DC.ENERGY_STORAGE, stored
                )
            )
        if {231, 278} <= c.data.caps.keys():
            entities.append(
                Estimate(
                    c, "remaining", "mdi:timer-outline", "min", DC.DURATION, minutes
                )
            )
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
            if cap == 59:
                self._attr_state_class = None
        else:
            self._attr_state_class = SC.MEASUREMENT
        if cap == 293:
            self._attr_suggested_display_precision = 0
        if cap in (179, 270, 267, 59):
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
        if self.cap == 293 and val.is_integer():
            return int(val)
        if self.cap in ENERGY or self.cap == 59:
            return val / 1000
        return val


class Estimate(Entity, SensorEntity):
    _attr_state_class = SC.MEASUREMENT

    def __init__(self, c, key, icon, unit, kind, compute):
        super().__init__(c, key, icon)
        self._attr_device_class = kind
        self._attr_native_unit_of_measurement = unit
        self.compute = compute

    @property
    def native_value(self):
        val = self.compute(self.coordinator.data.caps)
        if val is None:
            return None
        return round(val, 1 if self.compute is mean else 2)


class Meter(Entity, RestoreSensor):
    """Keep the previous total across restarts without integrating any downtime."""

    _attr_device_class = DC.ENERGY
    _attr_state_class = SC.TOTAL_INCREASING
    _attr_native_unit_of_measurement = "kWh"
    _attr_suggested_display_precision = 3

    async def async_added_to_hass(self):
        self.total = 0.0
        self.previous = None
        self.last = time.monotonic()
        await super().async_added_to_hass()
        old = await self.async_get_last_sensor_data()
        if old is not None and old.native_unit_of_measurement == "kWh":
            self.total = max(0, number(old.native_value) or 0)
        self.previous = watts(self.coordinator.data.caps) if self.available else None
        self.last = time.monotonic()

    @property
    def native_value(self):
        return round(self.total, 6)

    @callback
    def _handle_coordinator_update(self):
        now = time.monotonic()
        current = watts(self.coordinator.data.caps) if self.available else None
        if current is not None:
            self.total += increment(self.previous, now - self.last)
        self.previous = current
        self.last = now
        super()._handle_coordinator_update()


class Daily(Meter):
    """Integrate observed intervals within the local calendar day."""

    def __init__(self, c, key, icon):
        super().__init__(c, key, icon)
        self.duration = key == "daily_minutes"
        if self.duration:
            self._attr_device_class = DC.DURATION
            self._attr_native_unit_of_measurement = "min"
            self._attr_state_class = SC.MEASUREMENT
            self._attr_suggested_display_precision = 0

    @property
    def extra_state_attributes(self):
        return {"local_day": self.day}

    async def async_added_to_hass(self):
        self.day = dt_util.now().date().isoformat()
        await super().async_added_to_hass()
        old = await self.async_get_last_state()
        data = await self.async_get_last_sensor_data()
        self.total = 0.0
        if (
            old
            and old.attributes.get("local_day") == self.day
            and data
            and data.native_unit_of_measurement == self.native_unit_of_measurement
        ):
            self.total = max(0, number(data.native_value) or 0)

    @callback
    def _handle_coordinator_update(self):
        now = dt_util.now()
        day = now.date().isoformat()
        tick = time.monotonic()
        elapsed = tick - self.last
        if self.day != day:
            self.total = 0.0
            self.day = day
        current = watts(self.coordinator.data.caps) if self.available else None
        if (
            current is not None
            and 0 < elapsed <= 300
            and self.previous
            and (not self.duration or self.previous >= 100)
        ):
            midnight = now.replace(hour=0, minute=0, second=0, microsecond=0, fold=0)
            seconds = min(elapsed, now.timestamp() - midnight.timestamp())
            self.total += (
                seconds / 60 if self.duration else increment(self.previous, seconds)
            )
        self.previous = current
        self.last = tick
        Entity._handle_coordinator_update(self)

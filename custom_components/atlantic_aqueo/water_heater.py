"""Native water heater with manual temperature control."""

from homeassistant.components.water_heater import (
    WaterHeaterEntity,
    WaterHeaterEntityFeature,
)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from .api import CloudError, number
from .const import DOMAIN, MODES
from .coordinator import Entity
from .estimates import mean, temperature
from .schedule import day_slots, editable, encode_day, schedule


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    if 87 in c.data.caps:
        async_add_entities([Heater(c, "tank", "mdi:water-boiler")])


class Heater(Entity, WaterHeaterEntity):
    _attr_temperature_unit = "°C"

    _attr_target_temperature_step = 1

    @property
    def min_temp(self):
        return (self.coordinator.data.limits or (50, 65))[0]

    @property
    def max_temp(self):
        return (self.coordinator.data.limits or (50, 65))[1]

    async def async_set_temperature(self, **kwargs):
        temp = number(kwargs.get("temperature"))
        if (
            temp is None
            or not temp.is_integer()
            or not self.min_temp <= temp <= self.max_temp
        ):
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="blocked"
            )
        await self.coordinator.send(231, str(int(temp)))

    @property
    def extra_state_attributes(self):
        registry = er.async_get(self.hass)
        links = {}
        for platform, keys in {
            "sensor": "top middle bottom probe_mean target power remaining reserve showers v40 v40_max estimated_energy daily_energy daily_minutes stored cold average mode",
            "binary_sensor": "heating boosting",
            "switch": "boost",
            "select": "program",
        }.items():
            for key in keys.split():
                eid = registry.async_get_entity_id(
                    platform, DOMAIN, f"{self.coordinator.uid}_{key}"
                )
                if eid:
                    links[key] = eid
        attrs = {"aqueo_entities": links, "aqueo_control": self.coordinator.control}
        for cap, key in [(105907, "requested_percent"), (105906, "applied_percent")]:
            val = number(self.coordinator.data.caps.get(cap))
            if val is not None and 0 <= val <= 100:
                attrs[key] = val
        attrs["schedule_editable"] = (
            self.coordinator.control
            and self.coordinator.data.online is True
            and editable(self.coordinator.data.caps)
        )
        attrs.update(schedule(self.coordinator.data.caps))
        return attrs

    @property
    def supported_features(self):
        features = WaterHeaterEntityFeature(0)
        if self.coordinator.control and self.coordinator.data.adjustable:
            features |= WaterHeaterEntityFeature.TARGET_TEMPERATURE
        if (
            self.coordinator.control
            and self.current_operation in self.operation_list
            and len(self.operation_list) > 1
        ):
            features |= WaterHeaterEntityFeature.OPERATION_MODE
        return features

    @property
    def current_temperature(self):
        t = mean(self.coordinator.data.caps)
        return None if t is None else round(t, 1)

    @property
    def target_temperature(self):
        return temperature(self.coordinator.data.caps, 231)

    @property
    def operation_list(self):
        return list(self.coordinator.data.modes.values())

    @property
    def current_operation(self):
        return MODES.get(number(self.coordinator.data.caps.get(87)))

    async def async_set_operation_mode(self, operation_mode):
        if operation_mode not in self.operation_list:
            raise ValueError(operation_mode)
        await self.coordinator.send(
            87, next(str(k) for k, v in MODES.items() if v == operation_mode)
        )

    async def async_set_day_schedule(self, day, slots, expected):
        c = self.coordinator
        if (
            not self.available
            or not c.control
            or not editable(c.data.caps)
            or type(day) is not int
            or not 1 <= day <= 7
        ):
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="blocked"
            )
        try:
            requested = day_slots(encode_day(slots))
            await c.client.write_day(c.uid, day, slots, expected)
        except ValueError as err:
            raise HomeAssistantError(str(err)) from err
        except CloudError as err:
            await c.async_refresh()
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="unconfirmed"
            ) from err
        await c.async_refresh()
        if not self.available or day_slots(c.data.caps.get(244 + day)) != requested:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="unconfirmed"
            )

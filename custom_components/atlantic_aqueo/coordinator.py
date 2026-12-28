"""One device per entry. Poll the account once every two minutes."""

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
    UpdateFailed,
)

from .api import Client, CloudError, LoginError, Tank
from .const import CONTROL, DEVICE, DOMAIN, TITLE


class Coordinator(DataUpdateCoordinator[Tank]):
    def __init__(self, hass, entry: ConfigEntry):
        super().__init__(
            hass,
            logging.getLogger(__name__),
            name=DOMAIN,
            config_entry=entry,
            update_interval=timedelta(seconds=120),
            always_update=False,
        )
        self.client = Client(
            async_get_clientsession(hass),
            entry.data[CONF_USERNAME],
            entry.data[CONF_PASSWORD],
        )
        self.uid = entry.data[DEVICE]
        self.control = entry.options.get(CONTROL, False)

    async def _async_update_data(self):
        try:
            tank = (await self.client.tanks()).get(self.uid)
        except LoginError as err:
            raise ConfigEntryAuthFailed from err
        except CloudError as err:
            raise UpdateFailed("Cozytouch indisponible") from err
        if not tank:
            raise UpdateFailed("Aquéo 200 L introuvable")
        if not tank.caps:
            raise UpdateFailed("Aucune mesure reçue")
        return tank

    async def send(self, cap, value):
        if (
            not self.control
            or not self.last_update_success
            or not self.data.accepts(cap, value)
        ):
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="blocked"
            )
        try:
            await self.client.command(self.uid, cap, value)
        except CloudError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="unconfirmed"
            ) from err
        await self.async_refresh()


class Entity(CoordinatorEntity[Coordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key, icon):
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.uid}_{key}"
        self._attr_translation_key = key
        self._attr_icon = icon
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, str(coordinator.uid))},
            manufacturer="Atlantic",
            name=TITLE,
            model="Aquéo ACI Hybride VM 200 L",
            model_id="154117",
        )

    @property
    def available(self):
        return super().available and self.coordinator.data.online is not False

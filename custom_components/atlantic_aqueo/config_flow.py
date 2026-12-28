"""Account sign-in, explicit device choice, and optional controls."""

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import Busy, Client, CloudError, LoginError
from .const import CONTROL, DEVICE, DOMAIN, TITLE

LOGIN = vol.Schema(
    {
        vol.Required(CONF_USERNAME): TextSelector(
            TextSelectorConfig(type=TextSelectorType.EMAIL)
        ),
        vol.Required(CONF_PASSWORD): TextSelector(
            TextSelectorConfig(type=TextSelectorType.PASSWORD)
        ),
    }
)


class AqueoFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return Options()

    async def async_step_user(self, user_input=None):
        return await self._signin("user", user_input)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._signin("reauth_confirm", user_input)

    async def _signin(self, step, data):
        errors = {}
        if data is not None:
            creds = {
                CONF_USERNAME: data[CONF_USERNAME].strip(),
                CONF_PASSWORD: data[CONF_PASSWORD],
            }
            client = Client(
                async_get_clientsession(self.hass),
                creds[CONF_USERNAME],
                creds[CONF_PASSWORD],
            )
            try:
                tanks = await client.tanks()
            except LoginError:
                errors["base"] = "invalid_auth"
            except Busy:
                errors["base"] = "rate_limited"
            except CloudError:
                errors["base"] = "cannot_connect"
            else:
                if step == "reauth_confirm":
                    entry = self._get_reauth_entry()
                    if entry.data[DEVICE] not in tanks:
                        return self.async_abort(reason="wrong_account")
                    return self.async_update_reload_and_abort(entry, data_updates=creds)
                if not tanks:
                    return self.async_abort(reason="no_tank")
                self.creds = creds
                self.choices = {
                    str(uid): f"{tank.name} · …{str(uid)[-4:]}"
                    for uid, tank in tanks.items()
                }
                return await self.async_step_device()
        return self.async_show_form(step_id=step, data_schema=LOGIN, errors=errors)

    async def async_step_device(self, user_input=None):
        if user_input is not None:
            uid = user_input[DEVICE]
            if uid not in self.choices:
                return self.async_abort(reason="no_tank")
            await self.async_set_unique_id(uid)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=TITLE, data={**self.creds, DEVICE: int(uid)}
            )
        return self.async_show_form(
            step_id="device",
            data_schema=vol.Schema(
                {
                    vol.Required(DEVICE, default=next(iter(self.choices))): vol.In(
                        self.choices
                    )
                }
            ),
        )


class Options(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONTROL, default=self.config_entry.options.get(CONTROL, False)
                    ): bool
                }
            ),
        )

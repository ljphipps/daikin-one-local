from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .const import CONF_PORT, DEFAULT_PORT, DOMAIN
from .coordinator import DaikinOneLocalCoordinator


class CannotConnect(HomeAssistantError):
    """Error connecting to the thermostat."""


class InvalidThermostat(HomeAssistantError):
    """The endpoint is not a supported Daikin ONE Local API thermostat."""


async def _validate_input(hass: HomeAssistant, data: dict) -> dict:
    coordinator = DaikinOneLocalCoordinator(hass, data[CONF_HOST], data[CONF_PORT])
    try:
        identity = await coordinator.async_validate()
    except ValueError as err:
        raise InvalidThermostat from err
    except Exception as err:
        raise CannotConnect from err

    return {
        "title": identity.get("name") or "Daikin ONE Touch",
        "identity": identity,
    }


class DaikinOneLocalConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Daikin ONE Local."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input[CONF_PORT]
            data = {CONF_HOST: host, CONF_PORT: port}
            try:
                result = await _validate_input(self.hass, data)
            except InvalidThermostat:
                errors["base"] = "unsupported"
            except CannotConnect:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(f"{host}:{port}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=result["title"], data=data)

        schema = vol.Schema({
            vol.Required(CONF_HOST): str,
            vol.Optional(CONF_PORT, default=DEFAULT_PORT): vol.All(int, vol.Range(min=1, max=65535)),
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

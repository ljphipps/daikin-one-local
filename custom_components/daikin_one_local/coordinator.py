from __future__ import annotations

import asyncio
import logging

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)


class DaikinOneLocalCoordinator(DataUpdateCoordinator[dict]):
    """Fetch read-only status from a Daikin ONE Local API."""

    def __init__(self, hass: HomeAssistant, host: str, port: int) -> None:
        self.host = host
        self.port = port
        self.base_url = f"http://{host}:{port}"
        self.session = async_get_clientsession(hass)
        super().__init__(
            hass,
            _LOGGER,
            name="Daikin ONE Local",
            update_interval=UPDATE_INTERVAL,
        )

    async def _get_json(self, path: str) -> dict:
        url = f"{self.base_url}{path}"
        try:
            async with asyncio.timeout(10):
                async with self.session.get(url) as response:
                    response.raise_for_status()
                    payload = await response.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
            raise UpdateFailed(f"Unable to read {url}: {err}") from err

        if not isinstance(payload, dict):
            raise UpdateFailed(f"Unexpected response from {url}: expected a JSON object")
        if payload.get("error"):
            raise UpdateFailed(payload.get("reason", "Thermostat returned an API error"))
        return payload

    async def _async_update_data(self) -> dict:
        info = await self._get_json("/query/info")
        required = ("spaceTemp", "state")
        missing = [key for key in required if key not in info]
        if missing:
            raise UpdateFailed(f"Thermostat response is missing fields: {', '.join(missing)}")
        return info

    async def async_validate(self) -> dict:
        """Validate API identity and read initial status."""
        identity = await self._get_json("/")
        if int(identity.get("api_ver", 0)) != 1:
            raise ValueError(f"Unsupported Daikin Local API version: {identity.get('api_ver')}")
        model = str(identity.get("model", "")).lower()
        if model not in ("onetouch", "oneplus"):
            raise ValueError(f"Unsupported thermostat model: {identity.get('model')}")
        status = await self._get_json("/query/info")
        if "spaceTemp" not in status or "state" not in status:
            raise ValueError("Thermostat status response is missing required fields")
        return identity

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, UnitOfTemperature
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, EQUIPMENT_STATES
from .coordinator import DaikinOneLocalCoordinator


def _device_info(coordinator: DaikinOneLocalCoordinator) -> DeviceInfo:
    data = coordinator.data or {}
    return DeviceInfo(
        identifiers={(DOMAIN, f"{coordinator.host}:{coordinator.port}")},
        name=data.get("name") or "Daikin ONE Touch",
        manufacturer="Daikin",
        model="Daikin ONE Touch",
        sw_version=None,
        configuration_url=f"http://{coordinator.host}:{coordinator.port}/",
    )


class DaikinOneSensor(CoordinatorEntity[DaikinOneLocalCoordinator], SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key: str, name: str) -> None:
        super().__init__(coordinator)
        self._key = key
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.host}_{coordinator.port}_{key}"
        self._attr_device_info = _device_info(coordinator)


class DaikinIndoorTemperature(DaikinOneSensor):
    _attr_native_unit_of_measurement = UnitOfTemperature.FAHRENHEIT
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:thermometer"

    def __init__(self, coordinator):
        super().__init__(coordinator, "indoor_temperature", "Indoor temperature")

    @property
    def native_value(self):
        value = self.coordinator.data.get("spaceTemp")
        return round((float(value) * 9 / 5) + 32, 1) if value is not None else None


class DaikinIndoorHumidity(DaikinOneSensor):
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_device_class = SensorDeviceClass.HUMIDITY
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:water-percent"

    def __init__(self, coordinator):
        super().__init__(coordinator, "indoor_humidity", "Indoor humidity")

    @property
    def native_value(self):
        return self.coordinator.data.get("spaceHum")


class DaikinEquipmentState(DaikinOneSensor):
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(EQUIPMENT_STATES.values()) + ["Unknown"]
    _attr_icon = "mdi:hvac"

    def __init__(self, coordinator):
        super().__init__(coordinator, "equipment_state", "Equipment state")

    @property
    def native_value(self):
        try:
            state = int(self.coordinator.data.get("state", -1))
        except (TypeError, ValueError):
            return "Unknown"
        return EQUIPMENT_STATES.get(state, "Unknown")


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        DaikinIndoorTemperature(coordinator),
        DaikinIndoorHumidity(coordinator),
        DaikinEquipmentState(coordinator),
    ])

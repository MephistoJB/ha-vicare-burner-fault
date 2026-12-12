"""Read the current burner fault from the cached ViCare feature payload."""

from PyViCare.PyViCareUtils import PyViCareNotSupportedFeatureError

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import EntityCategory
from homeassistant.components.vicare.utils import get_device_identifier
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity


async def async_setup_entry(hass, config_entry, async_add_entities):
    """Attach diagnostic sensors to the configured ViCare devices."""
    entities = []
    for entry in hass.config_entries.async_entries("vicare"):
        if entry.state is not ConfigEntryState.LOADED:
            continue
        for device in entry.runtime_data.devices:
            if device.coordinator is None:
                continue
            sensor = BurnerFaultSensor(device)
            await hass.async_add_executor_job(sensor.read_code)
            if sensor.native_value is not None:
                entities.append(sensor)
    async_add_entities(entities)


class BurnerFaultSensor(CoordinatorEntity, SensorEntity):
    """Publish the current code using the built-in integration's refresh cycle."""

    _attr_name = "ViCare Brennerfehlercode"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, device):
        """Bind to the gateway coordinator and its device."""
        super().__init__(device.coordinator)
        self._api = device.api
        identifier = get_device_identifier(device.config, device.serial)
        self._attr_unique_id = f"{identifier}-burner-0-fault-code"
        self._attr_device_info = DeviceInfo(identifiers={("vicare", identifier)})

    async def async_added_to_hass(self):
        """Read each new snapshot before the coordinator publishes it."""
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.async_add_value_reader(self.read_code))

    def read_code(self):
        """Treat absent or malformed data as unknown."""
        self._attr_native_value = None
        try:
            feature = self._api.getProperty("heating.burners.0.errorStatus")
            code = feature["properties"]["errorCode"]["value"]
        except (PyViCareNotSupportedFeatureError, KeyError, TypeError):
            return
        if type(code) is int and code >= 0:
            self._attr_native_value = code

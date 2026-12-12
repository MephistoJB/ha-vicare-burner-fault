"""Expose the burner fault code from the existing ViCare coordinator."""

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import Platform
from homeassistant.exceptions import ConfigEntryNotReady


async def async_setup_entry(hass, entry):
    """Load sensors after the built-in ViCare entry is ready."""
    if not any(
        item.state is ConfigEntryState.LOADED
        for item in hass.config_entries.async_entries("vicare")
    ):
        raise ConfigEntryNotReady("Waiting for the built-in ViCare integration")

    await hass.config_entries.async_forward_entry_setups(entry, [Platform.SENSOR])
    return True


async def async_unload_entry(hass, entry):
    """Unload the diagnostic sensors before removing the config entry."""
    return await hass.config_entries.async_unload_platforms(entry, [Platform.SENSOR])

"""Set up the ViCare burner fault companion from the integrations page."""

from homeassistant import config_entries


class ViCareBurnerFaultConfigFlow(config_entries.ConfigFlow, domain="vicare_burner_fault"):
    """Register one entry that shares the existing ViCare connections."""

    async def async_step_user(self, user_input=None):
        """Create a single companion entry."""
        await self.async_set_unique_id("vicare_burner_fault")
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title="ViCare burner fault", data={})

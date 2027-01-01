"""Battery Feed-in Control: steuert die Einspeisung eines Batteriespeichers."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import DOMAIN, PLATFORMS
from .controller import FeedInConfigEntry, FeedInController, speicher

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
URL = f"/{DOMAIN}"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Stellt die Dashboard-Karte bereit."""
    version = (await async_get_integration(hass, DOMAIN)).version
    await hass.http.async_register_static_paths(
        [StaticPathConfig(URL, str(Path(__file__).parent / "frontend"), True)]
    )
    add_extra_js_url(hass, f"{URL}/battery-feed-in-card.js?v={version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: FeedInConfigEntry) -> bool:
    """Startet die Steuerung für einen Speicher."""
    controller = FeedInController(hass, entry)
    await controller.async_load(dict(entry.options))
    entry.runtime_data = controller
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    controller.async_start()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: FeedInConfigEntry) -> bool:
    """Hält die Steuerung an. Der Speicher behält seine letzte Einstellung."""
    if ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.async_stop()
    return ok


async def async_remove_entry(hass: HomeAssistant, entry: FeedInConfigEntry) -> None:
    """Löscht die gespeicherten Werte."""
    await speicher(hass, entry.entry_id).async_remove()

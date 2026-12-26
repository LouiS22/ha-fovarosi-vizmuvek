"""Fővárosi Vízművek vízminőség integráció."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import (
    CONF_AREAS,
    DOMAIN,
    FRONTEND_DIR,
    FRONTEND_LOADER,
    FRONTEND_URL,
    SIGNAL_DATA,
)
from .coordinator import VizmuvekConfigEntry, VizmuvekCoordinator, get_store
from .websocket import async_register_websocket

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = [Platform.SENSOR]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """A kártyák és a hozzájuk tartozó adatcsatorna regisztrálása."""
    async_register_websocket(hass)

    integration = await async_get_integration(hass, DOMAIN)
    path = str(Path(__file__).parent / FRONTEND_DIR)
    await hass.http.async_register_static_paths(
        [StaticPathConfig(FRONTEND_URL, path, cache_headers=True)]
    )
    # A verzió a címben: frissítés után a böngésző biztosan az új fájlt tölti be.
    add_extra_js_url(hass, f"{FRONTEND_LOADER}?v={integration.version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: VizmuvekConfigEntry) -> bool:
    """Az integráció indítása."""
    coordinator = VizmuvekCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    _remove_deselected_devices(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    async_dispatcher_send(hass, SIGNAL_DATA)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: VizmuvekConfigEntry) -> bool:
    """Leállítás."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: VizmuvekConfigEntry) -> None:
    """Törléskor a mentett adatok is törlődnek."""
    await get_store(hass).async_remove()
    async_dispatcher_send(hass, SIGNAL_DATA)


async def _async_reload(hass: HomeAssistant, entry: VizmuvekConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


def _remove_deselected_devices(hass: HomeAssistant, entry: VizmuvekConfigEntry) -> None:
    """A listából kivett területek eszközeinek eltávolítása."""
    registry = dr.async_get(hass)
    keep = {(DOMAIN, area_id) for area_id in entry.options[CONF_AREAS]}
    for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
        if not device.identifiers & keep:
            registry.async_remove_device(device.id)

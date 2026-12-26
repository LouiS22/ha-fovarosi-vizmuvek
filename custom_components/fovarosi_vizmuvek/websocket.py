"""Adatcsatorna a kártyák felé: minden terület adata, nem csak a kiválasztottaké."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import (
    CONF_AREAS,
    DOMAIN,
    KEY_HARDNESS,
    PARAMETERS,
    QUALITY_URL,
    SIGNAL_DATA,
    hardness_category,
)
from .coordinator import VizmuvekCoordinator


@callback
def async_register_websocket(hass: HomeAssistant) -> None:
    """Parancs regisztrálása."""
    websocket_api.async_register_command(hass, ws_subscribe)


@callback
def build_payload(hass: HomeAssistant) -> dict[str, Any]:
    """A kártyáknak küldött teljes adatcsomag."""
    entries = hass.config_entries.async_entries(DOMAIN)
    if not entries:
        return {"status": "not_configured"}
    entry = entries[0]
    if entry.state is not ConfigEntryState.LOADED and not hasattr(entry, "runtime_data"):
        return {"status": "unavailable"}

    coordinator: VizmuvekCoordinator = entry.runtime_data
    data = coordinator.data
    selected: list[str] = entry.options[CONF_AREAS]

    entities: dict[str, dict[str, str]] = {}
    for item in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id):
        area_id, _, key = item.unique_id.partition(":")
        if item.disabled_by is None:
            entities.setdefault(area_id, {})[key] = item.entity_id

    areas = []
    for area in data.areas.values():
        payload = area.as_dict()
        if hardness := area.values.get(KEY_HARDNESS):
            payload["hardness_category"] = hardness_category(hardness.value)
        areas.append(payload)

    return {
        "status": "ok",
        "language": coordinator.language,
        "areas": areas,
        "selected": [area_id for area_id in selected if area_id in data.areas],
        "entities": entities,
        "parameters": {
            param.key: {
                "unit": param.unit,
                "limit": param.limit,
                "minimum": param.minimum,
            }
            for param in PARAMETERS
        },
        "details": data.details,
        "source_url": QUALITY_URL,
        "fetched_at": data.fetched_at.isoformat(),
        "stale": data.stale,
    }


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@callback
def ws_subscribe(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Feliratkozás: azonnal elküldi az adatokat, majd minden frissítéskor újra."""

    @callback
    def send() -> None:
        connection.send_message(
            websocket_api.event_message(msg["id"], build_payload(hass))
        )

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(
        hass, SIGNAL_DATA, send
    )
    connection.send_result(msg["id"])
    send()

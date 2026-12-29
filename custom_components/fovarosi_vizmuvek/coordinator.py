"""Adatlekérés a Fővárosi Vízművek weboldaláról."""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
import logging
from typing import Any

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    CONF_LANGUAGE,
    DEFAULT_LANGUAGE,
    DETAILS_URL,
    DOMAIN,
    QUALITY_URL,
    REQUEST_TIMEOUT,
    RETRY_INTERVAL,
    SIGNAL_DATA,
    STORAGE_VERSION,
    UPDATE_INTERVAL,
)
from .parser import Area, ParseError, parse_areas, parse_details

_LOGGER = logging.getLogger(__name__)


def language_of(options: Mapping[str, Any]) -> str:
    """A választott nyelv; az 1.0.0-val létrehozott bejegyzésekben még nincs."""
    return options.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)


type VizmuvekConfigEntry = ConfigEntry[VizmuvekCoordinator]


@dataclass(slots=True)
class WaterQuality:
    """Egy lekérdezés eredménye."""

    areas: dict[str, Area]
    fetched_at: datetime
    details: dict[str, str] = field(default_factory=dict)
    stale: bool = False

    def as_dict(self) -> dict[str, Any]:
        """JSON-ba írható alak."""
        return {
            "areas": [area.as_dict() for area in self.areas.values()],
            "fetched_at": self.fetched_at.isoformat(),
            "details": self.details,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WaterQuality:
        """Visszaalakítás JSON-ból."""
        areas = [Area.from_dict(item) for item in data["areas"]]
        return cls(
            areas={area.id: area for area in areas},
            fetched_at=datetime.fromisoformat(data["fetched_at"]),
            details=data["details"],
        )


async def _get(hass: HomeAssistant, url: str) -> str:
    session = async_get_clientsession(hass)
    async with session.get(
        url, timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
    ) as response:
        response.raise_for_status()
        return await response.text()


async def async_fetch(
    hass: HomeAssistant, previous_details: dict[str, str] | None = None
) -> WaterQuality:
    """Vízminőségi adatok letöltése. Hálózati hiba vagy ParseError lehet."""
    html = await _get(hass, QUALITY_URL)
    areas = await hass.async_add_executor_job(parse_areas, html)
    details = previous_details or {}
    try:
        page = await _get(hass, DETAILS_URL)
        details = await hass.async_add_executor_job(parse_details, page) or details
    except (aiohttp.ClientError, TimeoutError, UnicodeDecodeError) as err:
        # Az időszak csak kiegészítő adat, hiánya nem akadályozza a működést.
        _LOGGER.debug("A részletes adatközlés oldala nem érhető el: %s", err)
    return WaterQuality(areas=areas, fetched_at=dt_util.utcnow(), details=details)


def get_store(hass: HomeAssistant) -> Store[dict[str, Any]]:
    """Az utolsó sikeres lekérdezés tárolója."""
    return Store(hass, STORAGE_VERSION, DOMAIN)


class VizmuvekCoordinator(DataUpdateCoordinator[WaterQuality]):
    """Naponta egyszer frissíti az összes terület adatát.

    Ha a weboldal nem érhető el, az utolsó ismert adatok maradnak érvényben
    (stale jelzéssel), és óránként újra próbálkozik.
    """

    config_entry: VizmuvekConfigEntry

    def __init__(self, hass: HomeAssistant, entry: VizmuvekConfigEntry) -> None:
        """Előkészítés."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.language = language_of(entry.options)
        self._store = get_store(hass)
        self._cached: WaterQuality | None = None

    async def _async_setup(self) -> None:
        if stored := await self._store.async_load():
            try:
                self._cached = WaterQuality.from_dict(stored)
            except (KeyError, TypeError, ValueError):
                _LOGGER.debug("A mentett adatok nem olvashatók, eldobva")

    async def _async_update_data(self) -> WaterQuality:
        previous = self.data or self._cached
        try:
            data = await async_fetch(self.hass, previous.details if previous else None)
        except (
            aiohttp.ClientError,
            asyncio.TimeoutError,
            ParseError,
            UnicodeDecodeError,
        ) as err:
            self.update_interval = RETRY_INTERVAL
            if previous is None:
                raise UpdateFailed(
                    translation_domain=DOMAIN,
                    translation_key=f"cannot_connect_{self.language}",
                    translation_placeholders={"error": str(err)},
                ) from err
            if not previous.stale:
                _LOGGER.warning(
                    "A vizmuvek.hu lekérdezése nem sikerült (%s), az utolsó ismert "
                    "adatok maradnak érvényben",
                    err,
                )
            return WaterQuality(
                previous.areas, previous.fetched_at, previous.details, stale=True
            )
        if previous and previous.stale:
            _LOGGER.info("A vizmuvek.hu újra elérhető, az adatok frissültek")
        self.update_interval = UPDATE_INTERVAL
        await self._store.async_save(data.as_dict())
        return data

    def async_update_listeners(self) -> None:
        """Az entitások mellett a kártyák értesítése is."""
        super().async_update_listeners()
        async_dispatcher_send(self.hass, SIGNAL_DATA)

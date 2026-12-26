"""Beállítás a felületen: területek kiválasztása listából."""

from __future__ import annotations

import logging
from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import (
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import CONF_AREAS, DOMAIN
from .coordinator import VizmuvekConfigEntry, async_fetch
from .parser import ParseError

_LOGGER = logging.getLogger(__name__)


def _schema(options: dict[str, str], selected: list[str]) -> vol.Schema:
    """A területválasztó űrlap."""
    return vol.Schema(
        {
            vol.Required(CONF_AREAS, default=selected): SelectSelector(
                SelectSelectorConfig(
                    options=[
                        SelectOptionDict(value=area_id, label=name)
                        for area_id, name in options.items()
                    ],
                    multiple=True,
                    mode=SelectSelectorMode.DROPDOWN,
                )
            )
        }
    )


class VizmuvekConfigFlow(ConfigFlow, domain=DOMAIN):
    """Első beállítás."""

    VERSION = 1

    def __init__(self) -> None:
        """Előkészítés."""
        self._areas: dict[str, str] = {}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: VizmuvekConfigEntry) -> OptionsFlow:
        """Területek későbbi módosítása."""
        return VizmuvekOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Területek kiválasztása a weboldalról frissen letöltött listából."""
        if not self._areas:
            try:
                data = await async_fetch(self.hass)
            except (aiohttp.ClientError, TimeoutError, UnicodeDecodeError) as err:
                _LOGGER.warning("A vizmuvek.hu nem érhető el: %s", err)
                return self.async_abort(reason="cannot_connect")
            except ParseError as err:
                _LOGGER.warning("A vizmuvek.hu oldala nem dolgozható fel: %s", err)
                return self.async_abort(reason="invalid_data")
            self._areas = {area.id: area.name for area in data.areas.values()}

        errors: dict[str, str] = {}
        if user_input is not None:
            if user_input[CONF_AREAS]:
                return self.async_create_entry(
                    title="Fővárosi Vízművek", data={}, options=user_input
                )
            errors[CONF_AREAS] = "no_area"
        return self.async_show_form(
            step_id="user",
            data_schema=_schema(self._areas, []),
            errors=errors,
            description_placeholders={"count": str(len(self._areas))},
        )


class VizmuvekOptionsFlow(OptionsFlow):
    """Területek módosítása."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Területek hozzáadása vagy elvétele."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if user_input[CONF_AREAS]:
                return self.async_create_entry(data=user_input)
            errors[CONF_AREAS] = "no_area"

        selected: list[str] = self.config_entry.options[CONF_AREAS]
        coordinator = getattr(self.config_entry, "runtime_data", None)
        if coordinator is None:
            return self.async_abort(reason="not_loaded")
        options = {area.id: area.name for area in coordinator.data.areas.values()}
        # Olyan terület is maradjon látható, amely időközben eltűnt az oldalról.
        options |= {area_id: area_id for area_id in selected if area_id not in options}
        return self.async_show_form(
            step_id="init", data_schema=_schema(options, selected), errors=errors
        )

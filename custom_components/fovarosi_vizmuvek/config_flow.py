"""Beállítás a felületen: előbb a nyelv, majd a területek.

A Home Assistant a saját nyelvén keresi ki a szövegeket. Hogy a választott
nyelv ettől függetlenül érvényesüljön, a területválasztó lépésnek nyelvenként
külön azonosítója van, és mindkét fordítási fájl mindkét nyelvet tartalmazza.
"""

from __future__ import annotations

import logging
from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntryBaseFlow,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import CONF_AREAS, CONF_LANGUAGE, DEFAULT_LANGUAGE, DOMAIN, LANGUAGES
from .coordinator import VizmuvekConfigEntry, async_fetch, language_of
from .parser import Area, ParseError

_LOGGER = logging.getLogger(__name__)


def _select(options: dict[str, str], **config: Any) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[
                SelectOptionDict(value=value, label=label)
                for value, label in options.items()
            ],
            **config,
        )
    )


class _Steps(ConfigEntryBaseFlow):
    """Az első beállítás és a későbbi módosítás közös lépései."""

    _language = DEFAULT_LANGUAGE
    _areas: dict[str, Area] | None = None

    @property
    def _saved(self) -> dict[str, Any]:
        """A jelenlegi beállítások."""
        return {}

    async def _load_areas(self) -> dict[str, Area]:
        raise NotImplementedError

    def _finish(self, options: dict[str, Any]) -> ConfigFlowResult:
        raise NotImplementedError

    async def _language_step(
        self, step_id: str, user_input: dict[str, Any] | None
    ) -> ConfigFlowResult:
        if user_input is not None:
            self._language = user_input[CONF_LANGUAGE]
            return await self._areas_step()
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_LANGUAGE, default=language_of(self._saved)
                ): _select(LANGUAGES, mode=SelectSelectorMode.LIST)
            }
        )
        return self.async_show_form(step_id=step_id, data_schema=schema)

    async def _areas_step(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if self._areas is None:
            try:
                self._areas = await self._load_areas()
            except (aiohttp.ClientError, TimeoutError, UnicodeDecodeError) as err:
                _LOGGER.warning("A vizmuvek.hu nem érhető el: %s", err)
                return self.async_abort(reason=f"cannot_connect_{self._language}")
            except ParseError as err:
                _LOGGER.warning("A vizmuvek.hu oldala nem dolgozható fel: %s", err)
                return self.async_abort(reason=f"invalid_data_{self._language}")

        errors: dict[str, str] = {}
        if user_input is not None:
            if user_input[CONF_AREAS]:
                return self._finish({CONF_LANGUAGE: self._language, **user_input})
            errors[CONF_AREAS] = f"no_area_{self._language}"

        selected: list[str] = self._saved.get(CONF_AREAS, [])
        options = {
            area.id: area.label(self._language) for area in self._areas.values()
        }
        # Olyan terület is maradjon látható, amely időközben eltűnt az oldalról.
        options |= {area_id: area_id for area_id in selected if area_id not in options}
        schema = vol.Schema(
            {
                vol.Required(CONF_AREAS, default=selected): _select(
                    options, multiple=True, mode=SelectSelectorMode.DROPDOWN
                )
            }
        )
        return self.async_show_form(
            step_id=f"areas_{self._language}",
            data_schema=schema,
            errors=errors,
            description_placeholders={"count": str(len(self._areas))},
        )

    async def async_step_areas_hu(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Területek kiválasztása magyarul."""
        return await self._areas_step(user_input)

    async def async_step_areas_en(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Területek kiválasztása angolul."""
        return await self._areas_step(user_input)


class VizmuvekConfigFlow(_Steps, ConfigFlow, domain=DOMAIN):
    """Első beállítás."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: VizmuvekConfigEntry,
    ) -> VizmuvekOptionsFlow:
        """Nyelv és területek későbbi módosítása."""
        return VizmuvekOptionsFlow()

    async def _load_areas(self) -> dict[str, Area]:
        """A weboldalról frissen letöltött lista."""
        return (await async_fetch(self.hass)).areas

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Nyelv kiválasztása."""
        return await self._language_step("user", user_input)

    def _finish(self, options: dict[str, Any]) -> ConfigFlowResult:
        return self.async_create_entry(
            title="Fővárosi Vízművek",
            # A nyitott oldalak csak újratöltés után ismerik meg a kártyákat.
            description=f"reload_{self._language}",
            data={},
            options=options,
        )


class VizmuvekOptionsFlow(_Steps, OptionsFlowWithReload):
    """Nyelv és területek módosítása."""

    @property
    def _saved(self) -> dict[str, Any]:
        return dict(self.config_entry.options)

    async def _load_areas(self) -> dict[str, Area]:
        """A már letöltött lista; ha még nincs, a weboldalról."""
        coordinator = getattr(self.config_entry, "runtime_data", None)
        if coordinator is not None:
            return coordinator.data.areas
        return (await async_fetch(self.hass)).areas

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Nyelv kiválasztása."""
        return await self._language_step("init", user_input)

    def _finish(self, options: dict[str, Any]) -> ConfigFlowResult:
        return self.async_create_entry(data=options)

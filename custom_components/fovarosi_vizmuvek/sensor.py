"""Vízminőségi érzékelők."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfConductivity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    ATTRIBUTIONS,
    CONF_AREAS,
    DEVICE_NAMES,
    DOMAIN,
    HARDNESS_OPTIONS,
    KEY_HARDNESS,
    PARAMETERS,
    PARAMETERS_BY_KEY,
    QUALITY_URL,
    hardness_category,
)
from .coordinator import VizmuvekConfigEntry, VizmuvekCoordinator
from .parser import Area, Measurement

PARALLEL_UPDATES = 0

KEY_HARDNESS_DEGREE = "kemenyseg_nk"
KEY_HARDNESS_CATEGORY = "kemenyseg_kategoria"


def _description(key: str, unit: str) -> SensorEntityDescription:
    if key == "vezetokepesseg":
        return SensorEntityDescription(
            key=key,
            device_class=SensorDeviceClass.CONDUCTIVITY,
            native_unit_of_measurement=UnitOfConductivity.MICROSIEMENS_PER_CM,
            state_class=SensorStateClass.MEASUREMENT,
        )
    return SensorEntityDescription(
        key=key,
        native_unit_of_measurement=unit,
        state_class=SensorStateClass.MEASUREMENT,
    )


DESCRIPTIONS = (
    *(_description(param.key, param.unit) for param in PARAMETERS),
    _description(KEY_HARDNESS_DEGREE, "nk°"),
    SensorEntityDescription(
        key=KEY_HARDNESS_CATEGORY,
        device_class=SensorDeviceClass.ENUM,
        options=HARDNESS_OPTIONS,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: VizmuvekConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Érzékelők létrehozása a kiválasztott területekhez."""
    coordinator = entry.runtime_data
    async_add_entities(
        VizmuvekSensor(coordinator, area, description)
        for area_id in entry.options[CONF_AREAS]
        if (area := coordinator.data.areas.get(area_id))
        for description in DESCRIPTIONS
    )


class VizmuvekSensor(CoordinatorEntity[VizmuvekCoordinator], SensorEntity):
    """Egy terület egy paramétere."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: VizmuvekCoordinator,
        area: Area,
        description: SensorEntityDescription,
    ) -> None:
        """Előkészítés."""
        super().__init__(coordinator)
        self.entity_description = description
        self._area_id = area.id
        self._source_key = (
            KEY_HARDNESS
            if description.key in (KEY_HARDNESS_DEGREE, KEY_HARDNESS_CATEGORY)
            else description.key
        )
        # A két nyelv külön fordítási kulcs, így a Home Assistant nyelvétől
        # függetlenül a választott nyelv jelenik meg.
        language = coordinator.language
        self._attr_translation_key = f"{description.key}_{language}"
        self._attr_attribution = ATTRIBUTIONS[language]
        self._attr_unique_id = f"{area.id}:{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, area.id)},
            name=f"{DEVICE_NAMES[language]} {area.label(language)}",
            manufacturer="Fővárosi Vízművek Zrt.",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=QUALITY_URL,
        )

    @property
    def _measurement(self) -> Measurement | None:
        area = self.coordinator.data.areas.get(self._area_id)
        return area.values.get(self._source_key) if area else None

    @property
    def available(self) -> bool:
        """Csak akkor elérhető, ha az oldal közöl értéket."""
        return super().available and self._measurement is not None

    @property
    def native_value(self) -> float | str | None:
        """A mért átlag; kimutatási határ alatt maga a kimutatási határ."""
        if (measurement := self._measurement) is None:
            return None
        if self.entity_description.key == KEY_HARDNESS_CATEGORY:
            return hardness_category(measurement.value)
        if self.entity_description.key == KEY_HARDNESS_DEGREE:
            return round(measurement.value / 10, 1)
        return measurement.value

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Határérték, eredeti szöveg és az adatok időszaka."""
        attributes: dict[str, Any] = {}
        if measurement := self._measurement:
            attributes["kozolt_ertek"] = measurement.text
            attributes["kimutatasi_hatar_alatt"] = measurement.below
        param = PARAMETERS_BY_KEY.get(self.entity_description.key)
        if param and param.limit is not None:
            attributes["hatarertek"] = param.limit
        if param and param.minimum is not None:
            attributes["minimum_ertek"] = param.minimum
        details = self.coordinator.data.details
        if "period_from" in details:
            attributes["idoszak_kezdete"] = details["period_from"]
            attributes["idoszak_vege"] = details["period_to"]
        return attributes

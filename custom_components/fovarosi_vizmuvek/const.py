"""Állandók a Fővárosi Vízművek vízminőség integrációhoz."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from typing import Final

DOMAIN: Final = "fovarosi_vizmuvek"
CONF_AREAS: Final = "areas"
CONF_LANGUAGE: Final = "language"

# A megjelenés nyelve nem a Home Assistant nyelvét követi, hanem ezt.
LANGUAGES: Final[dict[str, str]] = {"hu": "Magyar", "en": "English"}
DEFAULT_LANGUAGE: Final = "hu"

BASE_URL: Final = "https://www.vizmuvek.hu"
QUALITY_URL: Final = f"{BASE_URL}/hu/kezdolap/vizminoseg-vizkemenyseg"
DETAILS_URL: Final = f"{BASE_URL}/hu/kozerdeku-adatok-uj/nfm-adatkozles"

# Az adatok 12 havi átlagok, ezért napi egy lekérdezés bőven elég.
UPDATE_INTERVAL: Final = timedelta(hours=24)
RETRY_INTERVAL: Final = timedelta(hours=1)
REQUEST_TIMEOUT: Final = 30

STORAGE_VERSION: Final = 1
SIGNAL_DATA: Final = f"{DOMAIN}_data"

FRONTEND_URL: Final = f"/{DOMAIN}"
FRONTEND_DIR: Final = "frontend"
FRONTEND_LOADER: Final = f"{FRONTEND_URL}/loader.js"

ATTRIBUTIONS: Final[dict[str, str]] = {
    "hu": "Adatforrás: Fővárosi Vízművek Zrt. (vizmuvek.hu)",
    "en": "Data: Budapest Waterworks (vizmuvek.hu)",
}
DEVICE_NAMES: Final[dict[str, str]] = {"hu": "Vízminőség", "en": "Water quality"}

KEY_HARDNESS: Final = "kemenyseg"


@dataclass(frozen=True, slots=True)
class Parameter:
    """Egy vizsgált vízminőségi paraméter.

    A határértékek az 5/2023. (I. 12.) Korm. rendelet szerintiek, ahogyan a
    Fővárosi Vízművek részletes adatközlése feltünteti őket. None: az
    adatközlés nem tüntet fel határértéket.
    """

    key: str
    label_prefix: str  # ékezet nélküli, kisbetűs címke-előtag a weboldalon
    unit: str
    limit: float | None = None
    minimum: float | None = None


PARAMETERS: Final[tuple[Parameter, ...]] = (
    Parameter(KEY_HARDNESS, "osszes kemenyseg", "mg/l CaO", 350, 50),
    Parameter("nitrat", "nitrat", "mg/l", 50),
    Parameter("nitrit", "nitrit", "mg/l", 0.1),
    Parameter("ammonium", "ammonium", "mg/l", 0.2),
    Parameter("klor", "szabad aktiv klor", "mg/l"),
    Parameter("olom", "olom", "µg/l", 10),
    Parameter("arzen", "arzen", "µg/l", 10),
    Parameter("kalcium", "kalcium", "mg/l"),
    Parameter("magnezium", "magnezium", "mg/l"),
    Parameter("vezetokepesseg", "vezetokepesseg", "µS/cm", 2500),
)
PARAMETERS_BY_KEY: Final = {param.key: param for param in PARAMETERS}

# (felső határ mg/l CaO-ban, kulcs) – a Fővárosi Vízművek besorolása szerint.
# A közös határérték (pl. 180) a magasabb kategóriába számít.
HARDNESS_CATEGORIES: Final[tuple[tuple[float, str], ...]] = (
    (40, "nagyon_lagy"),
    (80, "lagy"),
    (180, "kozepesen_kemeny"),
    (300, "kemeny"),
)
HARDNESS_HIGHEST: Final = "nagyon_kemeny"
HARDNESS_OPTIONS: Final = [key for _, key in HARDNESS_CATEGORIES] + [HARDNESS_HIGHEST]


def hardness_category(value: float) -> str:
    """Vízkeménységi kategória a mg/l CaO érték alapján."""
    for upper, key in HARDNESS_CATEGORIES:
        if value < upper or (upper == 300 and value == 300):
            return key
    return HARDNESS_HIGHEST

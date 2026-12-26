"""A vizmuvek.hu vízminőségi tábláinak feldolgozása.

Csak a Python standard könyvtárát használja, így Home Assistant nélkül is
tesztelhető. A feldolgozás a látható szövegre épül (terület neve, paraméter
neve, érték), nem a HTML osztályneveire, ezért kisebb arculati változásokat
túlél.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from html import unescape
from html.parser import HTMLParser
import re
from typing import Any
import unicodedata
from urllib.parse import urljoin

from .const import DETAILS_URL, PARAMETERS

_ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}
_DISTRICT = re.compile(r"^budapest\W+([ivxl]+)\W*\s*ker", re.IGNORECASE)
_VALUE = re.compile(r"^(<)?\s*(\d[\d\s\u00a0\u202f]*(?:[.,]\d+)?)")
_PERIOD = re.compile(r"(20\d{2})(\d{2})(\d{2})[-_](20\d{2})(\d{2})(\d{2})")


class ParseError(ValueError):
    """Az oldal nem a várt felépítésű."""


@dataclass(slots=True)
class Measurement:
    """Egy mért érték. Ha below igaz, a valódi érték value alatt van."""

    value: float
    below: bool
    text: str


@dataclass(slots=True)
class Area:
    """Egy szolgáltatási terület: budapesti kerület vagy település."""

    id: str
    name: str
    short: str
    kind: str  # "kerulet" | "telepules"
    number: int | None
    values: dict[str, Measurement] = field(default_factory=dict)

    def label(self, language: str) -> str:
        """A terület neve a választott nyelven."""
        if language == "en" and self.kind == "kerulet":
            return f"Budapest, District {self.short.partition('.')[0]}"
        return self.name

    def as_dict(self) -> dict[str, Any]:
        """JSON-ba írható alak."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Area:
        """Visszaalakítás JSON-ból."""
        values = {key: Measurement(**item) for key, item in data["values"].items()}
        return cls(**{**data, "values": values})


def normalize(text: str) -> str:
    """Kisbetűs, ékezet nélküli, egyszeres szóközökkel tagolt szöveg."""
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(plain.lower().split())


def _roman_to_int(roman: str) -> int:
    total = 0
    digits = [_ROMAN[char] for char in roman.upper()]
    for current, following in zip(digits, [*digits[1:], 0], strict=True):
        total += -current if current < following else current
    return total


def _make_area(heading: str) -> Area:
    if match := _DISTRICT.match(heading):
        roman = match.group(1).upper()
        return Area(
            id=f"budapest_{roman.lower()}_kerulet",
            name=f"Budapest, {roman}. kerület",
            short=f"{roman}. kerület",
            kind="kerulet",
            number=_roman_to_int(roman),
        )
    name = " ".join(heading.split())
    if name.isupper():  # az oldalon a települések nevei nagybetűsek
        name = re.sub(r"[^\W\d_]+", lambda word: word.group().capitalize(), name)
    return Area(
        id=re.sub(r"[^a-z0-9]+", "_", normalize(name)).strip("_"),
        name=name,
        short=name,
        kind="telepules",
        number=None,
    )


def parse_value(text: str) -> Measurement | None:
    """'< 0,04 mg/l' -> Measurement(0.04, True, ...)."""
    clean = " ".join(text.split())
    if not (match := _VALUE.match(clean)):
        return None
    number = re.sub(r"\s", "", match.group(2)).replace(",", ".")
    return Measurement(value=float(number), below=bool(match.group(1)), text=clean)


class _RowCollector(HTMLParser):
    """Táblázatsorok gyűjtése; egymásba ágyazott táblázatokat is kezel."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[list[str]] = []
        self.scripts: list[str] = []
        self.links: list[str] = []
        self._stack: list[list[str]] = []
        self._in_script = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "tr":
            self._stack.append([])
        elif tag in ("td", "th") and self._stack:
            self._stack[-1].append("")
        elif tag == "script":
            self._in_script = True
        elif tag == "a" and (href := dict(attrs).get("href")):
            self.links.append(href)

    def handle_endtag(self, tag: str) -> None:
        if tag == "tr" and self._stack:
            self.rows.append([" ".join(cell.split()) for cell in self._stack.pop()])
        elif tag == "script":
            self._in_script = False

    def handle_data(self, data: str) -> None:
        if self._in_script:
            self.scripts.append(data)
        elif self._stack and self._stack[-1]:
            self._stack[-1][-1] += f"{data} "


def _parameter_key(label: str) -> str | None:
    plain = normalize(label)
    return next((p.key for p in PARAMETERS if plain.startswith(p.label_prefix)), None)


def _areas_from_rows(rows: list[list[str]]) -> dict[str, Area]:
    areas: dict[str, Area] = {}
    current: Area | None = None
    for row in rows:
        filled = [cell for cell in row if cell]
        if len(filled) == 1 and not _parameter_key(filled[0]):
            current = _make_area(filled[0]) if len(filled[0]) <= 60 else None
        elif len(filled) >= 2 and current and (key := _parameter_key(filled[0])):
            if measurement := parse_value(filled[1]):
                current.values[key] = measurement
                if current.id:
                    areas[current.id] = current
    return areas


def parse_areas(html: str) -> dict[str, Area]:
    """Az összes kerület és település kiolvasása az oldalból."""
    collector = _RowCollector()
    collector.feed(html)
    collector.close()
    areas = _areas_from_rows(collector.rows)
    if len(areas) < 2:
        # Tartalék: ha a táblázatokat JavaScript szövegként tárolná az oldal.
        inner = _RowCollector()
        source = "".join(collector.scripts)
        source = re.sub(
            r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), source
        )
        inner.feed(source.replace('\\"', '"').replace("\\/", "/"))
        inner.close()
        areas = {**_areas_from_rows(inner.rows), **areas}
    if not areas:
        raise ParseError("Nem található vízminőségi táblázat az oldalon")
    return dict(
        sorted(
            areas.items(),
            key=lambda item: (
                item[1].kind != "kerulet",
                item[1].number or 0,
                normalize(item[1].name),
            ),
        )
    )


def parse_details(html: str) -> dict[str, str]:
    """A részletes PDF címe és az adatok időszaka az adatközlési oldalról."""
    collector = _RowCollector()
    collector.feed(html)
    collector.close()
    for href in collector.links:
        name = href.rsplit("/", 1)[-1]
        if ".pdf" not in name or "nfm-adatkozles" not in name:
            continue
        result = {"pdf_url": urljoin(DETAILS_URL, unescape(href))}
        if match := _PERIOD.search(name):
            parts = match.groups()
            result["period_from"] = "-".join(parts[:3])
            result["period_to"] = "-".join(parts[3:])
        return result
    return {}

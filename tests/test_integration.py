import json
from datetime import timedelta
from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.fovarosi_vizmuvek.const import DETAILS_URL, DOMAIN, QUALITY_URL
from custom_components.fovarosi_vizmuvek.sensor import DESCRIPTIONS
from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

from .fixture_data import DETAILS_PAGE, quality_page

AREAS = ["budapest_xi_kerulet", "tokol"]


async def _setup(hass, areas=AREAS):
    entry = MockConfigEntry(domain=DOMAIN, options={"areas": areas})
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def _start(hass, language="hu"):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    if result["type"] != "form":
        return result
    (key,) = result["data_schema"].schema
    assert key.default() == "hu"
    return await hass.config_entries.flow.async_configure(result["flow_id"], {"language": language})


@pytest.mark.parametrize(("language", "label"), [("hu", "Budapest, XI. kerület"), ("en", "Budapest, District XI")])
async def test_config_flow(hass, site, language, label):
    result = await _start(hass, language)
    assert result["step_id"] == f"areas_{language}"
    (selector,) = result["data_schema"].schema.values()
    options = {o["value"]: o["label"] for o in selector.config["options"]}
    assert len(options) == 34 and options["budapest_xi_kerulet"] == label
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"areas": []})
    assert result["errors"] == {"areas": f"no_area_{language}"}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"areas": AREAS})
    assert result["type"] == "create_entry"
    assert result["options"] == {"language": language, "areas": AREAS}
    await hass.async_block_till_done()
    assert len(hass.states.async_all("sensor")) == 24
    assert (await _start(hass))["reason"] == "single_instance_allowed"


async def test_config_flow_offline(hass, aioclient_mock):
    aioclient_mock.get(QUALITY_URL, status=503)
    assert (await _start(hass))["reason"] == "cannot_connect_hu"


async def test_config_flow_changed_page(hass, aioclient_mock):
    aioclient_mock.get(QUALITY_URL, text="<html></html>")
    assert (await _start(hass, "en"))["reason"] == "invalid_data_en"


async def test_sensors(hass, site):
    # A Home Assistant angol, az 1.0.0-val készült bejegyzésben nincs nyelv: magyar marad.
    assert hass.config.language == "en"
    await _setup(hass)
    state = hass.states.get("sensor.vizminoseg_tokol_nitrat")
    assert state.state == "15.4"
    assert state.attributes["hatarertek"] == 50
    assert state.attributes["idoszak_vege"] == "2026-09-30"
    below = hass.states.get("sensor.vizminoseg_budapest_xi_kerulet_ammonium")
    assert below.state == "0.04" and below.attributes["kimutatasi_hatar_alatt"] is True
    assert hass.states.get("sensor.vizminoseg_tokol_vizkemenyseg_besorolasa").state == "kemeny"
    assert hass.states.get("sensor.vizminoseg_tokol_kemenyseg_nemet_fokban").state == "20.7"


async def test_language_change_keeps_entity_ids(hass, site):
    entry = await _setup(hass)
    before = {s.entity_id for s in hass.states.async_all("sensor")}
    assert hass.states.get("sensor.vizminoseg_tokol_nitrat").name == "Vízminőség Tököl Nitrát"
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"language": "en"})
    assert flow["step_id"] == "areas_en"
    await hass.config_entries.options.async_configure(flow["flow_id"], {"areas": AREAS})
    await hass.async_block_till_done()
    assert {s.entity_id for s in hass.states.async_all("sensor")} == before
    state = hass.states.get("sensor.vizminoseg_tokol_nitrat")
    assert state.name == "Water quality Tököl Nitrate"
    assert state.attributes["attribution"].startswith("Data:")
    names = {d.name for d in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)}
    assert names == {"Water quality Tököl", "Water quality Budapest, District XI"}


def test_translations_complete():
    root = Path(__file__).parents[1] / "custom_components" / DOMAIN
    files = {code: json.loads((root / "translations" / f"{code}.json").read_text()) for code in ("hu", "en")}

    def paths(value, prefix=""):
        if not isinstance(value, dict):
            return {prefix}
        return set().union(*(paths(v, f"{prefix}/{k}") for k, v in value.items()))

    assert paths(files["hu"]) == paths(files["en"])
    names = {f"{d.key}_{code}" for d in DESCRIPTIONS for code in ("hu", "en")}
    assert set(files["hu"]["entity"]["sensor"]) == names
    assert set(json.loads((root / "icons.json").read_text())["entity"]["sensor"]) == names


async def test_options_remove_device(hass, site):
    entry = await _setup(hass)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"language": "hu"})
    await hass.config_entries.options.async_configure(flow["flow_id"], {"areas": ["tokol"]})
    await hass.async_block_till_done()
    assert len(dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)) == 1
    assert len(er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)) == 12


async def test_keeps_last_data_when_site_fails(hass, site):
    entry = await _setup(hass)
    site.clear_requests()
    site.get(QUALITY_URL, status=500)
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(hours=25))
    await hass.async_block_till_done(wait_background_tasks=True)
    assert entry.runtime_data.data.stale
    assert entry.runtime_data.update_interval == timedelta(hours=1)
    assert hass.states.get("sensor.vizminoseg_tokol_nitrat").state == "15.4"
    # Újraindítás leállt weboldal mellett: a mentett adatból indul.
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert entry.runtime_data.data.stale and len(entry.runtime_data.data.areas) == 34


async def test_logs_outage_and_recovery_once(hass, site, caplog):
    entry = await _setup(hass)
    caplog.set_level("INFO")
    site.clear_requests()
    site.get(QUALITY_URL, status=500)
    for _ in range(2):
        await entry.runtime_data.async_refresh()
    assert caplog.text.count("lekérdezése nem sikerült") == 1
    site.clear_requests()
    site.get(QUALITY_URL, text=quality_page())
    site.get(DETAILS_URL, text=DETAILS_PAGE)
    for _ in range(2):
        await entry.runtime_data.async_refresh()
    assert caplog.text.count("újra elérhető") == 1
    assert not entry.runtime_data.data.stale


def _scripts(hass):
    return [url for url in hass.data[DATA_EXTRA_MODULE_URL].urls if DOMAIN in url]


async def test_script_follows_entry(hass, site):
    entry = await _setup(hass)
    assert len(_scripts(hass)) == 1
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert len(_scripts(hass)) == 1
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert _scripts(hass) == []


async def test_script_removed_after_failed_start(hass, aioclient_mock):
    aioclient_mock.get(QUALITY_URL, status=500)
    entry = await _setup(hass)
    assert entry.state is ConfigEntryState.SETUP_RETRY and len(_scripts(hass)) == 1
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert _scripts(hass) == []


async def test_first_start_offline_retries(hass, aioclient_mock):
    aioclient_mock.get(QUALITY_URL, status=500)
    entry = await _setup(hass)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_websocket(hass, site, hass_ws_client):
    assert await async_setup_component(hass, DOMAIN, {})
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": f"{DOMAIN}/subscribe"})
    assert (await client.receive_json())["success"]
    assert (await client.receive_json())["event"] == {"status": "not_configured"}
    entry = await _setup(hass)
    event = (await client.receive_json())["event"]
    while event["status"] != "ok" or not event["entities"]:
        event = (await client.receive_json())["event"]
    assert event["language"] == "hu"
    assert len(event["areas"]) == 34 and event["selected"] == AREAS
    assert len(event["entities"]["tokol"]) == 12
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    while event["status"] != "not_configured":
        event = (await client.receive_json())["event"]


async def test_card_served(hass, site, hass_client):
    await _setup(hass)
    client = await hass_client()
    loader = await client.get(f"/{DOMAIN}/loader.js?v=1.0.0")
    assert loader.status == 200 and "vizmuvek-cards.js" in await loader.text()
    response = await client.get(f"/{DOMAIN}/vizmuvek-cards.js")
    assert response.status == 200 and "vizmuvek-card-editor" in await response.text()

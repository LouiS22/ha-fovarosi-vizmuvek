from datetime import timedelta

from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.fovarosi_vizmuvek.const import DOMAIN, QUALITY_URL
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

AREAS = ["budapest_xi_kerulet", "tokol"]


async def _setup(hass, areas=AREAS):
    entry = MockConfigEntry(domain=DOMAIN, options={"areas": areas})
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_config_flow(hass, site):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] == "form"
    (selector,) = result["data_schema"].schema.values()
    assert len(selector.config["options"]) == 34
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"areas": []})
    assert result["errors"] == {"areas": "no_area"}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"areas": AREAS})
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    assert len(hass.states.async_all("sensor")) == 24
    again = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert again["reason"] == "single_instance_allowed"


async def test_config_flow_offline(hass, aioclient_mock):
    aioclient_mock.get(QUALITY_URL, status=503)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["reason"] == "cannot_connect"


async def test_config_flow_changed_page(hass, aioclient_mock):
    aioclient_mock.get(QUALITY_URL, text="<html></html>")
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["reason"] == "invalid_data"


async def test_sensors(hass, site):
    hass.config.language = "hu"
    await _setup(hass)
    state = hass.states.get("sensor.vizminoseg_tokol_nitrat")
    assert state.state == "15.4"
    assert state.attributes["hatarertek"] == 50
    assert state.attributes["idoszak_vege"] == "2026-09-30"
    below = hass.states.get("sensor.vizminoseg_budapest_xi_kerulet_ammonium")
    assert below.state == "0.04" and below.attributes["kimutatasi_hatar_alatt"] is True
    assert hass.states.get("sensor.vizminoseg_tokol_vizkemenyseg_besorolasa").state == "kemeny"
    assert hass.states.get("sensor.vizminoseg_tokol_kemenyseg_nemet_fokban").state == "20.7"


async def test_options_remove_device(hass, site):
    entry = await _setup(hass)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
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
    assert hass.states.get("sensor.vizminoseg_tokol_nitrat" if hass.states.get("sensor.vizminoseg_tokol_nitrat") else "sensor.vizminoseg_tokol_nitrate").state == "15.4"
    # Újraindítás leállt weboldal mellett: a mentett adatból indul.
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert entry.runtime_data.data.stale and len(entry.runtime_data.data.areas) == 34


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
    assert response.status == 200 and "vizmuvek-attekintes-card" in await response.text()

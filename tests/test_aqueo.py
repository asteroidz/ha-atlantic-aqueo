"""Simulated Magellan replies and a real HA configuration lifecycle."""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant import config_entries
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.atlantic_aqueo.api import (
    Busy,
    Client,
    CloudError,
    LoginError,
    discover,
    number,
)
from custom_components.atlantic_aqueo.const import CONTROL, DEVICE, DOMAIN
from custom_components.atlantic_aqueo.diagnostics import (
    async_get_config_entry_diagnostics,
)

CREDS = {"username": "test@example.org", "password": "fake-password"}
CAPS = {
    87: "0",
    105011: "13",
    165: "0",
    231: "55",
    264: "40",
    265: "51",
    266: "59",
    267: "48",
    268: "215",
    270: "300",
    271: "72",
    278: "2180",
    280: "12",
    283: "true",
    293: "4",
    298: "12345",
    256: "1",
    179: "-55",
}


def setup(caps=CAPS, online=True):
    return [
        {
            "devices": [
                {
                    "deviceId": 23,
                    "modelId": 391,
                    "name": "Cellier",
                    "isAvailable": online,
                    "gatewaySerialNumber": "secret",
                    "capabilities": [
                        {"capabilityId": k, "value": v} for k, v in caps.items()
                    ],
                },
                {"deviceId": 42, "modelId": 390, "name": "Aquéo 150 L"},
                {"deviceId": 43, "modelId": 12, "name": "Aquéo 200 L"},
            ]
        }
    ]


def test_filter_and_modes():
    tanks = discover(setup())
    assert list(tanks) == [23]
    assert tanks[23].accepts(87, "3") and tanks[23].accepts(165, "1")
    assert not tanks[23].accepts(152, "1")
    assert not discover(setup(online=False))[23].accepts(165, "1")
    assert not discover(setup({87: "0", 105011: "1"}))[23].accepts(87, "3")
    assert not discover(setup({87: "0", 105011: "?"}))[23].accepts(87, "0")
    assert discover([{"devices": []}, *setup()]) == tanks
    with pytest.raises(CloudError):
        discover(setup() * 2)


@pytest.mark.parametrize("raw", [None, "NaN", "inf", "--", True, []])
def test_bad_values(raw):
    assert number(raw) is None


def session_for(*responses):
    session = MagicMock()
    replies = []
    for status, payload in responses:
        ctx = MagicMock()
        response = ctx.__aenter__.return_value
        response.status = status
        response.headers = {}
        response.json = AsyncMock(return_value=payload)
        replies.append(ctx)
    session.request.side_effect = replies
    return session


TOKEN = (200, {"access_token": "fake", "expires_in": 3600})


async def test_token_and_rate_limit():
    s = session_for(TOKEN, (401, {}), TOKEN, (200, setup()), (429, {}))
    client = Client(s, **CREDS)
    assert 23 in await client.tanks()
    assert (
        s.request.call_args_list[0].kwargs["data"]["username"]
        == "GA-PRIVATEPERSON/test@example.org"
    )
    for _ in range(2):
        with pytest.raises(Busy):
            await client.tanks()
    assert s.request.call_count == 5


async def test_auth_failure():
    with pytest.raises(LoginError):
        await Client(session_for((400, {"error": "invalid_grant"})), **CREDS).tanks()


async def test_targeted_write():
    s = session_for(TOKEN, (200, setup()), (201, 123), (200, {"state": 3}))
    with patch(
        "custom_components.atlantic_aqueo.api.asyncio.sleep", new_callable=AsyncMock
    ):
        await Client(s, **CREDS).command(23, 87, "3")
    assert s.request.call_args_list[2].kwargs["json"] == {
        "deviceId": 23,
        "capabilityId": 87,
        "value": "3",
    }
    assert s.request.call_args.args[1].endswith("/executions/123")


@pytest.mark.parametrize(
    "uid,cap,val", [(43, 165, "1"), (23, 152, "1"), (23, 87, "2"), (23, 165, "true")]
)
async def test_cannot_target_radiator_or_away(uid, cap, val):
    s = session_for(TOKEN, (200, setup()))
    with pytest.raises(CloudError):
        await Client(s, **CREDS).command(uid, cap, val)
    assert s.request.call_count == 2


async def test_flow(hass, enable_custom_integrations):
    with (
        patch.object(Client, "tanks", return_value=discover(setup())),
        patch("custom_components.atlantic_aqueo.async_setup_entry", return_value=True),
    ):
        flow = hass.config_entries.flow
        r = await flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        assert r["step_id"] == "user"
        r = await flow.async_configure(r["flow_id"], CREDS)
        assert r["step_id"] == "device"
        r = await flow.async_configure(r["flow_id"], {DEVICE: "23"})
        assert r["data"] == {**CREDS, DEVICE: 23}
        await hass.async_block_till_done()


@pytest.mark.parametrize("control", [False, True])
async def test_ha(hass, enable_custom_integrations, control):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={**CREDS, DEVICE: 23},
        unique_id="23",
        options={CONTROL: control},
    )
    entry.add_to_hass(hass)
    with (
        patch.object(Client, "tanks", return_value=discover(setup())) as fetch,
        patch.object(Client, "command") as send,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        reg = er.async_get(hass)

        def entity(domain, key):
            return reg.async_get_entity_id(domain, DOMAIN, "23_" + key)

        def state(domain, key):
            return hass.states.get(entity(domain, key)).state

        assert state("sensor", "reserve") == "72.0"
        assert float(state("sensor", "energy_298")) == 12.345
        assert state("binary_sensor", "heating") == "on"
        assert state("sensor", "mode") == "manual"
        assert bool(entity("switch", "boost")) == control
        assert bool(entity("select", "program")) == control
        if control:
            await hass.services.async_call(
                "switch",
                "turn_on",
                {"entity_id": entity("switch", "boost")},
                blocking=True,
            )
            send.assert_awaited_once_with(23, 165, "1")
            await hass.services.async_call(
                "select",
                "select_option",
                {"entity_id": entity("select", "program"), "option": "eco_plus"},
                blocking=True,
            )
            send.assert_awaited_with(23, 87, "3")
        else:
            with pytest.raises(HomeAssistantError):
                await entry.runtime_data.send(165, "1")
            send.assert_not_awaited()
        diag = json.dumps(await async_get_config_entry_diagnostics(hass, entry))
        for field in (
            "secret",
            "Cellier",
            "test@example.org",
            "fake-password",
            "deviceId",
        ):
            assert field not in diag
        fetch.return_value = discover(setup(online=False))
        await entry.runtime_data.async_refresh()
        assert state("sensor", "reserve") == "unavailable"
        assert await hass.config_entries.async_unload(entry.entry_id)


def test_blueprint():
    from homeassistant.components.blueprint.models import Blueprint
    from homeassistant.components.blueprint.schemas import BLUEPRINT_SCHEMA
    from homeassistant.util.yaml import load_yaml

    bp = Blueprint(
        load_yaml("blueprints/reserve_basse.yaml"),
        schema=BLUEPRINT_SCHEMA,
        expected_domain="automation",
    )
    assert set(bp.inputs) == {"reserve", "threshold", "notification"}


async def test_failed_execution_no_replay():
    s = session_for(TOKEN, (200, setup()), (201, 123), (200, {"state": 4}))
    with (
        patch(
            "custom_components.atlantic_aqueo.api.asyncio.sleep", new_callable=AsyncMock
        ),
        pytest.raises(CloudError),
    ):
        await Client(s, **CREDS).command(23, 165, "1")
    assert s.request.call_count == 4


async def test_correct_account_required(hass, enable_custom_integrations):
    with patch.object(Client, "tanks", return_value={}):
        flow = hass.config_entries.flow
        r = await flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        r = await flow.async_configure(r["flow_id"], CREDS)
        assert r["reason"] == "no_tank"


MORNING = {
    87: "3",
    231: "65",
    264: "64.7",
    265: "62.8",
    266: "64",
    267: "12.97",
    278: "0",
    280: "10",
    59: "18000",
    293: "5",
}


def test_measurements():
    from custom_components.atlantic_aqueo.estimates import (
        heating,
        increment,
        mean,
        minutes,
        stored,
    )

    assert round(mean(MORNING), 1) == 63.8
    assert stored(MORNING) == pytest.approx(12.52, abs=0.02)
    assert minutes(MORNING) is None
    assert heating(MORNING) is False
    assert heating({}) is None
    assert mean({264: 21, 265: 25}) is None
    assert minutes({**MORNING, 264: 28.8, 265: 28, 266: 29.9, 278: 2100}) == 240
    assert increment(2100, 120) == pytest.approx(0.07)
    assert increment(2100, 420) == 0


async def test_morning(hass, enable_custom_integrations):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={**CREDS, DEVICE: 23},
        unique_id="23",
        options={CONTROL: True},
    )
    entry.add_to_hass(hass)
    with (
        patch.object(Client, "tanks", return_value=discover(setup(MORNING))) as fetch,
        patch.object(Client, "command") as send,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        reg = er.async_get(hass)

        def entity(domain, key):
            return reg.async_get_entity_id(domain, DOMAIN, "23_" + key)

        def sensor(key):
            return hass.states.get(entity("sensor", key)).state

        assert float(sensor("probe_mean")) == 63.8
        assert float(sensor("average")) == 12.97
        assert float(sensor("stored")) == pytest.approx(12.52, abs=0.02)
        assert float(sensor("atlantic_counter_59")) == 18
        assert hass.states.get(entity("binary_sensor", "heating")).state == "off"
        heater = entity("water_heater", "tank")
        assert hass.states.get(heater).state == "eco_plus"
        attrs = hass.states.get(heater).attributes
        assert attrs["aqueo_entities"]["top"] == entity("sensor", "top")
        assert attrs["aqueo_control"] is True
        assert "manual" in attrs["operation_list"]
        await hass.services.async_call(
            "water_heater",
            "set_operation_mode",
            {"entity_id": heater, "operation_mode": "manual"},
            blocking=True,
        )
        send.assert_awaited_once_with(23, 87, "0")
        fetch.return_value = discover(setup({**MORNING, 278: 2100}))
        with patch("custom_components.atlantic_aqueo.sensor.time") as clock:
            clock.monotonic.side_effect = [1000] * 3 + [1120] * 3
            await entry.runtime_data.async_refresh()
            await entry.runtime_data.async_refresh()
        assert float(sensor("estimated_energy")) == pytest.approx(0.07)
        assert float(sensor("daily_energy")) == pytest.approx(0.07)
        assert float(sensor("daily_minutes")) == pytest.approx(2)
        assert await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
        assert float(sensor("estimated_energy")) == pytest.approx(0.07)
        assert float(sensor("daily_energy")) == pytest.approx(0.07)
        assert float(sensor("daily_minutes")) == pytest.approx(2)
        assert await hass.config_entries.async_unload(entry.entry_id)


def test_limits():
    def tank(extra):
        return discover(setup({**CAPS, **extra}))[23]

    for v in ("50", "60", "65"):
        assert tank({}).accepts(231, v)
    for v in ("49", "66", "60.5", "nan"):
        assert not tank({}).accepts(231, v)
    for changes in ({87: "3"}, {87: "4"}, {252: "58"}, {253: "61"}, {252: "bad"}):
        assert not tank(changes).accepts(231, "60")


async def test_manual_temperature(hass, enable_custom_integrations):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={**CREDS, DEVICE: 23},
        unique_id="23",
        options={CONTROL: True},
    )
    entry.add_to_hass(hass)
    with (
        patch.object(
            Client,
            "tanks",
            return_value=discover(
                setup({**CAPS, 105907: "73", 105906: "78", 231: "50"})
            ),
        ) as fetch,
        patch.object(Client, "command") as send,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        eid = er.async_get(hass).async_get_entity_id("water_heater", DOMAIN, "23_tank")
        attrs = hass.states.get(eid).attributes
        assert attrs["supported_features"] & 1
        assert attrs["requested_percent"] == 73 and attrs["applied_percent"] == 78
        assert attrs["temperature"] == 50
        await hass.services.async_call(
            "water_heater",
            "set_temperature",
            {"entity_id": eid, "temperature": 60},
            blocking=True,
        )
        send.assert_awaited_once_with(23, 231, "60")
        fetch.return_value = discover(setup({**CAPS, 87: "3"}))
        await entry.runtime_data.async_refresh()
        assert not hass.states.get(eid).attributes["supported_features"] & 1
        with pytest.raises(HomeAssistantError):
            await entry.runtime_data.send(231, "59")
        assert send.await_count == 1
        assert await hass.config_entries.async_unload(entry.entry_id)


async def test_schedule_diagnostics():
    slots = "00:00-06:00;22:00-24:00"
    caps = {
        87: "3",
        230: "1",
        237: "0,55",
        245: slots,
        251: slots,
        179: "secret",
        105012: 3,
        246: [{"start": 0, "end": 360, "deviceId": "secret"}],
        247: "test@example.org",
    }
    entry = MagicMock()
    entry.runtime_data.data = discover(setup(caps))[23]
    entry.runtime_data.last_update_success = True
    entry.runtime_data.control = False
    diag = await async_get_config_entry_diagnostics(None, entry)
    raw = diag["schedule_raw"]
    assert raw["245"] == slots == raw["251"]
    assert raw["87"] == "3" and raw["230"] == "1"
    assert raw["246"] == [{"start": 0, "end": 360}]
    assert "248" not in raw and "179" not in raw
    for private in ["secret", "test@example.org", "Cellier", "deviceId"]:
        assert private not in json.dumps(diag)
    entry.runtime_data.client.assert_not_called()


def test_no_schedule_commands():
    tank = discover(setup({87: "3", 230: "1", 245: "22:00"}))[23]
    assert not tank.accepts(245, "00:00")
    assert not tank.accepts(230, "0")


def test_week():
    from custom_components.atlantic_aqueo.schedule import schedule

    data = schedule(
        {
            87: 3,
            230: "1",
            245: "[[0,120],[120,180],[0,0]]",
            246: [],
            251: [[1380, 1440]],
        }
    )
    assert data["weekly_slots"] == [
        [[0, 180]],
        [],
        None,
        None,
        None,
        None,
        [[1380, 1440]],
    ]
    assert data["schedule_mode"] == "custom"
    assert schedule({87: 3}) == {}


def test_invalid_slots():
    from custom_components.atlantic_aqueo.schedule import day_slots

    for v in [None, "error", [[1300, 10]], [[0, 1450]], [[1, True]], [[2]], {}]:
        assert day_slots(v) is None


PROFILE = {
    **CAPS,
    87: "3",
    230: "1",
    244: "3",
    307: "480",
    330: "15",
    332: "15",
    245: "[[0,120],[1080,1440],[0,0]]",
}
OLD = [[0, 120], [1080, 1440]]
NEW = [[0, 240], [1200, 1440]]


@pytest.mark.parametrize(
    "slots",
    [
        [[0, 465]],
        [[0, 360], [300, 480]],
        [[0, 481]],
        [[1320, 360]],
        [[0, 480]] * 4,
        [],
        [[0, 1500]],
    ],
)
def test_bad_hours(slots):
    from custom_components.atlantic_aqueo.schedule import encode_day

    with pytest.raises(ValueError):
        encode_day(slots)


async def test_write_only_monday():
    s = session_for(TOKEN, (200, setup(PROFILE)), (201, 123), (200, {"state": 3}))
    with patch(
        "custom_components.atlantic_aqueo.api.asyncio.sleep", new_callable=AsyncMock
    ):
        await Client(s, **CREDS).write_day(23, 1, NEW, OLD)
    assert s.request.call_args_list[2].kwargs["json"] == {
        "deviceId": 23,
        "capabilityId": 245,
        "value": "[[0,240],[1200,1440],[0,0]]",
    }


@pytest.mark.parametrize(
    "changes", [{245: "[]"}, {230: "0"}, {307: "600"}, {330: "30"}]
)
async def test_no_stale_write(changes):
    s = session_for(TOKEN, (200, setup({**PROFILE, **changes})))
    with pytest.raises(CloudError):
        await Client(s, **CREDS).write_day(23, 1, NEW, OLD)
    assert s.request.call_count == 2


@pytest.mark.parametrize("pilot", [True, False])
async def test_service_day(hass, enable_custom_integrations, pilot):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={**CREDS, DEVICE: 23},
        unique_id="23",
        options={CONTROL: pilot},
    )
    entry.add_to_hass(hass)
    with (
        patch.object(Client, "tanks", return_value=discover(setup(PROFILE))) as fetch,
        patch.object(Client, "write_day") as write,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        eid = er.async_get(hass).async_get_entity_id("water_heater", DOMAIN, "23_tank")
        assert hass.states.get(eid).attributes["schedule_editable"] is pilot
        params = {"entity_id": eid, "day": 1, "slots": NEW, "expected": OLD}
        if pilot:
            fetch.return_value = discover(setup({**PROFILE, 245: json.dumps(NEW)}))
            await hass.services.async_call(
                DOMAIN, "set_day_schedule", params, blocking=True
            )
            write.assert_awaited_once_with(23, 1, NEW, OLD)
        else:
            with pytest.raises(HomeAssistantError):
                await hass.services.async_call(
                    DOMAIN, "set_day_schedule", params, blocking=True
                )
            write.assert_not_awaited()
        assert await hass.config_entries.async_unload(entry.entry_id)

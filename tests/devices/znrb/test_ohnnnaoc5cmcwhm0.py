"""Tests for the ohnnnaoc5cmcwhm0 air-to-water heat pump quirk."""

import json

from tuya_sharing import Manager

from tests import create_device
from tests.integration_helpers.sensor import get_sensor_default_definitions
from tuya_device_handlers.registry import QuirksRegistry

FIXTURE = "znrb_ohnnnaoc5cmcwhm0.json"


def test_quirk_adds_datapoints(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Tuya advertises only `switch`; the quirk declares all 34 datapoints."""
    device = create_device(FIXTURE)
    assert set(device.status_range) == {"switch"}
    assert set(device.function) == {"switch"}

    filled_quirks_registry.initialise_device_quirk(device)

    assert len(device.status_range) == 34
    # the 18 writable datapoints from the thing model
    assert len(device.function) == 18
    assert "cop" in device.status_range
    assert "heating_target_temp" in device.function
    # read-only datapoints are not writable
    assert "cop" not in device.function


def test_read_only_datapoints_use_core_codes(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Four read-only datapoints adopt the codes core already defines."""
    device = create_device(FIXTURE)
    filled_quirks_registry.initialise_device_quirk(device)

    for thing_model_code, core_code in (
        ("inlet_water_temp", "inlet_temp"),
        ("outlet_water_temp", "outlet_temp"),
        ("ambient_temp", "temp_around"),
        ("water_flow_rate", "flow_rate"),
    ):
        assert core_code in device.status_range
        assert thing_model_code not in device.status_range


def test_default_definitions(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The renamed ambient temperature becomes a sensor core can build.

    Only `temp_around` is asserted here: of the datapoints this quirk adds,
    it is the one core already maps for the znrb category. Descriptions for
    the rest are added in home-assistant/core#198036.
    """
    device = create_device(FIXTURE)
    assert "temp_around" not in get_sensor_default_definitions(device)

    filled_quirks_registry.initialise_device_quirk(device)

    assert "temp_around" in get_sensor_default_definitions(device)


def test_datapoint_specifications(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Ranges, scales and units come from the thing model."""
    device = create_device(FIXTURE)
    filled_quirks_registry.initialise_device_quirk(device)

    # 150..750 at scale 1 is 15.0..75.0 degrees
    assert json.loads(device.status_range["heating_target_temp"].values) == {
        "unit": "℃",
        "min": 150,
        "max": 750,
        "scale": 1,
        "step": 1,
    }
    # the energy counters report an unusual spelling of kilowatt-hour
    assert (
        json.loads(device.status_range["heating_consumption"].values)["unit"]
        == "kW*h"
    )
    assert json.loads(device.status_range["mode"].values) == {
        "range": [
            "0_hot_water",
            "1_heating",
            "2_cooling",
            "3_hot_water_heating",
            "4_hot_water_cooling",
        ]
    }


def test_mqtt(
    filled_quirks_registry: QuirksRegistry, mock_manager: Manager
) -> None:
    """Reports keyed by dpid land on the declared codes."""
    device = create_device(FIXTURE)
    mock_manager.device_map[device.id] = device
    filled_quirks_registry.initialise_device_quirk(device)

    assert "temp_around" not in device.status

    mock_manager._on_device_report(
        device.id,
        [
            {"dpId": 118, "t": 1757721600000, "value": 258},
            {"dpId": 121, "t": 1757721600000, "value": 29},
            {"dpId": 124, "t": 1757721600000, "value": 406},
            {"dpId": 2, "t": 1757721600000, "value": "1_heating"},
        ],
    )

    assert device.status["inlet_temp"] == 258
    assert device.status["temp_around"] == 29
    assert device.status["cop"] == 406
    assert device.status["mode"] == "1_heating"

"""Test device-level quirk initialisation."""

from tuya_sharing import Manager

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.binary_sensor import (
    get_binary_sensor_default_definitions,
)
from tests.integration_helpers.sensor import get_sensor_default_definitions
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_adds_datapoints(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Quirk registers the door, tamper and battery datapoints."""
    sdk_device = create_device("mcs_KajlwMlIaQUARNpb.json")
    assert sdk_device.status_range == {}

    device = apply_quirk(filled_quirks_registry, sdk_device)

    assert device.category == "mcs"
    assert set(device.status_range) == {
        "doorcontact_state",
        "temper_alarm",
        "battery_percentage",
    }
    assert device.function == {}


def test_default_definitions(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Quirk exposes door and tamper binary sensors and a battery sensor."""
    sdk_device = create_device("mcs_KajlwMlIaQUARNpb.json")
    unquirked = without_quirk(sdk_device)
    assert get_binary_sensor_default_definitions(unquirked) == {}
    assert get_sensor_default_definitions(unquirked) == {}

    device = apply_quirk(filled_quirks_registry, sdk_device)

    assert {"doorcontact_state", "temper_alarm"} <= set(
        get_binary_sensor_default_definitions(device)
    )
    assert "battery_percentage" in get_sensor_default_definitions(device)


def test_mqtt(
    filled_quirks_registry: QuirksRegistry, mock_manager: Manager
) -> None:
    """Check local strategy handling of MQTT reports."""
    sdk_device = create_device("mcs_KajlwMlIaQUARNpb.json")
    mock_manager.device_map[sdk_device.id] = sdk_device
    device = apply_quirk(filled_quirks_registry, sdk_device)

    mock_manager._on_device_report(
        device.id,
        [
            {"dpId": 101, "t": 1794096541000, "value": True},
            {"dpId": 102, "t": 1794096541000, "value": False},
            {"dpId": 103, "t": 1794096541000, "value": 100},
        ],
    )
    assert device.status["doorcontact_state"] is True
    assert device.status["temper_alarm"] is False
    assert device.status["battery_percentage"] == 100

    mock_manager._on_device_report(
        device.id,
        [{"dpId": 101, "t": 1794096550000, "value": False}],
    )
    assert device.status["doorcontact_state"] is False

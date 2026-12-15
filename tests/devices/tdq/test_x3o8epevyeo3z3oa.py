"""Test device-level quirk initialisation."""

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.sensor import get_sensor_default_definitions
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_overrides(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Quirk registers the temperature, humidity, unit and battery DPs."""
    sdk_device = create_device("tdq_x3o8epevyeo3z3oa.json")

    assert "temp_unit_convert" not in sdk_device.status_range
    assert "temp_current" not in sdk_device.status_range
    assert "humidity_value" not in sdk_device.status_range
    assert "battery_state" not in sdk_device.status_range
    assert "temp_unit_convert" not in sdk_device.function

    device = apply_quirk(filled_quirks_registry, sdk_device)

    assert "temp_unit_convert" in device.status_range
    assert "temp_current" in device.status_range
    assert "humidity_value" in device.status_range
    assert "battery_state" in device.status_range
    assert "temp_unit_convert" in device.function


def test_default_definitions(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """TDQ quirk registers explicit sensor device classes."""
    sdk_device = create_device("tdq_x3o8epevyeo3z3oa.json")
    unquirked = without_quirk(sdk_device)

    definitions = get_sensor_default_definitions(unquirked)
    assert "temp_current" not in definitions
    assert "humidity_value" not in definitions
    assert "battery_state" not in definitions

    device = apply_quirk(filled_quirks_registry, sdk_device)

    definitions = get_sensor_default_definitions(device)
    assert "temp_current" in definitions
    assert "humidity_value" in definitions
    assert "battery_state" in definitions

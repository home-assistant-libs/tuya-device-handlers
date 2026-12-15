"""Test device-level quirk initialisation."""

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.sensor import get_sensor_default_definitions
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_overrides(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Quirk registers the temperature, humidity and unit datapoints."""
    device = create_device("tdq_datzwoplui1zao16.json")

    assert "temp_current" not in device.status_range
    assert "humidity_value" not in device.status_range
    assert "temp_unit_convert" not in device.status_range
    assert "temp_unit_convert" not in device.function

    device = apply_quirk(filled_quirks_registry, device)

    assert "temp_current" in device.status_range
    assert "humidity_value" in device.status_range
    assert "temp_unit_convert" in device.status_range
    assert "temp_unit_convert" in device.function


def test_default_definitions(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """TDQ quirk exposes temperature and humidity sensors."""
    device = create_device("tdq_datzwoplui1zao16.json")
    unquirked = without_quirk(device)

    # Tuya advertises a generic socket profile, so no sensors are built.
    definitions = get_sensor_default_definitions(unquirked)
    assert "temp_current" not in definitions
    assert "humidity_value" not in definitions

    device = apply_quirk(filled_quirks_registry, device)

    definitions = get_sensor_default_definitions(device)
    assert "temp_current" in definitions
    assert "humidity_value" in definitions

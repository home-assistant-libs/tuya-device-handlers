"""Test device-level quirk initialisation for WSDCG devices."""

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.sensor import get_sensor_default_definitions
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_overrides(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Test quirk.

    adds ext&int Tem&Hum Sensor of 5065WIFI weather station & remove dpid1.
    """
    sdk_device = create_device("wsdcg_cddnp6k9u7qkusve.json")

    assert sdk_device.category == "wsdcg"
    assert "va_temperature" in sdk_device.status_range
    assert "temp_current" not in sdk_device.status_range
    assert "humidity_value" not in sdk_device.status_range
    assert "temp_current_external_1" not in sdk_device.status_range
    assert "humidity_outdoor_1" not in sdk_device.status_range
    assert "temp_current_external_2" not in sdk_device.status_range
    assert "humidity_outdoor_2" not in sdk_device.status_range
    assert "temp_current_external_3" not in sdk_device.status_range
    assert "humidity_outdoor_3" not in sdk_device.status_range

    device = apply_quirk(filled_quirks_registry, sdk_device)

    assert sdk_device.category == "qxj"
    assert "va_temperature" not in device.status_range
    assert "temp_current" in sdk_device.status_range
    assert "humidity_value" in sdk_device.status_range
    assert "temp_current_external_1" in sdk_device.status_range
    assert "humidity_outdoor_1" in sdk_device.status_range
    assert "temp_current_external_2" in sdk_device.status_range
    assert "humidity_outdoor_2" in sdk_device.status_range
    assert "temp_current_external_3" in sdk_device.status_range
    assert "humidity_outdoor_3" in sdk_device.status_range


def test_default_definitions(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Test quirk.

    adds ext&int Tem&Hum Sensor of 5065WIFI weather station & remove dpid1.
    """
    sdk_device = create_device("wsdcg_cddnp6k9u7qkusve.json")
    unquirked = without_quirk(sdk_device)

    definitions = get_sensor_default_definitions(unquirked)
    assert "va_temperature" in definitions
    assert "temp_current" not in definitions
    assert "humidity_value" not in definitions
    assert "temp_current_external_1" not in definitions
    assert "humidity_outdoor_1" not in definitions
    assert "temp_current_external_2" not in definitions
    assert "humidity_outdoor_2" not in definitions
    assert "temp_current_external_3" not in definitions
    assert "humidity_outdoor_3" not in definitions

    device = apply_quirk(filled_quirks_registry, sdk_device)

    definitions = get_sensor_default_definitions(device)
    assert "va_temperature" not in definitions
    assert "temp_current" in definitions
    assert "humidity_value" in definitions
    assert "temp_current_external_1" in definitions
    assert "humidity_outdoor_1" in definitions
    assert "temp_current_external_2" in definitions
    assert "humidity_outdoor_2" in definitions
    assert "temp_current_external_3" in definitions
    assert "humidity_outdoor_3" in definitions

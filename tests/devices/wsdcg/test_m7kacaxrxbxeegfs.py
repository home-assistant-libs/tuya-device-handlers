"""Test device-level quirk initialisation for WSDCG devices."""

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.sensor import get_sensor_default_definitions
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_overrides(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Tem&Hum Sensor with Probe registers the temp_current DP."""
    sdk_device = create_device("wsdcg_m7kacaxrxbxeegfs.json")

    assert "va_temperature" in sdk_device.status_range
    assert "ext_temp" not in sdk_device.status_range

    device = apply_quirk(filled_quirks_registry, sdk_device)

    assert "va_temperature" in device.status_range
    assert "ext_temp" in device.status_range


def test_default_definitions(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Tem&Hum Sensor with Probe exposes both temperature sensors."""
    sdk_device = create_device("wsdcg_m7kacaxrxbxeegfs.json")
    unquirked = without_quirk(sdk_device)

    definitions = get_sensor_default_definitions(unquirked)
    assert "va_temperature" in definitions
    assert "ext_temp" not in definitions

    device = apply_quirk(filled_quirks_registry, sdk_device)

    definitions = get_sensor_default_definitions(device)
    assert "va_temperature" in definitions
    assert "ext_temp" in definitions

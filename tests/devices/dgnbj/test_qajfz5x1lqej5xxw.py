"""Test device-level quirk initialisation for the 5 in 1 tester (dgnbj)."""

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.sensor import get_sensor_default_definitions
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_overrides(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The 5 in 1 tester registers the ph_current DP."""
    sdk_device = create_device("dgnbj_qajfz5x1lqej5xxw.json")

    assert "temp_current" in sdk_device.status_range
    assert "ph_current" not in sdk_device.status_range

    device = apply_quirk(filled_quirks_registry, sdk_device)

    assert "temp_current" in device.status_range
    assert "ph_current" in device.status_range


def test_default_definitions(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The 5 in 1 tester exposes the pH sensor after the quirk."""
    sdk_device = create_device("dgnbj_qajfz5x1lqej5xxw.json")
    unquirked = without_quirk(sdk_device)

    definitions = get_sensor_default_definitions(unquirked)
    assert "temp_current" in definitions
    assert "ph_current" not in definitions

    device = apply_quirk(filled_quirks_registry, sdk_device)

    definitions = get_sensor_default_definitions(device)
    assert "temp_current" in definitions
    assert "ph_current" in definitions

"""Tests for the Hama thermostat quirk (product_id h4cgnbzg)."""

from unittest.mock import patch

from tests import create_device
from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.registry import QuirksRegistry
from tuya_device_handlers.type_information import IntegerTypeInformation


def test_quirk_adds_current_temperature(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """DP 102 (temp_current) is recognized and scaled to degrees Celsius."""
    device = create_device("wk_h4cgnbzg.json")

    # Without the quirk, temp_current is unknown.
    with patch.dict(TUYA_QUIRKS_REGISTRY._quirks, clear=True):
        assert (
            IntegerTypeInformation.find_dpcode(device, "temp_current")
            is None
        )

    # With the quirk, DP 102 is recognized as an integer datapoint.
    filled_quirks_registry.initialise_device_quirk(device)

    device.status["temp_current"] = 125

    type_information = IntegerTypeInformation.find_dpcode(
        device, "temp_current"
    )

    assert type_information is not None
    assert type_information.dpcode == "temp_current"
    assert type_information.scale == 1
    assert type_information.unit == "℃"

    # Raw value 125 represents 12.5 °C.
    assert type_information.read_device_value(device) == 12.5

"""Test the Smart WiFi TRV 16 mode enum quirk."""

import json

import pytest

from tests import apply_quirk, create_device
from tuya_device_handlers.definition.climate import get_default_definition
from tuya_device_handlers.helpers.homeassistant import (
    TuyaClimateHVACMode,
    TuyaUnitOfTemperature,
)
from tuya_device_handlers.registry import QuirksRegistry


@pytest.mark.parametrize("mode", ["home", "temporary"])
def test_missing_modes_are_presets(
    filled_quirks_registry: QuirksRegistry, mode: str
) -> None:
    """The missing modes are exposed as presets, `auto` stays an HVAC mode."""
    sdk_device = create_device("wk_ihedujbuli6hsx9b.json")
    before = json.loads(sdk_device.status_range["mode"].values)["range"]
    assert before == ["auto"]

    device = apply_quirk(filled_quirks_registry, sdk_device)

    definition = get_default_definition(device, TuyaUnitOfTemperature.CELSIUS)
    assert definition.hvac_mode_wrapper is not None
    assert definition.preset_wrapper is not None
    assert definition.preset_wrapper.options == ["home", "temporary"]

    device.status["mode"] = mode
    assert definition.hvac_mode_wrapper.read_device_status(device) is None
    assert definition.preset_wrapper.read_device_status(device) == mode

    device.status["mode"] = "auto"
    assert (
        definition.hvac_mode_wrapper.read_device_status(device)
        is TuyaClimateHVACMode.HEAT_COOL
    )
    assert definition.preset_wrapper.read_device_status(device) is None

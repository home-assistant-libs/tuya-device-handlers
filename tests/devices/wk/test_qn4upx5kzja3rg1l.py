"""Test device-level quirk initialisation."""

from tests import apply_quirk, create_device, without_quirk
from tuya_device_handlers.definition.climate import get_default_definition
from tuya_device_handlers.helpers.homeassistant import (
    TuyaClimateHVACMode,
    TuyaUnitOfTemperature,
)
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Test quirk adds the missing `heat` mode value."""
    sdk_device = create_device("wk_qn4upx5kzja3rg1l.json")
    unquirked = without_quirk(sdk_device)
    assert sdk_device.status["mode"] == "heat"

    definition = get_default_definition(
        unquirked, TuyaUnitOfTemperature.CELSIUS
    )
    assert definition is not None
    assert definition.hvac_mode_wrapper is not None
    assert definition.hvac_mode_wrapper.options == [
        TuyaClimateHVACMode.HEAT_COOL
    ]
    assert definition.hvac_mode_wrapper.read_device_status(unquirked) is None

    device = apply_quirk(filled_quirks_registry, sdk_device)

    definition = get_default_definition(device, TuyaUnitOfTemperature.CELSIUS)
    assert definition is not None
    assert definition.hvac_mode_wrapper is not None
    assert definition.hvac_mode_wrapper.options == [
        TuyaClimateHVACMode.HEAT_COOL,
        TuyaClimateHVACMode.HEAT,
    ]
    assert (
        definition.hvac_mode_wrapper.read_device_status(device)
        == TuyaClimateHVACMode.HEAT
    )

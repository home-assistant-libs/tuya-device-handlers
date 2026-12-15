"""Test device-level quirk initialisation."""

from tests import apply_quirk, create_device, without_quirk
from tuya_device_handlers.definition.climate import get_default_definition
from tuya_device_handlers.helpers.homeassistant import TuyaUnitOfTemperature
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Test quirk adds temp_current (reported in tenths of a degree)."""
    sdk_device = create_device("wk_lmtejj3f4kafi2k1.json")
    unquirked = without_quirk(sdk_device)
    assert sdk_device.status["temp_current"] == 215

    definition = get_default_definition(
        unquirked, TuyaUnitOfTemperature.CELSIUS
    )
    assert definition is not None
    # DP 105 is not declared by the cloud
    assert definition.current_temperature_wrapper is None

    device = apply_quirk(filled_quirks_registry, sdk_device)

    definition = get_default_definition(device, TuyaUnitOfTemperature.CELSIUS)
    assert definition is not None
    assert definition.current_temperature_wrapper is not None
    assert (
        definition.current_temperature_wrapper.read_device_status(device)
        == 21.5
    )

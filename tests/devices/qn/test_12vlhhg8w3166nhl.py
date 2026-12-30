"""Test device-level quirk initialisation for the 12vlhhg8w3166nhl heater."""

from tests import apply_quirk, create_device, without_quirk
from tuya_device_handlers.definition.climate import (
    get_default_definition as get_climate_definition,
)
from tuya_device_handlers.helpers.homeassistant import TuyaUnitOfTemperature
from tuya_device_handlers.registry import QuirksRegistry


def test_panel_heater_exposes_current_temperature(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Test temp_current is read as a temperature."""
    sdk_device = create_device("qn_12vlhhg8w3166nhl.json")
    unquirked = without_quirk(sdk_device)

    definition = get_climate_definition(
        unquirked, TuyaUnitOfTemperature.CELSIUS
    )
    assert definition.current_temperature_wrapper is None

    device = apply_quirk(filled_quirks_registry, sdk_device)

    definition = get_climate_definition(device, TuyaUnitOfTemperature.CELSIUS)
    assert definition.current_temperature_wrapper is not None
    assert (
        definition.current_temperature_wrapper.read_device_status(device) == 19
    )

"""Test the ibmmirhhq62mmf1g Pioneer Wall AC Fahrenheit temp_set quirk."""

from tests import apply_quirk, create_device, without_quirk
from tuya_device_handlers.definition.climate import (
    get_default_definition as get_climate_definition,
)
from tuya_device_handlers.device_wrapper.common import DPCodeIntegerWrapper
from tuya_device_handlers.helpers.homeassistant import TuyaUnitOfTemperature
from tuya_device_handlers.registry import QuirksRegistry

FIXTURE = "kt_ibmmirhhq62mmf1g.json"


def test_fahrenheit_temp_set(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The quirk fixes the unit and range of a Fahrenheit temp_set."""
    sdk_device = create_device(FIXTURE)
    unquirked = without_quirk(sdk_device)

    climate_definition = get_climate_definition(
        unquirked, TuyaUnitOfTemperature.FAHRENHEIT
    )
    assert climate_definition is not None
    set_temperature_wrapper = climate_definition.set_temperature_wrapper
    assert set_temperature_wrapper is not None
    # 740 with the cloud-declared Celsius unit: 74C, shown as 165F
    assert set_temperature_wrapper.read_device_status(unquirked) == 74
    assert set_temperature_wrapper.native_unit == "℃"

    device = apply_quirk(filled_quirks_registry, sdk_device)

    climate_definition = get_climate_definition(
        device, TuyaUnitOfTemperature.FAHRENHEIT
    )
    assert climate_definition is not None
    set_temperature_wrapper = climate_definition.set_temperature_wrapper
    assert set_temperature_wrapper is not None
    # 740 with the corrected Fahrenheit unit: 74F
    assert set_temperature_wrapper.read_device_status(device) == 74
    assert isinstance(set_temperature_wrapper, DPCodeIntegerWrapper)
    assert set_temperature_wrapper.native_unit == "℉"
    assert set_temperature_wrapper.type_information.min == 610
    assert set_temperature_wrapper.type_information.max == 880
    assert "temp_set_f" not in device.status_range
    assert "temp_set_f" not in device.function


def test_update_commands(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Setting the temperature writes 10x the Fahrenheit value."""
    sdk_device = create_device(FIXTURE)
    device = apply_quirk(filled_quirks_registry, sdk_device)

    climate_definition = get_climate_definition(
        device, TuyaUnitOfTemperature.FAHRENHEIT
    )
    assert climate_definition is not None
    set_temperature_wrapper = climate_definition.set_temperature_wrapper
    assert set_temperature_wrapper is not None
    assert set_temperature_wrapper.get_update_commands(device, 72) == [
        {"code": "temp_set", "value": 720}
    ]

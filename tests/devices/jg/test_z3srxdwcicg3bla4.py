"""Test device-level quirk initialisation."""

from tuya_sharing import Manager

from tests import apply_quirk, create_device
from tuya_device_handlers.definition.climate import (
    get_default_definition as get_climate_definition,
)
from tuya_device_handlers.helpers.homeassistant import TuyaUnitOfTemperature
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_overrides_category(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Quirk overrides the category and adds the beer zone datapoints."""
    sdk_device = create_device("jg_z3srxdwcicg3bla4.json")
    assert sdk_device.category == "jg"
    function = dict(sdk_device.function)
    status_range = dict(sdk_device.status_range)
    for dpcode in ("temp_set_beer", "temp_current_beer", "heating_door"):
        assert dpcode not in sdk_device.status_range

    device = apply_quirk(filled_quirks_registry, sdk_device)

    assert device.category == "kt"
    # The cloud datapoints are left untouched
    for dpcode, value in function.items():
        assert device.function[dpcode] == value
    for dpcode, value in status_range.items():
        assert device.status_range[dpcode] == value
    # The beer zone datapoints are added
    assert set(device.function) - set(function) == {
        "temp_set_beer",
        "heating_door",
    }
    assert set(device.status_range) - set(status_range) == {
        "temp_set_beer",
        "temp_current_beer",
        "heating_door",
    }


def test_climate_definition(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The cooler datapoints fit the default climate definition."""
    sdk_device = create_device("jg_z3srxdwcicg3bla4.json")
    device = apply_quirk(filled_quirks_registry, sdk_device)

    climate_definition = get_climate_definition(
        device, TuyaUnitOfTemperature.CELSIUS
    )
    assert climate_definition is not None
    assert climate_definition.temperature_unit == TuyaUnitOfTemperature.CELSIUS

    switch_wrapper = climate_definition.switch_wrapper
    assert switch_wrapper is not None
    assert switch_wrapper.read_device_status(device) is True

    current_temperature_wrapper = climate_definition.current_temperature_wrapper
    assert current_temperature_wrapper is not None
    assert current_temperature_wrapper.read_device_status(device) == 11

    set_temperature_wrapper = climate_definition.set_temperature_wrapper
    assert set_temperature_wrapper is not None
    assert set_temperature_wrapper.read_device_status(device) == 11
    assert set_temperature_wrapper.native_unit == "℃"
    assert set_temperature_wrapper.min_value == 5
    assert set_temperature_wrapper.max_value == 20

    # The cooler has no mode datapoint: it is either off or cooling.
    assert climate_definition.hvac_mode_wrapper is None
    assert climate_definition.preset_wrapper is None


def test_mqtt(
    filled_quirks_registry: QuirksRegistry, mock_manager: Manager
) -> None:
    """Reports keyed by dpid update the beer zone datapoints."""
    device = create_device("jg_z3srxdwcicg3bla4.json")
    mock_manager.device_map[device.id] = device
    filled_quirks_registry.initialise_device_quirk(device)

    for dpcode in ("temp_set_beer", "temp_current_beer", "heating_door"):
        assert dpcode not in device.status

    mock_manager._on_device_report(
        device.id,
        [
            {"dpId": 101, "t": 1757721600000, "value": -4},
            {"dpId": 102, "t": 1757721600000, "value": -2},
            {"dpId": 103, "t": 1757721600000, "value": True},
        ],
    )
    assert device.status["temp_set_beer"] == -4
    assert device.status["temp_current_beer"] == -2
    assert device.status["heating_door"] is True

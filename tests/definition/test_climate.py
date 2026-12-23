"""Tests for climate definition."""

import pytest

from tests import create_device, without_quirk
from tuya_device_handlers.definition.climate import (
    get_default_definition,
    get_infrared_ac_definition,
)
from tuya_device_handlers.device_wrapper.climate import (
    InfraredAcFanModeWrapper,
    InfraredAcHVACModeWrapper,
    InfraredAcPowerWrapper,
    InfraredAcTemperatureWrapper,
)
from tuya_device_handlers.device_wrapper.common import (
    DPCodeBooleanWrapper,
    DPCodeEnumWrapper,
    DPCodeIntegerWrapper,
)
from tuya_device_handlers.helpers.homeassistant import TuyaUnitOfTemperature


@pytest.mark.parametrize(
    "unit", [TuyaUnitOfTemperature.CELSIUS, TuyaUnitOfTemperature.FAHRENHEIT]
)
def test_get_default_definition(unit: TuyaUnitOfTemperature) -> None:
    """Test get_default_definition."""
    device = without_quirk(create_device("kt_5wnlzekkstwcdsvm.json"))
    assert (definition := get_default_definition(device, unit))
    assert not definition.current_humidity_wrapper
    assert isinstance(
        definition.current_temperature_wrapper, DPCodeIntegerWrapper
    )
    assert isinstance(definition.set_temperature_wrapper, DPCodeIntegerWrapper)
    assert isinstance(definition.fan_mode_wrapper, DPCodeEnumWrapper)
    assert not definition.hvac_mode_wrapper
    assert not definition.preset_wrapper
    assert isinstance(definition.switch_wrapper, DPCodeBooleanWrapper)
    assert not definition.swing_wrapper
    assert not definition.target_humidity_wrapper


@pytest.mark.parametrize(
    "unit", [TuyaUnitOfTemperature.CELSIUS, TuyaUnitOfTemperature.FAHRENHEIT]
)
def test_get_default_definition_with_convert(
    unit: TuyaUnitOfTemperature,
) -> None:
    """Test get_default_definition."""
    device = without_quirk(create_device("wk_B0eP8qYAdpUo4yR9.json"))
    assert (definition := get_default_definition(device, unit))
    assert not definition.current_humidity_wrapper
    assert isinstance(
        definition.current_temperature_wrapper, DPCodeIntegerWrapper
    )
    assert isinstance(definition.set_temperature_wrapper, DPCodeIntegerWrapper)
    assert not definition.fan_mode_wrapper
    assert not definition.hvac_mode_wrapper
    assert not definition.preset_wrapper
    assert not definition.switch_wrapper
    assert not definition.swing_wrapper
    assert not definition.target_humidity_wrapper


@pytest.mark.parametrize(
    "fixture",
    ["infrared_ac_47peys.json", "infrared_ac_qzktzhehinzsz2je.json"],
)
def test_get_infrared_ac_definition(fixture: str) -> None:
    """Test the climate definition for infrared AC remotes."""
    device = without_quirk(create_device(fixture))

    assert (definition := get_infrared_ac_definition(device))
    assert not definition.current_humidity_wrapper
    assert not definition.current_temperature_wrapper
    assert isinstance(definition.fan_mode_wrapper, InfraredAcFanModeWrapper)
    assert definition.fan_mode_wrapper.options == [
        "auto",
        "low",
        "medium",
        "high",
    ]
    assert isinstance(definition.hvac_mode_wrapper, InfraredAcHVACModeWrapper)
    assert definition.hvac_mode_wrapper.options == [
        "cool",
        "heat",
        "auto",
        "fan_only",
        "dry",
    ]
    assert isinstance(
        definition.set_temperature_wrapper, InfraredAcTemperatureWrapper
    )
    assert definition.set_temperature_wrapper.min_value == 16
    assert definition.set_temperature_wrapper.max_value == 30
    assert definition.set_temperature_wrapper.value_step == 1
    assert not definition.preset_wrapper
    assert not definition.swing_wrapper
    assert isinstance(definition.switch_wrapper, InfraredAcPowerWrapper)
    assert not definition.target_humidity_wrapper
    assert definition.temperature_unit == TuyaUnitOfTemperature.CELSIUS


@pytest.mark.parametrize("missing_dpcode", ["PowerOn", "PowerOff", "M"])
def test_get_infrared_ac_definition_requires_core_commands(
    missing_dpcode: str,
) -> None:
    """Test infrared AC definitions require power and mode commands."""
    device = without_quirk(create_device("infrared_ac_47peys.json"))
    device.function.pop(missing_dpcode)

    assert get_infrared_ac_definition(device) is None

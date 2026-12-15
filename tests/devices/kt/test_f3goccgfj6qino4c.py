"""Test the f3goccgfj6qino4c air conditioner mode and fan speed quirk."""

from unittest.mock import patch

import pytest
from tuya_sharing import Manager

from tests import apply_quirk, create_device, without_quirk
from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.definition.climate import get_default_definition
from tuya_device_handlers.helpers.homeassistant import (
    TuyaClimateHVACMode,
    TuyaUnitOfTemperature,
)
from tuya_device_handlers.registry import QuirksRegistry

FIXTURE = "kt_f3goccgfj6qino4c.json"


def test_initial_status(filled_quirks_registry: QuirksRegistry) -> None:
    """Raw `hot` and `level_4` read as heat and mid_high."""
    device = create_device(FIXTURE)
    unquirked = without_quirk(device)
    with patch.dict(TUYA_QUIRKS_REGISTRY._quirks, clear=True):
        definition = get_default_definition(
            unquirked, TuyaUnitOfTemperature.CELSIUS
        )
        assert definition.hvac_mode_wrapper is not None
        assert definition.fan_mode_wrapper is not None
        assert (
            definition.hvac_mode_wrapper.read_device_status(unquirked) is None
        )
        assert definition.fan_mode_wrapper.read_device_status(unquirked) is None

    device = apply_quirk(filled_quirks_registry, device)
    assert device.status["mode"] == "heat"
    assert device.status["fan_speed_enum"] == "mid_high"

    definition = get_default_definition(device, TuyaUnitOfTemperature.CELSIUS)
    assert definition.hvac_mode_wrapper is not None
    assert definition.fan_mode_wrapper is not None
    assert (
        definition.hvac_mode_wrapper.read_device_status(device)
        == TuyaClimateHVACMode.HEAT
    )
    assert definition.fan_mode_wrapper.read_device_status(device) == "mid_high"


@pytest.mark.parametrize(
    ("dpid", "dpcode", "raw_value", "expected"),
    [
        pytest.param(4, "mode", "hot", "heat", id="mode-hot"),
        pytest.param(4, "mode", "wind", "fan", id="mode-wind"),
        pytest.param(4, "mode", "cold", "cold", id="mode-cold"),
        pytest.param(4, "mode", "wet", "wet", id="mode-wet"),
        pytest.param(5, "fan_speed_enum", "level_2", "low_mid", id="fan-l2"),
        pytest.param(5, "fan_speed_enum", "middle", "mid", id="fan-middle"),
        pytest.param(5, "fan_speed_enum", "level_4", "mid_high", id="fan-l4"),
        pytest.param(5, "fan_speed_enum", "strong", "turbo", id="fan-strong"),
        pytest.param(5, "fan_speed_enum", "low", "low", id="fan-low"),
    ],
)
def test_mqtt_status(
    filled_quirks_registry: QuirksRegistry,
    mock_manager: Manager,
    dpid: int,
    dpcode: str,
    raw_value: str,
    expected: str,
) -> None:
    """Raw codes pushed by the device are mapped to the standard values."""
    device = create_device(FIXTURE)
    filled_quirks_registry.initialise_device_quirk(device)
    mock_manager.device_map[device.id] = device

    mock_manager._on_device_report(
        device.id,
        [{"dpId": dpid, "t": 1794100000000, "value": raw_value}],
    )
    assert device.status[dpcode] == expected


def test_update_commands(filled_quirks_registry: QuirksRegistry) -> None:
    """Commands keep using the standard values the cloud declares."""
    device = create_device(FIXTURE)
    device = apply_quirk(filled_quirks_registry, device)
    definition = get_default_definition(device, TuyaUnitOfTemperature.CELSIUS)
    assert definition.hvac_mode_wrapper is not None
    assert definition.fan_mode_wrapper is not None

    assert definition.hvac_mode_wrapper.get_update_commands(
        device, TuyaClimateHVACMode.HEAT
    ) == [{"code": "mode", "value": "heat"}]
    assert definition.fan_mode_wrapper.get_update_commands(
        device, "mid_high"
    ) == [{"code": "fan_speed_enum", "value": "mid_high"}]

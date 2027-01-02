"""Test device-level quirk initialisation."""

from tuya_sharing import Manager

from tests import apply_quirk, create_device, without_quirk
from tuya_device_handlers.definition import climate, sensor
from tuya_device_handlers.device_wrapper.common import DPCodeIntegerWrapper
from tuya_device_handlers.helpers.homeassistant import TuyaUnitOfTemperature
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk(
    filled_quirks_registry: QuirksRegistry, mock_manager: Manager
) -> None:
    """Test room and floor temperature reports reach their definitions."""
    sdk_device = create_device("wk_tqS7rb8AmQtwAza1.json")
    mock_manager.device_map[sdk_device.id] = sdk_device
    unquirked = without_quirk(sdk_device)

    # Neither sensor is declared by the cloud
    climate_definition = climate.get_default_definition(
        unquirked, TuyaUnitOfTemperature.CELSIUS
    )
    assert climate_definition is not None
    assert climate_definition.current_temperature_wrapper is None
    assert (
        sensor.get_default_definition(
            unquirked, "outtemp", (DPCodeIntegerWrapper,)
        )
        is None
    )

    device = apply_quirk(filled_quirks_registry, sdk_device)

    # As reported by a real device
    mock_manager._on_device_report(
        device.id,
        [
            {"dpId": 105, "t": 1798852293055, "value": 225},
            {"dpId": 106, "t": 1798852303109, "value": 255},
        ],
    )

    climate_definition = climate.get_default_definition(
        device, TuyaUnitOfTemperature.CELSIUS
    )
    assert climate_definition is not None
    room = climate_definition.current_temperature_wrapper
    assert room is not None
    assert room.read_device_status(device) == 22.5

    floor_definition = sensor.get_default_definition(
        device, "outtemp", (DPCodeIntegerWrapper,)
    )
    assert floor_definition is not None
    assert floor_definition.sensor_wrapper.read_device_status(device) == 25.5

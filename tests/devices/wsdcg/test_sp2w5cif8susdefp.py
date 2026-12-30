"""Tests for the Weather Forecast station with three remote probes."""

from tuya_sharing import Manager

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.sensor import get_sensor_default_definitions
from tuya_device_handlers.registry import QuirksRegistry


def test_station_reports(
    filled_quirks_registry: QuirksRegistry, mock_manager: Manager
) -> None:
    """Replace the stale cloud temperature and route reports by probe."""
    sdk_device = create_device("wsdcg_sp2w5cif8susdefp.json")
    unquirked = without_quirk(sdk_device)
    before = get_sensor_default_definitions(unquirked)
    assert set(before) == {"va_temperature"}
    assert (
        before["va_temperature"].sensor_wrapper.read_device_status(unquirked)
        == -20
    )

    device = apply_quirk(filled_quirks_registry, sdk_device)
    sensors = get_sensor_default_definitions(device)
    indoor = sensors["va_temperature"].sensor_wrapper
    assert indoor.read_device_status(device) is None
    assert not sdk_device.function

    mock_manager.device_map[sdk_device.id] = sdk_device
    mock_manager._on_device_report(
        sdk_device.id,
        [
            {"dpId": 101, "value": 269},
            {"dpId": 102, "value": 410},
            {"dpId": 103, "value": -157},
            {"dpId": 104, "value": 700},
            {"dpId": 105, "value": 47},
            {"dpId": 106, "value": 520},
            {"dpId": 107, "value": 0},
            {"dpId": 108, "value": 0},
            {"dpId": 1, "value": -200},
        ],
    )
    assert {
        code: definition.sensor_wrapper.read_device_status(device)
        for code, definition in sensors.items()
    } == {
        "va_temperature": 26.9,
        "va_humidity": 41,
        "temp_current_external_1": -15.7,
        "humidity_outdoor_1": 70,
        "temp_current_external_2": 4.7,
        "humidity_outdoor_2": 52,
        "temp_current_external_3": 0,
        "humidity_outdoor_3": 0,
    }

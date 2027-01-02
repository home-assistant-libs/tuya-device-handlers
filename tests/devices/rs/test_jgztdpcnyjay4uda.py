"""Test device-level quirk initialisation."""

from tuya_sharing import Manager

from tests import apply_quirk, create_device
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_adds_missing_datapoints(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Quirk registers the 33 datapoints missing from the cloud model."""
    sdk_device = create_device("rs_jgztdpcnyjay4uda.json")
    assert "waterlever" not in sdk_device.status_range
    assert "water_level" not in sdk_device.function
    assert 112 not in sdk_device.local_strategy

    device = apply_quirk(filled_quirks_registry, sdk_device)

    assert "waterlever" in device.status_range
    assert device.status_range["waterlever"].type == "Enum"
    assert "work_state" in device.status_range
    assert "water_level" in device.function
    assert 112 in sdk_device.local_strategy
    assert sdk_device.local_strategy[112]["status_code"] == "waterlever"
    assert sdk_device.local_strategy[17]["status_code"] == "water_level"
    assert len(sdk_device.local_strategy) == 40
    assert len(device.status_range) == 40


def test_mqtt(
    filled_quirks_registry: QuirksRegistry, mock_manager: Manager
) -> None:
    """Reports for the added dpIds are decoded into device.status."""
    sdk_device = create_device("rs_jgztdpcnyjay4uda.json")
    mock_manager.device_map[sdk_device.id] = sdk_device
    device = apply_quirk(filled_quirks_registry, sdk_device)
    assert "waterlever" not in device.status

    mock_manager._on_device_report(
        device.id,
        [
            {"dpId": 5, "t": 1767350400000, "value": "0"},
            {"dpId": 17, "t": 1767350400000, "value": "75"},
            {"dpId": 112, "t": 1767350400000, "value": "50"},
            {"dpId": 104, "t": 1767350400000, "value": "f1"},
            {"dpId": 106, "t": 1767350400000, "value": 3000},
            {"dpId": 999, "t": 1767350400000, "value": 1},
        ],
    )
    assert device.status["work_state"] == "0"
    assert device.status["water_level"] == "75"
    assert device.status["waterlever"] == "50"
    assert device.status["s_mode"] == "f1"
    assert device.status["power_w"] == 3000
    assert 999 not in sdk_device.local_strategy

    mock_manager._on_device_report(
        device.id,
        [{"dpId": 112, "t": 1767350460000, "value": "25"}],
    )
    assert device.status["waterlever"] == "25"

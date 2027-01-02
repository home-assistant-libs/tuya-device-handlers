"""Test the Smart Pet Feeder fault quirk."""

import pytest
from tuya_sharing import Manager

from tests import apply_quirk, create_device, without_quirk
from tuya_device_handlers.definition.binary_sensor import get_default_definition
from tuya_device_handlers.registry import QuirksRegistry

_FIXTURE = "cwwsq_xrmz72mcfa17gmn4.json"
_LABELS = ("food_shortage", "feed_blockage", "low_water", "yuliangbuzu")


def test_fault_ignored_without_quirk(mock_manager: Manager) -> None:
    """Without the quirk, reports for dpid 13 are dropped."""
    sdk_device = create_device(_FIXTURE)
    mock_manager.device_map[sdk_device.id] = sdk_device
    device = without_quirk(sdk_device)

    mock_manager._on_device_report(
        device.id, [{"dpId": 13, "t": 1757721600000, "value": 4}]
    )

    assert "fault" not in device.status
    assert get_default_definition(device, "fault", "low_water") is None


@pytest.mark.parametrize(
    ("value", "active"),
    [
        (0, set()),
        (1, {"food_shortage"}),
        (4, {"low_water"}),
    ],
)
def test_fault_reported_with_quirk(
    filled_quirks_registry: QuirksRegistry,
    mock_manager: Manager,
    value: int,
    active: set[str],
) -> None:
    """With the quirk, each fault bit can be read on its own."""
    sdk_device = create_device(_FIXTURE)
    mock_manager.device_map[sdk_device.id] = sdk_device
    device = apply_quirk(filled_quirks_registry, sdk_device)

    mock_manager._on_device_report(
        device.id, [{"dpId": 13, "t": 1757721600000, "value": value}]
    )

    assert device.status["fault"] == value
    for label in _LABELS:
        definition = get_default_definition(device, "fault", label)
        assert definition is not None
        assert definition.binary_sensor_wrapper.read_device_status(device) is (
            label in active
        )

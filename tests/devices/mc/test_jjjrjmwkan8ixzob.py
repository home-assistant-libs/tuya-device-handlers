"""Tests for the jjjrjmwkan8ixzob door sensor quirk.

The device reports the door as `open`/`closed`, which the cloud's local
strategy doesn't fully map, and the battery as unmapped hex codes.

See https://github.com/home-assistant/core/issues/193365.
"""

from typing import Any
from unittest.mock import patch

import pytest
from tuya_sharing import Manager

from tests import create_device
from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.registry import QuirksRegistry


def _report(manager: Manager, device_id: str, dpid: int, value: Any) -> None:
    manager._on_device_report(
        device_id, [{"dpId": dpid, "t": 1795148949000, "value": value}]
    )


def test_without_quirk(mock_manager: Manager) -> None:
    """Without the quirk, door and battery reports are not usable."""
    device = create_device("mc_jjjrjmwkan8ixzob.json")
    with patch.dict(TUYA_QUIRKS_REGISTRY._quirks, clear=True):
        TUYA_QUIRKS_REGISTRY.initialise_device_quirk(device)
    mock_manager.device_map[device.id] = device

    # The cached status is a string, not a boolean
    assert device.status["doorcontact_state"] == "false"

    # `open` is not mapped, so it falls back to False (closed)
    _report(mock_manager, device.id, 1, "open")
    assert device.status["doorcontact_state"] is False

    # Mapped values are converted to strings
    _report(mock_manager, device.id, 1, "opened")
    assert device.status["doorcontact_state"] == "true"

    # Hex codes are not mapped, so they fall back to `low`
    _report(mock_manager, device.id, 101, "0x00")
    assert device.status["battery_state"] == "low"


def test_quirk_maps_initial_status(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The cached "false" string is converted to a boolean."""
    device = create_device("mc_jjjrjmwkan8ixzob.json")
    assert device.status["doorcontact_state"] == "false"

    filled_quirks_registry.initialise_device_quirk(device)

    assert device.status["doorcontact_state"] is False


@pytest.mark.parametrize(
    ("value", "expected"),
    [("open", True), ("opened", True), ("closed", False)],
)
def test_quirk_maps_door_reports(
    filled_quirks_registry: QuirksRegistry,
    mock_manager: Manager,
    value: str,
    expected: bool,
) -> None:
    """With the quirk, door reports are stored as booleans."""
    device = create_device("mc_jjjrjmwkan8ixzob.json")
    filled_quirks_registry.initialise_device_quirk(device)
    mock_manager.device_map[device.id] = device

    _report(mock_manager, device.id, 1, value)

    assert device.status["doorcontact_state"] is expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("0x00", "high"),
        ("0x01", "middle"),
        ("0x02", "middle"),
        ("0x03", "low"),
        ("middle", "middle"),
    ],
)
def test_quirk_maps_battery_reports(
    filled_quirks_registry: QuirksRegistry,
    mock_manager: Manager,
    value: str,
    expected: str,
) -> None:
    """With the quirk, battery hex codes are mapped to the enum range."""
    device = create_device("mc_jjjrjmwkan8ixzob.json")
    filled_quirks_registry.initialise_device_quirk(device)
    mock_manager.device_map[device.id] = device

    _report(mock_manager, device.id, 101, value)

    assert device.status["battery_state"] == expected

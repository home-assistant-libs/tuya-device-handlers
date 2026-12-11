"""Test the Smart Zigbee M2 Switch button event quirk."""

import pytest
from tuya_sharing import Manager

from tests import create_device
from tuya_device_handlers.definition.event import get_default_definition
from tuya_device_handlers.registry import QuirksRegistry


def test_button_event_definitions(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Expose event definitions for both buttons after applying the quirk."""
    device = create_device("wxkg_dfgbtub0.json")

    assert get_default_definition(device, "switch_mode1") is None
    assert get_default_definition(device, "switch_mode2") is not None

    filled_quirks_registry.initialise_device_quirk(device)

    assert get_default_definition(device, "switch_mode1") is not None
    assert get_default_definition(device, "switch_mode2") is not None


@pytest.mark.parametrize(
    ("button", "raw_value", "expected"),
    [
        (1, "single_click", "click"),
        (1, "double_click", "double_click"),
        (1, "long_press", "press"),
        (2, "single_click", "click"),
        (2, "double_click", "double_click"),
        (2, "long_press", "press"),
    ],
)
def test_mqtt_status(
    filled_quirks_registry: QuirksRegistry,
    mock_manager: Manager,
    button: int,
    raw_value: str,
    expected: str,
) -> None:
    """Normalize each button report without changing the other button."""
    device = create_device("wxkg_dfgbtub0.json")
    filled_quirks_registry.initialise_device_quirk(device)
    mock_manager.device_map[device.id] = device

    dpcode = f"switch_mode{button}"
    device.status.pop(dpcode, None)
    expected_status = {**device.status, dpcode: expected}

    mock_manager._on_device_report(
        device.id,
        [{"dpId": button, "t": 1752456620499, "value": raw_value}],
    )

    assert device.status[dpcode] == expected
    assert device.status == expected_status

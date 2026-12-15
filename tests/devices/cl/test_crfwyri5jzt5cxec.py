"""Tests for the crfwyri5jzt5cxec cover position quirk."""

from unittest.mock import patch

import pytest

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.cover import get_cover_default_definitions
from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.registry import QuirksRegistry


@pytest.mark.parametrize(
    ("percent_state", "default_position", "quirk_position"),
    [
        (0, 100, 0),
        (25, 75, 25),
        (100, 0, 100),
    ],
)
def test_quirk_corrects_position(
    filled_quirks_registry: QuirksRegistry,
    percent_state: int,
    default_position: int,
    quirk_position: int,
) -> None:
    """With quirk, percent_state is reported as is (not inverted)."""
    device = create_device("cl_crfwyri5jzt5cxec.json")
    unquirked = without_quirk(device)
    assert device.status["control_back_mode"] == "back"
    device.status["percent_state"] = percent_state

    with patch.dict(TUYA_QUIRKS_REGISTRY._quirks, clear=True):
        definitions = get_cover_default_definitions(unquirked)
    wrapper = definitions["control"].current_position_wrapper
    assert wrapper is not None
    assert wrapper.read_device_status(unquirked) == default_position

    device = apply_quirk(filled_quirks_registry, device)

    definitions = get_cover_default_definitions(device)
    wrapper = definitions["control"].current_position_wrapper
    assert wrapper is not None
    assert wrapper.read_device_status(device) == quirk_position


def test_quirk_corrects_position_write(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Quirk pre-inverts percent_control so writes use HA convention.

    Without the quirk the default wrapper inverts position 70 into raw 30;
    with the quirk the pre-inversion cancels out and raw 70 is sent.
    """
    device = create_device("cl_crfwyri5jzt5cxec.json")
    unquirked = without_quirk(device)

    with patch.dict(TUYA_QUIRKS_REGISTRY._quirks, clear=True):
        definitions = get_cover_default_definitions(unquirked)
    wrapper = definitions["control"].set_position_wrapper
    assert wrapper is not None
    assert wrapper.get_update_commands(unquirked, 70) == [
        {"code": "percent_control", "value": 30}
    ]

    device = apply_quirk(filled_quirks_registry, device)

    definitions = get_cover_default_definitions(device)
    wrapper = definitions["control"].set_position_wrapper
    assert wrapper is not None
    assert wrapper.get_update_commands(device, 70) == [
        {"code": "percent_control", "value": 70}
    ]


def test_quirk_follows_control_back_mode(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """In forward mode, the position stays inverted by the default wrapper."""
    device = create_device("cl_crfwyri5jzt5cxec.json")
    device.status["control_back_mode"] = "forward"
    device.status["percent_state"] = 25

    device = apply_quirk(filled_quirks_registry, device)

    definitions = get_cover_default_definitions(device)
    read_wrapper = definitions["control"].current_position_wrapper
    write_wrapper = definitions["control"].set_position_wrapper
    assert read_wrapper is not None
    assert write_wrapper is not None
    assert read_wrapper.read_device_status(device) == 75
    assert write_wrapper.get_update_commands(device, 70) == [
        {"code": "percent_control", "value": 30}
    ]

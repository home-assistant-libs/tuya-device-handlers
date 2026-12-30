"""Tests for the ILIFE A30 Pro status quirk.

The device reports `status` values missing from the cloud's declared range, so
without the quirk the vacuum activity cannot be read.

See https://github.com/home-assistant-libs/tuya-device-handlers/issues/477
"""

import pytest

from tests import apply_quirk, create_device, without_quirk
from tuya_device_handlers.device_wrapper.vacuum import VacuumActivityWrapper
from tuya_device_handlers.helpers.homeassistant import TuyaVacuumActivity
from tuya_device_handlers.registry import QuirksRegistry


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        pytest.param("smart", TuyaVacuumActivity.CLEANING, id="smart"),
        pytest.param(
            "base_charging", TuyaVacuumActivity.DOCKED, id="base_charging"
        ),
        pytest.param(
            "base_sleeping", TuyaVacuumActivity.DOCKED, id="base_sleeping"
        ),
    ],
)
def test_quirk_accepts_reported_status(
    filled_quirks_registry: QuirksRegistry,
    status: str,
    expected: TuyaVacuumActivity,
) -> None:
    """Status values reported by the device map to a vacuum activity."""
    sdk_device = create_device("sd_5309qt4sjd4uz4qz.json")
    sdk_device.status["status"] = status

    unquirked = without_quirk(sdk_device)
    wrapper = VacuumActivityWrapper.find_dpcode(unquirked)
    assert wrapper is not None
    assert wrapper.read_device_status(unquirked) is None

    device = apply_quirk(filled_quirks_registry, sdk_device)
    wrapper = VacuumActivityWrapper.find_dpcode(device)
    assert wrapper is not None
    assert wrapper.read_device_status(device) == expected

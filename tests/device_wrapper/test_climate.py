"""Test DeviceWrapper classes."""

from typing import Any

import pytest

from tests import create_device, without_quirk
from tuya_device_handlers.device import TuyaDevice
from tuya_device_handlers.device_wrapper.climate import (
    DefaultClimateActionWrapper,
    DefaultHVACModeWrapper,
    DefaultPresetModeWrapper,
    InfraredAcFanModeWrapper,
    InfraredAcHVACModeWrapper,
    InfraredAcPowerWrapper,
    InfraredAcTemperatureWrapper,
    SwingModeCompositeWrapper,
)
from tuya_device_handlers.helpers.homeassistant import (
    TuyaClimateAction,
    TuyaClimateHVACMode,
    TuyaClimateSwingMode,
)

from . import inject_dpcode


@pytest.mark.parametrize(
    (
        "sample",
        "status_updates",
        "expected_device_status",
    ),
    [
        ("swing_only", {"swing": True}, TuyaClimateSwingMode.ON),
        ("swing_only", {"swing": False}, TuyaClimateSwingMode.OFF),
        (
            "horizontal_only",
            {"switch_horizontal": True},
            TuyaClimateSwingMode.HORIZONTAL,
        ),
        (
            "horizontal_only",
            {"switch_horizontal": False},
            TuyaClimateSwingMode.OFF,
        ),
        (
            "vertical_only",
            {"switch_vertical": True},
            TuyaClimateSwingMode.VERTICAL,
        ),
        (
            "vertical_only",
            {"switch_vertical": False},
            TuyaClimateSwingMode.OFF,
        ),
        (
            "both",
            {"switch_horizontal": True, "switch_vertical": True},
            TuyaClimateSwingMode.BOTH,
        ),
    ],
)
def test_read_swing_mode(
    sample: str,
    status_updates: dict[str, Any],
    expected_device_status: Any,
    unquirked_device: TuyaDevice,
) -> None:
    """Test reading swing mode from device status."""
    if sample == "swing_only":
        inject_dpcode(unquirked_device, "swing", None, dptype="Boolean")
    if sample in {"horizontal_only", "both"}:
        inject_dpcode(
            unquirked_device, "switch_horizontal", None, dptype="Boolean"
        )
    if sample in {"vertical_only", "both"}:
        inject_dpcode(
            unquirked_device, "switch_vertical", None, dptype="Boolean"
        )
    unquirked_device.status.update(status_updates)
    wrapper = SwingModeCompositeWrapper.find_dpcode(unquirked_device)

    assert wrapper
    assert (
        wrapper.read_device_status(unquirked_device) == expected_device_status
    )


def test_swing_mode_unavailable(
    unquirked_device: TuyaDevice,
) -> None:
    """Test swing mode returns None when no dpcode is available."""
    wrapper = SwingModeCompositeWrapper.find_dpcode(unquirked_device)

    assert wrapper is None


@pytest.mark.parametrize(
    ("sample", "action", "expected"),
    [
        (
            "swing_only",
            TuyaClimateSwingMode.ON,
            [{"code": "swing", "value": True}],
        ),
        (
            "swing_only",
            TuyaClimateSwingMode.OFF,
            [{"code": "swing", "value": False}],
        ),
        (
            "horizontal_only",
            TuyaClimateSwingMode.HORIZONTAL,
            [{"code": "switch_horizontal", "value": True}],
        ),
        (
            "horizontal_only",
            TuyaClimateSwingMode.OFF,
            [{"code": "switch_horizontal", "value": False}],
        ),
        (
            "vertical_only",
            TuyaClimateSwingMode.VERTICAL,
            [{"code": "switch_vertical", "value": True}],
        ),
        (
            "vertical_only",
            TuyaClimateSwingMode.OFF,
            [{"code": "switch_vertical", "value": False}],
        ),
        (
            "both",
            TuyaClimateSwingMode.BOTH,
            [
                {"code": "switch_vertical", "value": True},
                {"code": "switch_horizontal", "value": True},
            ],
        ),
    ],
)
def test_swing_mode_action_command(
    sample: str,
    action: TuyaClimateSwingMode,
    expected: list[dict[str, Any]],
    unquirked_device: TuyaDevice,
) -> None:
    """Test get_update_commands."""
    if sample == "swing_only":
        inject_dpcode(unquirked_device, "swing", None, dptype="Boolean")
    if sample in {"horizontal_only", "both"}:
        inject_dpcode(
            unquirked_device, "switch_horizontal", None, dptype="Boolean"
        )
    if sample in {"vertical_only", "both"}:
        inject_dpcode(
            unquirked_device, "switch_vertical", None, dptype="Boolean"
        )
    wrapper = SwingModeCompositeWrapper.find_dpcode(unquirked_device)

    assert wrapper
    assert wrapper.get_update_commands(unquirked_device, action) == expected


@pytest.mark.parametrize(
    ("range", "status_updates", "expected_hvac_mode", "expected_preset"),
    [
        (
            '["cold", "hot", "wet", "wind", "auto"]',
            {"mode": "cold"},
            TuyaClimateHVACMode.COOL,
            None,
        ),
        (
            '["cold", "freeze", "hot", "wet", "wind", "auto"]',
            {"mode": "cold"},
            TuyaClimateHVACMode.COOL,
            "cold",
        ),
        (
            '["cold", "freeze", "hot", "wet", "wind", "auto"]',
            {"mode": "auto"},
            TuyaClimateHVACMode.HEAT_COOL,
            None,
        ),
        (
            '["cold", "freeze", "hot", "wet", "wind", "auto"]',
            {},
            None,
            None,
        ),
        (
            '["auto", "manual", "off"]',
            {"mode": "manual"},
            TuyaClimateHVACMode.HEAT_COOL,
            "manual",
        ),
    ],
)
def test_read_hvac_preset(
    range: str,
    status_updates: dict[str, Any],
    expected_hvac_mode: Any,
    expected_preset: Any,
    unquirked_device: TuyaDevice,
) -> None:
    """Test reading HVAC mode and preset from device status."""
    inject_dpcode(
        unquirked_device,
        "mode",
        None,
        dptype="Enum",
        values=f'{{"range": {range}}}',
    )
    unquirked_device.status.update(status_updates)
    hvac_wrapper = DefaultHVACModeWrapper.find_dpcode(unquirked_device, "mode")
    preset_wrapper = DefaultPresetModeWrapper.find_dpcode(
        unquirked_device, "mode"
    )

    assert hvac_wrapper and preset_wrapper
    assert (
        hvac_wrapper.read_device_status(unquirked_device) == expected_hvac_mode
    )
    assert (
        preset_wrapper.read_device_status(unquirked_device) == expected_preset
    )


@pytest.mark.parametrize(
    ("range", "action", "expected"),
    [
        (
            '["cold", "hot", "wet", "wind", "auto"]',
            TuyaClimateHVACMode.COOL,
            [{"code": "mode", "value": "cold"}],
        ),
        (
            '["cold", "hot", "wet", "wind", "auto"]',
            TuyaClimateHVACMode.HEAT,
            [{"code": "mode", "value": "hot"}],
        ),
    ],
)
def test_hvac_action_command(
    range: str,
    action: TuyaClimateHVACMode,
    expected: list[dict[str, Any]],
    unquirked_device: TuyaDevice,
) -> None:
    """Test get_update_commands."""
    inject_dpcode(
        unquirked_device,
        "mode",
        None,
        dptype="Enum",
        values=f'{{"range": {range}}}',
    )
    wrapper = DefaultHVACModeWrapper.find_dpcode(unquirked_device, "mode")

    assert wrapper
    assert wrapper.get_update_commands(unquirked_device, action) == expected


@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        ("heating", TuyaClimateAction.HEATING),
        ("keep_warm", TuyaClimateAction.HEATING),
        ("opened", TuyaClimateAction.HEATING),
        ("cooling", TuyaClimateAction.COOLING),
        ("defrost", TuyaClimateAction.DEFROSTING),
        ("idle", TuyaClimateAction.IDLE),
        ("standby", TuyaClimateAction.IDLE),
        ("closed", TuyaClimateAction.IDLE),
        ("off", TuyaClimateAction.OFF),
        ("unknown_state", None),
    ],
)
def test_read_climate_action(
    raw_value: str,
    expected: TuyaClimateAction | None,
    unquirked_device: TuyaDevice,
) -> None:
    """Test reading HVAC action from the work_state datapoint."""
    inject_dpcode(
        unquirked_device,
        "work_state",
        None,
        dptype="Enum",
        values=(
            '{"range": ["heating", "cooling", "idle", "standby", '
            '"keep_warm", "off", "closed", "opened", "defrost", '
            '"unknown_state"]}'
        ),
    )
    unquirked_device.status["work_state"] = raw_value

    wrapper = DefaultClimateActionWrapper.find_dpcode(
        unquirked_device, "work_state"
    )

    assert wrapper
    assert wrapper.read_device_status(unquirked_device) == expected


def test_climate_action_options(unquirked_device: TuyaDevice) -> None:
    """Test options expose the mapped actions, not the raw values."""
    inject_dpcode(
        unquirked_device,
        "work_state",
        None,
        dptype="Enum",
        values='{"range": ["heating", "idle", "closed", "unknown_state"]}',
    )

    wrapper = DefaultClimateActionWrapper.find_dpcode(
        unquirked_device, "work_state"
    )

    assert wrapper
    assert wrapper.options == [
        TuyaClimateAction.HEATING,
        TuyaClimateAction.IDLE,
    ]


def test_climate_action_rejects_writes(unquirked_device: TuyaDevice) -> None:
    """Test the read-only work_state wrapper rejects update commands."""
    inject_dpcode(
        unquirked_device,
        "work_state",
        None,
        dptype="Enum",
        values='{"range": ["heating", "idle"]}',
    )
    wrapper = DefaultClimateActionWrapper.find_dpcode(
        unquirked_device, "work_state"
    )

    assert wrapper
    with pytest.raises(NotImplementedError):
        wrapper.get_update_commands(unquirked_device, TuyaClimateAction.HEATING)


@pytest.mark.parametrize(
    "fixture",
    ["infrared_ac_47peys.json", "infrared_ac_qzktzhehinzsz2je.json"],
)
def test_infrared_ac_wrappers(fixture: str) -> None:
    """Test infrared AC wrappers read and convert status and commands."""
    device = without_quirk(create_device(fixture))

    power = InfraredAcPowerWrapper.find_dpcode(device)
    hvac = InfraredAcHVACModeWrapper.find_dpcode(device, "M")
    fan = InfraredAcFanModeWrapper.find_dpcode(device, "F")
    temperature = InfraredAcTemperatureWrapper.find_dpcode(device, "T")

    assert power
    assert hvac
    assert fan
    assert temperature

    assert power.read_device_status(device) is None
    assert hvac.read_device_status(device) is None
    assert fan.read_device_status(device) is None
    assert temperature.read_device_status(device) is None

    device.status.update({"power": True, "mode": 0, "wind": 3, "temp": 24})

    assert power.read_device_status(device) is True
    assert hvac.read_device_status(device) == TuyaClimateHVACMode.COOL
    assert fan.read_device_status(device) == "high"
    assert temperature.read_device_status(device) == 24

    assert power.get_update_commands(device, True) == [
        {"code": "PowerOn", "value": "PowerOn"}
    ]
    assert hvac.get_update_commands(device, TuyaClimateHVACMode.HEAT) == [
        {"code": "M", "value": 1}
    ]
    assert fan.get_update_commands(device, "high") == [
        {"code": "F", "value": 3}
    ]
    assert temperature.get_update_commands(device, 24) == [
        {"code": "T", "value": 24}
    ]

"""Tests for the unvgwjvxa1dgmzjz smart litter box quirk."""

from unittest.mock import patch

import pytest
from tuya_sharing import Manager

from tests import apply_quirk, create_device
from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.registry import QuirksRegistry
from tuya_device_handlers.type_information import (
    EnumTypeInformation,
    IntegerTypeInformation,
)

_FIXTURE = "msp_unvgwjvxa1dgmzjz.json"


def test_quirk_corrects_daily_counter(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The actual daily counter replaces the incorrectly labelled DP 7."""
    sdk_device = create_device(_FIXTURE)

    with patch.dict(TUYA_QUIRKS_REGISTRY._quirks, clear=True):
        assert sdk_device.local_strategy[7]["status_code"] == (
            "excretion_times_day"
        )
        assert 106 not in sdk_device.local_strategy

    device = apply_quirk(filled_quirks_registry, sdk_device)

    assert 7 not in sdk_device.local_strategy
    assert (
        sdk_device.local_strategy[106]["status_code"] == "excretion_times_day"
    )
    type_information = IntegerTypeInformation.find_dpcode(
        device, "excretion_times_day"
    )
    assert type_information is not None
    assert type_information.report_type is None


def test_quirk_adds_normalised_status(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The missing status DP exposes Home Assistant's standard values."""
    sdk_device = create_device(_FIXTURE)
    assert 24 not in sdk_device.local_strategy

    device = apply_quirk(filled_quirks_registry, sdk_device)

    assert sdk_device.local_strategy[24]["status_code"] == "status"
    type_information = EnumTypeInformation.find_dpcode(device, "status")
    assert type_information is not None
    assert type_information.range == ["standby", "clean", "empty", "level"]


@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        pytest.param("IDLE", "standby", id="idle"),
        pytest.param("CAT_ENTER", "standby", id="cat_enter"),
        pytest.param("CAT_LEAVE", "standby", id="cat_leave"),
        pytest.param("CLEANING", "clean", id="cleaning"),
        pytest.param("CLEAN_STOP", "standby", id="clean_stop"),
        pytest.param("DUMPING", "empty", id="dumping"),
        pytest.param("DUMP_STOP", "standby", id="dump_stop"),
        pytest.param("APPEASING", "level", id="appeasing"),
        pytest.param("APPEASE_STOP", "standby", id="appease_stop"),
        pytest.param("RESET_STOP", "standby", id="reset_stop"),
        pytest.param("POWER_ON_RESET", "standby", id="power_on_reset"),
    ],
)
def test_status_mqtt_mapping(
    filled_quirks_registry: QuirksRegistry,
    mock_manager: Manager,
    raw_value: str,
    expected: str,
) -> None:
    """Vendor-specific status reports are mapped to standard values."""
    sdk_device = create_device(_FIXTURE)
    device = apply_quirk(filled_quirks_registry, sdk_device)
    mock_manager.device_map[sdk_device.id] = sdk_device

    mock_manager._on_device_report(
        sdk_device.id,
        [{"dpId": 24, "t": 1794427732251, "value": raw_value}],
    )

    assert device.status["status"] == expected
    type_information = EnumTypeInformation.find_dpcode(device, "status")
    assert type_information is not None
    assert type_information.read_device_value(device) == expected

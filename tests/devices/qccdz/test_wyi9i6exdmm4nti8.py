"""Tests for the AC charging pile EVCP (wyi9i6exdmm4nti8) quirk."""

from tuya_sharing import Manager

from tests import apply_quirk, create_device, without_quirk
from tuya_device_handlers.registry import QuirksRegistry
from tuya_device_handlers.type_information import EnumTypeInformation

_FIXTURE = "qccdz_wyi9i6exdmm4nti8.json"
_CLOUD_MODES = ["charge_now", "charge_pct", "charge_energy", "charge_schedule"]


def test_charge_delay_is_added(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The quirk keeps the cloud's modes and adds `charge_delay`."""
    sdk_device = create_device(_FIXTURE)

    before = EnumTypeInformation.find_dpcode(
        without_quirk(sdk_device), "work_mode"
    )
    assert before is not None
    assert before.range == _CLOUD_MODES

    device = apply_quirk(filled_quirks_registry, sdk_device)

    after = EnumTypeInformation.find_dpcode(device, "work_mode")
    assert after is not None
    assert after.range == [*_CLOUD_MODES, "charge_delay"]


def test_charge_delay_report(
    filled_quirks_registry: QuirksRegistry,
    mock_manager: Manager,
) -> None:
    """A reported `charge_delay` is dropped without the quirk, kept with it."""
    report = [{"dpId": 14, "t": 1798634515000, "value": "charge_delay"}]

    sdk_device = create_device(_FIXTURE)
    mock_manager.device_map[sdk_device.id] = sdk_device
    mock_manager._on_device_report(sdk_device.id, report)
    assert sdk_device.status["work_mode"] == "charge_schedule"

    device = apply_quirk(filled_quirks_registry, sdk_device)
    mock_manager._on_device_report(sdk_device.id, report)

    type_information = EnumTypeInformation.find_dpcode(device, "work_mode")
    assert type_information is not None
    assert type_information.read_device_value(device) == "charge_delay"

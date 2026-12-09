"""Tests for datapoints presented under another code than the cloud's."""

import json
from typing import Any

import pytest
from tuya_sharing import (
    CustomerDevice,
    DeviceFunction,
    DeviceStatusRange,
    Manager,
)

from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode
from tuya_device_handlers.datapoint_alias import (
    DatapointAlias,
    get_datapoint_aliases,
    get_status_dpcode,
)
from tuya_device_handlers.definition.climate import get_default_definition
from tuya_device_handlers.device_wrapper import SetValueOutOfRangeError
from tuya_device_handlers.device_wrapper.binary_sensor import DPCodeInSetWrapper
from tuya_device_handlers.device_wrapper.common import (
    DPCodeBooleanWrapper,
    DPCodeEnumWrapper,
)
from tuya_device_handlers.device_wrapper.sensor import DeltaIntegerWrapper
from tuya_device_handlers.helpers.diagnostics import customer_device_as_dict
from tuya_device_handlers.helpers.homeassistant import TuyaUnitOfTemperature

from .device_wrapper import send_wrapper_update


def _cloud_strategy(dpcode: str, dptype: str = "Boolean") -> dict[str, Any]:
    """Return a local strategy as the cloud provides it."""
    return {
        "value_convert": "default",
        "status_code": dpcode,
        "config_item": {
            "statusFormat": json.dumps({dpcode: "$"}),
            "valueDesc": "{}",
            "valueType": dptype,
            "enumMappingMap": {},
            "pid": "product_id",
        },
    }


def _add_cloud_boolean(
    device: CustomerDevice, dpid: int, dpcode: str, *, state: bool
) -> None:
    """Add a Boolean datapoint to the device, as the cloud declares it."""
    device.status[dpcode] = state
    device.function[dpcode] = DeviceFunction(
        code=dpcode, type="Boolean", values="{}"
    )
    device.status_range[dpcode] = DeviceStatusRange(
        code=dpcode, type="Boolean", values="{}"
    )
    if device.support_local:
        device.local_strategy[dpid] = _cloud_strategy(dpcode)


@pytest.fixture(name="eco_device", params=[True, False], ids=["local", "cloud"])
def eco_device_fixture(
    request: pytest.FixtureRequest, mock_device: CustomerDevice
) -> CustomerDevice:
    """Device with a Boolean `eco` datapoint presented as Enum `mode`."""
    mock_device.support_local = request.param
    mock_device.local_strategy = {}
    _add_cloud_boolean(mock_device, 5, "eco", state=False)
    DeviceQuirk().add_dpid_enum(
        dpid=5,
        dpcode="mode",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=["eco", "comfort"],
        cloud_dpcode="eco",
        value_mapping={True: "eco", False: "comfort"},
    ).initialise_device(mock_device)
    return mock_device


def _report(
    manager: Manager, device: CustomerDevice, dpid: int, dpcode: str, value: Any
) -> None:
    """Send a report the way the SDK receives it for this device."""
    manager.device_map[device.id] = device
    item: dict[str, Any] = (
        {"dpId": dpid, "t": 1752456620499}
        if device.support_local
        else {"code": dpcode}
    )
    manager._on_device_report(device.id, [{**item, "value": value}])


@pytest.mark.parametrize(
    ("value_mapping", "raw_value", "expected"),
    [
        pytest.param(None, True, True, id="no mapping"),
        pytest.param({True: "eco"}, True, "eco", id="mapped"),
        pytest.param({True: "eco"}, False, False, id="not in mapping"),
        pytest.param({True: "eco"}, None, None, id="missing"),
        pytest.param({True: "eco"}, [1], [1], id="unhashable"),
    ],
)
def test_alias_read_raw_value(
    mock_device: CustomerDevice,
    value_mapping: dict[Any, Any] | None,
    raw_value: Any,
    expected: Any,
) -> None:
    """The cloud value is read and translated to a presented value."""
    mock_device.status["eco"] = raw_value
    alias = DatapointAlias(cloud_dpcode="eco", value_mapping=value_mapping)
    assert alias.read_raw_value(mock_device) == expected


def test_no_alias_without_quirk(mock_device: CustomerDevice) -> None:
    """A device no quirk was applied to has no aliases."""
    assert get_datapoint_aliases(mock_device) == {}
    assert get_status_dpcode(mock_device, "demo_boolean") == "demo_boolean"


def test_alias_definition(eco_device: CustomerDevice) -> None:
    """The presented code replaces the cloud code in the definition only."""
    assert "mode" in eco_device.function
    assert "mode" in eco_device.status_range
    assert "eco" not in eco_device.function
    assert "eco" not in eco_device.status_range
    assert eco_device.status["eco"] is False
    assert "mode" not in eco_device.status
    assert get_datapoint_aliases(eco_device) == {
        "mode": DatapointAlias(
            cloud_dpcode="eco", value_mapping={True: "eco", False: "comfort"}
        )
    }


def test_alias_keeps_cloud_local_strategy(mock_device: CustomerDevice) -> None:
    """The local strategy of an aliased datapoint is left as the cloud's."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    _add_cloud_boolean(mock_device, 5, "eco", state=False)
    DeviceQuirk().add_dpid_enum(
        dpid=5,
        dpcode="mode",
        dpmode=DPMode.READ,
        enum_range=["eco", "comfort"],
        cloud_dpcode="eco",
        value_mapping={True: "eco", False: "comfort"},
    ).initialise_device(mock_device)
    assert mock_device.local_strategy == {5: _cloud_strategy("eco")}


def test_alias_read_and_update(
    eco_device: CustomerDevice, mock_manager: Manager
) -> None:
    """Reports under the cloud code update the presented datapoint."""
    wrapper = DPCodeEnumWrapper.find_dpcode(eco_device, "mode")
    assert wrapper
    assert wrapper.dpcode == "mode"
    assert wrapper.options == ["eco", "comfort"]
    assert get_status_dpcode(eco_device, "mode") == "eco"
    assert wrapper.read_device_status(eco_device) == "comfort"

    _report(mock_manager, eco_device, 5, "eco", True)

    assert eco_device.status["eco"] is True
    assert wrapper.read_device_status(eco_device) == "eco"


def test_alias_read_without_type_information(
    eco_device: CustomerDevice,
) -> None:
    """Wrappers without type information read the presented value too."""
    wrapper = DPCodeInSetWrapper("mode", {"eco"})
    assert wrapper.read_device_status(eco_device) is False

    eco_device.status["eco"] = True

    assert wrapper.read_device_status(eco_device) is True
    assert wrapper.skip_update(eco_device, ["eco"]) is False


@pytest.mark.parametrize(
    ("value_mapping", "raw_value", "expected"),
    [
        pytest.param(None, True, True, id="no mapping"),
        pytest.param({True: "eco"}, "eco", True, id="mapped"),
        pytest.param({True: "eco"}, "comfort", "comfort", id="not in mapping"),
        pytest.param({True: "eco"}, [1], [1], id="unhashable"),
    ],
)
def test_alias_get_update_commands(
    value_mapping: dict[Any, Any] | None,
    raw_value: Any,
    expected: Any,
) -> None:
    """Commands use the cloud code, with the value translated back."""
    alias = DatapointAlias(cloud_dpcode="eco", value_mapping=value_mapping)
    assert alias.get_update_commands(raw_value) == [
        {"code": "eco", "value": expected}
    ]


@pytest.mark.parametrize(
    ("preset", "expected"),
    [("eco", True), ("comfort", False)],
)
def test_alias_commands(
    eco_device: CustomerDevice, preset: str, expected: bool
) -> None:
    """A wrapper sends its commands under the cloud code."""
    wrapper = DPCodeEnumWrapper.find_dpcode(eco_device, "mode")
    assert wrapper
    assert wrapper.get_update_commands(eco_device, preset) == [
        {"code": "eco", "value": expected}
    ]


def test_alias_commands_reject_value_out_of_range(
    eco_device: CustomerDevice,
) -> None:
    """The presented range is validated before the value is translated."""
    wrapper = DPCodeEnumWrapper.find_dpcode(eco_device, "mode")
    assert wrapper
    with pytest.raises(SetValueOutOfRangeError):
        wrapper.get_update_commands(eco_device, "holiday")


def test_alias_climate_presets(eco_device: CustomerDevice) -> None:
    """The climate definition finds the presets and sends the cloud code."""
    definition = get_default_definition(
        eco_device, TuyaUnitOfTemperature.CELSIUS
    )
    preset_wrapper = definition.preset_wrapper
    assert preset_wrapper
    assert preset_wrapper.options == ["eco", "comfort"]
    assert preset_wrapper.read_device_status(eco_device) == "comfort"
    assert preset_wrapper.get_update_commands(eco_device, "eco") == [
        {"code": "eco", "value": True}
    ]


def test_alias_skip_update(eco_device: CustomerDevice) -> None:
    """Updates are announced under the cloud code."""
    wrapper = DPCodeEnumWrapper.find_dpcode(eco_device, "mode")
    assert wrapper
    assert wrapper.skip_update(eco_device, ["eco"]) is False
    assert wrapper.skip_update(eco_device, ["mode"]) is True


def test_alias_unmapped_value_is_unknown(eco_device: CustomerDevice) -> None:
    """A cloud value outside the mapping is not a value of the Enum."""
    eco_device.status["eco"] = "unexpected"
    wrapper = DPCodeEnumWrapper.find_dpcode(eco_device, "mode")
    assert wrapper
    assert wrapper.read_device_status(eco_device) is None


@pytest.mark.parametrize("support_local", [True, False], ids=["local", "cloud"])
def test_alias_swapped_codes(
    mock_device: CustomerDevice, mock_manager: Manager, support_local: bool
) -> None:
    """Two datapoints can swap codes in one quirk."""
    mock_device.support_local = support_local
    mock_device.local_strategy = {}
    _add_cloud_boolean(mock_device, 1, "switch", state=True)
    _add_cloud_boolean(mock_device, 2, "start", state=False)
    quirk = (
        DeviceQuirk()
        .add_dpid_boolean(
            dpid=2,
            dpcode="switch",
            dpmode=DPMode.READ | DPMode.WRITE,
            cloud_dpcode="start",
        )
        .add_dpid_enum(
            dpid=1,
            dpcode="work_mode",
            dpmode=DPMode.READ | DPMode.WRITE,
            enum_range=["capacity", "duration"],
            cloud_dpcode="switch",
            value_mapping={True: "capacity", False: "duration"},
        )
    )
    quirk.initialise_device(mock_device)

    assert "start" not in mock_device.function
    assert "start" not in mock_device.status_range
    assert mock_device.function["switch"].type == "Boolean"
    assert mock_device.status["switch"] is True
    assert mock_device.status["start"] is False

    valve = DPCodeBooleanWrapper.find_dpcode(mock_device, "switch")
    mode = DPCodeEnumWrapper.find_dpcode(mock_device, "work_mode")
    assert valve
    assert mode
    assert valve.read_device_status(mock_device) is False
    assert mode.read_device_status(mock_device) == "capacity"

    _report(mock_manager, mock_device, 2, "start", True)
    _report(mock_manager, mock_device, 1, "switch", False)

    assert valve.read_device_status(mock_device) is True
    assert mode.read_device_status(mock_device) == "duration"
    assert valve.skip_update(mock_device, ["start"]) is False
    assert valve.skip_update(mock_device, ["switch"]) is True

    assert valve.get_update_commands(mock_device, False) == [
        {"code": "start", "value": False}
    ]
    assert mode.get_update_commands(mock_device, "capacity") == [
        {"code": "switch", "value": True}
    ]

    # Applying the quirk again must not swap the values back
    quirk.initialise_device(mock_device)
    assert valve.read_device_status(mock_device) is True
    assert mode.read_device_status(mock_device) == "duration"


def test_alias_apply_when_not_met(mock_device: CustomerDevice) -> None:
    """An alias that does not apply leaves the cloud datapoint alone."""
    mock_device.support_local = False
    mock_device.local_strategy = {}
    _add_cloud_boolean(mock_device, 5, "eco", state=False)
    DeviceQuirk().add_dpid_enum(
        dpid=5,
        dpcode="mode",
        dpmode=DPMode.READ,
        enum_range=["eco", "comfort"],
        cloud_dpcode="eco",
        apply_when=lambda _: False,
    ).initialise_device(mock_device)
    assert "eco" in mock_device.function
    assert "mode" not in mock_device.status_range
    assert get_datapoint_aliases(mock_device) == {}


def test_alias_replaced_by_later_definition(
    mock_device: CustomerDevice,
) -> None:
    """A later plain definition of the presented code replaces the alias."""
    mock_device.support_local = False
    mock_device.local_strategy = {}
    _add_cloud_boolean(mock_device, 5, "eco", state=False)
    (
        DeviceQuirk()
        .add_dpid_boolean(
            dpid=5, dpcode="eco_mode", dpmode=DPMode.READ, cloud_dpcode="eco"
        )
        .add_dpid_boolean(dpid=6, dpcode="eco_mode", dpmode=DPMode.READ)
        .initialise_device(mock_device)
    )
    assert get_datapoint_aliases(mock_device) == {}
    assert "eco" in mock_device.function


def test_alias_delta_timestamps(mock_device: CustomerDevice) -> None:
    """Report timestamps are looked up under the cloud code."""
    mock_device.support_local = False
    mock_device.local_strategy = {}
    DeviceQuirk().add_dpid_integer(
        dpid=1,
        dpcode="add_ele",
        dpmode=DPMode.READ,
        unit="kWh",
        min=0,
        max=1000,
        scale=1,
        step=1,
        cloud_dpcode="demo_integer_sum",
    ).initialise_device(mock_device)
    wrapper = DeltaIntegerWrapper.find_dpcode(mock_device, "add_ele")
    assert wrapper
    wrapper.initialize(mock_device)

    send_wrapper_update(
        mock_device,
        wrapper,
        {"demo_integer_sum": 200},
        {"demo_integer_sum": 123456789},
    )
    assert wrapper.read_device_status(mock_device) == 20


def test_alias_diagnostics(eco_device: CustomerDevice) -> None:
    """Diagnostics list the cloud code behind each presented code."""
    eco_device.name = "name"
    eco_device.product_name = "product_name"
    eco_device.online = True
    eco_device.sub = False
    eco_device.time_zone = "+01:00"
    eco_device.active_time = eco_device.create_time = 0
    eco_device.update_time = 0
    eco_device.set_up = True
    assert customer_device_as_dict(eco_device)["aliases"] == {"mode": "eco"}

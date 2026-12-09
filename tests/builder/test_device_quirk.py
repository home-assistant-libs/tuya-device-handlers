"""Tests for the quirk builder entries and DeviceQuirk."""

from collections.abc import Callable
import json
import pathlib
from typing import Any

import pytest
from tuya_sharing import (
    CustomerDevice,
    DeviceFunction,
    DeviceStatusRange,
    Manager,
)

from tuya_device_handlers.builder.device_quirk import (
    DeviceQuirk,
    _DatapointDefinition,
    _DatapointRemoval,
    _LocalConvertStrategy,
    _LocalStrategyRemoval,
    _QuirkEntry,
)
from tuya_device_handlers.const import DPMode, DPType
from tuya_device_handlers.registry import QuirksRegistry
from tuya_device_handlers.type_information import (
    BitmapTypeInformation,
    BooleanTypeInformation,
    EnumTypeInformation,
    IntegerTypeInformation,
)


def test_datapoint_definition_to_function() -> None:
    """to_function builds a DeviceFunction from the definition."""
    definition = _DatapointDefinition(
        dpid=1,
        dpcode="x",
        dpmode=DPMode.READ | DPMode.WRITE,
        dptype=DPType.INTEGER,
        values='{"unit": "%"}',
    )
    function = definition.to_function()
    assert function.code == "x"
    assert function.type == DPType.INTEGER.value
    assert function.values == '{"unit": "%"}'


def test_datapoint_definition_to_local_strategy() -> None:
    """to_local_strategy builds the LocalStrategy dict for the device."""
    definition = _DatapointDefinition(
        dpid=2,
        dpcode="y",
        dpmode=DPMode.READ,
        dptype=DPType.STRING,
        values="{}",
    )
    strategy = definition.to_local_strategy("my_product")
    assert strategy["status_code"] == "y"
    assert strategy["config_item"]["pid"] == "my_product"
    assert strategy["config_item"]["valueType"] == DPType.STRING.value
    assert json.loads(strategy["config_item"]["statusFormat"]) == {"y": "$"}


def test_datapoint_definition_to_status_range() -> None:
    """to_status_range builds a DeviceStatusRange from the definition."""
    definition = _DatapointDefinition(
        dpid=3,
        dpcode="z",
        dpmode=DPMode.READ,
        dptype=DPType.BOOLEAN,
        values="{}",
    )
    status_range = definition.to_status_range()
    assert status_range.code == "z"
    assert status_range.type == DPType.BOOLEAN.value
    assert status_range.values == "{}"
    assert status_range.report_type is None


def test_datapoint_definition_to_status_range_report_type() -> None:
    """to_status_range carries the report_type to the DeviceStatusRange."""
    definition = _DatapointDefinition(
        dpid=4,
        dpcode="energy",
        dpmode=DPMode.READ,
        dptype=DPType.INTEGER,
        values='{"unit": "kWh", "min": 0, "max": 50000, "scale": 3, "step": 1}',
        report_type="sum",
    )
    status_range = definition.to_status_range()
    assert status_range.code == "energy"
    assert status_range.type == DPType.INTEGER.value
    assert status_range.report_type == "sum"


def test_device_quirk_provenance() -> None:
    """quirk_file/quirk_file_line capture the calling site."""
    quirk = DeviceQuirk()
    assert isinstance(quirk.quirk_file, pathlib.Path)
    assert quirk.quirk_file.name == "test_device_quirk.py"
    assert quirk.quirk_file_line > 0


def test_add_dpid_bitmap() -> None:
    """add_dpid_bitmap stores a Bitmap definition with label range."""
    quirk = DeviceQuirk().add_dpid_bitmap(
        dpid=1, dpcode="bm", dpmode=DPMode.READ, label_range=["a", "b"]
    )
    definition = quirk._quirk_entries[0]
    assert isinstance(definition, _DatapointDefinition)
    assert definition.dptype is DPType.BITMAP
    assert json.loads(definition.values or "")["label"] == ["a", "b"]


def test_add_dpid_boolean() -> None:
    """add_dpid_boolean stores a Boolean definition."""
    quirk = DeviceQuirk().add_dpid_boolean(
        dpid=2, dpcode="bo", dpmode=DPMode.WRITE
    )
    definition = quirk._quirk_entries[0]
    assert isinstance(definition, _DatapointDefinition)
    assert definition.dptype is DPType.BOOLEAN


def test_add_dpid_enum() -> None:
    """add_dpid_enum stores an Enum definition with the range."""
    quirk = DeviceQuirk().add_dpid_enum(
        dpid=3, dpcode="en", dpmode=DPMode.READ, enum_range=["scene", "auto"]
    )
    definition = quirk._quirk_entries[0]
    assert isinstance(definition, _DatapointDefinition)
    assert definition.dptype is DPType.ENUM
    assert json.loads(definition.values or "")["range"] == ["scene", "auto"]


def test_add_dpid_integer() -> None:
    """add_dpid_integer stores an Integer definition incl. report_type."""
    quirk = DeviceQuirk().add_dpid_integer(
        dpid=4,
        dpcode="i",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="%",
        min=0,
        max=100,
        scale=1,
        step=1,
        report_type="sum",
    )
    definition = quirk._quirk_entries[0]
    assert isinstance(definition, _DatapointDefinition)
    assert definition.dptype is DPType.INTEGER
    assert definition.report_type == "sum"
    payload = json.loads(definition.values or "")
    assert payload == {"unit": "%", "min": 0, "max": 100, "scale": 1, "step": 1}


def test_add_dpid_raw() -> None:
    """add_dpid_raw stores a Raw definition."""
    quirk = DeviceQuirk().add_dpid_raw(
        dpid=5,
        dpcode="raw",
        dpmode=DPMode.READ,
    )
    definition = quirk._quirk_entries[0]
    assert isinstance(definition, _DatapointDefinition)
    assert definition.dptype is DPType.RAW
    assert definition.values == "{}"


def test_remove_dpid() -> None:
    """remove_dpid stores a removal entry for the dpid."""
    quirk = DeviceQuirk().remove_dpid(dpid=5, dpcode="rm")
    entry = quirk._quirk_entries[0]
    assert isinstance(entry, _DatapointRemoval)
    assert entry.dpid == 5
    assert entry.dpcode == "rm"


def test_override_category() -> None:
    """override_category stores the new category on the quirk."""
    quirk = DeviceQuirk().override_category("kg")
    assert quirk._override_category == "kg"


def test_set_dpid_strategy_to_enum() -> None:
    """set_dpid_strategy_to_enum stores an enum local convert strategy."""
    quirk = DeviceQuirk().set_dpid_strategy_to_enum(
        dpid=1,
        dpcode="x",
        enum_mapping_map={"on": True, "off": False},
    )
    strategy = quirk._quirk_entries[0]
    assert isinstance(strategy, _LocalConvertStrategy)
    assert strategy.value_convert == "enum"
    assert strategy.enum_mapping_map == {
        "on": {"value": True},
        "off": {"value": False},
    }


def test_remove_dpid_strategy() -> None:
    """remove_dpid_strategy stores a removal entry for the strategy."""
    quirk = DeviceQuirk().remove_dpid_strategy(dpid=2, dpcode="y")
    entry = quirk._quirk_entries[0]
    assert isinstance(entry, _LocalStrategyRemoval)
    assert entry.dpid == 2
    assert entry.dpcode == "y"


def test_initialise_device_read_and_write_with_local(
    mock_device: CustomerDevice,
) -> None:
    """READ adds status_range; WRITE adds function."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    quirk = DeviceQuirk().add_dpid_integer(
        dpid=1,
        dpcode="x",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="%",
        min=0,
        max=100,
        scale=1,
        step=1,
    )
    quirk.initialise_device(mock_device)
    assert "x" in mock_device.status_range
    assert "x" in mock_device.function
    assert 1 in mock_device.local_strategy


def test_initialise_device_read_only_no_local(
    mock_device: CustomerDevice,
) -> None:
    """No WRITE: function popped. support_local=False: local_strategy popped."""
    mock_device.support_local = False
    mock_device.local_strategy = {2: {"some": "thing"}}
    mock_device.function["y"] = DeviceFunction(
        code="y", type="Boolean", values="{}"
    )
    quirk = DeviceQuirk().add_dpid_boolean(
        dpid=2, dpcode="y", dpmode=DPMode.READ
    )
    quirk.initialise_device(mock_device)
    assert "y" in mock_device.status_range
    assert "y" not in mock_device.function
    assert 2 not in mock_device.local_strategy


def test_initialise_device_write_only_clears_status_range(
    mock_device: CustomerDevice,
) -> None:
    """No READ: status_range popped (in case the cloud already had it)."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    mock_device.status_range["w"] = DeviceStatusRange(
        code="w", type="Boolean", values="{}"
    )
    quirk = DeviceQuirk().add_dpid_boolean(
        dpid=3, dpcode="w", dpmode=DPMode.WRITE
    )
    quirk.initialise_device(mock_device)
    assert "w" not in mock_device.status_range
    assert "w" in mock_device.function


def test_initialise_device_local_strategy_enum_with_local(
    mock_device: CustomerDevice,
) -> None:
    """set_dpid_strategy_to_enum writes the enum strategy to local_strategy."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    quirk = (
        DeviceQuirk()
        .add_dpid_boolean(dpid=1, dpcode="x", dpmode=DPMode.READ)
        .set_dpid_strategy_to_enum(
            dpid=1,
            dpcode="x",
            enum_mapping_map={"on": True, "off": False},
        )
    )
    quirk.initialise_device(mock_device)
    strategy = mock_device.local_strategy[1]
    assert strategy["value_convert"] == "enum"
    assert strategy["status_code"] == "x"
    assert strategy["config_item"]["enumMappingMap"] == {
        "on": {"value": True},
        "off": {"value": False},
    }
    assert strategy["config_item"]["valueType"] == DPType.BOOLEAN.value


@pytest.mark.parametrize(
    "add_entry",
    [
        lambda quirk: quirk.set_dpid_strategy_to_enum(
            dpid=1, dpcode="x", enum_mapping_map={"on": True}
        ),
        lambda quirk: quirk.remove_dpid_strategy(dpid=1, dpcode="x"),
    ],
    ids=["set_dpid_strategy_to_enum", "remove_dpid_strategy"],
)
def test_initialise_device_local_strategy_no_local(
    mock_device: CustomerDevice,
    add_entry: Callable[[DeviceQuirk], DeviceQuirk],
) -> None:
    """Without support_local, requires_local_support entries are skipped."""
    mock_device.support_local = False
    mock_device.local_strategy = {1: {"some": "thing"}}
    quirk = add_entry(DeviceQuirk())
    quirk.initialise_device(mock_device)
    assert mock_device.local_strategy == {1: {"some": "thing"}}


def test_quirk_entries_are_applied_in_builder_call_order(
    mock_device: CustomerDevice,
) -> None:
    """Entries share one list and are applied in the order they were added."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    mock_device.status_range = {}
    quirk = (
        DeviceQuirk()
        .add_dpid_boolean(dpid=1, dpcode="x", dpmode=DPMode.READ)
        .set_dpid_strategy_to_enum(
            dpid=1, dpcode="x", enum_mapping_map={"on": True}
        )
    )
    assert len(quirk._quirk_entries) == 2

    quirk.initialise_device(mock_device)

    # The strategy was added after the datapoint, so it sees its status_range.
    strategy = mock_device.local_strategy[1]
    assert strategy["value_convert"] == "enum"
    assert strategy["config_item"]["valueType"] == DPType.BOOLEAN.value


def test_initialise_device_enum_strategy_maps_whole_range(
    mock_device: CustomerDevice,
) -> None:
    """Enum range values without a mapping are mapped to themselves."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    mock_device.status_range["mode"] = DeviceStatusRange(
        code="mode",
        type="Enum",
        values='{"range":["auto","cold","heat","fan"]}',
    )
    quirk = DeviceQuirk().set_dpid_strategy_to_enum(
        dpid=4,
        dpcode="mode",
        enum_mapping_map={"hot": "heat", "wind": "fan", "fan": "auto"},
    )
    quirk.initialise_device(mock_device)

    assert mock_device.local_strategy[4]["config_item"]["enumMappingMap"] == {
        "hot": {"value": "heat"},
        "wind": {"value": "fan"},
        # Explicit mappings take precedence over the range values
        "fan": {"value": "auto"},
        "auto": {"value": "auto"},
        "cold": {"value": "cold"},
        "heat": {"value": "heat"},
    }


@pytest.mark.parametrize(
    ("support_local", "initial_status", "expected_status"),
    [
        (True, "hot", "heat"),
        (True, "cold", "cold"),
        (True, None, None),
        (False, "hot", "hot"),
    ],
)
def test_initialise_device_enum_strategy_maps_initial_status(
    mock_device: CustomerDevice,
    support_local: bool,
    initial_status: str | None,
    expected_status: str | None,
) -> None:
    """The enum mapping is also applied to the initial status."""
    mock_device.support_local = support_local
    mock_device.local_strategy = {}
    mock_device.status_range["mode"] = DeviceStatusRange(
        code="mode", type="Enum", values='{"range":["cold","heat"]}'
    )
    if initial_status is not None:
        mock_device.status["mode"] = initial_status
    quirk = DeviceQuirk().set_dpid_strategy_to_enum(
        dpid=4, dpcode="mode", enum_mapping_map={"hot": "heat"}
    )
    quirk.initialise_device(mock_device)

    assert mock_device.status.get("mode") == expected_status


def test_initialise_device_remove_dpid_strategy(
    mock_device: CustomerDevice,
) -> None:
    """remove_dpid_strategy pops the dpid from local_strategy."""
    mock_device.support_local = True
    mock_device.local_strategy = {1: {"some": "thing"}}
    quirk = DeviceQuirk().remove_dpid_strategy(dpid=1, dpcode="x")
    quirk.initialise_device(mock_device)
    assert 1 not in mock_device.local_strategy


@pytest.mark.parametrize(
    "add_entry",
    [
        lambda quirk, apply_when: quirk.set_dpid_strategy_to_enum(
            dpid=1,
            dpcode="x",
            enum_mapping_map={"on": True},
            apply_when=apply_when,
        ),
        lambda quirk, apply_when: quirk.remove_dpid_strategy(
            dpid=1, dpcode="x", apply_when=apply_when
        ),
    ],
    ids=["set_dpid_strategy_to_enum", "remove_dpid_strategy"],
)
def test_initialise_device_local_strategy_apply_when_not_met(
    mock_device: CustomerDevice,
    add_entry: Callable[
        [DeviceQuirk, Callable[[CustomerDevice], bool]], DeviceQuirk
    ],
) -> None:
    """A local strategy whose apply_when returns False is skipped."""
    mock_device.support_local = True
    mock_device.local_strategy = {1: {"some": "thing"}}
    quirk = add_entry(DeviceQuirk(), lambda _device: False)
    quirk.initialise_device(mock_device)
    assert mock_device.local_strategy == {1: {"some": "thing"}}


@pytest.mark.parametrize(
    ("add_entry", "expected_entry_type"),
    [
        (
            lambda quirk, apply_when: quirk.set_dpid_strategy_to_enum(
                dpid=1,
                dpcode="x",
                enum_mapping_map={"on": True},
                apply_when=apply_when,
            ),
            _LocalConvertStrategy,
        ),
        (
            lambda quirk, apply_when: quirk.remove_dpid_strategy(
                dpid=1, dpcode="x", apply_when=apply_when
            ),
            _LocalStrategyRemoval,
        ),
    ],
    ids=["set_dpid_strategy_to_enum", "remove_dpid_strategy"],
)
def test_local_strategy_apply_when_is_stored(
    add_entry: Callable[
        [DeviceQuirk, Callable[[CustomerDevice], bool]], DeviceQuirk
    ],
    expected_entry_type: type[_QuirkEntry],
) -> None:
    """The builder methods forward apply_when onto the stored entry."""

    def apply_when(_device: CustomerDevice) -> bool:
        return True

    quirk = add_entry(DeviceQuirk(), apply_when)
    entry = quirk._quirk_entries[0]
    assert isinstance(entry, expected_entry_type)
    assert entry.apply_when is apply_when


def test_mqtt_enum_strategy_mapping(
    mock_device: CustomerDevice, mock_manager: Manager
) -> None:
    """_on_device_report maps raw enum values via the enum strategy."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    quirk = (
        DeviceQuirk()
        .add_dpid_boolean(dpid=1, dpcode="x", dpmode=DPMode.READ)
        .set_dpid_strategy_to_enum(
            dpid=1,
            dpcode="x",
            enum_mapping_map={"on": True, "off": False},
        )
    )
    quirk.initialise_device(mock_device)
    mock_manager.device_map[mock_device.id] = mock_device

    assert "x" not in mock_device.status

    # Trigger mqtt updates
    mock_manager._on_device_report(
        mock_device.id,
        [{"dpId": 1, "t": 1752456620499, "value": "off"}],
    )
    assert mock_device.status["x"] is False

    mock_manager._on_device_report(
        mock_device.id,
        [{"dpId": 1, "t": 1752456620499, "value": "on"}],
    )
    assert mock_device.status["x"] is True

    # Unmapped raw value falls back to the Boolean default (False).
    mock_manager._on_device_report(
        mock_device.id,
        [{"dpId": 1, "t": 1752456620499, "value": True}],
    )
    assert mock_device.status["x"] is False


def test_initialise_device_remove_dpid_removes_everything(
    mock_device: CustomerDevice,
) -> None:
    """remove_dpid: function, strategy, status all popped."""
    mock_device.support_local = True
    mock_device.local_strategy = {7: {"some": "thing"}}
    mock_device.function["g"] = DeviceFunction(
        code="g", type="Boolean", values="{}"
    )
    mock_device.status["g"] = True
    mock_device.status_range["g"] = DeviceStatusRange(
        code="g", type="Boolean", values="{}"
    )
    quirk = DeviceQuirk().remove_dpid(dpid=7, dpcode="g")
    quirk.initialise_device(mock_device)
    assert "g" not in mock_device.function
    assert 7 not in mock_device.local_strategy
    assert "g" not in mock_device.status
    assert "g" not in mock_device.status_range


@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        pytest.param("true", True, id="true-string"),
        pytest.param("false", False, id="false-string"),
        pytest.param(True, True, id="native-true"),
        pytest.param("other", "other", id="unmapped"),
    ],
)
def test_initialise_device_map_dpid_initial_status_values(
    mock_device: CustomerDevice,
    raw_value: Any,
    expected: Any,
) -> None:
    """map_dpid_initial_status_values rewrites only mapped initial values."""
    mock_device.status["x"] = raw_value
    quirk = DeviceQuirk().map_dpid_initial_status_values(
        dpid=1, dpcode="x", status_mapping={"true": True, "false": False}
    )
    quirk.initialise_device(mock_device)
    assert mock_device.status["x"] is expected


def test_initialise_device_map_dpid_initial_status_values_unhashable(
    mock_device: CustomerDevice,
) -> None:
    """An unhashable initial value is left untouched."""
    mock_device.status["x"] = ["unhashable"]
    quirk = DeviceQuirk().map_dpid_initial_status_values(
        dpid=1, dpcode="x", status_mapping={"true": True}
    )
    quirk.initialise_device(mock_device)
    assert mock_device.status["x"] == ["unhashable"]


def test_initialise_device_map_dpid_initial_status_values_missing_dpcode(
    mock_device: CustomerDevice,
) -> None:
    """An absent dpcode is left absent."""
    mock_device.status.pop("x", None)
    quirk = DeviceQuirk().map_dpid_initial_status_values(
        dpid=1, dpcode="x", status_mapping={"true": True}
    )
    quirk.initialise_device(mock_device)
    assert "x" not in mock_device.status


def test_initialise_device_map_dpid_initial_status_values_apply_when_not_met(
    mock_device: CustomerDevice,
) -> None:
    """A status mapping whose apply_when returns False is skipped."""
    mock_device.status["x"] = "true"
    quirk = DeviceQuirk().map_dpid_initial_status_values(
        dpid=1,
        dpcode="x",
        status_mapping={"true": True},
        apply_when=lambda _: False,
    )
    quirk.initialise_device(mock_device)
    assert mock_device.status["x"] == "true"


def test_initialise_device_apply_when_met(
    mock_device: CustomerDevice,
) -> None:
    """A definition whose apply_when returns True is applied."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    quirk = DeviceQuirk().add_dpid_boolean(
        dpid=1,
        dpcode="x",
        dpmode=DPMode.READ | DPMode.WRITE,
        apply_when=lambda device: device.status.get("demo_boolean") is True,
    )
    quirk.initialise_device(mock_device)
    assert "x" in mock_device.status_range
    assert "x" in mock_device.function
    assert 1 in mock_device.local_strategy


def test_initialise_device_apply_when_not_met(
    mock_device: CustomerDevice,
) -> None:
    """A definition whose apply_when returns False is skipped."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    quirk = DeviceQuirk().add_dpid_boolean(
        dpid=1,
        dpcode="x",
        dpmode=DPMode.READ | DPMode.WRITE,
        apply_when=lambda device: device.status.get("demo_boolean") is False,
    )
    quirk.initialise_device(mock_device)
    assert "x" not in mock_device.status_range
    assert "x" not in mock_device.function
    assert 1 not in mock_device.local_strategy


def test_initialise_device_remove_dpid_apply_when_not_met(
    mock_device: CustomerDevice,
) -> None:
    """A removal whose apply_when returns False is skipped."""
    mock_device.support_local = True
    mock_device.local_strategy = {7: {"some": "thing"}}
    mock_device.function["g"] = DeviceFunction(
        code="g", type="Boolean", values="{}"
    )
    mock_device.status["g"] = True
    mock_device.status_range["g"] = DeviceStatusRange(
        code="g", type="Boolean", values="{}"
    )
    quirk = DeviceQuirk().remove_dpid(
        dpid=7, dpcode="g", apply_when=lambda _device: False
    )
    quirk.initialise_device(mock_device)
    assert "g" in mock_device.function
    assert 7 in mock_device.local_strategy
    assert "g" in mock_device.status
    assert "g" in mock_device.status_range


def test_initialise_device_apply_when_variants(
    mock_device: CustomerDevice,
) -> None:
    """Two conditional definitions can target the same datapoint."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    quirk = (
        DeviceQuirk()
        .add_dpid_integer(
            dpid=1,
            dpcode="x",
            dpmode=DPMode.READ,
            unit="℃",
            min=0,
            max=100,
            scale=0,
            step=1,
            apply_when=lambda device: device.status.get("demo_integer") == 123,
        )
        .add_dpid_integer(
            dpid=1,
            dpcode="x",
            dpmode=DPMode.READ,
            unit="℉",
            min=0,
            max=100,
            scale=0,
            step=1,
            apply_when=lambda device: device.status.get("demo_integer") != 123,
        )
    )
    quirk.initialise_device(mock_device)
    values = mock_device.status_range["x"].values
    assert json.loads(values or "")["unit"] == "℃"


def test_initialise_device_override_category(
    mock_device: CustomerDevice,
) -> None:
    """initialise_device remaps device.category when an override is set."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    mock_device.category = "original"
    quirk = DeviceQuirk().override_category("kg")
    quirk.initialise_device(mock_device)
    assert mock_device.category == "kg"


def test_initialise_device_without_override_category(
    mock_device: CustomerDevice,
) -> None:
    """initialise_device leaves device.category alone without an override."""
    mock_device.support_local = True
    mock_device.local_strategy = {}
    mock_device.category = "original"
    quirk = DeviceQuirk()
    quirk.initialise_device(mock_device)
    assert mock_device.category == "original"


# --- override_dpid_type_information_cls tests ---


def test_override_dpid_type_information_cls_records_override() -> None:
    """override_dpid_type_information_cls records (dpid, dpcode) → class."""
    quirk = DeviceQuirk().override_dpid_type_information_cls(
        dpid=1,
        dpcode="bm",
        type_information_cls=BitmapTypeInformation,
    )
    assert quirk._type_information_overrides == {
        (1, "bm"): BitmapTypeInformation
    }


def test_override_dpid_type_information_cls_accepts_all_subclasses() -> None:
    """override_dpid_type_information_cls accepts any TypeInformation type."""
    quirk = (
        DeviceQuirk()
        .override_dpid_type_information_cls(
            dpid=1, dpcode="bm", type_information_cls=BitmapTypeInformation
        )
        .override_dpid_type_information_cls(
            dpid=2, dpcode="bo", type_information_cls=BooleanTypeInformation
        )
        .override_dpid_type_information_cls(
            dpid=3, dpcode="en", type_information_cls=EnumTypeInformation
        )
        .override_dpid_type_information_cls(
            dpid=4, dpcode="i", type_information_cls=IntegerTypeInformation
        )
    )
    assert quirk._type_information_overrides == {
        (1, "bm"): BitmapTypeInformation,
        (2, "bo"): BooleanTypeInformation,
        (3, "en"): EnumTypeInformation,
        (4, "i"): IntegerTypeInformation,
    }


def test_get_type_information_cls_returns_override() -> None:
    """get_type_information_cls returns the override registered on the quirk."""
    quirk = DeviceQuirk().override_dpid_type_information_cls(
        dpid=1,
        dpcode="bo",
        type_information_cls=BooleanTypeInformation,
    )
    assert quirk.get_type_information_cls(dpcode="bo") is BooleanTypeInformation


def test_get_type_information_cls_returns_none_when_no_override() -> None:
    """get_type_information_cls returns None when no override is set."""
    quirk = DeviceQuirk().add_dpid_boolean(
        dpid=1, dpcode="bo", dpmode=DPMode.READ
    )
    assert quirk.get_type_information_cls(dpcode="bo") is None


def test_get_type_information_cls_returns_none_for_unknown_dpcode() -> None:
    """get_type_information_cls returns None for an unregistered dpcode."""
    quirk = DeviceQuirk().override_dpid_type_information_cls(
        dpid=1,
        dpcode="bo",
        type_information_cls=BooleanTypeInformation,
    )
    assert quirk.get_type_information_cls(dpcode="unknown") is None


def test_applies_to_records_manufacturer_and_model() -> None:
    """applies_to stores manufacturer and model as readable attributes."""
    quirk = DeviceQuirk().applies_to(
        product_id="abc",
        manufacturer="Acme",
        model="Widget",
        model_id="Wid-1",
    )
    assert quirk.manufacturer == "Acme"
    assert quirk.model == "Widget"
    assert quirk.model_id == "Wid-1"


def test_applies_to_called_twice_raises() -> None:
    """Calling applies_to a second time raises ValueError."""
    quirk = DeviceQuirk().applies_to(product_id="abc")
    with pytest.raises(ValueError, match="already has an applies_to condition"):
        quirk.applies_to(product_id="def")


def test_register_without_applies_to_raises() -> None:
    """Register raises ValueError when applies_to was never called."""
    quirk = DeviceQuirk()
    with pytest.raises(
        ValueError, match="does not have an applies_to condition"
    ):
        quirk.register(QuirksRegistry())


def test_add_dpid_alias() -> None:
    """cloud_dpcode and value_mapping are stored on the definition."""
    quirk = DeviceQuirk().add_dpid_enum(
        dpid=5,
        dpcode="mode",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=["eco", "comfort"],
        cloud_dpcode="eco",
        value_mapping={True: "eco", False: "comfort"},
    )
    entry = quirk._quirk_entries[0]
    assert isinstance(entry, _DatapointDefinition)
    assert entry.dpcode == "mode"
    assert entry.cloud_dpcode == "eco"
    assert entry.value_mapping == {True: "eco", False: "comfort"}


@pytest.mark.parametrize(
    ("alias", "error"),
    [
        pytest.param(
            {"cloud_dpcode": "x"},
            "cannot be an alias of itself",
            id="alias of itself",
        ),
        pytest.param(
            {"value_mapping": {True: False}},
            "has a value_mapping but no cloud_dpcode",
            id="value mapping without cloud code",
        ),
    ],
)
def test_add_dpid_alias_invalid(alias: dict[str, Any], error: str) -> None:
    """An alias needs another code than its own to map values from."""
    with pytest.raises(ValueError, match=error):
        DeviceQuirk().add_dpid_boolean(
            dpid=1, dpcode="x", dpmode=DPMode.READ, **alias
        )


@pytest.mark.parametrize("enum_first", [True, False])
def test_add_dpid_enum_reusing_aliased_cloud_code_raises(
    enum_first: bool,
) -> None:
    """An Enum cannot be presented under an aliased datapoint's cloud code.

    The SDK would check the reports of the aliased datapoint against the
    range of the Enum, and drop them.
    """

    def add_enum(quirk: DeviceQuirk) -> DeviceQuirk:
        return quirk.add_dpid_enum(
            dpid=1,
            dpcode="mode",
            dpmode=DPMode.READ,
            enum_range=["a", "b"],
            cloud_dpcode="work_mode",
        )

    def add_alias(quirk: DeviceQuirk) -> DeviceQuirk:
        return quirk.add_dpid_boolean(
            dpid=2, dpcode="switch", dpmode=DPMode.READ, cloud_dpcode="mode"
        )

    first, second = (
        (add_enum, add_alias) if enum_first else (add_alias, add_enum)
    )
    quirk = first(DeviceQuirk())
    with pytest.raises(ValueError, match="cannot reuse the cloud code"):
        second(quirk)
    assert len(quirk._quirk_entries) == 1


def test_add_dpid_alias_writable_needs_one_to_one_mapping() -> None:
    """Commands need a single cloud value for each presented value."""
    mapping = {"wait_rfid": "charger_wait", "wait_charing": "charger_wait"}
    quirk = DeviceQuirk().add_dpid_enum(
        dpid=1,
        dpcode="work_state",
        dpmode=DPMode.READ,
        enum_range=["charger_wait"],
        cloud_dpcode="state",
        value_mapping=mapping,
    )
    with pytest.raises(ValueError, match="needs a one-to-one value_mapping"):
        quirk.add_dpid_enum(
            dpid=2,
            dpcode="work_state_2",
            dpmode=DPMode.READ | DPMode.WRITE,
            enum_range=["charger_wait"],
            cloud_dpcode="state_2",
            value_mapping=mapping,
        )

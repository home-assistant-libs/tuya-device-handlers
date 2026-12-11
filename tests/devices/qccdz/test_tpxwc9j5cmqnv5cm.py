"""Test the single-gun charger's product-scoped entity definitions."""

from copy import deepcopy
import json
from unittest.mock import patch

import pytest
from tuya_sharing import CustomerDevice, Manager

from tests import create_device
from tuya_device_handlers.definition.sensor import (
    get_default_definition as sensor_definition,
)
from tuya_device_handlers.definition.switch import (
    SwitchDefinition,
    get_default_definition,
)
from tuya_device_handlers.devices.qccdz import ChargerQuirk, get_charger_quirk
from tuya_device_handlers.registry import QuirksRegistry


def charger(device: CustomerDevice) -> ChargerQuirk:
    """Resolve the product through the consumer entry point."""
    result = get_charger_quirk(device)
    assert result is not None
    return result


@pytest.fixture
def device(filled_quirks_registry: QuirksRegistry) -> CustomerDevice:
    """Load the captured specification and apply its registered product rule."""
    result = create_device("qccdz_tpxwc9j5cmqnv5cm.json")
    filled_quirks_registry.initialise_device_quirk(result)
    return result


def test_registration_does_not_rewrite_cloud_model(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The rule selects definitions without inventing or deleting cloud DPs."""
    result = create_device("qccdz_tpxwc9j5cmqnv5cm.json")
    before = deepcopy(
        (
            result.function,
            result.status_range,
            result.local_strategy,
            result.status,
        )
    )
    filled_quirks_registry.initialise_device_quirk(result)
    assert (
        result.function,
        result.status_range,
        result.local_strategy,
        result.status,
    ) == before
    quirk = filled_quirks_registry.get_quirk_for_device(result)
    assert quirk is not None
    assert quirk.quirk_file.name == "qccdz_tpxwc9j5cmqnv5cm.py"
    assert result.support_local is False


@pytest.mark.parametrize(
    ("reported", "expected"),
    [
        ("charge", True),
        ("disabled", False),
        ("discharge", None),
        (None, None),
        ("invalid", None),
    ],
)
def test_request_feedback(
    device: CustomerDevice, reported: str | None, expected: bool | None
) -> None:
    """Actual charging status is independent from the request."""
    definition = charger(device).charging_request(device)
    assert definition is not None
    device.status["charge_discharge"] = reported
    assert definition.switch_wrapper.read_device_status(device) is expected


@pytest.mark.parametrize(
    ("enabled", "raw"), [(True, "charge"), (False, "disabled")]
)
def test_request_commands(
    device: CustomerDevice, enabled: bool, raw: str
) -> None:
    """The cloud receives the original code and enum, never a bool or alias."""
    definition = charger(device).charging_request(device)
    assert definition is not None
    wrapper = definition.switch_wrapper
    assert wrapper.get_update_commands(device, enabled) == [
        {"code": "charge_discharge", "value": raw}
    ]
    assert wrapper.skip_update(device, ["charge_discharge"]) is False
    assert wrapper.skip_update(device, ["evse_state"]) is True


def test_readonly_request_does_not_create_control(
    device: CustomerDevice,
) -> None:
    """Status alone does not grant this product a writable request."""
    device.function.pop("charge_discharge")
    assert charger(device).charging_request(device) is None


@pytest.mark.parametrize("range_values", [["charge"], ["disabled"]])
def test_request_needs_both_command_values(
    device: CustomerDevice, range_values: list[str]
) -> None:
    """Do not offer a start/stop pair the cloud does not advertise."""
    device.function["charge_discharge"].values = json.dumps(
        {"range": range_values}
    )
    assert charger(device).charging_request(device) is None


@pytest.mark.parametrize("range_values", [["charge"], ["disabled"]])
def test_request_needs_both_feedback_values(
    device: CustomerDevice, range_values: list[str]
) -> None:
    """Both request feedback states must be advertised."""
    device.status_range["charge_discharge"].values = json.dumps(
        {"range": range_values}
    )
    assert charger(device).charging_request(device) is None


@pytest.mark.parametrize(
    ("reported", "expected"),
    [
        ("controlpi_12v", False),
        ("controlpi_12v_pwm", False),
        ("controlpi_9v", True),
        ("controlpi_9v_pwm", True),
        ("controlpi_6v", True),
        ("controlpi_6v_pwm", True),
        ("controlpi_error", None),
        ("ventilation_required", None),
        (None, None),
    ],
)
def test_connection_states(
    device: CustomerDevice, reported: str | None, expected: bool | None
) -> None:
    """Only mapped CP states imply connection or disconnection."""
    definition = charger(device).vehicle_connection(device)
    assert definition is not None
    device.status["connection_state"] = reported
    assert (
        definition.binary_sensor_wrapper.read_device_status(device) is expected
    )


@pytest.mark.parametrize(
    ("raw", "state", "flags", "unknown", "expected_raw"),
    [
        (0, False, [], [], 0),
        (2, True, ["ov2_cr_fault"], [], 2),
        (8194, True, ["ov2_cr_fault", "adhesion_fault"], [], 8194),
        ((1 << 20) | 2, True, ["ov2_cr_fault"], [20], (1 << 20) | 2),
        (None, None, None, None, None),
        (-1, None, None, None, None),
        (True, None, None, None, None),
        ("invalid", None, None, None, None),
    ],
)
def test_fault_details(
    device: CustomerDevice,
    raw: int | bool | str | None,
    state: bool | None,
    flags: list[str] | None,
    unknown: list[int] | None,
    expected_raw: int | None,
) -> None:
    """One total fault retains all simultaneous reasons and unknown bits."""
    definition = charger(device).fault(device)
    assert definition is not None
    assert definition.attributes_wrapper is not None
    device.status["fault"] = raw
    assert definition.binary_sensor_wrapper.read_device_status(device) is state
    assert definition.attributes_wrapper.read_device_status(device) == {
        "raw_value": expected_raw,
        "active_flags": flags,
        "unknown_bits": unknown,
    }


def test_partial_fault_clear_uses_current_value(device: CustomerDevice) -> None:
    """Removing one reason retains the other; zero clears all reasons."""
    definition = charger(device).fault(device)
    assert definition is not None
    assert definition.attributes_wrapper is not None
    device.status["fault"] = 8194
    details = definition.attributes_wrapper.read_device_status(device)
    assert details is not None
    assert details["active_flags"] == ["ov2_cr_fault", "adhesion_fault"]
    device.status["fault"] = 2
    details = definition.attributes_wrapper.read_device_status(device)
    assert details is not None
    assert details["active_flags"] == ["ov2_cr_fault"]
    device.status["fault"] = 0
    assert definition.binary_sensor_wrapper.read_device_status(device) is False
    details = definition.attributes_wrapper.read_device_status(device)
    assert details is not None
    assert details["active_flags"] == []


def test_label_order_is_taken_from_device_metadata(
    device: CustomerDevice,
) -> None:
    """The product rule does not hardcode label bit positions."""
    specification = json.loads(device.status_range["fault"].values)
    specification["label"].reverse()
    device.status_range["fault"].values = json.dumps(specification)
    device.status["fault"] = 1
    definition = charger(device).fault(device)
    assert definition is not None
    assert definition.attributes_wrapper is not None
    details = definition.attributes_wrapper.read_device_status(device)
    assert details is not None
    assert details["active_flags"] == ["high_temp"]


@pytest.mark.parametrize(
    "dpcode",
    ["connection_state", "fault"],
)
def test_wrong_type_does_not_fall_back(
    device: CustomerDevice, dpcode: str
) -> None:
    """An unsupported product definition cannot become a Boolean by fallback."""
    device.status_range[dpcode].type = "Boolean"
    device.function.pop(dpcode, None)
    device.status[dpcode] = True
    quirk = charger(device)
    lookup = quirk.fault if dpcode == "fault" else quirk.vehicle_connection
    assert lookup(device) is None


def test_different_pid_does_not_gain_product_definitions(
    device: CustomerDevice,
) -> None:
    """Same category and DP names do not apply the product's private rules."""
    device.product_id = "another_product"
    assert get_charger_quirk(device) is None
    assert sensor_definition(device, "charge_power") is not None


def test_code_reports_update_only_the_addressed_device(
    device: CustomerDevice, mock_manager: Manager
) -> None:
    """Real SDK code reports work without a synthetic local strategy."""
    other = deepcopy(device)
    other.id = "other_device_same_product"
    other.status["charge_discharge"] = "disabled"
    other.status["fault"] = 0
    mock_manager.device_map = {device.id: device, other.id: other}
    request = charger(device).charging_request(device)
    fault = charger(device).fault(device)
    other_request = charger(other).charging_request(other)
    other_fault = charger(other).fault(other)
    assert request and fault and other_request and other_fault
    mock_manager._on_device_report(
        device.id,
        [
            {"code": "charge_discharge", "value": "charge"},
            {"code": "fault", "value": 8194},
        ],
    )
    assert request.switch_wrapper.read_device_status(device) is True
    assert fault.binary_sensor_wrapper.read_device_status(device) is True
    assert other_request.switch_wrapper.read_device_status(other) is False
    assert other_fault.binary_sensor_wrapper.read_device_status(other) is False
    assert device.local_strategy == {}


def test_undeclared_connection_value_is_unknown(device: CustomerDevice) -> None:
    """A known CP value outside this device's declared range is not accepted."""
    device.status_range["connection_state"].values = json.dumps(
        {"range": ["controlpi_12v"]}
    )
    device.status["connection_state"] = "controlpi_9v"
    definition = charger(device).vehicle_connection(device)
    assert definition is not None
    assert definition.binary_sensor_wrapper.read_device_status(device) is None


def test_request_requires_reported_state_metadata(
    device: CustomerDevice,
) -> None:
    """A writable command alone cannot supply request feedback."""
    device.status_range.pop("charge_discharge")
    assert charger(device).charging_request(device) is None


def test_request_only_product(
    device: CustomerDevice, filled_quirks_registry: QuirksRegistry
) -> None:
    """A charger can opt into request handling independently of telemetry."""

    class RequestOnlyCharger(ChargerQuirk):
        @staticmethod
        def charging_request(device: CustomerDevice) -> SwitchDefinition | None:
            return get_default_definition(device, "auto_start_enabled")

    device.product_id = "request_only_test_product"
    with patch.object(
        filled_quirks_registry, "_quirks", filled_quirks_registry._quirks.copy()
    ):
        RequestOnlyCharger().applies_to(product_id=device.product_id).register(
            filled_quirks_registry
        )
        quirk = charger(device)
        definition = quirk.charging_request(device)
        assert definition is not None
        assert definition.switch_wrapper.read_device_status(device) is True
        assert quirk.vehicle_connection(device) is None
        assert quirk.fault(device) is None

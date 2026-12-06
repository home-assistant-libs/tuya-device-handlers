"""Test DeviceWrapper classes."""

from typing import Any

import pytest
from tuya_sharing import CustomerDevice

from tuya_device_handlers.device_wrapper import SetValueOutOfRangeError
from tuya_device_handlers.device_wrapper.common import (
    DPCodeTypeInformationWrapper,
)
from tuya_device_handlers.device_wrapper.extended import (
    DPCodeInvertedBooleanWrapper,
    DPCodeInvertedPercentageWrapper,
    DPCodePercentageWrapper,
    DPCodeRoundedIntegerWrapper,
)


@pytest.mark.parametrize(
    ("wrapper_type", "dpcode", "status", "expected_device_status"),
    [
        (DPCodeRoundedIntegerWrapper, "demo_integer", 0, 0),
        (DPCodeRoundedIntegerWrapper, "demo_integer", 123, 12),
        (DPCodePercentageWrapper, "demo_integer", 0, 0),
        (DPCodePercentageWrapper, "demo_integer", 123, 12),
        (DPCodeInvertedPercentageWrapper, "demo_integer", 0, 100),
        (DPCodeInvertedPercentageWrapper, "demo_integer", 123, 88),
        (DPCodeInvertedBooleanWrapper, "demo_boolean", True, False),
        (DPCodeInvertedBooleanWrapper, "demo_boolean", False, True),
    ],
)
def test_read_device_status(
    dpcode: str,
    wrapper_type: type[DPCodeTypeInformationWrapper[Any, Any, Any]],
    status: Any,
    expected_device_status: Any,
    mock_device: CustomerDevice,
) -> None:
    """Test read_device_status."""
    mock_device.status[dpcode] = status
    wrapper = wrapper_type.find_dpcode(mock_device, dpcode)

    assert wrapper
    assert wrapper.read_device_status(mock_device) == expected_device_status

    # All wrappers return None if status is None
    mock_device.status[dpcode] = None
    assert wrapper.read_device_status(mock_device) is None

    # All wrappers return None if status is missing
    mock_device.status.pop(dpcode)
    assert wrapper.read_device_status(mock_device) is None


@pytest.mark.parametrize(
    ("wrapper_type", "dpcode", "value", "expected"),
    [
        (
            DPCodePercentageWrapper,
            "demo_integer",
            11.3,
            [{"code": "demo_integer", "value": 113}],
        ),
        (
            DPCodeInvertedPercentageWrapper,
            "demo_integer",
            11.3,
            [{"code": "demo_integer", "value": 887}],
        ),
        (
            DPCodeInvertedBooleanWrapper,
            "demo_boolean",
            False,
            [{"code": "demo_boolean", "value": True}],
        ),
    ],
)
def test_get_update_commands(
    dpcode: str,
    wrapper_type: type[DPCodeTypeInformationWrapper[Any, Any, Any]],
    value: Any,
    expected: list[dict[str, Any]],
    mock_device: CustomerDevice,
) -> None:
    """Test read_device_status."""
    wrapper = wrapper_type.find_dpcode(mock_device, dpcode)

    assert wrapper
    assert wrapper.get_update_commands(mock_device, value) == expected


@pytest.mark.parametrize(
    ("values", "value", "expected"),
    [
        (
            '{"unit": "%", "min": 30, "max": 80, "scale": 0, "step": 5}',
            33,
            35,
        ),
        (
            '{"unit": "%", "min": 32, "max": 80, "scale": 0, "step": 5}',
            80,
            77,
        ),
        (
            '{"unit": "%", "min": 300, "max": 800, "scale": 1, "step": 25}',
            33,
            325,
        ),
        (
            '{"unit": "%", "min": 305, "max": 805, "scale": 1, "step": 50}',
            30,
            305,
        ),
        (
            '{"unit": "%", "min": 305, "max": 805, "scale": 1, "step": 50}',
            31,
            305,
        ),
        (
            '{"unit": "%", "min": 300, "max": 800, "scale": 1, "step": 6}',
            34,
            342,
        ),
        (
            '{"unit": "%", "min": 0, "max": 100, "scale": 0, "step": 1}',
            33,
            33,
        ),
    ],
)
def test_get_update_commands_rounded_integer(
    values: str,
    value: int,
    expected: int,
    mock_device: CustomerDevice,
) -> None:
    """Test DPCodeRoundedIntegerWrapper normalizes writes to the step."""
    mock_device.function["demo_integer"].values = values
    mock_device.status_range["demo_integer"].values = values
    wrapper = DPCodeRoundedIntegerWrapper.find_dpcode(
        mock_device, "demo_integer"
    )

    assert wrapper
    assert wrapper.get_update_commands(mock_device, value) == [
        {"code": "demo_integer", "value": expected}
    ]


def test_get_update_commands_rounded_integer_out_of_range(
    mock_device: CustomerDevice,
) -> None:
    """Test rounded writes reject values outside the datapoint range."""
    values = '{"unit": "%", "min": 30, "max": 80, "scale": 0, "step": 5}'
    mock_device.function["demo_integer"].values = values
    mock_device.status_range["demo_integer"].values = values
    wrapper = DPCodeRoundedIntegerWrapper.find_dpcode(
        mock_device, "demo_integer"
    )

    assert wrapper
    with pytest.raises(SetValueOutOfRangeError):
        wrapper.get_update_commands(mock_device, 81)

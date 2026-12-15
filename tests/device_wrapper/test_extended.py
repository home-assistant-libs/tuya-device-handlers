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
from tuya_device_handlers.type_information_ex import (
    InvertedIntegerTypeInformationEx,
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
    unquirked_device: CustomerDevice,
) -> None:
    """Test read_device_status."""
    unquirked_device.status[dpcode] = status
    wrapper = wrapper_type.find_dpcode(unquirked_device, dpcode)

    assert wrapper
    assert (
        wrapper.read_device_status(unquirked_device) == expected_device_status
    )

    # All wrappers return None if status is None
    unquirked_device.status[dpcode] = None
    assert wrapper.read_device_status(unquirked_device) is None

    # All wrappers return None if status is missing
    unquirked_device.status.pop(dpcode)
    assert wrapper.read_device_status(unquirked_device) is None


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
    unquirked_device: CustomerDevice,
) -> None:
    """Test read_device_status."""
    wrapper = wrapper_type.find_dpcode(unquirked_device, dpcode)

    assert wrapper
    assert wrapper.get_update_commands(unquirked_device, value) == expected


@pytest.mark.parametrize(
    ("values", "value", "expected"),
    [
        (
            '{"unit": "%", "min": 30, "max": 80, "scale": 0, "step": 5}',
            30,
            30,
        ),
        (
            '{"unit": "%", "min": 30, "max": 80, "scale": 0, "step": 5}',
            33,
            35,
        ),
        (
            '{"unit": "%", "min": 30, "max": 80, "scale": 0, "step": 5}',
            32,
            30,
        ),
        (
            '{"unit": "%", "min": 30, "max": 80, "scale": 0, "step": 5}',
            79,
            80,
        ),
        (
            '{"unit": "%", "min": 30, "max": 80, "scale": 0, "step": 5}',
            80,
            80,
        ),
        (
            '{"unit": "%", "min": 35, "max": 70, "scale": 0, "step": 5}',
            36,
            35,
        ),
        (
            '{"unit": "%", "min": 35, "max": 70, "scale": 0, "step": 5}',
            69,
            70,
        ),
        (
            '{"unit": "%", "min": 32, "max": 80, "scale": 0, "step": 5}',
            33,
            32,
        ),
        (
            '{"unit": "%", "min": 32, "max": 80, "scale": 0, "step": 5}',
            80,
            77,
        ),
        (
            '{"unit": "%", "min": 0, "max": 100, "scale": 0, "step": 1}',
            33,
            33,
        ),
        (
            '{"unit": "%", "min": 0, "max": 100, "scale": 0, "step": 0}',
            33,
            33,
        ),
    ],
)
def test_get_update_commands_rounded_integer(
    values: str,
    value: int,
    expected: int,
    unquirked_device: CustomerDevice,
) -> None:
    """Test DPCodeRoundedIntegerWrapper normalizes writes to the step."""
    unquirked_device.function["demo_integer"].values = values
    unquirked_device.status_range["demo_integer"].values = values
    wrapper = DPCodeRoundedIntegerWrapper.find_dpcode(
        unquirked_device, "demo_integer"
    )

    assert wrapper
    assert wrapper.get_update_commands(unquirked_device, value) == [
        {"code": "demo_integer", "value": expected}
    ]


@pytest.mark.parametrize("value", [29, 81])
def test_get_update_commands_rounded_integer_out_of_range(
    value: int,
    unquirked_device: CustomerDevice,
) -> None:
    """Test rounded writes reject values outside the datapoint range."""
    values = '{"unit": "%", "min": 30, "max": 80, "scale": 0, "step": 5}'
    unquirked_device.function["demo_integer"].values = values
    unquirked_device.status_range["demo_integer"].values = values
    wrapper = DPCodeRoundedIntegerWrapper.find_dpcode(
        unquirked_device, "demo_integer"
    )

    assert wrapper
    with pytest.raises(SetValueOutOfRangeError):
        wrapper.get_update_commands(unquirked_device, value)


@pytest.mark.parametrize("value", [None, "33"])
def test_get_update_commands_rounded_integer_invalid(
    value: Any,
    unquirked_device: CustomerDevice,
) -> None:
    """Test rounded writes reject non-numeric values."""
    values = '{"unit": "%", "min": 30, "max": 80, "scale": 0, "step": 5}'
    unquirked_device.function["demo_integer"].values = values
    unquirked_device.status_range["demo_integer"].values = values
    wrapper = DPCodeRoundedIntegerWrapper.find_dpcode(
        unquirked_device, "demo_integer"
    )

    assert wrapper
    with pytest.raises(SetValueOutOfRangeError):
        wrapper.get_update_commands(unquirked_device, value)


def test_get_update_commands_rounded_integer_inverted(
    unquirked_device: CustomerDevice,
) -> None:
    """Test rounded writes preserve type-information conversions."""
    values = '{"unit": "%", "min": 0, "max": 100, "scale": 0, "step": 1}'
    unquirked_device.function["demo_integer"].values = values
    unquirked_device.status_range["demo_integer"].values = values
    type_information = InvertedIntegerTypeInformationEx(
        dpcode="demo_integer",
        type_data="",
        report_type=None,
        min=0,
        max=100,
        scale=0,
        step=1,
    )
    wrapper = DPCodeRoundedIntegerWrapper(
        dpcode="demo_integer", type_information=type_information
    )

    assert wrapper.get_update_commands(unquirked_device, 30) == [
        {"code": "demo_integer", "value": 70}
    ]

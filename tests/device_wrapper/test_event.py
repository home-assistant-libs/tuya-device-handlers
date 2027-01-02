"""Test DeviceWrapper classes."""

import base64
from typing import Any

import pytest

from tests import create_device, without_quirk
from tuya_device_handlers.device import TuyaDevice
from tuya_device_handlers.device_wrapper.common import (
    DPCodeTypeInformationWrapper,
)
from tuya_device_handlers.device_wrapper.event import (
    Base64Utf8RawEventWrapper,
    Base64Utf8StringEventWrapper,
    BooleanTriggerEventWrapper,
    IntegerUserIdEventWrapper,
    IpcDoorbellEventWrapper,
    SimpleEventEnumWrapper,
)

from . import inject_dpcode


@pytest.mark.parametrize(
    ("wrapper_type", "dpcode", "status", "expected_device_status"),
    [
        (
            Base64Utf8RawEventWrapper,
            "demo_raw",
            "aHR0cHM6Ly9zb21lLXBpY3R1cmUtdXJsLmNvbS9pbWFnZS5qcGc=",
            (
                "triggered",
                {"message": "https://some-picture-url.com/image.jpg"},
            ),
        ),
        (
            Base64Utf8StringEventWrapper,
            "demo_string",
            "TXkgZG9nIGF0ZSBteSBkaW5uZXI=",
            (
                "triggered",
                {"message": "My dog ate my dinner"},
            ),
        ),
        (
            SimpleEventEnumWrapper,
            "demo_enum",
            "scene",
            ("scene", None),
        ),
        (
            BooleanTriggerEventWrapper,
            "demo_boolean",
            True,
            ("triggered", None),
        ),
        (
            IntegerUserIdEventWrapper,
            "demo_integer",
            30,  # demo_integer has scale 1
            ("triggered", {"user_id": 3}),
        ),
    ],
)
def test_read_device_status(
    dpcode: str,
    wrapper_type: type[DPCodeTypeInformationWrapper[Any, Any, Any]],
    status: Any,
    expected_device_status: Any,
    unquirked_device: TuyaDevice,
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


def test_boolean_trigger_event(
    unquirked_device: TuyaDevice,
) -> None:
    """Test boolean trigger wrapper ignores false and exposes its options."""
    wrapper = BooleanTriggerEventWrapper.find_dpcode(
        unquirked_device, "demo_boolean"
    )

    assert wrapper
    assert wrapper.options == ["triggered"]

    # A false report is not an event
    unquirked_device.status["demo_boolean"] = False
    assert wrapper.read_device_status(unquirked_device) is None


def test_integer_user_id_event_options(
    unquirked_device: TuyaDevice,
) -> None:
    """Test integer user id wrapper exposes its options."""
    wrapper = IntegerUserIdEventWrapper.find_dpcode(
        unquirked_device, "demo_integer"
    )

    assert wrapper
    assert wrapper.options == ["triggered"]


def test_integer_user_id_event_range(unquirked_device: TuyaDevice) -> None:
    """Test integer user id wrapper with a lock unlock datapoint."""
    inject_dpcode(
        unquirked_device,
        "unlock_fingerprint",
        3,
        dptype="Integer",
        values='{"min": 0, "max": 999, "scale": 0, "step": 1}',
    )
    wrapper = IntegerUserIdEventWrapper.find_dpcode(
        unquirked_device, "unlock_fingerprint"
    )

    assert wrapper
    assert wrapper.read_device_status(unquirked_device) == (
        "triggered",
        {"user_id": 3},
    )

    # A value outside the datapoint range is not an event
    unquirked_device.status["unlock_fingerprint"] = 1000
    assert wrapper.read_device_status(unquirked_device) is None


@pytest.mark.parametrize(
    ("message", "expected_device_status"),
    [
        (
            b'{"v": "4.0", "cmd": "ipc_doorbell", "type": "image"}',
            ("ring", None),
        ),
        (b'{"v": "4.0", "cmd": "ipc_motion"}', None),
        (b'{"v": "4.0", "cmd": "ipc_human"}', None),
        (b'{"v": "4.0"}', None),
        (b'["ipc_doorbell"]', None),
        (b"ipc_doorbell", None),
        (b"\xff\xfe", None),
        (b"", None),
    ],
)
def test_ipc_doorbell_event(
    message: bytes, expected_device_status: tuple[str, None] | None
) -> None:
    """Test only the message about the doorbell button is a ring."""
    device = without_quirk(create_device("sp_sdd5f5f2dl5wydjf.json"))
    wrapper = IpcDoorbellEventWrapper.find_dpcode(device, "initiative_message")

    assert wrapper
    assert wrapper.options == ["ring"]

    device.status["initiative_message"] = base64.b64encode(message).decode()
    assert wrapper.read_device_status(device) == expected_device_status

    # No message yet
    device.status.pop("initiative_message")
    assert wrapper.read_device_status(device) is None


def test_ipc_doorbell_event_without_button() -> None:
    """Test a camera without a doorbell button does not ring."""
    device = without_quirk(create_device("sp_sdd5f5f2dl5wydjf.json"))
    device.status_range.pop("doorbell_active")

    assert (
        IpcDoorbellEventWrapper.find_dpcode(device, "initiative_message")
        is None
    )

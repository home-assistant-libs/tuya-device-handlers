"""Tuya device wrapper."""

import base64
import json
from typing import Any, Self

from tuya_device_handlers.device import TuyaDevice

from .common import (
    DPCodeBooleanWrapper,
    DPCodeEnumWrapper,
    DPCodeIntegerWrapper,
    DPCodeRawWrapper,
    DPCodeStringWrapper,
)


class SimpleEventEnumWrapper(DPCodeEnumWrapper[tuple[str, None]]):
    """Wrapper for event enum DP codes.

    Does not provide attributes.
    """

    def read_device_status(self, device: TuyaDevice) -> tuple[str, None] | None:
        """Return the event details."""
        if (raw_value := self._read_dpcode_value(device)) is None:
            return None
        return (raw_value, None)


class Base64Utf8StringEventWrapper(
    DPCodeStringWrapper[tuple[str, dict[str, Any]]]
):
    """Wrapper for a string message received in a base64/UTF-8 STRING DPCode.

    Raises 'triggered' event, with the message in the event attributes.
    """

    def __init__(self, dpcode: str, type_information: Any) -> None:
        """Init Base64Utf8StringEventWrapper."""
        super().__init__(dpcode, type_information)
        self.options = ["triggered"]

    def read_device_status(
        self, device: TuyaDevice
    ) -> tuple[str, dict[str, Any]] | None:
        """Return the event with message attribute."""
        if (raw_value := self._read_dpcode_value(device)) is None:
            return None
        return (
            "triggered",
            {"message": base64.b64decode(raw_value).decode("utf-8")},
        )


class Base64Utf8RawEventWrapper(DPCodeRawWrapper[tuple[str, dict[str, Any]]]):
    """Wrapper for a string message received in a base64/UTF-8 RAW DPCode.

    Raises 'triggered' event, with the message in the event attributes.
    """

    def __init__(self, dpcode: str, type_information: Any) -> None:
        """Init Base64Utf8RawEventWrapper."""
        super().__init__(dpcode, type_information)
        self.options = ["triggered"]

    def read_device_status(
        self, device: TuyaDevice
    ) -> tuple[str, dict[str, Any]] | None:
        """Return the event with message attribute."""
        if (status := self._read_dpcode_value(device)) is None:
            return None
        return ("triggered", {"message": status.decode("utf-8")})


class BooleanTriggerEventWrapper(DPCodeBooleanWrapper[tuple[str, None]]):
    """Wrapper for Boolean DP codes pushed as true when something happens.

    Locks report e.g. `hijack: true` or `open_inside: true` and never reset the
    value, so a binary sensor would stay on forever. Raises a 'triggered'
    event whenever the DP code is reported as true; false is ignored.
    """

    def __init__(self, dpcode: str, type_information: Any) -> None:
        """Init BooleanTriggerEventWrapper."""
        super().__init__(dpcode, type_information)
        self.options = ["triggered"]

    def read_device_status(self, device: TuyaDevice) -> tuple[str, None] | None:
        """Return the event when the DP code is true."""
        if not self._read_dpcode_value(device):
            return None
        return ("triggered", None)


class IntegerUserIdEventWrapper(
    DPCodeIntegerWrapper[tuple[str, dict[str, Any]]]
):
    """Wrapper for Integer DP codes reporting an action with a user id.

    Locks report e.g. `unlock_fingerprint: 3` every time user 3 unlocks the
    door. Raises a 'triggered' event with the user id in the attributes.
    """

    def __init__(self, dpcode: str, type_information: Any) -> None:
        """Init IntegerUserIdEventWrapper."""
        super().__init__(dpcode, type_information)
        self.options = ["triggered"]

    def read_device_status(
        self, device: TuyaDevice
    ) -> tuple[str, dict[str, Any]] | None:
        """Return the event with the user id attribute."""
        if (value := self._read_dpcode_value(device)) is None:
            return None
        return ("triggered", {"user_id": int(value)})


class IpcDoorbellEventWrapper(DPCodeRawWrapper[tuple[str, None]]):
    """Wrapper for the doorbell button in the messages of a camera.

    Cameras push all their messages in one RAW DPCode, as JSON with the kind
    of message in `cmd`: `ipc_doorbell`, `ipc_motion`, `ipc_human`, ...
    Raises a 'ring' event for `ipc_doorbell`, other messages are ignored.

    The wrapper is only found if the device has a doorbell button, as cameras
    without one use the same DPCode.
    """

    def __init__(self, dpcode: str, type_information: Any) -> None:
        """Init IpcDoorbellEventWrapper."""
        super().__init__(dpcode, type_information)
        self.options = ["ring"]

    @classmethod
    def find_dpcode(
        cls,
        device: TuyaDevice,
        dpcodes: str | tuple[str, ...] | None,
        *,
        prefer_function: bool = False,
    ) -> Self | None:
        """Find the dpcode, unless the device has no doorbell button."""
        if "doorbell_active" not in device.status_range:
            return None
        return super().find_dpcode(
            device, dpcodes, prefer_function=prefer_function
        )

    def read_device_status(self, device: TuyaDevice) -> tuple[str, None] | None:
        """Return the event when the message is about the doorbell button."""
        if (raw_value := self._read_dpcode_value(device)) is None:
            return None
        try:
            message = json.loads(raw_value)
        except ValueError:
            return None
        if (
            not isinstance(message, dict)
            or message.get("cmd") != "ipc_doorbell"
        ):
            return None
        return ("ring", None)

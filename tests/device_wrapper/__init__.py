"""Test DeviceWrapper classes."""

from typing import Any

from tuya_sharing import DeviceFunction, DeviceStatusRange

from tests import send_device_update
from tuya_device_handlers.device import TuyaDevice
from tuya_device_handlers.device_wrapper.base import DeviceWrapper


def send_wrapper_update(
    device: TuyaDevice,
    wrapper: DeviceWrapper[Any],
    updated_status_properties: dict[str, Any] | None = None,
    dp_timestamps: dict[str, int] | None = None,
) -> None:
    """Send device update, and trigger skip_update."""
    send_device_update(device, updated_status_properties)
    if updated_status_properties:
        wrapper.skip_update(
            device, list(updated_status_properties), dp_timestamps
        )


def inject_dpcode_status(
    unquirked_device: TuyaDevice, dpcode: str, state: Any
) -> None:
    """Inject a status value for a dpcode into a mock device."""
    unquirked_device.status[dpcode] = state


def inject_dpcode_function(
    unquirked_device: TuyaDevice, dpcode: str, dptype: str, values: str
) -> None:
    """Inject a function definition for a dpcode into a mock device."""
    unquirked_device.function[dpcode] = DeviceFunction(
        {"code": dpcode, "type": dptype, "values": values}
    )


def inject_dpcode_status_range(
    unquirked_device: TuyaDevice, dpcode: str, dptype: str, values: str
) -> None:
    """Inject a status range definition for a dpcode into a mock device."""
    unquirked_device.status_range[dpcode] = DeviceStatusRange(
        {"code": dpcode, "type": dptype, "values": values}
    )


def inject_dpcode(
    unquirked_device: TuyaDevice,
    dpcode: str,
    state: Any,
    *,
    dptype: str | None = None,
    values: str = "{}",
    skip_function: bool = False,
    skip_status_range: bool = False,
) -> None:
    """Inject a dpcode with status, function, and status range."""
    inject_dpcode_status(unquirked_device, dpcode, state)
    if dptype is not None:
        if not skip_function:
            inject_dpcode_function(unquirked_device, dpcode, dptype, values)
        if not skip_status_range:
            inject_dpcode_status_range(unquirked_device, dpcode, dptype, values)

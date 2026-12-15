"""Tuya device with the quirk applied to it, if any."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from tuya_sharing import CustomerDevice, DeviceFunction, DeviceStatusRange

    from .registry import DeviceQuirkProtocol


@dataclass(frozen=True)
class TuyaDevice:
    """A Tuya device and the quirk applied to it, if any.

    `QuirksRegistry.initialise_device_quirk` applies the quirk to the SDK
    device and returns it wrapped here, so the device keeps the quirk that
    was applied to it, without adding attributes to the SDK object.

    The properties expose what definitions and wrappers read from the
    device. `sdk_device` is for SDK-only work, such as applying the quirk,
    diagnostics, or the host integration's own use of the SDK.
    """

    sdk_device: CustomerDevice
    quirk: DeviceQuirkProtocol | None

    @property
    def id(self) -> str:
        """Device id."""
        return self.sdk_device.id

    @property
    def category(self) -> str:
        """Product category, as overridden by the quirk."""
        return self.sdk_device.category

    @property
    def product_id(self) -> str:
        """Product id."""
        return self.sdk_device.product_id

    @property
    def status(self) -> dict[str, Any]:
        """Current datapoint values, by code."""
        return self.sdk_device.status

    @property
    def function(self) -> dict[str, DeviceFunction]:
        """Writable datapoints, by code."""
        return self.sdk_device.function

    @property
    def status_range(self) -> dict[str, DeviceStatusRange]:
        """Readable datapoints, by code."""
        return self.sdk_device.status_range

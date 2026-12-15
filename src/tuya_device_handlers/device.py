"""Device with the quirk assigned to it."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tuya_sharing import CustomerDevice

    from .registry import DeviceQuirkProtocol


@dataclass(frozen=True)
class QuirkedDevice:
    """A Tuya device and the quirk assigned to it.

    `QuirksRegistry.initialise_device_quirk` applies the quirk to the SDK
    device and returns it wrapped here, so the device keeps the quirk that
    was applied to it, without adding attributes to the SDK object.
    """

    sdk_device: CustomerDevice
    quirk: DeviceQuirkProtocol | None

"""Tuya binary sensor definition."""

from collections.abc import Callable
from dataclasses import dataclass

from tuya_device_handlers.device import TuyaDevice
from tuya_device_handlers.device_wrapper import DeviceWrapper
from tuya_device_handlers.device_wrapper.binary_sensor import (
    DPCodeBitmapBitWrapper,
    DPCodeInSetValue,
    DPCodeInSetWrapper,
)
from tuya_device_handlers.device_wrapper.common import DPCodeBooleanWrapper

from .base import BaseEntityQuirk

# A raw value, or a set of raw values
type BinarySensorValues = DPCodeInSetValue | set[DPCodeInSetValue]


@dataclass(kw_only=True)
class BinarySensorDefinition:
    """Definition for a binary sensor entity."""

    binary_sensor_wrapper: DeviceWrapper[bool]


@dataclass(kw_only=True)
class BinarySensorQuirk(BaseEntityQuirk):
    """Quirk for a binary sensor entity."""

    definition_fn: Callable[
        [TuyaDevice],
        BinarySensorDefinition | None,
    ]


def _as_set(values: BinarySensorValues) -> set[DPCodeInSetValue]:
    """Return the raw value(s) as a set."""
    return values if isinstance(values, set) else {values}


def get_default_definition(
    device: TuyaDevice,
    dpcode: str,
    bitmap_key: str | None = None,
    on_value: BinarySensorValues = True,
    off_value: BinarySensorValues | None = None,
) -> BinarySensorDefinition | None:
    """Get the default binary sensor definition for a device."""
    if bitmap_key is not None:
        if bitmap_wrapper := DPCodeBitmapBitWrapper.find_dpcode(
            device, dpcode, bitmap_key=bitmap_key
        ):
            return BinarySensorDefinition(binary_sensor_wrapper=bitmap_wrapper)
        return None

    if bool_type := DPCodeBooleanWrapper.find_dpcode(device, dpcode):
        return BinarySensorDefinition(binary_sensor_wrapper=bool_type)

    # Legacy / compatibility
    if not (
        dpcode in device.function
        or dpcode in device.status
        or dpcode in device.status_range
    ):
        return None
    return BinarySensorDefinition(
        binary_sensor_wrapper=DPCodeInSetWrapper(
            dpcode,
            _as_set(on_value),
            None if off_value is None else _as_set(off_value),
        )
    )

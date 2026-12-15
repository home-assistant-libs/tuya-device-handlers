"""Tuya camera definition."""

from collections.abc import Callable
from dataclasses import dataclass

from tuya_device_handlers.device import TuyaDevice
from tuya_device_handlers.device_wrapper import DeviceWrapper
from tuya_device_handlers.device_wrapper.common import DPCodeBooleanWrapper

from .base import BaseEntityQuirk


@dataclass(kw_only=True)
class CameraDefinition:
    """Definition for a camera entity."""

    motion_detection_switch: DeviceWrapper[bool] | None
    recording_status: DeviceWrapper[bool] | None


@dataclass(kw_only=True)
class CameraQuirk(BaseEntityQuirk):
    """Quirk for a camera entity."""

    definition_fn: Callable[
        [TuyaDevice],
        CameraDefinition | None,
    ]


def get_default_definition(device: TuyaDevice) -> CameraDefinition:
    """Get the default camera definition for a device."""
    return CameraDefinition(
        motion_detection_switch=DPCodeBooleanWrapper.find_dpcode(
            device, "motion_switch", prefer_function=True
        ),
        recording_status=DPCodeBooleanWrapper.find_dpcode(
            device, "record_switch"
        ),
    )

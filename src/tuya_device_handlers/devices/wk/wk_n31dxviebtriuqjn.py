"""Quirk for R7 Smart Wifi Thermostat new (product_id n31dxviebtriuqjn).

DP 2 (``mode``) is missing the expected ``home`` and ``temporary`` values
for the enum: ``home`` is Manual, ``auto`` the weekly schedule and
``temporary`` the schedule overridden until the next slot.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="n31dxviebtriuqjn")
    .add_dpid_enum(
        dpid=2,
        dpcode="mode",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=["auto", "home", "temporary"],
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

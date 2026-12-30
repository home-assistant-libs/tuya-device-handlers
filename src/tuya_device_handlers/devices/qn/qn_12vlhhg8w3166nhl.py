"""Quirk for the Klarstein HotSpot Spotless Smart panel heater.

The Tuya cloud declares temp_current with the countdown timer's specification
(unit "min", 0 to 1440, step 60), so the climate entity shows no current
temperature. The values here follow the thing model of the device (dpid 4).
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(
        product_id="12vlhhg8w3166nhl",
        manufacturer="Klarstein",
        model="HotSpot Spotless Smart",
    )
    .add_dpid_integer(
        dpid=4,
        dpcode="temp_current",
        dpmode=DPMode.READ,
        unit="℃",
        min=0,
        max=100,
        scale=0,
        step=1,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

"""Quirk for EZAIOT TRV901W WiFi radiator valve (siuigsky8rpz2slf).

The cloud database only lists `eco` and `auto` for the `mode` datapoint, but
the device also sends `Comfort` for it, which the cloud enum doesn't list.
Redeclare the full enum range so Home Assistant exposes it as a preset.
See #848.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="siuigsky8rpz2slf")
    .add_dpid_enum(
        dpid=2,
        dpcode="mode",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=[
            "eco",      # already in the cloud range
            "auto",     # already in the cloud range
            "Comfort",  # from the warning log
        ],
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

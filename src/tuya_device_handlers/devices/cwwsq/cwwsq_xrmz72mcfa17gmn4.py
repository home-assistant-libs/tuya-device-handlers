"""Quirk for Smart Pet Feeder with water dispenser (xrmz72mcfa17gmn4).

The feeder reports its warnings on dpid 13, but the cloud doesn't declare that
datapoint, so the reports are dropped as an unknown dpid. This adds it as the
`fault` bitmap.

`food_shortage` (bit 0) and `low_water` (bit 2) were confirmed on the device.
`feed_blockage` (bit 1) and `yuliangbuzu` (bit 3, "not enough food left") were
not triggered: their labels come from the Tuya developer API.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="xrmz72mcfa17gmn4")
    .add_dpid_bitmap(
        dpid=13,
        dpcode="fault",
        dpmode=DPMode.READ,
        label_range=[
            "food_shortage",
            "feed_blockage",
            "low_water",
            "yuliangbuzu",
        ],
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

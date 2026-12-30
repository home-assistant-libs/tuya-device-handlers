"""Quirk for 3-Way Dimmer Switch (product_id pamuhe7ou65fz6cj).

The cloud database only lists `incandescent` and `halogen` for the
`led_type_1` datapoint, but the device reports `LED` when an LED light
source is attached. Home Assistant rejects the value, so the "Light 1
source type" select stays at `unknown` and every report logs an invalid
ENUM warning.

See https://github.com/home-assistant/core/issues/158881 for the same
defect on another dimmer product.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="pamuhe7ou65fz6cj")
    .add_dpid_enum(
        dpid=4,
        dpcode="led_type_1",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=[
            "incandescent",  # already worked
            "halogen",  # already worked
            "LED",  # raw value the device reports for an LED light source
        ],
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

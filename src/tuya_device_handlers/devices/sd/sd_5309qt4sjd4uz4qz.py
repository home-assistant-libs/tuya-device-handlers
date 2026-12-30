"""Quirk for ILIFE A30 Pro robot vacuum (5309qt4sjd4uz4qz).

The cloud status range omits values the device reports: `smart` while
cleaning, and `base_charging` and `base_sleeping` on the dock. Reports outside
the declared range are dropped, so the vacuum shows as docked while it cleans,
stays returning after it docks, and shows unknown after a restart. Redeclare
the full status range so Home Assistant accepts these values.

See https://github.com/home-assistant-libs/tuya-device-handlers/issues/477
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="5309qt4sjd4uz4qz")
    .add_dpid_enum(
        dpid=5,
        dpcode="status",
        dpmode=DPMode.READ,
        enum_range=[
            "standby",
            "zone_clean",
            "part_clean",
            "cleaning",
            "paused",
            "goto_pos",
            "pos_arrived",
            "pos_unarrive",
            "goto_charge",
            "charging",
            "charge_done",
            "sleep",
            "smart",
            "base_charging",
            "base_sleeping",
        ],
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

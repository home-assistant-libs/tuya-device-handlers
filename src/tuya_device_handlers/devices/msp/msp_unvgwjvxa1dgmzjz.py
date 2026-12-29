"""Quirk for the unvgwjvxa1dgmzjz smart litter box.

The cloud definition omits the device status and the actual daily visit
counter. It labels dpId 7 as the daily counter although that datapoint reports
deltas, while the daily value is reported on dpId 106. The device also uses
vendor-specific uppercase status values instead of the standard values used by
Home Assistant.

See https://github.com/home-assistant/core/pull/193823.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="unvgwjvxa1dgmzjz")
    .remove_dpid(dpid=7, dpcode="excretion_times_day")
    .add_dpid_enum(
        dpid=24,
        dpcode="status",
        dpmode=DPMode.READ,
        enum_range=["standby", "clean", "empty", "level"],
    )
    .set_dpid_strategy_to_enum(
        dpid=24,
        dpcode="status",
        enum_mapping_map={
            "IDLE": "standby",
            "CAT_ENTER": "standby",
            "CAT_LEAVE": "standby",
            "CLEANING": "clean",
            "CLEAN_STOP": "standby",
            "DUMPING": "empty",
            "DUMP_STOP": "standby",
            "APPEASING": "level",
            "APPEASE_STOP": "standby",
            "RESET_STOP": "standby",
            "POWER_ON_RESET": "standby",
        },
    )
    .add_dpid_integer(
        dpid=106,
        dpcode="excretion_times_day",
        dpmode=DPMode.READ,
        unit="times",
        min=0,
        max=60,
        scale=0,
        step=1,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

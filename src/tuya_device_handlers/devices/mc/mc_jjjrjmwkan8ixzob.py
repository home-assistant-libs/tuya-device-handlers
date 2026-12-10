"""Quirk for Tuya door sensor product jjjrjmwkan8ixzob.

The device reports `doorcontact_state` (dpid 1) as `open`/`closed`, but the
cloud's local strategy only maps `opened`/`closed`, to the strings
`"true"`/`"false"` instead of booleans. The cached status from the cloud is
also the string `"true"`/`"false"`. Map all of these to booleans.

`battery_state` (dpid 101) is reported as hex codes (`0x00` full to `0x03`
low) that the local strategy doesn't map, so every report became `low`.

https://github.com/home-assistant/core/issues/193365
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk

(
    DeviceQuirk()
    .applies_to(product_id="jjjrjmwkan8ixzob")
    .set_dpid_strategy_to_enum(
        dpid=1,
        dpcode="doorcontact_state",
        enum_mapping_map={
            "open": True,
            "opened": True,
            "closed": False,
            "true": True,
            "false": False,
        },
    )
    .set_dpid_strategy_to_enum(
        dpid=101,
        dpcode="battery_state",
        enum_mapping_map={
            "0x00": "high",
            "0x01": "middle",
            "0x02": "middle",
            "0x03": "low",
        },
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

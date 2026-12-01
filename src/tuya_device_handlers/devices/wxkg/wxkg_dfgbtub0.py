"""Fix button 1 events for the Smart Zigbee M2 Switch (dfgbtub0).

Tuya reports button 1 as `switch1_value`, but Home Assistant expects
`switch_mode1`. Normalize its click values to match button 2. See
https://github.com/home-assistant-libs/tuya-device-handlers/issues/751.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="dfgbtub0")
    .add_dpid_enum(
        dpid=1,
        dpcode="switch_mode1",
        dpmode=DPMode.READ,
        enum_range=["click", "double_click", "press"],
    )
    .set_dpid_strategy_to_enum(
        dpid=1,
        dpcode="switch_mode1",
        enum_mapping_map={
            "single_click": "click",
            "double_click": "double_click",
            "long_press": "press",
        },
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

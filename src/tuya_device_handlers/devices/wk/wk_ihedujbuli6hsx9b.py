"""Quirk for Smart WiFi TRV 16 radiator valve (product_id ihedujbuli6hsx9b).

The cloud database only lists `auto` for the `mode` datapoint, but the
device also reports `home` and `temporary`, which are rejected as invalid
ENUM values. The climate entity then has no HVAC mode (state `unknown`).
Redeclare the full range so Home Assistant accepts them.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="ihedujbuli6hsx9b")
    .add_dpid_enum(
        dpid=2,
        dpcode="mode",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=["auto", "home", "temporary"],
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

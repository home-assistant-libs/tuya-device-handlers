"""Quirk for Tuya curtain switch (xqvhthwkbmp3aghs).

The device reports its position as 0 = closed and 100 = open in forward
mode, so the default position mapping is incorrect.
Only forward motor mode was tested; back mode has not been verified.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.type_information_ex import (
    InvertedIntegerTypeInformationEx,
)

(
    DeviceQuirk()
    .applies_to(product_id="xqvhthwkbmp3aghs")
    .override_dpid_type_information_cls(
        dpid=2,
        dpcode="percent_control",
        type_information_cls=InvertedIntegerTypeInformationEx,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

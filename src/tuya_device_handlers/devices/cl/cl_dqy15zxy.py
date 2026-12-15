"""Quirk for Motor tubular Zigbee (product_id dqy15zxy).

This device reports its position in the standard HA convention (0 = closed,
100 = open), but the default mapping inverts it, so the position is displayed
and set backwards: a closed shade shows as open, and the open button closes
it.

Tested in `forward` mode only: the position is standard in it. `back` mode was
not tested, as it reverses the motor's physical direction.

See https://github.com/home-assistant/core/issues/159800.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.type_information_ex import (
    InvertedIntegerTypeInformationEx,
)

(
    DeviceQuirk()
    .applies_to(product_id="dqy15zxy")
    .override_dpid_type_information_cls(
        dpid=2,
        dpcode="percent_control",
        type_information_cls=InvertedIntegerTypeInformationEx,
    )
    .override_dpid_type_information_cls(
        dpid=3,
        dpcode="percent_state",
        type_information_cls=InvertedIntegerTypeInformationEx,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

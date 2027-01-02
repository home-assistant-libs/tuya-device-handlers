"""Quirk for Blinds Motor (product_id stp9bwdi1zmd5mkr).

``percent_state`` follows the usual Tuya convention (0 = open, 100 = closed),
which the default mapping already handles. ``percent_control`` uses the
opposite one (0 = closed, 100 = open), so the position was sent backwards.
Only ``percent_control`` is overridden.

The device has no ``control_back_mode``.

See https://github.com/home-assistant/core/issues/191590.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.type_information_ex import (
    InvertedIntegerTypeInformationEx,
)

(
    DeviceQuirk()
    .applies_to(product_id="stp9bwdi1zmd5mkr")
    .override_dpid_type_information_cls(
        dpid=2,
        dpcode="percent_control",
        type_information_cls=InvertedIntegerTypeInformationEx,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

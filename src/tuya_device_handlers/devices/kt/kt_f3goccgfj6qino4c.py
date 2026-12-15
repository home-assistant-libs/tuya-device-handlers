"""Quirk for Air Conditioner (product_id f3goccgfj6qino4c).

The cloud declares the standard values for `mode` and `fan_speed_enum`, but
the device reports raw codes: `hot` and `wind` for `mode`, and `level_2`,
`middle`, `level_4` and `strong` for `fan_speed_enum`. They fall outside the
declared ranges, so the climate entity shows no HVAC mode or fan mode while
the unit runs. Map each raw code to the standard value it stands for, as
the device's own local strategy already does in the other direction.

https://github.com/home-assistant-libs/tuya-device-handlers/issues/803
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk

(
    DeviceQuirk()
    .applies_to(product_id="f3goccgfj6qino4c")
    .set_dpid_strategy_to_enum(
        dpid=4,
        dpcode="mode",
        enum_mapping_map={"hot": "heat", "wind": "fan"},
    )
    .set_dpid_strategy_to_enum(
        dpid=5,
        dpcode="fan_speed_enum",
        enum_mapping_map={
            "level_2": "low_mid",
            "middle": "mid",
            "level_4": "mid_high",
            "strong": "turbo",
        },
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

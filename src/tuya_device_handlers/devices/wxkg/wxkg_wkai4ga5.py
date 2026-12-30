from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="wkai4ga5")
    .add_dpid_enum(
        dpid=1,
        dpcode="switch_mode1",
        enum_range=["click", "double_click", "press"],
        dpmode=DPMode.READ,
    )
    .set_dpid_strategy_to_enum(
        dpid=1,
        dpcode="switch_mode1",
        enum_mapping_map={
            "single_click":"click",
            "double_click":"double_click",
            "long_press":"press"
        },
    )
    .add_dpid_enum(
        dpid=2,
        dpcode="switch_mode2",
        enum_range=["click", "double_click", "press"],
        dpmode=DPMode.READ,
    )
    .set_dpid_strategy_to_enum(
        dpid=2,
        dpcode="switch_mode2",
        enum_mapping_map={
            "single_click":"click",
            "double_click":"double_click",
            "long_press":"press"
        },
    )
    .add_dpid_enum(
        dpid=3,
        dpcode="switch_mode3",
        enum_range=["click", "double_click", "press"],
        dpmode=DPMode.READ,
    )
    .set_dpid_strategy_to_enum(
        dpid=3,
        dpcode="switch_mode3",
        enum_mapping_map={
            "single_click":"click",
            "double_click":"double_click",
            "long_press":"press"
        },
    )
    .add_dpid_enum(
        dpid=4,
        dpcode="switch_mode4",
        enum_range=["click", "double_click", "press"],
        dpmode=DPMode.READ,
    )
    .set_dpid_strategy_to_enum(
        dpid=4,
        dpcode="switch_mode4",
        enum_mapping_map={
            "single_click":"click",
            "double_click":"double_click",
            "long_press":"press"
        },
    )
    .register(TUYA_QUIRKS_REGISTRY)
)
from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="dfgbtub0")
    .add_dpid_enum(
        dpid=1,
        dpcode="switch_mode1",
        enum_range=["click", "double_click", "press"],
        dpmode=DPMode.READ | DPMode.WRITE,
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
    .add_dpid_integer(
        dpid=10,
        dpcode="battery_percentage",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="%",          
        min=0,         
        max=100,
        scale=0,          
        step=1,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)
"""Quirk for 5065WIFI weather station.

the cloud only declares DP 1 (va_temperature),
which always reports -20 °C,
while the readings come on DP 101 to 108;
the category is switched to qxj so that Home Assistant
creates a sensor for each channel;
see #826.

"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="cddnp6k9u7qkusve")
    .override_category("qxj")
    .add_dpid_integer(
        dpid=101,
        dpcode="temp_current",
        dpmode=DPMode.READ,
        unit="°C",
        min=-500,
        max=700,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=102,
        dpcode="humidity_value",
        dpmode=DPMode.READ,
        unit="%",
        min=0,
        max=1000,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=103,
        dpcode="temp_current_external_1",
        dpmode=DPMode.READ,
        unit="°C",
        min=-500,
        max=700,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=104,
        dpcode="humidity_outdoor_1",
        dpmode=DPMode.READ,
        unit="%",
        min=0,
        max=1000,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=105,
        dpcode="temp_current_external_2",
        dpmode=DPMode.READ,
        unit="°C",
        min=-500,
        max=700,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=106,
        dpcode="humidity_outdoor_2",
        dpmode=DPMode.READ,
        unit="%",
        min=0,
        max=1000,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=107,
        dpcode="temp_current_external_3",
        dpmode=DPMode.READ,
        unit="°C",
        min=-500,
        max=700,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=108,
        dpcode="humidity_outdoor_3",
        dpmode=DPMode.READ,
        unit="%",
        min=0,
        max=1000,
        scale=1,
        step=1,
    )
    .remove_dpid(dpid=1, dpcode="va_temperature")
    .register(TUYA_QUIRKS_REGISTRY)
)

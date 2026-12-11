"""Quirk for Zigbee Thermostat (product_id h4cgnbzg).

DP 102 (``temp_current``) is ignored by Home Assistant as unknown, but the
device reports tenths of a degree (e.g. 125 = 12.5 °C), consistent with
its ``temp_set`` datapoint (scale 1).

"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="h4cgnbzg")
    .add_dpid_integer(
        dpid=102,
        dpcode="temp_current",
        dpmode=DPMode.READ,
        unit="℃",
        min=50,
        max=300,
        scale=1,
        step=5,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

"""Quirk for Cosytoes Curve-W thermostat (product_id tqS7rb8AmQtwAza1).

Sold in the UK by Easy Bathrooms:
https://www.easybathrooms.com/curve-wifi-touchscreen-thermostat

The thermostat controls underfloor heating and has two sensors: one for the
room and an external probe for the floor. The cloud declares neither, but the
device reports the room temperature on DP 105 and the floor temperature on
DP 106, in tenths of a degree (e.g. 255 = 25.5 °C), so Home Assistant never
shows a measured temperature.

The floor is added as ``outtemp``, which Home Assistant exposes as the external
temperature of a thermostat.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(
        product_id="tqS7rb8AmQtwAza1",
        manufacturer="Cosytoes",
        model="Curve",
        model_id="Curve-W",
    )
    .add_dpid_integer(
        dpid=105,
        dpcode="temp_current",
        dpmode=DPMode.READ,
        unit="℃",
        min=0,
        max=850,
        scale=1,
        step=5,
    )
    .add_dpid_integer(
        dpid=106,
        dpcode="outtemp",
        dpmode=DPMode.READ,
        unit="℃",
        min=0,
        max=850,
        scale=1,
        step=5,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

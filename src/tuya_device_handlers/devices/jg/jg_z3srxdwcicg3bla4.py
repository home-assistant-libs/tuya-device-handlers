"""Quirk for EVOL Beer & Wine JC-115 cooler (product_id z3srxdwcicg3bla4).

Tuya reports this cooler under the category `jg`, which Home Assistant
doesn't know, so no entities are created. Treat it as an air conditioner to
get a climate entity for the wine zone.

The cooler also has a beer zone and a door heater. The device's thing model
declares them, but the cloud does not advertise them to the device sharing
API, so they are added here under the thing model codes:
  DP 101 -> temp_set_beer (beer zone target temperature, -5 to 5 °C)
  DP 102 -> temp_current_beer (beer zone current temperature)
  DP 103 -> heating_door (door heater)

The cloud rejects commands for DP 101 and DP 103 with error 2008, so for now
they can only be read.

Upstream issue: https://github.com/home-assistant/core/issues/183166
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="z3srxdwcicg3bla4")
    .override_category("kt")
    .add_dpid_integer(
        dpid=101,
        dpcode="temp_set_beer",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="℃",
        min=-5,
        max=5,
        scale=0,
        step=1,
    )
    .add_dpid_integer(
        dpid=102,
        dpcode="temp_current_beer",
        dpmode=DPMode.READ,
        unit="℃",
        min=-15,
        max=30,
        scale=0,
        step=1,
    )
    .add_dpid_boolean(
        dpid=103,
        dpcode="heating_door",
        dpmode=DPMode.READ | DPMode.WRITE,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

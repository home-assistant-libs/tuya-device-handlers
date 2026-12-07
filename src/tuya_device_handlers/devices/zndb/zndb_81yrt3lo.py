"""Quirk for PJ1203A dual-clamp energy meter (81yrt3lo).

The cloud schema omits the individual clamp readings and shared supply
measurements. Map their reported datapoints to Home Assistant sensor codes.

See https://github.com/home-assistant/core/issues/165256
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="81yrt3lo")
    # Channel A active power
    .add_dpid_integer(
        dpid=101,
        dpcode="cur_power1",
        dpmode=DPMode.READ,
        unit="W",
        min=0,
        max=600000,
        scale=1,
        step=1,
    )
    # Channel B active power
    .add_dpid_integer(
        dpid=105,
        dpcode="cur_power2",
        dpmode=DPMode.READ,
        unit="W",
        min=0,
        max=600000,
        scale=1,
        step=1,
    )
    # Channel A imported energy
    .add_dpid_integer(
        dpid=106,
        dpcode="total_energy1",
        dpmode=DPMode.READ,
        unit="kWh",
        min=0,
        max=0xFFFFFFFF,
        scale=2,
        step=1,
    )
    # Channel A exported energy
    .add_dpid_integer(
        dpid=107,
        dpcode="reverse_energy1",
        dpmode=DPMode.READ,
        unit="kWh",
        min=0,
        max=0xFFFFFFFF,
        scale=2,
        step=1,
    )
    # Channel B imported energy
    .add_dpid_integer(
        dpid=108,
        dpcode="total_energy2",
        dpmode=DPMode.READ,
        unit="kWh",
        min=0,
        max=0xFFFFFFFF,
        scale=2,
        step=1,
    )
    # Channel B exported energy
    .add_dpid_integer(
        dpid=109,
        dpcode="reverse_energy2",
        dpmode=DPMode.READ,
        unit="kWh",
        min=0,
        max=0xFFFFFFFF,
        scale=2,
        step=1,
    )
    # Shared supply frequency
    .add_dpid_integer(
        dpid=111,
        dpcode="supply_frequency",
        dpmode=DPMode.READ,
        unit="Hz",
        min=0,
        max=10000,
        scale=2,
        step=1,
    )
    # Shared supply voltage
    .add_dpid_integer(
        dpid=112,
        dpcode="cur_voltage",
        dpmode=DPMode.READ,
        unit="V",
        min=0,
        max=28000,
        scale=1,
        step=1,
    )
    # Channel A current
    .add_dpid_integer(
        dpid=113,
        dpcode="cur_current1",
        dpmode=DPMode.READ,
        unit="A",
        min=0,
        max=1000000,
        scale=3,
        step=1,
    )
    # Channel B current
    .add_dpid_integer(
        dpid=114,
        dpcode="cur_current2",
        dpmode=DPMode.READ,
        unit="A",
        min=0,
        max=1000000,
        scale=3,
        step=1,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

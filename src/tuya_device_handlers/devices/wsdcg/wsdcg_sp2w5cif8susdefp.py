"""Expose the indoor and three probe readings of the Weather Forecast station.

Tuya presents the station as a thermometer with DP 1 stuck at its lower
limit. The station reports the actual readings in tenths on DPs 101-108.
The weather station category provides indexed sensors for the probes.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="sp2w5cif8susdefp")
    .override_category("qxj")
    .remove_dpid(dpid=1, dpcode="va_temperature")
    .add_dpid_integer(
        dpid=101,
        dpcode="va_temperature",
        dpmode=DPMode.READ,
        unit="℃",
        min=-100,
        max=500,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=102,
        dpcode="va_humidity",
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
        unit="℃",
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
        unit="℃",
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
        unit="℃",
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
    .register(TUYA_QUIRKS_REGISTRY)
)

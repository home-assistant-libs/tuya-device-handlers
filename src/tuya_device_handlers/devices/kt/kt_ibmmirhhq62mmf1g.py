"""Quirk for Pioneer Wall AC (product_id ibmmirhhq62mmf1g).

The cloud declares temp_set in Celsius (160-880, scale 1), but the device
reports 10x the Fahrenheit temperature: 740 with the target at 74F, so
Home Assistant reads it as 74C and shows a target of 165F with a range of
61-190F. Force the datapoint to advertise a Fahrenheit unit so Home
Assistant treats it as a Fahrenheit temperature control, and remove the
redundant temp_set_f datapoint. The declared setpoint range does not
overlap between the two units, so the quirk only applies to units whose
current temp_set value cannot be a Celsius reading.

https://github.com/home-assistant-libs/tuya-device-handlers/issues/929
"""

from tuya_sharing import CustomerDevice

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode


def _is_fahrenheit_variant(device: CustomerDevice) -> bool:
    """Check if the device reports temp_set in Fahrenheit."""
    raw_value = device.status.get("temp_set")
    return isinstance(raw_value, int) and raw_value >= 450


(
    DeviceQuirk()
    .applies_to(product_id="ibmmirhhq62mmf1g")
    .add_dpid_integer(
        dpid=2,
        dpcode="temp_set",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="℉",
        min=610,
        max=880,
        scale=1,
        step=10,
        apply_when=_is_fahrenheit_variant,
    )
    .remove_dpid(
        dpid=136,
        dpcode="temp_set_f",
        apply_when=_is_fahrenheit_variant,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

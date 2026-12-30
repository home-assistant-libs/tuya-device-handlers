"""Quirk for Tuya EV charger (qccdz) with product_id wyi9i6exdmm4nti8.

Product name: AC charging pile EVCP.

The cloud definition of `work_mode` (DP 14) lacks `charge_delay`, which the
charger reports when "Delayed charging" is selected in the Tuya app. Declare
the full range so Home Assistant shows the mode instead of keeping the
previous one.

Selecting `charge_delay` from Home Assistant is rejected by the Tuya cloud
with error 2008, as the value is missing from the cloud definition. The other
modes can be selected; `charge_now` ends a delay and resumes charging.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="wyi9i6exdmm4nti8")
    .add_dpid_enum(
        dpid=14,
        dpcode="work_mode",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=[
            "charge_now",
            "charge_pct",
            "charge_energy",
            "charge_schedule",
            "charge_delay",
        ],
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

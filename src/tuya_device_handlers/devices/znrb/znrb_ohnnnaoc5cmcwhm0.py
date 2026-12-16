"""Quirk for the Climate air-to-water heat pump (ohnnnaoc5cmcwhm0).

Tuya advertises only one datapoint for this heat pump: function,
status_range and local_strategy each contain just `switch` (dpid 1), so
Home Assistant builds a single switch entity while the app shows a full
air-to-water heat pump.

The device's thing model declares 34 datapoints: space heating, domestic
hot water and cooling setpoints, inlet/outlet/tank/ambient temperatures,
electrical input power, thermal output, COP, flow rate, weather
compensation, SG Ready and six energy counters. Read with Tuya's 2C API
(`tuya device model`): modelId e1o9ojio, firmware 1.0.2.

Ranges, scales and units are taken verbatim from the thing model. Four
read-only datapoints are declared under the equivalent code Home
Assistant already defines:

    inlet_water_temp  -> inlet_temp
    outlet_water_temp -> outlet_temp
    ambient_temp      -> temp_around
    water_flow_rate   -> flow_rate

Writable datapoints keep their own codes, since commands are sent by
DPCode and renaming one would guarantee the cloud rejects it.

Of the datapoints added here, only `temp_around` yields an entity today:
it is the one renamed code Home Assistant Core maps for the znrb
category. `inlet_temp`, `outlet_temp` and `flow_rate` are existing
DPCode members but are not referenced by any znrb entity description, and
`mode` needs a select platform the category does not have. Reusing those
codes still avoids adding new DPCode members. Descriptions for all of
them, and the znrb select, are added in home-assistant/core#198036.

Tuya has no cloud definition for this product beyond `switch` (visible as
original_function once this quirk is active), so commands for the other
datapoints are expected to be rejected with error 2008. They are declared
READ | WRITE as the documentation instructs, but writes are not
guaranteed to be accepted; the quirk is worth having for the readings.
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

(
    DeviceQuirk()
    .applies_to(product_id="ohnnnaoc5cmcwhm0")
    # dpid 1 (switch) is already advertised by Tuya; left alone.
    .add_dpid_enum(
        dpid=2,
        dpcode="mode",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=[
            "0_hot_water",
            "1_heating",
            "2_cooling",
            "3_hot_water_heating",
            "4_hot_water_cooling",
        ],
    )
    .add_dpid_boolean(
        dpid=101,
        dpcode="fast_silent",
        dpmode=DPMode.READ | DPMode.WRITE,
    )
    .add_dpid_boolean(
        dpid=102,
        dpcode="electric_heater",
        dpmode=DPMode.READ | DPMode.WRITE,
    )
    .add_dpid_integer(
        dpid=103,
        dpcode="dhw_target_temp",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="℃",
        min=150,
        max=700,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=104,
        dpcode="heating_target_temp",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="℃",
        min=150,
        max=750,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=105,
        dpcode="cooling_target_temp",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="℃",
        min=70,
        max=280,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=106,
        dpcode="compensate_slope",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="",
        min=0,
        max=35,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=107,
        dpcode="compensate_offset",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="",
        min=0,
        max=850,
        scale=1,
        step=1,
    )
    .add_dpid_boolean(
        dpid=108,
        dpcode="pos_wth_comp_enable",
        dpmode=DPMode.READ | DPMode.WRITE,
    )
    .add_dpid_enum(
        dpid=109,
        dpcode="sg_geady_application",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=[
            "0_Disabled",
            "1_One_dry_Ccontact",
            "2_Two_dry_contact",
            "3_RS485",
            "4_EMS",
            "5_New_single_dry_contact",
            "6_New_dual_dry_contacts",
            "7_New_RS485",
        ],
    )
    .add_dpid_integer(
        dpid=110,
        dpcode="m1_slp_cyc_block_time",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="min",
        min=0,
        max=120,
        scale=0,
        step=1,
    )
    .add_dpid_integer(
        dpid=111,
        dpcode="low_power_limit_pwr1",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="KW",
        min=0,
        max=999,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=112,
        dpcode="low_power_limit_pwr2",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="KW",
        min=0,
        max=999,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=113,
        dpcode="solar_high_add_dhw_tgt",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="℃",
        min=0,
        max=250,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=114,
        dpcode="solar_high_add_heat_tgt",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="℃",
        min=0,
        max=250,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=115,
        dpcode="solar_high_add_cool_tgt",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="℃",
        min=0,
        max=250,
        scale=1,
        step=1,
    )
    .add_dpid_boolean(
        dpid=116,
        dpcode="solar_high_eheat_on_now",
        dpmode=DPMode.READ | DPMode.WRITE,
    )
    .add_dpid_boolean(
        dpid=117,
        dpcode="alarm",
        dpmode=DPMode.READ,
    )
    .add_dpid_integer(
        dpid=118,
        dpcode="inlet_temp",  # thing model: inlet_water_temp
        dpmode=DPMode.READ,
        unit="℃",
        min=-2147483647,
        max=2147483647,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=119,
        dpcode="outlet_temp",  # thing model: outlet_water_temp
        dpmode=DPMode.READ,
        unit="℃",
        min=-2147483647,
        max=2147483647,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=120,
        dpcode="dhw_tank_temp",
        dpmode=DPMode.READ,
        unit="℃",
        min=-2147483647,
        max=2147483647,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=121,
        dpcode="temp_around",  # thing model: ambient_temp
        dpmode=DPMode.READ,
        unit="℃",
        min=-2147483647,
        max=2147483647,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=122,
        dpcode="power_input",
        dpmode=DPMode.READ,
        unit="kW",
        min=0,
        max=2147483647,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=123,
        dpcode="capacity_output",
        dpmode=DPMode.READ,
        unit="kW",
        min=0,
        max=2147483647,
        scale=1,
        step=1,
    )
    .add_dpid_integer(
        dpid=124,
        dpcode="cop",
        dpmode=DPMode.READ,
        unit="",
        min=0,
        max=2147483647,
        scale=2,
        step=1,
    )
    .add_dpid_integer(
        dpid=125,
        dpcode="flow_rate",  # thing model: water_flow_rate
        dpmode=DPMode.READ,
        unit="",
        min=0,
        max=2147483647,
        scale=2,
        step=1,
    )
    .add_dpid_integer(
        dpid=126,
        dpcode="comsuption_power",
        dpmode=DPMode.READ,
        unit="",
        min=0,
        max=2147483647,
        scale=0,
        step=1,
    )
    .add_dpid_integer(
        dpid=127,
        dpcode="heating_consumption",
        dpmode=DPMode.READ,
        unit="kW*h",
        min=0,
        max=2147483647,
        scale=0,
        step=1,
    )
    .add_dpid_integer(
        dpid=128,
        dpcode="heating_generated",
        dpmode=DPMode.READ,
        unit="kW*h",
        min=0,
        max=2147483647,
        scale=0,
        step=1,
    )
    .add_dpid_integer(
        dpid=129,
        dpcode="cooling_consumption",
        dpmode=DPMode.READ,
        unit="kW*h",
        min=0,
        max=2147483647,
        scale=0,
        step=1,
    )
    .add_dpid_integer(
        dpid=130,
        dpcode="cooling_generated",
        dpmode=DPMode.READ,
        unit="kW*h",
        min=0,
        max=2147483647,
        scale=0,
        step=1,
    )
    .add_dpid_integer(
        dpid=131,
        dpcode="dhw_consumption",
        dpmode=DPMode.READ,
        unit="kW*h",
        min=0,
        max=2147483647,
        scale=0,
        step=1,
    )
    .add_dpid_integer(
        dpid=132,
        dpcode="dhw_generated",
        dpmode=DPMode.READ,
        unit="kW*h",
        min=0,
        max=2147483647,
        scale=0,
        step=1,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

"""Quirk for the Tuya solar water heater controller (jgztdpcnyjay4uda).

The device is a solar water heater controller (product_id
``jgztdpcnyjay4uda``, category ``rs``, model ``sun1000``). Tuya's cloud
only exposes 7 of its datapoints (``switch``, ``temp_current``,
``temp_set``, ``instant_heating``, ``power_consumption``, ``fault``,
``temp_set_f``), so ``function``, ``status_range`` and ``local_strategy``
all lack the other 33 datapoints. The device itself
exposes 40 datapoints and reports the missing ones over MQTT by dpId; the
SDK logs them as ``mq _on_device_report unknown dpId: <n>`` and drops them
because ``local_strategy`` has no entry for those dpIds.

This quirk adds the missing datapoints so their MQTT reports are decoded
into ``device.status``:

- ``waterlever`` (dp 112): remaining water level, enum 0/25/50/75/100 %
- ``work_state`` (dp 5): work state, enum 0-19 (numeric codes, so the
  default climate action wrapper does not recognise them and the climate
  action stays unknown)
- ``water_level`` (dp 17): water fill level setting, enum 25/50/75/100 %
- ``defrost`` (dp 14): heat trace defrost switch
- ``T_CONSTANT`` (dp 101), ``W_CONSTANT`` (dp 102), ``T_WATER`` (dp 103):
  constant temperature heating / constant level water fill / smart defrost
- ``s_mode`` (dp 104), ``t_switch`` (dp 105), ``power_w`` (dp 106),
  ``df_time_over`` (dp 107), ``ph`` (dp 108), ``pl`` (dp 109),
  ``yu_level`` (dp 110), ``yu_temp`` (dp 111), ``led_light`` (dp 114),
  ``set_watter_low`` (dp 116), ``df_delay`` (dp 119)
- host timers 1-5: ``df_h1``/``df_m1``/``df_l1`` (dp 120-122),
  ``df_h2``/``df_m2``/``df_l2`` (dp 123-125), ``df_h3``/``df_m3``/``df_l3``
  (dp 126-128), ``pf_h4``/``pf_m4``/``pf_p1`` (dp 129-131),
  ``pf_h5``/``pf_m5``/``pf_p2`` (dp 132-134); temperatures are enum codes
  in 5 °C steps from 0 to 80.

Notes:
- ``switch`` (dp 1) is the water fill switch on this controller, while
  electric heating is ``instant_heating`` (dp 8). The default ``rs``
  climate definition binds ``switch`` as the heating wrapper; that cannot
  be changed by a quirk (it is a core/category definition matter).
- Datapoints that are meant to be writable are declared as
  ``DPMode.READ | DPMode.WRITE``. The Tuya cloud currently rejects commands
  for datapoints missing from its own definition with error ``2008``, so
  only ``switch``, ``temp_set``, ``instant_heating`` and ``temp_set_f`` can
  actually be written; the added ones are readable from device reports.
- ``work_state`` and ``waterlever`` are read-only in the device's thing
  model, the rest of the added datapoints are read/write.

Upstream issue: https://github.com/home-assistant-libs/tuya-device-handlers/issues/944
"""

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode

_HOURS = [str(hour) for hour in range(24)]
_MINUTES = [str(minute) for minute in range(0, 60, 5)]
_LEVEL_CODES = ["0", "1", "2", "3", "4"]
_TIMER_TEMPS = [str(temp) for temp in range(0, 85, 5)]
_WORK_STATES = [str(state) for state in range(20)]

(
    DeviceQuirk()
    .applies_to(product_id="jgztdpcnyjay4uda")
    # --- status sensor datapoints (read-only) ---
    .add_dpid_enum(
        dpid=5,
        dpcode="work_state",
        dpmode=DPMode.READ,
        enum_range=_WORK_STATES,
    )
    .add_dpid_enum(
        dpid=112,
        dpcode="waterlever",
        dpmode=DPMode.READ,
        enum_range=["0", "25", "50", "75", "100"],
    )
    # --- water level / heat trace / heating settings ---
    .add_dpid_enum(
        dpid=17,
        dpcode="water_level",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=["25", "50", "75", "100"],
    )
    .add_dpid_boolean(
        dpid=14,
        dpcode="defrost",
        dpmode=DPMode.READ | DPMode.WRITE,
    )
    .add_dpid_boolean(
        dpid=101,
        dpcode="T_CONSTANT",
        dpmode=DPMode.READ | DPMode.WRITE,
    )
    .add_dpid_boolean(
        dpid=102,
        dpcode="W_CONSTANT",
        dpmode=DPMode.READ | DPMode.WRITE,
    )
    .add_dpid_boolean(
        dpid=103,
        dpcode="T_WATER",
        dpmode=DPMode.READ | DPMode.WRITE,
    )
    .add_dpid_enum(
        dpid=104,
        dpcode="s_mode",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=["f0", "f1"],
    )
    .add_dpid_enum(
        dpid=105,
        dpcode="t_switch",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=["25", "50"],
    )
    .add_dpid_integer(
        dpid=106,
        dpcode="power_w",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="W",
        min=0,
        max=3000,
        scale=0,
        step=100,
    )
    .add_dpid_integer(
        dpid=107,
        dpcode="df_time_over",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="s",
        min=5,
        max=120,
        scale=0,
        step=5,
    )
    .add_dpid_integer(
        dpid=108,
        dpcode="ph",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="min",
        min=5,
        max=120,
        scale=0,
        step=5,
    )
    .add_dpid_integer(
        dpid=109,
        dpcode="pl",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="min",
        min=5,
        max=120,
        scale=0,
        step=5,
    )
    .add_dpid_enum(
        dpid=110,
        dpcode="yu_level",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=["25", "50", "75", "100"],
    )
    .add_dpid_integer(
        dpid=111,
        dpcode="yu_temp",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="℃",
        min=50,
        max=90,
        scale=0,
        step=1,
    )
    .add_dpid_enum(
        dpid=114,
        dpcode="led_light",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=["H0", "H1", "H2", "H3", "H4", "OFF", "ON"],
    )
    .add_dpid_enum(
        dpid=116,
        dpcode="set_watter_low",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=["0", "1", "2", "3", "4"],
    )
    .add_dpid_integer(
        dpid=119,
        dpcode="df_delay",
        dpmode=DPMode.READ | DPMode.WRITE,
        unit="min",
        min=5,
        max=120,
        scale=0,
        step=5,
    )
    # --- host timer 1 ---
    .add_dpid_enum(
        dpid=120,
        dpcode="df_h1",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_HOURS,
    )
    .add_dpid_enum(
        dpid=121,
        dpcode="df_m1",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_MINUTES,
    )
    .add_dpid_enum(
        dpid=122,
        dpcode="df_l1",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_LEVEL_CODES,
    )
    # --- host timer 2 ---
    .add_dpid_enum(
        dpid=123,
        dpcode="df_h2",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_HOURS,
    )
    .add_dpid_enum(
        dpid=124,
        dpcode="df_m2",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_MINUTES,
    )
    .add_dpid_enum(
        dpid=125,
        dpcode="df_l2",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_LEVEL_CODES,
    )
    # --- host timer 3 ---
    .add_dpid_enum(
        dpid=126,
        dpcode="df_h3",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_HOURS,
    )
    .add_dpid_enum(
        dpid=127,
        dpcode="df_m3",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_MINUTES,
    )
    .add_dpid_enum(
        dpid=128,
        dpcode="df_l3",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_LEVEL_CODES,
    )
    # --- host timer 4 (water level + temperature) ---
    .add_dpid_enum(
        dpid=129,
        dpcode="pf_h4",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_HOURS,
    )
    .add_dpid_enum(
        dpid=130,
        dpcode="pf_m4",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_MINUTES,
    )
    .add_dpid_enum(
        dpid=131,
        dpcode="pf_p1",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_TIMER_TEMPS,
    )
    # --- host timer 5 (water level + temperature) ---
    .add_dpid_enum(
        dpid=132,
        dpcode="pf_h5",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_HOURS,
    )
    .add_dpid_enum(
        dpid=133,
        dpcode="pf_m5",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_MINUTES,
    )
    .add_dpid_enum(
        dpid=134,
        dpcode="pf_p2",
        dpmode=DPMode.READ | DPMode.WRITE,
        enum_range=_TIMER_TEMPS,
    )
    .register(TUYA_QUIRKS_REGISTRY)
)

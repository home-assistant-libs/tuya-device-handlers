"""Test device-level quirk initialisation for DJ lights."""

from tests import apply_quirk, create_device
from tuya_device_handlers.const import ColorTempScale
from tuya_device_handlers.definition.light import (
    FallbackColorDataMode,
    LightDefinition,
    get_default_definition,
)
from tuya_device_handlers.device import TuyaDevice
from tuya_device_handlers.device_wrapper.light import ColorTempWrapper
from tuya_device_handlers.registry import QuirksRegistry


def _light_definition(device: TuyaDevice) -> LightDefinition | None:
    return get_default_definition(
        device,
        switch_dpcode="switch_led",
        brightness_dpcode=("bright_value_v2", "bright_value"),
        brightness_max_dpcode=None,
        brightness_min_dpcode=None,
        color_data_dpcode=("colour_data_v2", "colour_data"),
        color_mode_dpcode="work_mode",
        color_temp_dpcode=("temp_value_v2", "temp_value"),
        fallback_color_data_mode=FallbackColorDataMode.V1,
    )


def test_quirk_overrides_color_temp_kelvin_range(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Smart bulb CCT is 1600-4000 K, not the Tuya default 2000-6500 K."""
    sdk_device = create_device("dj_ewxuxtzrwf4zxyqj.json")

    device = apply_quirk(filled_quirks_registry, sdk_device)
    definition = _light_definition(device)
    assert definition is not None
    wrapper = definition.color_temp_wrapper
    assert isinstance(wrapper, ColorTempWrapper)
    assert wrapper.min_kelvin == 1600
    assert wrapper.max_kelvin == 4000
    assert wrapper.color_temp_scale is ColorTempScale.KELVIN
    assert wrapper.read_device_status(device) == 3508
    assert wrapper.get_update_commands(device, 1600) == [
        {"code": "temp_value_v2", "value": 0}
    ]
    assert wrapper.get_update_commands(device, 4000) == [
        {"code": "temp_value_v2", "value": 1000}
    ]

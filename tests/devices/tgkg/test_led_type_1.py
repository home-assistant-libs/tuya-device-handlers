"""Test the TGKG dimmer led_type_1 enum quirks."""

import pytest

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.select import get_select_default_definitions
from tuya_device_handlers.registry import QuirksRegistry


@pytest.mark.parametrize(
    "fixture",
    [
        "tgkg_jkxm3kquvq7o8c0f.json",
        "tgkg_jvrjesijz0ghngyi.json",
        "tgkg_pamuhe7ou65fz6cj.json",
    ],
)
def test_led_type_1_enum_extended(
    fixture: str,
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The quirk adds the missing `led` value the dimmer reports."""
    sdk_device = create_device(fixture)

    # BEFORE the quirk: the cloud range only knows incandescent/halogen,
    # so the LED status is rejected and the select shows unknown.
    unquirked = without_quirk(sdk_device)
    unquirked_definitions = get_select_default_definitions(unquirked)
    unquirked_definition = unquirked_definitions["led_type_1"]
    assert unquirked_definition.select_wrapper.options == [
        "incandescent",
        "halogen",
    ]
    assert (
        unquirked_definition.select_wrapper.read_device_status(unquirked)
        is None
    )

    # APPLY the quirk, as Home Assistant does at setup.
    device = apply_quirk(filled_quirks_registry, sdk_device)

    # AFTER the quirk: the full range is present and the LED value the
    # device reports is accepted instead of discarded.
    definitions = get_select_default_definitions(device)
    definition = definitions["led_type_1"]
    assert definition.select_wrapper.options == [
        "incandescent",
        "halogen",
        "LED",
    ]
    assert definition.select_wrapper.read_device_status(device) == "LED"

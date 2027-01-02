"""Test the stp9bwdi1zmd5mkr cover position quirk.

See https://github.com/home-assistant/core/issues/191590.
"""

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.cover import get_cover_default_definitions
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_corrects_position_write_only(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The quirk fixes the position sent and leaves the position read as is."""
    sdk_device = create_device("cl_stp9bwdi1zmd5mkr.json")
    unquirked = without_quirk(sdk_device)

    # The fixture was captured with the blind closed
    definitions = get_cover_default_definitions(unquirked)
    read_wrapper = definitions["control"].current_position_wrapper
    write_wrapper = definitions["control"].set_position_wrapper
    assert read_wrapper is not None
    assert write_wrapper is not None
    assert read_wrapper.read_device_status(unquirked) == 0
    assert write_wrapper.get_update_commands(unquirked, 70) == [
        {"code": "percent_control", "value": 30}
    ]

    device = apply_quirk(filled_quirks_registry, sdk_device)

    definitions = get_cover_default_definitions(device)
    read_wrapper = definitions["control"].current_position_wrapper
    write_wrapper = definitions["control"].set_position_wrapper
    assert read_wrapper is not None
    assert write_wrapper is not None
    assert read_wrapper.read_device_status(device) == 0
    assert write_wrapper.get_update_commands(device, 70) == [
        {"code": "percent_control", "value": 70}
    ]

    sdk_device.status["percent_state"] = 25
    assert read_wrapper.read_device_status(device) == 75

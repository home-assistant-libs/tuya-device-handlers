"""Test the Tuya curtain switch position quirk."""

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.cover import get_cover_default_definitions
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_corrects_position(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Correct reading and writing of cover positions in forward mode."""
    sdk_device = create_device("clkg_xqvhthwkbmp3aghs.json")
    unquirked = without_quirk(sdk_device)

    definitions = get_cover_default_definitions(unquirked)
    read_wrapper = definitions["control"].current_position_wrapper
    assert read_wrapper is not None
    assert read_wrapper.read_device_status(unquirked) == 37

    device = apply_quirk(filled_quirks_registry, sdk_device)
    definitions = get_cover_default_definitions(device)
    read_wrapper = definitions["control"].current_position_wrapper
    write_wrapper = definitions["control"].set_position_wrapper
    assert read_wrapper is not None
    assert write_wrapper is not None
    assert read_wrapper.read_device_status(device) == 63
    assert write_wrapper.get_update_commands(device, 70) == [
        {"code": "percent_control", "value": 70}
    ]

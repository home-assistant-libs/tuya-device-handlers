"""Test device-level quirk initialisation."""

from tests import apply_quirk, create_device, without_quirk
from tuya_device_handlers.definition.fan import get_default_definition
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Test quirk adds missing `normal` and `temprature` mode values."""
    sdk_device = create_device("fs_icihqzrdrvywnryy.json")
    unquirked = without_quirk(sdk_device)
    sdk_device.status["mode"] = "temprature"

    definition = get_default_definition(unquirked)
    assert definition is not None
    assert definition.mode_wrapper is not None
    assert definition.mode_wrapper.options == ["sleep", "nature"]
    assert definition.mode_wrapper.read_device_status(unquirked) is None

    device = apply_quirk(filled_quirks_registry, sdk_device)

    definition = get_default_definition(device)
    assert definition is not None
    assert definition.mode_wrapper is not None
    assert definition.mode_wrapper.options == [
        "normal",
        "sleep",
        "nature",
        "temprature",
    ]
    assert definition.mode_wrapper.read_device_status(device) == "temprature"

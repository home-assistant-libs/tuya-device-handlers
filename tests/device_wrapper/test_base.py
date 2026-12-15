"""Test DeviceWrapper classes."""

from tuya_device_handlers.device import TuyaDevice
from tuya_device_handlers.device_wrapper.base import DeviceWrapper


def test_skip_update(unquirked_device: TuyaDevice) -> None:
    """Test skip_update."""
    wrapper = DeviceWrapper[str]()

    assert wrapper
    assert wrapper.skip_update(unquirked_device, [], None) is True
    assert wrapper.skip_update(unquirked_device, ["a", "b", "c"], {}) is True
    # Ensure compatibility when dp_timestamps is not passed up
    assert wrapper.skip_update(unquirked_device, []) is True
    assert wrapper.skip_update(unquirked_device, ["a", "b", "c"]) is True

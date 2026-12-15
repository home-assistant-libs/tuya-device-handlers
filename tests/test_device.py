"""Tests for the device with its assigned quirk."""

from tuya_sharing import CustomerDevice

from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.const import DPMode
from tuya_device_handlers.device import QuirkedDevice
from tuya_device_handlers.registry import QuirksRegistry

_PRODUCT_ID = "test_product_quirked_device"


def _make_device() -> CustomerDevice:
    return CustomerDevice(
        id="dev",
        category="wk",
        product_id=_PRODUCT_ID,
        support_local=False,
        status={},
        function={},
        status_range={},
        local_strategy={},
    )


def test_initialise_assigns_quirk() -> None:
    """The device returned by the registry carries the applied quirk."""
    reg = QuirksRegistry()
    quirk = DeviceQuirk().add_dpid_boolean(
        dpid=2, dpcode="extra", dpmode=DPMode.READ
    )
    reg.register(_PRODUCT_ID, quirk)
    try:
        sdk_device = _make_device()
        device = reg.initialise_device_quirk(sdk_device)
    finally:
        reg._quirks.pop(_PRODUCT_ID, None)

    assert isinstance(device, QuirkedDevice)
    assert device.sdk_device is sdk_device
    assert device.quirk is quirk
    assert "extra" in sdk_device.status_range


def test_properties_read_the_quirked_sdk_device() -> None:
    """The properties expose the SDK device as the quirk changed it."""
    reg = QuirksRegistry()
    quirk = (
        DeviceQuirk()
        .override_category("kg")
        .add_dpid_boolean(
            dpid=1, dpcode="switch", dpmode=DPMode.READ | DPMode.WRITE
        )
    )
    reg.register(_PRODUCT_ID, quirk)
    try:
        sdk_device = _make_device()
        sdk_device.status["switch"] = True
        device = reg.initialise_device_quirk(sdk_device)
    finally:
        reg._quirks.pop(_PRODUCT_ID, None)

    assert device.id == "dev"
    assert device.product_id == _PRODUCT_ID
    assert device.category == "kg"
    assert device.status is sdk_device.status
    assert device.function is sdk_device.function
    assert device.status_range is sdk_device.status_range
    assert "switch" in device.function
    assert "switch" in device.status_range

    # Reports the SDK writes later are seen through the properties
    sdk_device.status["switch"] = False
    assert device.status["switch"] is False


def test_initialise_without_quirk() -> None:
    """A device without quirk gets `None` assigned."""
    device = QuirksRegistry().initialise_device_quirk(_make_device())
    assert device.quirk is None


def test_assigned_quirk_survives_registry_change() -> None:
    """The device keeps the quirk it was initialised with."""
    reg = QuirksRegistry()
    applied = DeviceQuirk()
    reg.register(_PRODUCT_ID, applied)
    try:
        sdk_device = _make_device()
        device = reg.initialise_device_quirk(sdk_device)
        # A custom quirk reload replaces the product's quirk
        replacement = DeviceQuirk()
        reg.register(_PRODUCT_ID, replacement)

        assert device.quirk is applied
        assert reg.get_quirk_for_device(sdk_device) is replacement
    finally:
        reg._quirks.pop(_PRODUCT_ID, None)

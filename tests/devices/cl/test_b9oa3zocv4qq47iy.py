"""Test device-level quirk initialisation."""

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.cover import get_cover_default_definitions
from tuya_device_handlers.device_wrapper.extended import (
    DPCodeInvertedPercentageWrapper,
)
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_overrides(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """A-OK AM45 Plus advertises ``percent_state`` but never pushes updates.

    The quirk must drop the DP so the default CL mapping falls back to
    ``percent_control``. See
    https://github.com/home-assistant/core/issues/168493.
    """
    device = create_device("cl_b9oa3zocv4qq47iy.json")

    assert "percent_state" in device.status_range
    assert "percent_state" in device.status
    assert 3 in device.local_strategy

    filled_quirks_registry.initialise_device_quirk(device)

    assert "percent_state" not in device.status_range
    assert "percent_state" not in device.status
    assert 3 not in device.local_strategy


def test_default_definitions(filled_quirks_registry: QuirksRegistry) -> None:
    """A-OK AM45 Plus advertises ``percent_state`` but never pushes updates.

    The quirk must drop the DP so the default CL mapping falls back to
    ``percent_control``. See
    https://github.com/home-assistant/core/issues/168493.
    """
    sdk_device = create_device("cl_b9oa3zocv4qq47iy.json")
    unquirked = without_quirk(sdk_device)

    # Default without quirk would be DPCodeInvertedPercentageWrapper
    # with dpcode "percent_state"
    definitions = get_cover_default_definitions(unquirked)
    assert len(definitions) == 1
    definition = definitions["control"]
    assert isinstance(
        definition.current_position_wrapper, DPCodeInvertedPercentageWrapper
    )
    assert definition.current_position_wrapper.dpcode == "percent_state"

    device = apply_quirk(filled_quirks_registry, sdk_device)

    # With quirk applied it is still DPCodeInvertedPercentageWrapper
    # but with dpcode "percent_control"
    definitions = get_cover_default_definitions(device)
    assert len(definitions) == 1
    definition = definitions["control"]
    assert isinstance(
        definition.current_position_wrapper, DPCodeInvertedPercentageWrapper
    )
    assert definition.current_position_wrapper.dpcode == "percent_control"

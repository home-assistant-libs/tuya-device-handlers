"""Test device-level quirk initialisation for CS devices."""

import json

from tests import apply_quirk, create_device, without_quirk
from tests.integration_helpers.binary_sensor import (
    get_binary_sensor_default_definitions,
)
from tuya_device_handlers.registry import QuirksRegistry


def test_quirk_overrides(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Eeese Otto extends the fault bitmap with the tankfull label."""
    sdk_device = create_device("cs_ma3oq4onxxwg91ky.json")

    assert json.loads(sdk_device.status_range["fault"].values) == {
        "label": ["E1", "E2"]
    }

    device = apply_quirk(filled_quirks_registry, sdk_device)

    assert json.loads(device.status_range["fault"].values) == {
        "label": ["E1", "E2", "tankfull"]
    }


def test_default_definitions(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Eeese Otto exposes a tank full binary sensor."""
    sdk_device = create_device("cs_ma3oq4onxxwg91ky.json")
    unquirked = without_quirk(sdk_device)

    definitions = get_binary_sensor_default_definitions(unquirked)
    assert "tankfull" not in definitions

    device = apply_quirk(filled_quirks_registry, sdk_device)

    definitions = get_binary_sensor_default_definitions(device)
    assert "tankfull" in definitions

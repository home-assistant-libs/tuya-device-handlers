"""Test the EZAIOT TRV901W mode enum quirk."""

import json

from tests import create_device
from tuya_device_handlers.registry import QuirksRegistry


def test_mode_enum_extended(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The quirk adds the missing `Comfort` mode value."""
    device = create_device("wk_siuigsky8rpz2slf.json")

    # BEFORE the quirk: the cloud only knows `eco` and `auto`.
    before = json.loads(device.status_range["mode"].values)["range"]
    assert "Comfort" not in before

    filled_quirks_registry.initialise_device_quirk(device)

    # AFTER the quirk: the full list is present.
    after = json.loads(device.status_range["mode"].values)["range"]
    assert "Comfort" in after

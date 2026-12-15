"""Test the Konyks Priska Max 3 FR light mode enum quirk."""

import json

from tests import apply_quirk, create_device
from tuya_device_handlers.registry import QuirksRegistry


def test_light_mode_enum_extended(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Test that the quirk adds the missing `on` light mode value."""
    sdk_device = create_device("cz_ndvina39gbq8x0jk.json")

    before = json.loads(sdk_device.status_range["light_mode"].values)["range"]
    assert "on" not in before

    device = apply_quirk(filled_quirks_registry, sdk_device)

    after = json.loads(device.status_range["light_mode"].values)["range"]
    assert "on" in after

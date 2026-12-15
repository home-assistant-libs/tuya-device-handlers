"""Test the L15 Ultra enum quirk."""

import json

from tests import apply_quirk, create_device
from tuya_device_handlers.registry import QuirksRegistry


def test_cistern_enum_extended(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The quirk adds the missing `closed` cistern value."""
    sdk_device = create_device("sd_oaelsi57ejdiavfh.json")

    # Without the quirk, the cloud function list lacks `closed`.
    before = json.loads(sdk_device.function["cistern"].values)["range"]
    assert "closed" not in before

    device = apply_quirk(filled_quirks_registry, sdk_device)

    after = json.loads(device.function["cistern"].values)["range"]
    assert "closed" in after


def test_mode_enum_extended(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """The quirk adds the missing `goto_charge` mode value."""
    sdk_device = create_device("sd_oaelsi57ejdiavfh.json")

    # Without the quirk, the cloud function list lacks `goto_charge`.
    before = json.loads(sdk_device.function["mode"].values)["range"]
    assert "goto_charge" not in before

    device = apply_quirk(filled_quirks_registry, sdk_device)

    after = json.loads(device.function["mode"].values)["range"]
    assert "goto_charge" in after

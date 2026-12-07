"""Test the PJ1203A dual-clamp meter quirk."""

import json

import pytest

from tests import create_device
from tuya_device_handlers.registry import QuirksRegistry


@pytest.mark.parametrize(
    ("dpid", "code", "unit", "maximum", "scale"),
    [
        (101, "cur_power1", "W", 600000, 1),
        (105, "cur_power2", "W", 600000, 1),
        (106, "total_energy1", "kWh", 0xFFFFFFFF, 2),
        (107, "reverse_energy1", "kWh", 0xFFFFFFFF, 2),
        (108, "total_energy2", "kWh", 0xFFFFFFFF, 2),
        (109, "reverse_energy2", "kWh", 0xFFFFFFFF, 2),
        (111, "supply_frequency", "Hz", 10000, 2),
        (112, "cur_voltage", "V", 28000, 1),
        (113, "cur_current1", "A", 1000000, 3),
        (114, "cur_current2", "A", 1000000, 3),
    ],
)
def test_missing_datapoints(
    filled_quirks_registry: QuirksRegistry,
    dpid: int,
    code: str,
    unit: str,
    maximum: int,
    scale: int,
) -> None:
    """The quirk exposes each raw report with its correct units and scale."""
    device = create_device("zndb_81yrt3lo.json")
    assert dpid not in device.local_strategy
    assert code not in device.status_range

    filled_quirks_registry.initialise_device_quirk(device)

    assert json.loads(device.status_range[code].values) == {
        "unit": unit,
        "min": 0,
        "max": maximum,
        "scale": scale,
        "step": 1,
    }
    strategy = device.local_strategy[dpid]
    assert strategy["status_code"] == code
    assert json.loads(strategy["config_item"]["statusFormat"]) == {code: "$"}


def test_other_products_unaffected(
    filled_quirks_registry: QuirksRegistry,
) -> None:
    """Do not apply these mappings to a different product."""
    device = create_device("zndb_81yrt3lo.json")
    device.product_id = "other"
    filled_quirks_registry.initialise_device_quirk(device)
    assert 101 not in device.local_strategy
    assert "cur_power1" not in device.status_range

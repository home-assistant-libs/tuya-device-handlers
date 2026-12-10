"""Quirks for Tuya QCCDZ category (EV charger)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from tuya_sharing import CustomerDevice

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.builder import DeviceQuirk
from tuya_device_handlers.definition.binary_sensor import BinarySensorDefinition
from tuya_device_handlers.definition.switch import SwitchDefinition
from tuya_device_handlers.device_wrapper import DeviceWrapper


@dataclass(kw_only=True)
class FaultDefinition(BinarySensorDefinition):
    """Aggregate charger fault and its active causes from the same report."""

    attributes_wrapper: DeviceWrapper[dict[str, Any]]


class ChargerQuirk(DeviceQuirk, ABC):
    """Product-specific interpretations for a charger's basic entities."""

    @staticmethod
    @abstractmethod
    def charging_request(device: CustomerDevice) -> SwitchDefinition | None:
        """Get the writable charging request when supported."""

    @staticmethod
    @abstractmethod
    def vehicle_connection(
        device: CustomerDevice,
    ) -> BinarySensorDefinition | None:
        """Get vehicle presence from the product's connection states."""

    @staticmethod
    @abstractmethod
    def fault(device: CustomerDevice) -> FaultDefinition | None:
        """Get total fault and simultaneous causes."""


def get_charger_quirk(device: CustomerDevice) -> ChargerQuirk | None:
    """Find the registered charger interpretation for this product."""
    quirk = TUYA_QUIRKS_REGISTRY.get_quirk_for_device(device)
    return quirk if isinstance(quirk, ChargerQuirk) else None

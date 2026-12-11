"""Definitions for the Tuya single-gun charger (tpxwc9j5cmqnv5cm).

This product exposes an enum charging request, CP connection states and a
fault bitmap. Keep their entity conversions local to this product, without
changing the cloud's datapoint definitions or command values.
"""

from typing import Any

from tuya_sharing import CustomerDevice

from tuya_device_handlers import TUYA_QUIRKS_REGISTRY
from tuya_device_handlers.const import DPType
from tuya_device_handlers.definition.binary_sensor import BinarySensorDefinition
from tuya_device_handlers.definition.switch import SwitchDefinition
from tuya_device_handlers.device_wrapper import DeviceWrapper
from tuya_device_handlers.device_wrapper.binary_sensor import DPCodeInSetWrapper
from tuya_device_handlers.device_wrapper.common import (
    DPCodeBitmapWrapper,
    DPCodeEnumWrapper,
)
from tuya_device_handlers.type_information import EnumTypeInformation

from . import ChargerQuirk, FaultDefinition


class _ChargingRequestWrapper(DeviceWrapper[bool]):
    """Translate this charger's request without assuming actual charging."""

    def __init__(
        self, command: DPCodeEnumWrapper, state: DPCodeEnumWrapper
    ) -> None:
        """Keep command and reported-state validation separate."""
        self._command = command
        self._state = state

    def read_device_status(self, device: CustomerDevice) -> bool | None:
        """Only charge and disabled have a two-state meaning."""
        value = self._state.read_device_status(device)
        if value == "charge":
            return True
        if value == "disabled":
            return False
        return None

    def skip_update(
        self,
        device: CustomerDevice,
        updated_status_properties: list[str],
        dp_timestamps: dict[str, int] | None = None,
    ) -> bool:
        """Follow the request DP, independently of actual charging state."""
        return self._state.skip_update(
            device, updated_status_properties, dp_timestamps
        )

    def get_update_commands(
        self, device: CustomerDevice, value: bool
    ) -> list[dict[str, Any]]:
        """Send the enum instruction accepted by the cloud."""
        return self._command.get_update_commands(
            device, "charge" if value else "disabled"
        )


class _FaultWrapper(DPCodeBitmapWrapper[bool]):
    """Read total fault, including bits not in the advertised label list."""

    def read_device_status(self, device: CustomerDevice) -> bool | None:
        """Treat missing or invalid values as unknown."""
        value = self._read_dpcode_value(device)
        if value is None or isinstance(value, bool) or value < 0:
            return None
        return value != 0


class _FaultAttributesWrapper(DPCodeBitmapWrapper[dict[str, Any]]):
    """Explain all active bits using this product's reported labels."""

    def read_device_status(self, device: CustomerDevice) -> dict[str, Any]:
        """Retain simultaneous faults and unknown bits."""
        value = self._read_dpcode_value(device)
        if value is None or isinstance(value, bool) or value < 0:
            return {
                "raw_value": None,
                "active_flags": None,
                "unknown_bits": None,
            }
        labels = self.type_information.label
        return {
            "raw_value": value,
            "active_flags": [
                label for bit, label in enumerate(labels) if value & (1 << bit)
            ],
            "unknown_bits": [
                bit
                for bit in range(len(labels), value.bit_length())
                if value & (1 << bit)
            ],
        }


def _charging_request(device: CustomerDevice) -> SwitchDefinition | None:
    function = device.function.get("charge_discharge")
    status = device.status_range.get("charge_discharge")
    if (
        status is None
        or DPType.try_parse(status.type) is not DPType.ENUM
        or function is None
        or DPType.try_parse(function.type) is not DPType.ENUM
        or not (
            command := DPCodeEnumWrapper.find_dpcode(
                device, "charge_discharge", prefer_function=True
            )
        )
        or not (
            state := DPCodeEnumWrapper.find_dpcode(device, "charge_discharge")
        )
        or not {"charge", "disabled"} <= set(command.options)
        or not {"charge", "disabled"} <= set(state.options)
    ):
        return None
    return SwitchDefinition(
        switch_wrapper=_ChargingRequestWrapper(command, state)
    )


def _vehicle_connection(
    device: CustomerDevice,
) -> BinarySensorDefinition | None:
    if (
        type_information := EnumTypeInformation.find_dpcode(
            device, "connection_state"
        )
    ) is None:
        return None
    return BinarySensorDefinition(
        binary_sensor_wrapper=DPCodeInSetWrapper(
            "connection_state",
            {
                "controlpi_9v",
                "controlpi_9v_pwm",
                "controlpi_6v",
                "controlpi_6v_pwm",
            }
            & set(type_information.range),
            {"controlpi_12v", "controlpi_12v_pwm"}
            & set(type_information.range),
        )
    )


def _fault(device: CustomerDevice) -> FaultDefinition | None:
    if (wrapper := _FaultWrapper.find_dpcode(device, "fault")) is None:
        return None
    return FaultDefinition(
        binary_sensor_wrapper=wrapper,
        attributes_wrapper=_FaultAttributesWrapper(
            wrapper.dpcode, wrapper.type_information
        ),
    )


class _SingleGunCharger(ChargerQuirk):
    charging_request = staticmethod(_charging_request)
    vehicle_connection = staticmethod(_vehicle_connection)
    fault = staticmethod(_fault)


_SingleGunCharger().applies_to(product_id="tpxwc9j5cmqnv5cm").register(
    TUYA_QUIRKS_REGISTRY
)

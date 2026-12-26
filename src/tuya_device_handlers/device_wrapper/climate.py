"""Tuya device wrapper."""

import collections
from dataclasses import dataclass
import json
from typing import Any, Self

from tuya_device_handlers.device import TuyaDevice
from tuya_device_handlers.helpers.homeassistant import (
    TuyaClimateAction,
    TuyaClimateHVACMode,
    TuyaClimateSwingMode,
)
from tuya_device_handlers.type_information import EnumTypeInformation

from .base import DeviceWrapper
from .common import DPCodeBooleanWrapper, DPCodeEnumWrapper
from .exception import SetValueOutOfRangeError

_DEFAULT_DEVICE_MODE_TO_HVACMODE = {
    "auto": TuyaClimateHVACMode.HEAT_COOL,
    "cold": TuyaClimateHVACMode.COOL,
    "freeze": TuyaClimateHVACMode.COOL,
    "heat": TuyaClimateHVACMode.HEAT,
    "hot": TuyaClimateHVACMode.HEAT,
    "manual": TuyaClimateHVACMode.HEAT_COOL,
    "off": TuyaClimateHVACMode.OFF,
    "wet": TuyaClimateHVACMode.DRY,
    "wind": TuyaClimateHVACMode.FAN_ONLY,
}


@dataclass(kw_only=True)
class SwingModeCompositeWrapper(DeviceWrapper[TuyaClimateSwingMode]):
    """Wrapper for managing swing mode across multiple boolean DPCodes.

    on/off lookup based for "swing" or "shake"
    horizontal lookup based on "switch_horizontal"
    vertical lookup based on "switch_vertical"
    """

    on_off: DPCodeBooleanWrapper | None = None
    horizontal: DPCodeBooleanWrapper | None = None
    vertical: DPCodeBooleanWrapper | None = None
    options: list[str]

    @classmethod
    def find_dpcode(cls, device: TuyaDevice) -> Self | None:
        """Find and return a _SwingModeWrapper for the given DP codes."""
        on_off = DPCodeBooleanWrapper.find_dpcode(
            device, ("swing", "shake"), prefer_function=True
        )
        horizontal = DPCodeBooleanWrapper.find_dpcode(
            device, "switch_horizontal", prefer_function=True
        )
        vertical = DPCodeBooleanWrapper.find_dpcode(
            device, "switch_vertical", prefer_function=True
        )
        if on_off or horizontal or vertical:
            options: list[str] = [TuyaClimateSwingMode.OFF]
            if on_off:
                options.append(TuyaClimateSwingMode.ON)
            if horizontal:
                options.append(TuyaClimateSwingMode.HORIZONTAL)
            if vertical:
                options.append(TuyaClimateSwingMode.VERTICAL)
            return cls(
                on_off=on_off,
                horizontal=horizontal,
                vertical=vertical,
                options=options,
            )
        return None

    def read_device_status(
        self, device: TuyaDevice
    ) -> TuyaClimateSwingMode | None:
        """Read the device swing mode."""
        if self.on_off and self.on_off.read_device_status(device):
            return TuyaClimateSwingMode.ON

        horizontal = (
            self.horizontal.read_device_status(device)
            if self.horizontal
            else None
        )
        vertical = (
            self.vertical.read_device_status(device) if self.vertical else None
        )
        if horizontal and vertical:
            return TuyaClimateSwingMode.BOTH
        if horizontal:
            return TuyaClimateSwingMode.HORIZONTAL
        if vertical:
            return TuyaClimateSwingMode.VERTICAL

        return TuyaClimateSwingMode.OFF

    def get_update_commands(
        self, device: TuyaDevice, value: TuyaClimateSwingMode
    ) -> list[dict[str, Any]]:
        """Set new target swing operation."""
        commands = []
        if self.on_off:
            commands.extend(
                self.on_off.get_update_commands(
                    device, value == TuyaClimateSwingMode.ON
                )
            )

        if self.vertical:
            commands.extend(
                self.vertical.get_update_commands(
                    device,
                    value
                    in (
                        TuyaClimateSwingMode.BOTH,
                        TuyaClimateSwingMode.VERTICAL,
                    ),
                )
            )
        if self.horizontal:
            commands.extend(
                self.horizontal.get_update_commands(
                    device,
                    value
                    in (
                        TuyaClimateSwingMode.BOTH,
                        TuyaClimateSwingMode.HORIZONTAL,
                    ),
                )
            )
        return commands


def _filter_hvac_mode_mappings(
    tuya_range: list[str],
) -> dict[str, TuyaClimateHVACMode | None]:
    """Filter TUYA_HVAC_TO_HA modes not in the range.

    If multiple Tuya modes map to the same HA mode, set the
    mapping to None to avoid ambiguity when converting back
    from HA to Tuya modes.
    """
    modes_in_range = {
        tuya_mode: _DEFAULT_DEVICE_MODE_TO_HVACMODE.get(tuya_mode)
        for tuya_mode in tuya_range
    }
    modes_occurrences = collections.Counter(modes_in_range.values())
    for key, value in modes_in_range.items():
        if value is not None and modes_occurrences[value] > 1:
            modes_in_range[key] = None
    return modes_in_range


class DefaultHVACModeWrapper(DPCodeEnumWrapper[TuyaClimateHVACMode]):
    """Wrapper for managing climate HVACMode."""

    # Modes that do not map to HVAC modes are ignored
    # (they are handled by PresetWrapper)

    def __init__(
        self, dpcode: str, type_information: EnumTypeInformation
    ) -> None:
        """Init DefaultHVACModeWrapper."""
        super().__init__(dpcode, type_information)
        self._mappings = _filter_hvac_mode_mappings(type_information.range)
        self.options = [
            ha_mode
            for ha_mode in self._mappings.values()
            if ha_mode is not None
        ]

    def read_device_status(
        self, device: TuyaDevice
    ) -> TuyaClimateHVACMode | None:
        """Read the device status."""
        if (
            raw := self._read_dpcode_value(device)
        ) not in _DEFAULT_DEVICE_MODE_TO_HVACMODE:
            return None
        return _DEFAULT_DEVICE_MODE_TO_HVACMODE[raw]

    def _convert_value_to_raw_value(
        self,
        device: TuyaDevice,
        value: TuyaClimateHVACMode,
    ) -> Any:
        """Convert value to raw value."""
        return next(
            tuya_mode
            for tuya_mode, ha_mode in self._mappings.items()
            if ha_mode == value
        )


_DEFAULT_DEVICE_WORK_STATE_TO_ACTION = {
    "heating": TuyaClimateAction.HEATING,
    "keep_warm": TuyaClimateAction.HEATING,
    "opened": TuyaClimateAction.HEATING,
    "cooling": TuyaClimateAction.COOLING,
    "defrost": TuyaClimateAction.DEFROSTING,
    "idle": TuyaClimateAction.IDLE,
    "standby": TuyaClimateAction.IDLE,
    "closed": TuyaClimateAction.IDLE,
    "off": TuyaClimateAction.OFF,
}


class DefaultClimateActionWrapper(DPCodeEnumWrapper[TuyaClimateAction]):
    """Wrapper for managing climate HVAC action.

    Read-only: the work state is reported by the device and cannot be set.
    """

    def __init__(
        self, dpcode: str, type_information: EnumTypeInformation
    ) -> None:
        """Init DefaultClimateActionWrapper."""
        super().__init__(dpcode, type_information)
        self.options = list(
            dict.fromkeys(
                action
                for raw in type_information.range
                if (action := _DEFAULT_DEVICE_WORK_STATE_TO_ACTION.get(raw))
                is not None
            )
        )

    def read_device_status(
        self, device: TuyaDevice
    ) -> TuyaClimateAction | None:
        """Read the device status."""
        return _DEFAULT_DEVICE_WORK_STATE_TO_ACTION.get(
            self._read_dpcode_value(device)
        )

    def get_update_commands(
        self, device: TuyaDevice, value: TuyaClimateAction
    ) -> list[dict[str, Any]]:
        """Reject writes: the work state is read-only."""
        msg = (
            "The climate work state is reported by the device "
            "and cannot be set."
        )
        raise NotImplementedError(msg)


class DefaultPresetModeWrapper(DPCodeEnumWrapper):
    """Wrapper for managing climate preset modes."""

    # Modes that map to HVAC modes are ignored
    # (they are handled by HVACModeWrapper)

    def __init__(
        self, dpcode: str, type_information: EnumTypeInformation
    ) -> None:
        """Init DefaultPresetModeWrapper."""
        super().__init__(dpcode, type_information)
        mappings = _filter_hvac_mode_mappings(type_information.range)
        self.options = [
            tuya_mode
            for tuya_mode, ha_mode in mappings.items()
            if ha_mode is None
        ]

    def read_device_status(self, device: TuyaDevice) -> str | None:
        """Read the device status."""
        if (raw := self._read_dpcode_value(device)) in self.options:
            return raw
        return None


# Infrared AC support
# Mappings follow Tuya's IR AC control API:
# https://developer.tuya.com/en/docs/cloud/358c1fb2c3
_INFRARED_AC_MODE_TO_HVACMODE = {
    0: TuyaClimateHVACMode.COOL,
    1: TuyaClimateHVACMode.HEAT,
    2: TuyaClimateHVACMode.AUTO,
    3: TuyaClimateHVACMode.FAN_ONLY,
    4: TuyaClimateHVACMode.DRY,
}
_INFRARED_AC_FAN_MODES = {
    0: "auto",
    1: "low",
    2: "medium",
    3: "high",
}


def _parse_ir_type_data(type_data: str) -> tuple[int, int, int] | None:
    """Parse an integer range from an infrared AC datapoint value."""
    result: tuple[int, int, int] | None = None
    try:
        parsed = json.loads(type_data)
        if isinstance(parsed, dict) and "min" in parsed and "max" in parsed:
            min_value = int(parsed["min"])
            max_value = int(parsed["max"])
            scale = int(parsed.get("scale", 0))
            step = int(parsed.get("step", 1)) or 1
            type_name = str(parsed.get("type", "Integer")).lower()
            if (
                min_value <= max_value
                and step > 0
                and scale == 0
                and type_name in ("integer", "")
            ):
                result = min_value, max_value, step
    except (json.JSONDecodeError, TypeError, ValueError):
        pass
    return result


def _parse_ir_integer_range(
    device: TuyaDevice,
    dpcodes: str | tuple[str, ...] | None,
) -> tuple[int, int, int, str] | None:
    """Parse an integer range from an infrared AC datapoint."""
    if dpcodes is None:
        return None
    if not isinstance(dpcodes, tuple):
        dpcodes = (dpcodes,)

    for dpcode in dpcodes:
        for specs in (device.function, device.status_range):
            current = specs.get(dpcode)
            if current is None:
                continue
            if (result := _parse_ir_type_data(current.values)) is None:
                continue
            min_value, max_value, step = result
            return min_value, max_value, step, dpcode
    return None


class _InfraredAcRangeWrapper[T](DeviceWrapper[T]):
    """Base wrapper for integer-range infrared AC datapoints."""

    status_dpcode: str

    def __init__(
        self,
        dpcode: str,
        *,
        min_value: int,
        max_value: int,
        value_step: int,
    ) -> None:
        """Initialize an integer-range infrared AC wrapper."""
        self.dpcode = dpcode
        self.values = list(range(min_value, max_value + 1, value_step))

    @classmethod
    def find_dpcode(
        cls,
        device: TuyaDevice,
        dpcodes: str | tuple[str, ...] | None,
    ) -> Self | None:
        """Find a wrapper from an infrared AC range datapoint."""
        if (parsed := _parse_ir_integer_range(device, dpcodes)) is None:
            return None
        min_value, max_value, value_step, dpcode = parsed
        return cls(
            dpcode=dpcode,
            min_value=min_value,
            max_value=max_value,
            value_step=value_step,
        )

    def skip_update(
        self,
        device: TuyaDevice,
        updated_status_properties: list[str],
        dp_timestamps: dict[str, int] | None = None,
    ) -> bool:
        """Skip updates that do not report this datapoint."""
        return self.status_dpcode not in updated_status_properties

    def _read_dpcode_value(self, device: TuyaDevice) -> int | None:
        """Read the raw reported infrared AC value."""
        raw_value = device.status.get(self.status_dpcode)
        try:
            return int(raw_value) if raw_value is not None else None
        except (TypeError, ValueError):
            return None


class _InfraredAcMappedRangeWrapper[T](_InfraredAcRangeWrapper[T]):
    """Wrapper for an integer-range datapoint mapped to named values."""

    value_map: dict[int, T]

    def __init__(
        self,
        dpcode: str,
        *,
        min_value: int,
        max_value: int,
        value_step: int,
    ) -> None:
        """Initialize a mapped infrared AC range wrapper."""
        super().__init__(
            dpcode,
            min_value=min_value,
            max_value=max_value,
            value_step=value_step,
        )
        self.options = [
            str(mapped_value)
            for raw_value in self.values
            if (mapped_value := self.value_map.get(raw_value)) is not None
        ]

    def read_device_status(self, device: TuyaDevice) -> T | None:
        """Read and map the reported infrared AC value."""
        if (raw_value := self._read_dpcode_value(device)) is None:
            return None
        return self.value_map.get(raw_value)

    def get_update_commands(
        self, device: TuyaDevice, value: T
    ) -> list[dict[str, Any]]:
        """Build an update command for a mapped infrared AC value."""
        for raw_value, mapped_value in self.value_map.items():
            if mapped_value == value and raw_value in self.values:
                return [{"code": self.dpcode, "value": raw_value}]
        msg = f"Unsupported value `{value}` for `{self.dpcode}`"
        raise SetValueOutOfRangeError(msg)


class InfraredAcPowerWrapper(DeviceWrapper[bool]):
    """Power wrapper for Tuya infrared air conditioners."""

    def __init__(self, *, power_on: str, power_off: str) -> None:
        """Initialize the infrared AC power wrapper."""
        self.power_on = power_on
        self.power_off = power_off

    @classmethod
    def find_dpcode(cls, device: TuyaDevice) -> "InfraredAcPowerWrapper | None":
        """Find power commands in the infrared AC function data."""
        if (
            "PowerOn" not in device.function
            or "PowerOff" not in device.function
        ):
            return None
        return cls(power_on="PowerOn", power_off="PowerOff")

    def skip_update(
        self,
        device: TuyaDevice,
        updated_status_properties: list[str],
        dp_timestamps: dict[str, int] | None = None,
    ) -> bool:
        """Skip updates that do not report power."""
        return "power" not in updated_status_properties

    def _read_dpcode_value(self, device: TuyaDevice) -> bool | None:
        """Read the reported power state."""
        raw_value = device.status.get("power")
        if raw_value is None:
            return None
        if isinstance(raw_value, str):
            return raw_value.lower() in ("1", "true", "on")
        return bool(raw_value)

    def read_device_status(self, device: TuyaDevice) -> bool | None:
        """Read the reported power state."""
        return self._read_dpcode_value(device)

    def get_update_commands(
        self, device: TuyaDevice, value: bool
    ) -> list[dict[str, Any]]:
        """Build the PowerOn or PowerOff command."""
        code = self.power_on if value else self.power_off
        return [{"code": code, "value": code}]


class InfraredAcHVACModeWrapper(
    _InfraredAcMappedRangeWrapper[TuyaClimateHVACMode]
):
    """HVAC mode wrapper for Tuya infrared air conditioners (`M`)."""

    status_dpcode = "mode"
    value_map = _INFRARED_AC_MODE_TO_HVACMODE


class InfraredAcFanModeWrapper(_InfraredAcMappedRangeWrapper[str]):
    """Fan mode wrapper for Tuya infrared air conditioners (`F`)."""

    status_dpcode = "wind"
    value_map = _INFRARED_AC_FAN_MODES


class InfraredAcTemperatureWrapper(_InfraredAcRangeWrapper[float]):
    """Set temperature wrapper for Tuya infrared air conditioners (`T`)."""

    status_dpcode = "temp"

    def __init__(
        self,
        dpcode: str,
        *,
        min_value: int,
        max_value: int,
        value_step: int,
    ) -> None:
        """Initialize an infrared AC temperature wrapper."""
        super().__init__(
            dpcode,
            min_value=min_value,
            max_value=max_value,
            value_step=value_step,
        )
        self.min_value = min_value
        self.max_value = max_value
        self.value_step = value_step

    def read_device_status(self, device: TuyaDevice) -> float | None:
        """Read the reported target temperature."""
        raw_value = self._read_dpcode_value(device)
        if raw_value is None or raw_value not in self.values:
            return None
        return float(raw_value)

    def get_update_commands(
        self, device: TuyaDevice, value: float
    ) -> list[dict[str, Any]]:
        """Build a temperature update command."""
        if isinstance(value, float):
            steps = round((value - self.min_value) / (self.value_step or 1))
            value = self.min_value + steps * (self.value_step or 1)
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            msg = f"Invalid numeric value `{value}` ({type(value).__name__})"
            raise SetValueOutOfRangeError(msg)
        if value not in self.values:
            msg = f"Value `{value}` out of range: {self.values}"
            raise SetValueOutOfRangeError(msg)
        return [{"code": self.dpcode, "value": value}]

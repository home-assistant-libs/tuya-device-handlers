"""Datapoints presented under another code than the one the cloud uses."""

from dataclasses import dataclass
from typing import Any

from tuya_sharing import CustomerDevice

_DEVICE_ATTRIBUTE = "quirk_datapoint_aliases"


@dataclass(frozen=True, kw_only=True)
class DatapointAlias:
    """Link between a presented datapoint and its cloud datapoint.

    The device and the cloud keep reporting the datapoint under
    `cloud_dpcode`, so `device.status` is read under that code.
    `value_mapping` translates cloud values to presented values; values
    missing from it are passed through unchanged. Commands are sent under
    `cloud_dpcode`, with the value translated back.
    """

    cloud_dpcode: str
    value_mapping: dict[Any, Any] | None = None

    def read_raw_value(self, device: CustomerDevice) -> Any | None:
        """Read the cloud datapoint as a value of the presented datapoint."""
        raw_value = device.status.get(self.cloud_dpcode)
        if self.value_mapping is None:
            return raw_value
        try:
            return self.value_mapping.get(raw_value, raw_value)
        except TypeError:  # unhashable raw value
            return raw_value

    def get_update_commands(self, raw_value: Any) -> list[dict[str, Any]]:
        """Get the commands setting the presented datapoint to a raw value."""
        if self.value_mapping is not None:
            for cloud_value, presented_value in self.value_mapping.items():
                if presented_value == raw_value:
                    raw_value = cloud_value
                    break
        return [{"code": self.cloud_dpcode, "value": raw_value}]


def get_datapoint_aliases(device: CustomerDevice) -> dict[str, DatapointAlias]:
    """Get the aliases a quirk applied to the device, by presented code."""
    aliases = getattr(device, _DEVICE_ATTRIBUTE, None)
    return aliases if isinstance(aliases, dict) else {}


def set_datapoint_aliases(
    device: CustomerDevice, aliases: dict[str, DatapointAlias]
) -> None:
    """Store the aliases a quirk applied to the device, by presented code."""
    setattr(device, _DEVICE_ATTRIBUTE, aliases)


def get_status_dpcode(device: CustomerDevice, dpcode: str) -> str:
    """Get the code under which the device reports a presented datapoint."""
    if alias := get_datapoint_aliases(device).get(dpcode):
        return alias.cloud_dpcode
    return dpcode


def read_raw_value(device: CustomerDevice, dpcode: str) -> Any | None:
    """Read the raw value of a presented datapoint from the device status."""
    if alias := get_datapoint_aliases(device).get(dpcode):
        return alias.read_raw_value(device)
    return device.status.get(dpcode)


def get_update_commands(
    device: CustomerDevice, dpcode: str, raw_value: Any
) -> list[dict[str, Any]]:
    """Get the commands setting a presented datapoint to a raw value."""
    if alias := get_datapoint_aliases(device).get(dpcode):
        return alias.get_update_commands(raw_value)
    return [{"code": dpcode, "value": raw_value}]

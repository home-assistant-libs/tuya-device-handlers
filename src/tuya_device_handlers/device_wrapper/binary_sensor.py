"""Tuya device wrapper."""

from typing import Self

from tuya_sharing import CustomerDevice

from tuya_device_handlers.type_information import BitmapTypeInformation

from .common import DPCodeBitmapWrapper, DPCodeWrapper

# Raw value compared by DPCodeInSetWrapper
type DPCodeInSetValue = bool | float | int | str


class DPCodeBitmapBitWrapper(DPCodeBitmapWrapper[bool]):
    """Simple wrapper for a specific bit in bitmap values."""

    def __init__(
        self, dpcode: str, type_information: BitmapTypeInformation, mask: int
    ) -> None:
        """Init DPCodeBitmapWrapper."""
        super().__init__(dpcode, type_information)
        self._mask = mask

    def read_device_status(self, device: CustomerDevice) -> bool | None:
        """Read the device value for the dpcode."""
        if (raw_value := self._read_dpcode_value(device)) is None:
            return None
        return (raw_value & (1 << self._mask)) != 0

    @classmethod
    def find_dpcode(  # ty: ignore[incompatible-method-override]  # pylint: disable=arguments-differ
        cls,
        device: CustomerDevice,
        dpcodes: str | tuple[str, ...] | None,
        *,
        bitmap_key: str,
    ) -> Self | None:
        """Find and return a DPCodeBitmapBitWrapper for the given DP codes."""
        if (
            type_information := BitmapTypeInformation.find_dpcode(
                device, dpcodes
            )
        ) and bitmap_key in type_information.label:
            return cls(
                type_information.dpcode,
                type_information,
                type_information.label.index(bitmap_key),
            )
        return None


class DPCodeInSetWrapper(DPCodeWrapper[bool]):
    """DPCode Wrapper to check if value is in a set.

    When off values are given, any value outside both sets (for example a lock
    reporting its door as `unknown`) is read as None instead of False.
    """

    _valid_values: set[DPCodeInSetValue]
    _off_values: set[DPCodeInSetValue] | None

    def __init__(
        self,
        dpcode: str,
        valid_values: set[DPCodeInSetValue],
        off_values: set[DPCodeInSetValue] | None = None,
    ) -> None:
        """Init DPCodeInSetWrapper."""
        super().__init__(dpcode)
        self._valid_values = valid_values
        self._off_values = off_values

    def read_device_status(self, device: CustomerDevice) -> bool | None:
        """Read the device value for the dpcode."""
        if (raw_value := self._read_dpcode_value(device)) is None:
            return None
        if raw_value in self._valid_values:
            return True
        if self._off_values is None or raw_value in self._off_values:
            return False
        return None

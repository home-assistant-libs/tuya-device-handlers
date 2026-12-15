# AGENTS.md

This file provides guidance to AI coding agents (Claude Code, GitHub Copilot, …) when working with code in this repository. `CLAUDE.md` is a symlink to it, and `.github/copilot-instructions.md` is generated from it by `script/gen_copilot_instructions.py` — edit this file, not those.

## Project

`tuya-device-handlers` is a Python library of "quirks" for Tuya devices. It patches `tuya_sharing.CustomerDevice` instances (functions, status_range, local_strategy) and exposes per-platform definitions/wrappers so that Home Assistant's Tuya integration sees a corrected/normalised device. There is no CLI or runtime entry point — the library is consumed entirely by HA Core's [`homeassistant.components.tuya`](https://github.com/home-assistant/core/tree/dev/homeassistant/components/tuya), which pins it as a `requirement` in its manifest.

### Public API surface (do not break)

HA Core imports specific symbols from specific paths. Treat these as a stable contract — renames or moves require a coordinated bump of HA's pinned version.

- `tuya_device_handlers.devices.TUYA_QUIRKS_REGISTRY` and `tuya_device_handlers.devices.register_tuya_quirks` — used by `coordinator.py`. HA calls `register_tuya_quirks(<config>/tuya_quirks)` at setup and `TUYA_QUIRKS_REGISTRY.initialise_device_quirk(device)` per device, and passes the returned `TuyaDevice` to definitions and wrappers. (Note: HA imports `TUYA_QUIRKS_REGISTRY` from `.devices`, not the top-level package — the re-export in `devices/__init__.py` is load-bearing.)
- `tuya_device_handlers.device.TuyaDevice` — the SDK device (`sdk_device`) and the quirk applied to it (`quirk`), returned by `initialise_device_quirk`. Every definition, wrapper and `TypeInformation` takes it instead of the SDK `CustomerDevice`.
- `tuya_device_handlers.device_wrapper.DeviceWrapper` — used by `entity.py` as the generic type for `_read_wrapper` / `_async_send_wrapper_updates`.
- `tuya_device_handlers.definition.<platform>` — every platform module exposes `<Platform>Definition` (e.g. `ClimateDefinition`, `SensorDefinition`) **and** `get_default_definition(...)`. HA platforms call `get_default_definition(...)` as the fallback when no quirk overrides; quirks return the same dataclass type.
- `tuya_device_handlers.device_wrapper.<platform>` and `tuya_device_handlers.device_wrapper.common` — concrete wrapper classes (e.g. `ElectricityCurrentRawWrapper`, `WindDirectionEnumWrapper`, `DPCodeTypeInformationWrapper`) that HA platforms reference by name.
- `tuya_device_handlers.helpers.homeassistant` — `TuyaClimateHVACMode`, `TuyaUnitOfTemperature`, `TuyaSensorDeviceClass`, etc. HA maps these to its own enums; quirks use them so they don't import HA directly.

### The custom quirks path

`register_tuya_quirks(custom_quirks_path)` and `QuirksRegistry.purge_custom_quirks(...)` exist specifically to let HA users drop ad-hoc quirk files into `<HA config>/tuya_quirks/` and have them reloaded without restarting the integration. `purge_custom_quirks` filters by `quirk_file.is_relative_to(...)` — that is why `DeviceQuirk.__init__` captures the caller's filename via `inspect.currentframe().f_back`. Reload semantics depend on this provenance being correct, so each quirk file should produce exactly one `DeviceQuirk()` chain at module top level.

## Tooling

uv. Python 3.13, 3.14 and 3.15 are supported (CI runs all three).

- `uv sync` — set up dev environment.
- `uv run pytest --cov tuya_device_handlers tests` — full test suite with coverage.
- `uv run pytest tests/path/to/test_file.py::test_name` — single test.
- `uv run ty check src tests` — type-check with ty.
- `uv run ruff check .` — lint with ruff.
- `uv run ruff format --check .` — check formatting.
- `uv run pylint src/tuya_device_handlers` — lint with pylint.
- `uv run yamllint .` — lint YAML files.
- `uv run codespell` — check for common misspellings.
- `uv run prek install` — install pre-commit hooks.
- `uv run prek run --all-files` — run all pre-commit hooks on all files.
- `uv run prek run ruff-check --all-files` — run a single hook on all files.

Ruff config lives in [pyproject.toml](pyproject.toml) (line-length 80, isort with `force-sort-within-sections`, mccabe max-complexity 10). Type checking uses ty.

## Architecture

### Registry and the quirks lookup path

[src/tuya_device_handlers/\_\_init\_\_.py](src/tuya_device_handlers/__init__.py) exposes `TUYA_QUIRKS_REGISTRY`, the single `QuirksRegistry` instance consumers import. The registry is a singleton: `QuirksRegistry.__new__` reuses the class-level `instance`, and `__init__` is guarded to not wipe `_quirks` on re-instantiation (see commit `e4cf692`). Treat re-instantiation as a no-op — never reset state by constructing a new registry.

`QuirksRegistry` ([src/tuya_device_handlers/registry.py](src/tuya_device_handlers/registry.py)) maps `product_id → DeviceQuirkProtocol`. The protocol has three keys: `original_function`/`original_local_strategy`/`original_status_range` (snapshots taken at apply time), `quirk_file`/`quirk_file_line` (provenance for diagnostics), and `initialise_device(device)` (the mutation step).

`initialise_device_quirk(device)` applies the quirk to the SDK device and returns a `TuyaDevice` holding both. Definitions, wrappers and `find_dpcode` look the quirk up on `TuyaDevice.quirk`, not in the registry, so a device keeps the quirk that was applied to it.

`purge_custom_quirks(custom_quirks_root)` filters quirks by `quirk_file.is_relative_to(...)` — this is what makes user-supplied quirks reloadable without restarting the host. Built-in quirks are not affected.

### Loading quirks

[src/tuya_device_handlers/devices/\_\_init\_\_.py](src/tuya_device_handlers/devices/__init__.py) — `register_tuya_quirks(custom_quirks_path=None)`:

1. Purge previously-loaded custom quirks (by file path).
2. `pkgutil.walk_packages` over the `devices/` subpackage: importing each module registers its quirks as a side effect (the module body runs the `DeviceQuirk()...register(TUYA_QUIRKS_REGISTRY)` chain).
3. If `custom_quirks_path` is set, walk that directory and import each module via `importlib.util` so user quirks register the same way.

Quirk discovery is therefore import-driven. A new quirk file under `src/tuya_device_handlers/devices/<category>/` is picked up automatically — there is no manifest.

### Building a quirk

[src/tuya_device_handlers/builder/device_quirk.py](src/tuya_device_handlers/builder/device_quirk.py) — `DeviceQuirk` is a fluent builder:

```python
(
    DeviceQuirk()
    .applies_to(product_id="...")
    .add_dpid_integer(dpid=..., dpcode="...", dpmode=DPMode.READ | DPMode.WRITE, ...)
    .remove_dpid(dpid=..., dpcode="...")
    .register(TUYA_QUIRKS_REGISTRY)
)
```

`__init__` captures the caller's filename/lineno via `inspect.currentframe().f_back` for `quirk_file*` — each quirk file should produce exactly one `DeviceQuirk()` chain at module top level so provenance points at the right line.

`initialise_device` snapshots the device's original maps then walks `_datapoint_definitions`. For each entry it adds/removes from `device.function` (WRITE flag), `device.status_range` (READ flag), and `device.local_strategy` (only when `device.support_local`). A `None` value means "remove this dpid/dpcode entirely".

`DPMode` is an `IntFlag` (`READ=1`, `WRITE=2`) so combine with `|`. `DPType` is a `StrEnum` and has a forgiving `try_parse` for ill-formed cloud values (see [const.py](src/tuya_device_handlers/const.py)).

### Device categories

`devices/<two-letter-category>/<category>_<product_id_lowercased>.py`. Categories follow Tuya's official codes (e.g. `cl` curtain, `cz` plug/socket, `wk` thermostat) — the `__init__.py` of each category links to the relevant Tuya developer doc.

### Definitions and wrappers

These two layers exist because the cloud-side device shape (datapoints) doesn't map 1:1 to Home Assistant entities.

- `definition/` — per-platform dataclasses (`TuyaClimateDefinition`, etc.) the host integration consumes to build HA entities. All inherit from `BaseEntityQuirk` ([base.py](src/tuya_device_handlers/definition/base.py)) with a single `key` field.
- `device_wrapper/` — `DeviceWrapper[T]` + typed `DPCodeWrapper[T]` subclasses (`DPCodeBooleanWrapper`, `DPCodeIntegerWrapper`, …) that encapsulate the read/write conversion between a raw DPCode value and the HA-facing value. `read_device_status` and `_convert_value_to_raw_value` are the override points; `find_dpcode(device, code, prefer_function=...)` is the standard lookup. Wrappers read the current value via `_read_dpcode_value`, not `device.status.get(self.dpcode)`. When a device needs custom scaling/encoding of a single datapoint, prefer `.override_dpid_type_information_cls(...)` with a class from [type_information_ex.py](src/tuya_device_handlers/type_information_ex.py) (see [devices/cl/cl_68nvbio9.py](src/tuya_device_handlers/devices/cl/cl_68nvbio9.py)).
- Definitions and wrappers take a `TuyaDevice` and read through its properties (`status`, `function`, `status_range`, `quirk`, …), never through `sdk_device`, which is for SDK-only work (applying the quirk, diagnostics). Quirk application itself (`initialise_device`, `apply_when`) works on the SDK `CustomerDevice`. Never add attributes to `tuya_sharing` objects: put new per-device state on `TuyaDevice`.
- `raw_data_model.py` — parsers for base64-encoded RAW DPs (e.g. `ElectricityData.from_bytes` handles legacy/v01/v02 layouts).

### Helpers

[helpers/homeassistant.py](src/tuya_device_handlers/helpers/homeassistant.py) re-exports HA enums (`TuyaSensorDeviceClass`, `TuyaEntityCategory`, `TuyaUnitOfTemperature`, …) so quirks don't import Home Assistant directly. Keep new HA-shaped constants here.

## Tests

`tests/` mirrors `src/tuya_device_handlers/`. Per-device JSON fixtures live under [tests/fixtures/devices/](tests/fixtures/devices/) named `<category>_<product_id>.json` — these capture real `CustomerDevice` payloads. Snapshot tests use `syrupy` (`__snapshots__/` directories). [tests/conftest.py](tests/conftest.py) provides `mock_device` (a `CustomerDevice` Mock pre-populated with `demo_*` DPs covering every `DPType`), `unquirked_device` (the same device wrapped in a `TuyaDevice` without quirk, as definitions and wrappers read it) and `filled_quirks_registry` (calls `register_tuya_quirks()` once per module).

Tests pass definitions and wrappers the `TuyaDevice` returned by `apply_quirk(registry, sdk_device)` or `without_quirk(sdk_device)` from [tests/\_\_init\_\_.py](tests/__init__.py), and use `mock_device` or `sdk_device = create_device(...)` for SDK-level checks (`local_strategy`, MQTT reports through `device_map`, applying a quirk). Keep the two in separate variables: `device = apply_quirk(registry, sdk_device)`, never `device = apply_quirk(registry, device)`. Applying a quirk changes the SDK device in place (as in Home Assistant), so a `without_quirk(sdk_device)` read after it sees the quirked datapoints; read it before, or use a second device from the fixture.

When adding or reviewing a device quirk (including turning a diagnostics file into a fixture), follow the `tuya-device-quirk` skill in [.claude/skills/tuya-device-quirk/SKILL.md](.claude/skills/tuya-device-quirk/SKILL.md).

## AI policy

This project follows the [Open Home Foundation AI Policy](AI_POLICY.md).
Autonomous contributions are not accepted: a human must review, understand,
and be able to explain every change before it is submitted. Do not open
issues or pull requests autonomously, and do not post comments on behalf of
a user without their review.

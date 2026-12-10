# HA Bolletta

Home Assistant integration + Lovelace cards for electricity and gas bill estimates.

> **Development status: foundation / migration in progress. Not installable through HACS yet.**
>
> The supplied electricity card is preserved byte-for-byte in `legacy/electricity-card-original.yaml`.
> The original gas card was not present among the accessible source files for this work session, so no replacement or visual redesign has been invented.

## Project goals

- One Home Assistant integration for electricity and gas.
- Two distinct Lovelace card types, retaining the existing visual design.
- Visual card editor and YAML configuration support.
- Every card data point can be sourced from an HA entity or overridden with a fixed value.
- Calculation inputs and formulas are configurable and centrally defined.
- Bimonthly history and snapshots managed by the integration, not external shell scripts or SQL template sensors.
- HACS distribution from GitHub.

## Current contents

- `legacy/`: immutable copies of the supplied configuration and electricity card.
- `docs/SOURCE_AUDIT.md`: source-backed inventory and gaps.
- `custom_components/bolletta/core/`: isolated calculation, input resolution, bimonthly period and SQLite snapshot primitives. These primitives do not yet reproduce the original tariff formulas; the original formula definitions were not included in the accessible files.
- `tests/`: unit tests for the generic core.

## Important

Do not install this foundation in a live Home Assistant instance. The config flow, HA entity platform, Lovelace cards/editor, migration/import tooling, and exact tariff formulas are not implemented yet. This is intentionally not advertised as a working integration.

## Development

Run the core tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

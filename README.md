# HA Bolletta

Home Assistant integration + Lovelace cards for electricity and gas bill estimates.

> **Development status: backend prototype in progress. Not ready for live installation or HACS release.**
>
> The supplied electricity card is preserved byte-for-byte in `legacy/electricity-card-original.yaml`. The original gas card and the four automations are still being recovered from the earlier conversation before porting.

## Project goals

- One Home Assistant integration for electricity and gas.
- Two distinct Lovelace card types, retaining the existing visual design.
- Visual card editor and YAML configuration support.
- Every input can be sourced from an HA entity, a fixed value or a validated formula.
- Bimonthly history and snapshots managed by the integration.

## Implemented in the current development branch

- Config flow to create a gas or electricity supply.
- Native sensor platform with one sensor per configured metric.
- Per-metric source modes: entity, fixed value or safe arithmetic formula.
- Reload when integration options are changed.
- Core tests for formula evaluation, input resolution, bimonthly periods and SQLite snapshots.

The current options editor accepts a JSON mapping as an interim configuration interface. The guided per-input options editor and the Lovelace visual card editors are not implemented yet.

## Not implemented yet

- Exact legacy tariff formula catalog: the provided configuration references source sensors but does not include their full calculation definitions.
- Original gas card port.
- The four legacy automations and snapshot/import services.
- Migration of the existing SQLite databases.
- Lovelace frontend resources and both card types.
- Clean Home Assistant install/upgrade validation.

Do not install this development branch in a live Home Assistant instance yet.

## Development

Run the core tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

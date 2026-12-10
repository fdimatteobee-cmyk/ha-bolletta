# HA Bolletta

Home Assistant integration + Lovelace cards for electricity and gas bill estimates.

> **Development status: backend prototype in progress. Not ready for live installation or HACS release.**

The original electricity card is preserved byte-for-byte in `legacy/electricity-card-original.yaml`. The user also supplied the gas card and four automations in the conversation; these source texts must be archived in the repository before faithful porting.

## Project goals

- One Home Assistant integration for electricity and gas.
- Two distinct Lovelace card types, retaining the existing visual design.
- Visual card editor and YAML configuration support.
- Every numeric input can use an HA entity, a fixed value or a validated formula.
- Bimonthly history, manual and automatic snapshots, and legacy database import.

## Implemented in the current development branch

- Config flow to create one electricity supply and one gas supply.
- Native sensor platform with one sensor per configured metric, including separate gas commercialisation and network fixed fees.
- Guided per-input options wizard for entity, fixed-value and formula sources.
- Safe arithmetic formula evaluator.
- Automatic end-of-bimester snapshots.
- `bolletta.create_snapshot` and `bolletta.get_history` services, including normalized legacy values, a consistent selected-period record, live current-period values and a six-period chronological chart series.
- Non-destructive, atomic import from the legacy electricity and gas SQLite tables.
- Initial electricity Lovelace wrapper that reuses the original `custom:button-card` source, with synthetic legacy states, historical navigation and a visual editor for the initial period.
- Static frontend resource serving and deterministic generated JS module committed by CI.
- 29 core tests plus Node-based frontend behavior tests; GitHub Actions on Python 3.12 and 3.13 checks Python compilation, both JavaScript modules and card navigation/data selection.

## Not implemented yet

- Exact legacy tariff formula catalog: the provided configuration references source sensors but does not include their full calculation definitions.
- Gas Lovelace card and its visual editor.
- Screenshot comparison and end-to-end verification of the electricity card in Home Assistant.
- Faithful port of the gas card and four supplied automations.
- Validation against copies of the user's real SQLite databases.
- End-to-end test on a running Home Assistant instance.

Do not install this development branch in a live Home Assistant instance yet.

## Frontend build and electricity card

The preserved electricity YAML is the canonical source. Install `requirements-build.txt` and run `python scripts/build_frontend.py` to generate the deterministic JavaScript configuration module. See [`docs/FRONTEND_BUILD.md`](docs/FRONTEND_BUILD.md). CI verifies the conversion, checks the wrapper JavaScript syntax and commits the generated module to the development branch.

A first Lovelace wrapper now delegates rendering to the original `custom:button-card` configuration, provides a visual editor for the initial period and adapts historical/live data and navigation. It serves the module at `/bolletta/bolletta-card.js`. See [`docs/FRONTEND_INSTALL.md`](docs/FRONTEND_INSTALL.md) for the manual Lovelace resource registration and card setup. This is an implementation milestone, not yet a claim of pixel-perfect fidelity or production readiness.

## Frontend porting audit

The exact legacy electricity card dependencies and the requirements for preserving its period navigation and annual chart are documented in [`docs/FRONTEND_PORTING.md`](docs/FRONTEND_PORTING.md). The audit identifies the original card's 14 sensor dependencies and the data contract now exposed for selected-period rendering and the annual chart.

## Development

Run the core tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

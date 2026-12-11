# HA Bolletta

Home Assistant integration + Lovelace cards for electricity and gas bill estimates.

> **Development status: prototype. Not ready for live installation or HACS release.**

The original electricity and gas cards and four original automations are archived in `legacy/`. The cards remain the canonical visual sources.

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
- Electricity Lovelace wrapper with original `custom:button-card` rendering, synthetic legacy states, historical navigation and initial-period visual editor.
- Initial gas Lovelace wrapper with the original gas `custom:button-card` rendering, gas-specific synthetic states, historical navigation and initial-period visual editor.
- Static frontend resource serving and deterministic generated JS modules for both original cards.
- 33 core tests plus Node-based frontend behavior tests; GitHub Actions on Python 3.12 and 3.13 checks Python compilation, both wrappers, generated card modules and navigation/data selection.
- Official Home Assistant `hassfest` validation passes. HACS validation currently stops on repository-level GitHub metadata (description, topics and a license GitHub can identify); no license has been chosen or inferred.

## Not implemented or not yet verified

- Exact legacy tariff formula catalog: the provided configuration references source sensors but does not include their full calculation definitions.
- Screenshot comparison and end-to-end verification of either card in Home Assistant.
- Validation against copies of the user's real SQLite databases.
- End-to-end test on a running Home Assistant instance.

Do not install this development branch in a live Home Assistant instance yet.

See [`docs/RELEASE_CHECKLIST.md`](docs/RELEASE_CHECKLIST.md) for the exact technical and repository-metadata blockers before a release.

## Frontend build and cards

The preserved YAML files in `legacy/` are the canonical sources. Install `requirements-build.txt` and run `python scripts/build_frontend.py` to generate both deterministic JavaScript configuration modules. See [`docs/FRONTEND_BUILD.md`](docs/FRONTEND_BUILD.md).

The wrappers reuse the original `custom:button-card` configurations rather than recreating their layouts. They provide visual editors for the initial period and adapt historical/live data and navigation. The resources are served at:

- `/bolletta/bolletta-card.js` — electricity.
- `/bolletta/bolletta-gas-card.js` — gas.

See [`docs/FRONTEND_INSTALL.md`](docs/FRONTEND_INSTALL.md) for resource registration and card setup. This is an implementation milestone, not a claim of pixel-perfect fidelity or production readiness.

## Original automations

The four automations are retained in `legacy/automations-original.yaml` for audit. The integration already handles bimonthly snapshots and selected-history refresh internally. Do not enable the legacy snapshot automations alongside the integration without a controlled migration.

## Development

Run the core tests from the repository root:

```bash
python -m unittest discover -s tests -v
node tests/frontend-card.test.mjs
node tests/gas-card.test.mjs
```

# Development status

This repository is being migrated from an existing Home Assistant package and Lovelace YAML into a dedicated integration.

## Current milestone

Repository metadata and hygiene:

- Home Assistant integration manifest added.
- HACS repository metadata added.
- Python cache/build artifacts excluded from future commits.
- Existing legacy YAML sources remain immutable reference material.

## Not ready for installation

The manifest is metadata, not proof of a functioning integration. The following work remains before installation in a live Home Assistant instance:

1. Recover and document all original calculation inputs and formulas.
2. Implement the integration config flow and options flow.
3. Implement the calculation coordinator and sensor entities.
4. Implement history/snapshot import and migration from the existing SQLite databases.
5. Port both Lovelace cards without visual redesign and add visual editors.
6. Add automated tests against supported Home Assistant versions and a real migration fixture.

Do not publish a release or install this development branch as a working integration.

# Implementation roadmap

## Phase 0 — source freeze and domain primitives (current)

- Preserve the supplied YAML card and configuration as immutable migration references.
- Define stable internal data keys independent of legacy entity IDs.
- Implement and test safe formula evaluation, source/fixed/formula input resolution, bimonthly periods and snapshot persistence.

## Phase 1 — complete source recovery

Required before reproducing calculations:

- Original electricity and gas formula/template sensor definitions (likely in Home Assistant packages not included in the supplied configuration export).
- `init_bollette_db.py`, `snapshot_bolletta.py`, `snapshot_bolletta_gas.py` and any related scripts.
- Full current gas card YAML.
- Exact four automations and current input_select definitions/options.
- Representative sensor histories / source units where a conversion is involved.

## Phase 2 — integration backend

- Config flow for one or more electricity/gas supplies.
- Options flow with per-input source selector (entity, fixed value, formula).
- Formula registry with descriptions, units, validation and dependency checking.
- Coordinator and native sensor entities.
- SQLite migration/import from both legacy databases; retain imported history and provenance.
- Automatic end-of-period snapshot, manual snapshot and import service.

## Phase 3 — Lovelace frontend

- Port the supplied card without changing its visual output.
- Build the gas card by porting its actual supplied YAML, not by designing a substitute.
- Two card types, shared data adapter and visual editor.
- YAML remains supported; visual editor changes must serialize to the same config model.
- Golden-source diff and screenshot comparison to protect the current design.

## Phase 4 — release and distribution

- Home Assistant integration manifest, translations, diagnostics and config-flow tests.
- Frontend resource registration and HACS metadata.
- Documentation, examples, migration guide and release workflow.
- Install/upgrade test on a clean HA instance and a copy of the user's current data.

## Non-negotiable migration rules

1. No tariff formula is inferred from sample bills.
2. No legacy history is discarded.
3. No visual redesign is introduced.
4. Entity/fixed/formula override precedence is explicit and visible in the editor.
5. A migration dry-run and rollback/export path are required before touching a live instance.

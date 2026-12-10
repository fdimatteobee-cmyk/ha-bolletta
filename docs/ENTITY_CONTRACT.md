# Entity/data contract — migration target

This document records the logical data points found in the supplied legacy card and templates. The `key` values are the stable internal names proposed for the new integration; legacy entity IDs are retained here as migration aliases only.

## Electricity

| Internal key | Legacy entity | Unit / meaning |
|---|---|---|
| `period_label` | `sensor.bolletta_vista_periodo` | Selected bimonthly period |
| `consumption` | `sensor.bolletta_vista_totale_consumi_bimestre` | kWh |
| `consumption_cost` | `sensor.bolletta_vista_subtotale_quota_consumi` | € |
| `supply_cost` | `sensor.bolletta_vista_quota_vendita_energia` | € |
| `network_cost` | `sensor.bolletta_vista_quota_spesa_rete_e_oneri` | € |
| `fixed_costs` | `sensor.bolletta_vista_totale_costi_fissi` | € |
| `fixed_fee` | `sensor.bolletta_vista_quota_fissa_bimestrale` | € |
| `power_fee` | `sensor.bolletta_vista_quota_potenza_6kw_bimestrale` | €; source name explicitly encodes 6 kW |
| `taxable_amount` | `sensor.bolletta_vista_imponibile_iva` | € |
| `taxes_total` | `sensor.bolletta_vista_totale_imposte_e_accise` | € |
| `vat` | `sensor.bolletta_vista_iva` | € |
| `excise` | `sensor.bolletta_vista_accise` | € |
| `rai_fee` | `sensor.bolletta_vista_canone_rai` | € |
| `bill_total` | `sensor.bolletta_vista_totale_bolletta` | € |
| `history` | `sensor.bollette_grafico_12_mesi` | Six bimonthly points; attributes `labels`, `totale_bolletta`, `quota_consumi`, `consumi_kwh` |

## Gas

| Internal key | Legacy entity | Unit / meaning |
|---|---|---|
| `period_label` | `sensor.periodo_bolletta_gas_corrente` / selected period helper | Bimonthly period |
| `consumption` | `sensor.bolletta_gas_vista_consumi` | Template declares m³; snapshot notes refer to Smc. Confirm conversion/meaning before migration. |
| `supply_cost` | `sensor.bolletta_gas_vista_vendita` | € |
| `network_cost` | `sensor.bolletta_gas_vista_rete_oneri` | € |
| `consumption_cost` | `sensor.bolletta_gas_vista_subtotale_consumi` | € |
| `fixed_costs` | `sensor.bolletta_gas_vista_costi_fissi` | € |
| `fixed_fee` | `sensor.bolletta_gas_commercializzazione_fissa` | Quota fissa commercializzazione, € |
| `network_fixed_fee` | `sensor.bolletta_gas_rete_fissa` | Quota fissa rete/oneri, € |
| `taxable_amount` | `sensor.bolletta_gas_vista_imponibile` | € |
| `excise` | `sensor.bolletta_gas_vista_accise` | € |
| `vat` | `sensor.bolletta_gas_vista_iva` | € |
| `taxes_total` | `sensor.bolletta_gas_vista_imposte_iva` | € |
| `bill_total` | `sensor.bolletta_gas_vista_totale` | € |
| `history` | `sensor.bollette_gas_grafico_12_mesi` | Six bimonthly points; SQL selects total, consumption and consumption-cost series |

## Configuration semantics

Each configurable numeric input in the future UI/editor will support:

- `entity`: read a numeric state from a selected Home Assistant entity;
- `fixed`: use a user-entered numeric constant;
- `formula`: evaluate a validated expression against named numeric inputs.

The `core/inputs.py` and `core/formula.py` modules implement the generic resolver and safe arithmetic evaluator. The Home Assistant options flow already exposes entity, fixed-value and formula selectors, and the SQLite store persists resolved snapshots. Formula variables are resolved in the declared metric order; a separate dependency-graph editor/catalog is not implemented. The original electricity and gas tariff formulas remain unavailable in the supplied configuration and must not be inferred.

"""Constants for HA Bolletta."""
DOMAIN = "bolletta"
PLATFORMS = ["sensor"]
SUPPLIES = {"electricity": "Energia elettrica", "gas": "Gas"}
METRICS = {
    "electricity": {
        "period_label": ("Periodo visualizzato", None),
        "consumption": ("Consumi", "kWh"),
        "consumption_cost": ("Subtotale consumi", "€"),
        "supply_cost": ("Vendita energia", "€"),
        "network_cost": ("Rete e oneri", "€"),
        "fixed_costs": ("Costi fissi", "€"),
        "fixed_fee": ("Quota fissa", "€"),
        "power_fee": ("Quota potenza", "€"),
        "taxable_amount": ("Imponibile", "€"),
        "taxes_total": ("Imposte e accise", "€"),
        "vat": ("IVA", "€"),
        "excise": ("Accise", "€"),
        "rai_fee": ("Canone RAI", "€"),
        "bill_total": ("Totale bolletta", "€"),
    },
    "gas": {
        "period_label": ("Periodo visualizzato", None),
        "consumption": ("Consumi", "m³"),
        "consumption_cost": ("Subtotale consumi", "€"),
        "supply_cost": ("Vendita gas", "€"),
        "network_cost": ("Rete e oneri", "€"),
        "fixed_costs": ("Costi fissi", "€"),
        "fixed_fee": ("Quota fissa commercializzazione", "€"),
        "network_fixed_fee": ("Quota fissa rete e oneri", "€"),
        "taxable_amount": ("Imponibile", "€"),
        "taxes_total": ("Imposte e IVA", "€"),
        "vat": ("IVA", "€"),
        "excise": ("Accise", "€"),
        "bill_total": ("Totale bolletta", "€"),
    },
}

# Initial bindings to the live calculation sensors from the existing HA configuration.
# Users can replace any numeric binding with an entity, fixed value or formula.
LEGACY_ENTITY_DEFAULTS = {
    "electricity": {
        "period_label": "sensor.periodo_bolletta_corrente",
        "consumption": "sensor.totale_consumi_bimestrale",
        "consumption_cost": "sensor.subtotale_quota_consumi",
        "supply_cost": "sensor.quota_vendita_energia",
        "network_cost": "sensor.quota_spesa_rete_e_oneri",
        "fixed_costs": "sensor.totale_costi_fissi_bolletta",
        "fixed_fee": "sensor.quota_fissa_bimestrale",
        "power_fee": "sensor.quota_potenza_6kw_bimestrale",
        "taxable_amount": "sensor.imponibile_iva_bolletta",
        "taxes_total": "sensor.totale_imposte_e_accise",
        "vat": "sensor.iva_bolletta",
        "excise": "sensor.accise_bimestrali",
        "rai_fee": "sensor.canone_rai_bimestrale",
        "bill_total": "sensor.totale_bolletta_stimata",
    },
    "gas": {
        "period_label": "sensor.periodo_bolletta_gas_corrente",
        "consumption": "sensor.gas_consumo_bimestrale_stimato",
        "consumption_cost": "sensor.bolletta_gas_subtotale_consumi",
        "supply_cost": "sensor.bolletta_gas_quota_vendita",
        "network_cost": "sensor.bolletta_gas_rete_e_oneri",
        "fixed_costs": "sensor.bolletta_gas_costi_fissi",
        "fixed_fee": "sensor.bolletta_gas_commercializzazione_fissa",
        "network_fixed_fee": "sensor.bolletta_gas_rete_fissa",
        "taxable_amount": "sensor.bolletta_gas_imponibile",
        "taxes_total": "sensor.bolletta_gas_imposte_e_iva",
        "vat": "sensor.bolletta_gas_iva",
        "excise": "sensor.bolletta_gas_accise",
        "bill_total": "sensor.gas_previsione_bolletta_bimestrale",
    },
}

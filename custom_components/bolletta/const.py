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
        "fixed_fee_commercialization": ("Quota fissa commercializzazione", "€"),
        "fixed_fee_network": ("Quota fissa rete e oneri", "€"),
        "taxable_amount": ("Imponibile", "€"),
        "taxes_total": ("Imposte e IVA", "€"),
        "vat": ("IVA", "€"),
        "excise": ("Accise", "€"),
        "bill_total": ("Totale bolletta", "€"),
    },
}

# Initial bindings to the existing dashboard's "Vista" sensors. Users can replace
# any binding with a fixed value or formula in the integration options.
LEGACY_ENTITY_DEFAULTS = {
    "electricity": {
        "period_label": "sensor.bolletta_vista_periodo",
        "consumption": "sensor.bolletta_vista_totale_consumi_bimestre",
        "consumption_cost": "sensor.bolletta_vista_subtotale_quota_consumi",
        "supply_cost": "sensor.bolletta_vista_quota_vendita_energia",
        "network_cost": "sensor.bolletta_vista_quota_spesa_rete_e_oneri",
        "fixed_costs": "sensor.bolletta_vista_totale_costi_fissi",
        "fixed_fee": "sensor.bolletta_vista_quota_fissa_bimestrale",
        "power_fee": "sensor.bolletta_vista_quota_potenza_6kw_bimestrale",
        "taxable_amount": "sensor.bolletta_vista_imponibile_iva",
        "taxes_total": "sensor.bolletta_vista_totale_imposte_e_accise",
        "vat": "sensor.bolletta_vista_iva",
        "excise": "sensor.bolletta_vista_accise",
        "rai_fee": "sensor.bolletta_vista_canone_rai",
        "bill_total": "sensor.bolletta_vista_totale_bolletta",
    },
    "gas": {
        "period_label": "input_select.bolletta_gas_periodo_visualizzato",
        "consumption": "sensor.bolletta_gas_vista_consumi",
        "consumption_cost": "sensor.bolletta_gas_vista_subtotale_consumi",
        "supply_cost": "sensor.bolletta_gas_vista_vendita",
        "network_cost": "sensor.bolletta_gas_vista_rete_oneri",
        "fixed_costs": "sensor.bolletta_gas_vista_costi_fissi",
        "fixed_fee_commercialization": "sensor.bolletta_gas_vista_quota_fissa_commercializzazione",
        "fixed_fee_network": "sensor.bolletta_gas_vista_quota_fissa_rete_oneri",
        "taxable_amount": "sensor.bolletta_gas_vista_imponibile",
        "taxes_total": "sensor.bolletta_gas_vista_imposte_iva",
        "vat": "sensor.bolletta_gas_vista_iva",
        "excise": "sensor.bolletta_gas_vista_accise",
        "bill_total": "sensor.bolletta_gas_vista_totale",
    },
}

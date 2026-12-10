"""Constants for HA Bolletta."""
DOMAIN = "bolletta"
PLATFORMS = ["sensor"]
SUPPLIES = {"electricity": "Energia elettrica", "gas": "Gas"}
METRICS = {
    "electricity": {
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
        "consumption": ("Consumi", "m³"),
        "consumption_cost": ("Subtotale consumi", "€"),
        "supply_cost": ("Vendita gas", "€"),
        "network_cost": ("Rete e oneri", "€"),
        "fixed_costs": ("Costi fissi", "€"),
        "taxable_amount": ("Imponibile", "€"),
        "taxes_total": ("Imposte e IVA", "€"),
        "vat": ("IVA", "€"),
        "excise": ("Accise", "€"),
        "bill_total": ("Totale bolletta", "€"),
    },
}

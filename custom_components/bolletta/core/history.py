"""Pure helpers to build a consistent selected-period and annual history view."""
from __future__ import annotations

from math import isfinite
from typing import Any, Mapping, Sequence


def build_history_view(
    records: Sequence[Mapping[str, Any]],
    selected_period_key: str | None = None,
    *,
    count: int = 6,
    total_key: str = "bill_total",
) -> dict[str, Any]:
    """Return one selected snapshot and a chronological chart series.

    Input records may be newest-first (as returned by SnapshotStore.list).
    A missing requested period is reported as no selection; it never silently
    substitutes another period and risks mixing historical values.
    """
    if count < 1:
        raise ValueError("count must be positive")

    ordered = sorted(records, key=lambda item: str(item["period_key"]))
    selected = None
    if selected_period_key is None and ordered:
        selected = ordered[-1]
    elif selected_period_key is not None:
        selected = next(
            (item for item in ordered if item["period_key"] == selected_period_key),
            None,
        )

    chart_records = ordered[-count:]
    chart = []
    for record in chart_records:
        raw_total = record.get("values", {}).get(total_key)
        total = None
        if isinstance(raw_total, (int, float)) and not isinstance(raw_total, bool):
            candidate = float(raw_total)
            if isfinite(candidate):
                total = candidate
        chart.append({
            "period_key": record["period_key"],
            "period_label": record["period_label"],
            "total": total,
        })

    return {
        "selected": dict(selected) if selected is not None else None,
        "chart": chart,
        "available_periods": [
            {"period_key": item["period_key"], "period_label": item["period_label"]}
            for item in ordered
        ],
    }



_LEGACY_VALUE_ALIASES = {
    "consumption": ("totale_consumi_bimestrale",),
    "consumption_cost": ("subtotale_quota_consumi",),
    "supply_cost": ("quota_vendita_energia", "quota_vendita_gas"),
    "network_cost": ("quota_spesa_rete_e_oneri",),
    "fixed_costs": ("totale_costi_fissi_bolletta",),
    "fixed_fee": ("quota_fissa_bimestrale", "quota_fissa_commercializzazione"),
    "network_fixed_fee": ("quota_fissa_rete_oneri",),
    "power_fee": ("quota_potenza_6kw_bimestrale",),
    "taxable_amount": ("imponibile_iva_bolletta",),
    "taxes_total": ("totale_imposte_e_accise", "totale_imposte_e_iva"),
    "vat": ("iva_bolletta",),
    "excise": ("accise_bimestrali",),
    "rai_fee": ("canone_rai_bimestrale",),
    "bill_total": ("totale_bolletta_stimata",),
}


def normalize_history_records(records: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Expose legacy-imported and native snapshots through one metric-key contract."""
    normalized: list[dict[str, Any]] = []
    for record in records:
        item = dict(record)
        values = dict(record.get("values") or {})
        for metric, aliases in _LEGACY_VALUE_ALIASES.items():
            if metric not in values:
                for alias in aliases:
                    if alias in values:
                        values[metric] = values[alias]
                        break
        item["values"] = values
        normalized.append(item)
    return normalized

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

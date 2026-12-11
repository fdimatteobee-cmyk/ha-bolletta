"""Non-destructive importer for the legacy electricity and gas SQLite databases."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from .storage import SnapshotStore

_LEGACY_TABLES = {
    "electricity": ("bollette_storico", {
        "totale_consumi_bimestrale", "subtotale_quota_consumi", "quota_vendita_energia",
        "quota_spesa_rete_e_oneri", "totale_costi_fissi_bolletta", "quota_fissa_bimestrale",
        "quota_potenza_6kw_bimestrale", "imponibile_iva_bolletta",
        "totale_imposte_e_accise", "iva_bolletta", "accise_bimestrali",
        "canone_rai_bimestrale", "totale_bolletta_stimata",
    }),
    "gas": ("bollette_gas_storico", {
        "totale_consumi_bimestrale", "subtotale_quota_consumi", "quota_vendita_gas",
        "quota_spesa_rete_e_oneri", "totale_costi_fissi_bolletta",
        "quota_fissa_commercializzazione", "quota_fissa_rete_oneri",
        "imponibile_iva_bolletta", "totale_imposte_e_iva", "iva_bolletta",
        "accise_bimestrali", "totale_bolletta_stimata",
    }),
}
_REQUIRED = {"period_key", "period_label", "totale_bolletta_stimata"}


def import_legacy_database(database_path: str | Path, supply: str,
                           store: SnapshotStore) -> int:
    """Copy rows from a legacy DB into the new store; never modify the source DB."""
    if supply not in _LEGACY_TABLES:
        raise ValueError("supply must be electricity or gas")
    path = Path(database_path)
    if not path.is_file():
        return 0

    table, known_fields = _LEGACY_TABLES[supply]
    source_uri = path.resolve().as_uri() + "?mode=ro"
    source = sqlite3.connect(source_uri, uri=True)
    source.row_factory = sqlite3.Row
    try:
        table_exists = source.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
        ).fetchone()
        if table_exists is None:
            return 0
        columns = {row["name"] for row in source.execute(f'PRAGMA table_info("{table}")')}
        missing = sorted(_REQUIRED - columns)
        if missing:
            raise ValueError(
                f"Legacy {supply} table {table!r} is missing required columns: "
                + ", ".join(missing)
            )
        selected = sorted(known_fields.intersection(columns))
        metadata = ["period_key", "period_label", "captured_at", "source", "note", "period_start", "period_end", "period_order"]
        selected_sql = ", ".join(f'"{name}"' for name in metadata + selected if name in columns)
        order = "period_order" if "period_order" in columns else "period_key"
        rows = source.execute(
            f'SELECT {selected_sql} FROM "{table}" ORDER BY "{order}"'
        ).fetchall()
    finally:
        source.close()

    records: list[dict[str, Any]] = []
    for row in rows:
        record: dict[str, Any] = dict(row)
        values = {key: record[key] for key in selected if record.get(key) is not None}
        for metadata_key in ("period_start", "period_end", "period_order", "note"):
            if record.get(metadata_key) is not None:
                values[metadata_key] = record[metadata_key]
        records.append({
            "period_key": str(record["period_key"]),
            "period_label": str(record["period_label"]),
            "captured_at": str(record.get("captured_at") or record["period_label"]),
            "source": str(record.get("source") or "legacy_import"),
            "values": values,
        })
    return store.save_many(supply, records)

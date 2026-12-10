"""SQLite persistence for bimonthly snapshots; no tariff assumptions."""
from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any, Mapping
import math
import re

from .inputs import MAX_ABS_INPUT

_SCHEMA = """
CREATE TABLE IF NOT EXISTS snapshots (
  supply TEXT NOT NULL CHECK (supply IN ('electricity', 'gas')),
  period_key TEXT NOT NULL,
  period_label TEXT NOT NULL,
  captured_at TEXT NOT NULL,
  source TEXT NOT NULL DEFAULT 'automatic',
  payload_json TEXT NOT NULL,
  PRIMARY KEY (supply, period_key)
);
CREATE INDEX IF NOT EXISTS idx_snapshots_captured ON snapshots(supply, captured_at);
"""

_PERIOD_KEY = re.compile(r"^(\\d{4})-(01|03|05|07|09|11)$")


def _validate_snapshot_metadata(record: Mapping[str, Any]) -> None:
    """Keep period identifiers canonical so sorting and calendar navigation agree."""
    period_key = record.get("period_key")
    if not isinstance(period_key, str) or not _PERIOD_KEY.fullmatch(period_key):
        raise ValueError("period_key must use the YYYY-MM format with an odd start month")
    year = int(period_key[:4])
    if year < 1:
        raise ValueError("period_key year must be positive")
    for field in ("period_label", "captured_at"):
        value = record.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a non-empty string")
    source = record.get("source", "automatic")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("source must be a non-empty string")


def _validate_snapshot_value(value: Any, path: str = "values") -> None:
    """Reject non-JSON values and unsafe numeric magnitudes before persistence."""
    if value is None or isinstance(value, (str, bool)):
        return
    if isinstance(value, int):
        if abs(value) > MAX_ABS_INPUT:
            raise ValueError(f"{path} contains a number outside the supported range")
        return
    if isinstance(value, float):
        if not math.isfinite(value) or abs(value) > MAX_ABS_INPUT:
            raise ValueError(f"{path} contains a number outside the supported range")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            _validate_snapshot_value(item, f"{path}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(f"{path} contains a non-string key")
            _validate_snapshot_value(item, f"{path}.{key}")
        return
    raise ValueError(f"{path} contains an unsupported value type: {type(value).__name__}")


_UPSERT_SQL = """INSERT INTO snapshots VALUES (?, ?, ?, ?, ?, ?)
ON CONFLICT(supply, period_key) DO UPDATE SET
period_label=excluded.period_label, captured_at=excluded.captured_at,
source=excluded.source, payload_json=excluded.payload_json"""


class SnapshotStore:
    def __init__(self, path: str | Path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as conn:
            conn.executescript(_SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def save(self, supply: str, period_key: str, period_label: str, captured_at: str,
             payload: Mapping[str, Any], source: str = "automatic") -> None:
        self.save_many(supply, [{
            "period_key": period_key,
            "period_label": period_label,
            "captured_at": captured_at,
            "source": source,
            "values": dict(payload),
        }])

    def save_many(self, supply: str, records: list[Mapping[str, Any]]) -> int:
        """Atomically upsert multiple periods, used by the legacy migration."""
        if supply not in {"electricity", "gas"}:
            raise ValueError("supply must be electricity or gas")
        prepared = []
        for record in records:
            _validate_snapshot_metadata(record)
            values = dict(record["values"])
            _validate_snapshot_value(values)
            prepared.append((
                supply,
                str(record["period_key"]),
                str(record["period_label"]),
                str(record["captured_at"]),
                str(record.get("source", "automatic")),
                json.dumps(values, ensure_ascii=False, allow_nan=False),
            ))
        if not prepared:
            return 0
        with closing(self._connect()) as conn:
            with conn:
                conn.executemany(_UPSERT_SQL, prepared)
        return len(prepared)

    def get(self, supply: str, period_key: str) -> dict[str, Any] | None:
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT * FROM snapshots WHERE supply=? AND period_key=?",
                (supply, period_key),
            ).fetchone()
        if row is None:
            return None
        return {
            "supply": row["supply"],
            "period_key": row["period_key"],
            "period_label": row["period_label"],
            "captured_at": row["captured_at"],
            "source": row["source"],
            "values": json.loads(row["payload_json"]),
        }

    def list(self, supply: str, limit: int = 6) -> list[dict[str, Any]]:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                "SELECT * FROM snapshots WHERE supply=? ORDER BY period_key DESC LIMIT ?",
                (supply, limit),
            ).fetchall()
        return [{
            "supply": row["supply"],
            "period_key": row["period_key"],
            "period_label": row["period_label"],
            "captured_at": row["captured_at"],
            "source": row["source"],
            "values": json.loads(row["payload_json"]),
        } for row in rows]

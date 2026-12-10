"""SQLite persistence for bimonthly snapshots; no tariff assumptions."""
from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any, Mapping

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
        if supply not in {"electricity", "gas"}:
            raise ValueError("supply must be electricity or gas")
        with closing(self._connect()) as conn:
            with conn:
                conn.execute("""INSERT INTO snapshots VALUES (?, ?, ?, ?, ?, ?)
                  ON CONFLICT(supply, period_key) DO UPDATE SET
                  period_label=excluded.period_label, captured_at=excluded.captured_at,
                  source=excluded.source, payload_json=excluded.payload_json""",
                  (supply, period_key, period_label, captured_at, source,
                   json.dumps(dict(payload), ensure_ascii=False, allow_nan=False)))

    def get(self, supply: str, period_key: str) -> dict[str, Any] | None:
        with closing(self._connect()) as conn:
            row = conn.execute("SELECT * FROM snapshots WHERE supply=? AND period_key=?",
                               (supply, period_key)).fetchone()
        if row is None:
            return None
        return {"supply": row["supply"], "period_key": row["period_key"],
                "period_label": row["period_label"], "captured_at": row["captured_at"],
                "source": row["source"], "values": json.loads(row["payload_json"])}

    def list(self, supply: str, limit: int = 6) -> list[dict[str, Any]]:
        with closing(self._connect()) as conn:
            rows = conn.execute("SELECT * FROM snapshots WHERE supply=? ORDER BY period_key DESC LIMIT ?",
                                (supply, limit)).fetchall()
        return [{"supply": row["supply"], "period_key": row["period_key"],
                 "period_label": row["period_label"], "captured_at": row["captured_at"],
                 "source": row["source"], "values": json.loads(row["payload_json"])} for row in rows]

import tempfile
import unittest
from datetime import date
from pathlib import Path

from custom_components.bolletta.core.formula import FormulaError, evaluate_formula
from custom_components.bolletta.core.inputs import InputSpec, resolve_input
from custom_components.bolletta.core.periods import BillingPeriod, recent_periods
from custom_components.bolletta.core.storage import SnapshotStore


class FormulaTests(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(evaluate_formula("round(kwh * price + fixed, 2)",
                                          {"kwh": 100, "price": .25, "fixed": 12}), 37.0)

    def test_blocks_code_execution(self):
        with self.assertRaises(FormulaError):
            evaluate_formula("__import__('os').system('whoami')", {})

    def test_unknown_variable(self):
        with self.assertRaises(FormulaError):
            evaluate_formula("consumption * price", {"consumption": 2})


class InputTests(unittest.TestCase):
    def test_fixed_override(self):
        spec = InputSpec.from_mapping({"mode": "fixed", "value": "0.19"})
        self.assertEqual(resolve_input(spec, {}), .19)

    def test_entity_value(self):
        spec = InputSpec.from_mapping({"mode": "entity", "entity_id": "sensor.kwh"})
        self.assertEqual(resolve_input(spec, {"sensor.kwh": "123.4"}), 123.4)

    def test_formula_input(self):
        spec = InputSpec.from_mapping({"mode": "formula", "formula": "units * unit_price"})
        self.assertEqual(resolve_input(spec, {}, {"units": 10, "unit_price": .2}), 2)


class PeriodTests(unittest.TestCase):
    def test_current_period(self):
        self.assertEqual(BillingPeriod.containing(date(2026, 12, 10)).key, "2026-11")
        self.assertEqual(BillingPeriod.containing(date(2026, 12, 10)).label, "NOVEMBRE-DICEMBRE 2026")

    def test_six_periods_cross_year(self):
        periods = recent_periods(date(2026, 2, 10), 6)
        self.assertEqual([p.key for p in periods], ["2025-03", "2025-05", "2025-07", "2025-09", "2025-11", "2026-01"])


class StorageTests(unittest.TestCase):
    def test_snapshot_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SnapshotStore(Path(tmp) / "history.db")
            store.save("gas", "2026-09", "SETTEMBRE-OTTOBRE 2026", "2026-10-31T23:55:00",
                       {"total": 48.8, "smc": 6}, source="import")
            result = store.get("gas", "2026-09")
            self.assertEqual(result["values"]["total"], 48.8)
            self.assertEqual(result["source"], "import")

    def test_snapshot_updates_same_period(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SnapshotStore(Path(tmp) / "nested" / "history.db")
            store.save("electricity", "2026-11", "NOVEMBRE-DICEMBRE 2026",
                       "2026-12-01T00:00:00", {"bill_total": 100}, source="automatic")
            store.save("electricity", "2026-11", "NOVEMBRE-DICEMBRE 2026",
                       "2026-12-02T00:00:00", {"bill_total": 101}, source="manual")
            history = store.list("electricity")
            self.assertEqual(len(history), 1)
            self.assertEqual(history[0]["values"]["bill_total"], 101)
            self.assertEqual(history[0]["source"], "manual")

    def test_rejects_non_finite_json_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SnapshotStore(Path(tmp) / "history.db")
            with self.assertRaises(ValueError):
                store.save("gas", "2026-11", "NOV-DIC 2026", "2026-12-01",
                           {"bill_total": float("nan")})


if __name__ == "__main__":
    unittest.main()

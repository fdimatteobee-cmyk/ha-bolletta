import tempfile
from contextlib import closing
import unittest
from datetime import date
from pathlib import Path

from custom_components.bolletta.core.history import build_history_view, normalize_history_records
from custom_components.bolletta.core.formula import FormulaError, evaluate_formula
from custom_components.bolletta.core.inputs import InputSpec, resolve_input
from custom_components.bolletta.core.migration import import_legacy_database
from custom_components.bolletta.core.periods import BillingPeriod, recent_periods
from custom_components.bolletta.core.storage import SnapshotStore
from custom_components.bolletta.const import LEGACY_ENTITY_DEFAULTS, METRICS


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

    def test_rejects_non_finite_literals_and_variables(self):
        for expression, variables in [
            ("1e309", {}),
            ("amount", {"amount": float("inf")}),
            ("amount", {"amount": float("nan")}),
        ]:
            with self.subTest(expression=expression, variables=variables):
                with self.assertRaises(FormulaError):
                    evaluate_formula(expression, variables)

    def test_rejects_overflowing_formula_results(self):
        for expression in ("10 ** 12 * 10 ** 12", "1e100", "abs(1e100)"):
            with self.subTest(expression=expression):
                with self.assertRaises(FormulaError):
                    evaluate_formula(expression, {})

    def test_rejects_complex_and_unrepresentable_formula_results(self):
        for expression in ("(-1) ** 0.5", "10 ** 400"):
            with self.subTest(expression=expression):
                with self.assertRaises(FormulaError):
                    evaluate_formula(expression, {})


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

    def test_rejects_out_of_range_fixed_and_entity_values(self):
        with self.assertRaises(ValueError):
            InputSpec.from_mapping({"mode": "fixed", "value": 1e16})
        spec = InputSpec(mode="entity", entity_id="sensor.kwh")
        with self.assertRaises(ValueError):
            resolve_input(spec, {"sensor.kwh": "1e16"})

    def test_rejects_non_finite_fixed_and_entity_values(self):
        with self.assertRaises(ValueError):
            InputSpec.from_mapping({"mode": "fixed", "value": float("inf")})
        spec = InputSpec.from_mapping({"mode": "entity", "entity_id": "sensor.kwh"})
        for value in ("nan", "inf", "-inf"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    resolve_input(spec, {"sensor.kwh": value})


class PeriodTests(unittest.TestCase):
    def test_current_period(self):
        self.assertEqual(BillingPeriod.containing(date(2026, 12, 10)).key, "2026-11")
        self.assertEqual(BillingPeriod.containing(date(2026, 12, 10)).label, "NOVEMBRE-DICEMBRE 2026")

    def test_six_periods_cross_year(self):
        periods = recent_periods(date(2026, 2, 10), 6)
        self.assertEqual([p.key for p in periods], ["2025-03", "2025-05", "2025-07", "2025-09", "2025-11", "2026-01"])


    def test_every_month_maps_to_expected_bimonth(self):
        expected = {
            1: "2026-01", 2: "2026-01", 3: "2026-03", 4: "2026-03",
            5: "2026-05", 6: "2026-05", 7: "2026-07", 8: "2026-07",
            9: "2026-09", 10: "2026-09", 11: "2026-11", 12: "2026-11",
        }
        for month, key in expected.items():
            with self.subTest(month=month):
                self.assertEqual(BillingPeriod.containing(date(2026, month, 1)).key, key)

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

    def test_rejects_out_of_range_snapshot_values_atomically(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SnapshotStore(Path(tmp) / "history.db")
            with self.assertRaises(ValueError):
                store.save_many("gas", [
                    {"period_key": "2026-09", "period_label": "SET-OTT 2026",
                     "captured_at": "2026-10-31", "values": {"bill_total": 48.8}},
                    {"period_key": "2026-11", "period_label": "NOV-DIC 2026",
                     "captured_at": "2026-12-31", "values": {"bill_total": 1e16}},
                ])
            self.assertEqual(store.list("gas"), [])

    def test_rejects_unsupported_snapshot_values_atomically(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SnapshotStore(Path(tmp) / "history.db")
            with self.assertRaises(ValueError):
                store.save("gas", "2026-09", "SET-OTT 2026", "2026-10-31",
                           {"bill_total": object()})
            self.assertEqual(store.list("gas"), [])

    def test_rejects_noncanonical_period_metadata_atomically(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SnapshotStore(Path(tmp) / "history.db")
            invalid_records = [
                {"period_key": "2026-02", "period_label": "FEBBRAIO", "captured_at": "2026-02-28",
                 "values": {"bill_total": 10}},
                {"period_key": "2026-13", "period_label": "INVALIDO", "captured_at": "2026-12-31",
                 "values": {"bill_total": 10}},
                {"period_key": "2026-09", "period_label": " ", "captured_at": "2026-10-31",
                 "values": {"bill_total": 10}},
            ]
            for record in invalid_records:
                with self.subTest(record=record), self.assertRaises(ValueError):
                    store.save_many("gas", [record])
            self.assertEqual(store.list("gas"), [])

    def test_rejects_non_finite_json_values_atomically(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SnapshotStore(Path(tmp) / "history.db")
            with self.assertRaises(ValueError):
                store.save_many("gas", [
                    {"period_key": "2026-09", "period_label": "SET-OTT 2026",
                     "captured_at": "2026-10-31", "values": {"bill_total": 48.8}},
                    {"period_key": "2026-11", "period_label": "NOV-DIC 2026",
                     "captured_at": "2026-12-31", "values": {"bill_total": float("nan")}},
                ])
            self.assertEqual(store.list("gas"), [])

    def test_imports_legacy_database_read_only(self):
        import sqlite3

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = root / "bollette.db"
            with closing(sqlite3.connect(legacy)) as conn, conn:
                conn.execute("""
                    CREATE TABLE bollette_storico (
                        period_key TEXT PRIMARY KEY, period_label TEXT,
                        period_order INTEGER, captured_at TEXT, source TEXT,
                        period_start TEXT, period_end TEXT,
                        totale_consumi_bimestrale REAL, subtotale_quota_consumi REAL,
                        quota_vendita_energia REAL, quota_spesa_rete_e_oneri REAL,
                        totale_costi_fissi_bolletta REAL, quota_fissa_bimestrale REAL,
                        quota_potenza_6kw_bimestrale REAL, imponibile_iva_bolletta REAL,
                        totale_imposte_e_accise REAL, iva_bolletta REAL,
                        accise_bimestrali REAL, canone_rai_bimestrale REAL,
                        totale_bolletta_stimata REAL, note TEXT
                    )
                """)
                conn.execute("""
                    INSERT INTO bollette_storico VALUES
                    ('2026-01', 'GENNAIO-FEBBRAIO 2026', 202601,
                     '2026-02-28T23:55:00', 'import', '2026-01-01', '2026-02-28',
                     409.60, 77.18, 58.74, 18.44, 51.77, 28.05, 23.72,
                     128.95, 22.19, 12.89, 9.30, 18.00, 169.14,
                     'Import manuale da energia acquistata')
                """)
            store = SnapshotStore(root / "new" / "history.db")
            imported = import_legacy_database(legacy, "electricity", store)
            self.assertEqual(imported, 1)
            record = store.get("electricity", "2026-01")
            self.assertEqual(record["values"]["totale_bolletta_stimata"], 169.14)
            self.assertEqual(record["source"], "import")

            normalized = normalize_history_records([record])[0]["values"]
            expected = {
                "consumption": 409.60, "consumption_cost": 77.18,
                "supply_cost": 58.74, "network_cost": 18.44,
                "fixed_costs": 51.77, "fixed_fee": 28.05,
                "power_fee": 23.72, "taxable_amount": 128.95,
                "taxes_total": 22.19, "vat": 12.89, "excise": 9.30,
                "rai_fee": 18.00, "bill_total": 169.14,
            }
            for metric, value in expected.items():
                with self.subTest(metric=metric):
                    self.assertEqual(normalized[metric], value)

            with closing(sqlite3.connect(legacy)) as conn, conn:
                self.assertEqual(
                    conn.execute("SELECT COUNT(*) FROM bollette_storico").fetchone()[0],
                    1,
                )


    def test_legacy_import_reports_incomplete_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = root / "legacy database.sqlite"
            with closing(__import__("sqlite3").connect(legacy)) as conn, conn:
                conn.execute("CREATE TABLE bollette_gas_storico (period_key TEXT, total REAL)")
                conn.execute("INSERT INTO bollette_gas_storico VALUES ('2026-09', 10)")
            store = SnapshotStore(root / "history.db")
            with self.assertRaisesRegex(ValueError, "missing required columns: period_label, totale_bolletta_stimata"):
                import_legacy_database(legacy, "gas", store)
            self.assertEqual(store.list("gas"), [])

    def test_legacy_import_requires_bill_total_column(self):
        import sqlite3

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = root / "legacy.sqlite"
            with closing(sqlite3.connect(legacy)) as conn, conn:
                conn.execute("""
                    CREATE TABLE bollette_gas_storico (
                        period_key TEXT, period_label TEXT, total REAL
                    )
                """)
                conn.execute("""
                    INSERT INTO bollette_gas_storico VALUES
                    ('2026-09', 'SETTEMBRE-OTTOBRE 2026', 48.8)
                """)
            store = SnapshotStore(root / "history.db")

            with self.assertRaisesRegex(ValueError, "totale_bolletta_stimata"):
                import_legacy_database(legacy, "gas", store)

            self.assertEqual(store.list("gas"), [])


    def test_imports_legacy_gas_database(self):
        import sqlite3

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = root / "bollette_gas.db"
            with closing(sqlite3.connect(legacy)) as conn, conn:
                conn.execute("""
                    CREATE TABLE bollette_gas_storico (
                        period_key TEXT PRIMARY KEY, period_label TEXT,
                        period_order INTEGER, captured_at TEXT, source TEXT,
                        period_start TEXT, period_end TEXT,
                        totale_consumi_bimestrale REAL, subtotale_quota_consumi REAL,
                        quota_vendita_gas REAL, quota_spesa_rete_e_oneri REAL,
                        totale_costi_fissi_bolletta REAL,
                        quota_fissa_commercializzazione REAL, quota_fissa_rete_oneri REAL,
                        imponibile_iva_bolletta REAL, totale_imposte_e_iva REAL,
                        iva_bolletta REAL, accise_bimestrali REAL,
                        totale_bolletta_stimata REAL, note TEXT
                    )
                """)
                conn.execute("""
                    INSERT INTO bollette_gas_storico VALUES
                    ('2026-09', 'SETTEMBRE-OTTOBRE 2026', 202609,
                     '2026-10-31T23:55:00', 'import', '2026-09-01', '2026-10-31',
                     6, 3.94, 2.84, 1.10, 36.10, 24.00, 12.10,
                     40.43, 8.76, 8.37, 0.39, 48.80, 'Import reale')
                """)
            store = SnapshotStore(root / "history.db")
            imported = import_legacy_database(legacy, "gas", store)
            self.assertEqual(imported, 1)
            record = store.get("gas", "2026-09")
            self.assertEqual(record["values"]["quota_vendita_gas"], 2.84)
            self.assertEqual(record["values"]["subtotale_quota_consumi"], 3.94)
            self.assertEqual(record["values"]["quota_spesa_rete_e_oneri"], 1.10)
            self.assertEqual(record["values"]["totale_costi_fissi_bolletta"], 36.10)
            self.assertEqual(record["values"]["quota_fissa_commercializzazione"], 24.00)
            self.assertEqual(record["values"]["quota_fissa_rete_oneri"], 12.10)
            self.assertEqual(record["values"]["imponibile_iva_bolletta"], 40.43)
            self.assertEqual(record["values"]["totale_imposte_e_iva"], 8.76)
            self.assertEqual(record["values"]["iva_bolletta"], 8.37)
            self.assertEqual(record["values"]["accise_bimestrali"], 0.39)
            self.assertEqual(record["values"]["totale_bolletta_stimata"], 48.80)
            self.assertEqual(record["values"]["note"], "Import reale")
            self.assertEqual(record["values"]["period_order"], 202609)
            self.assertEqual(record["values"]["period_start"], "2026-09-01")
            self.assertEqual(record["values"]["period_end"], "2026-10-31")

            normalized = normalize_history_records([record])[0]["values"]
            expected = {
                "consumption": 6, "consumption_cost": 3.94,
                "supply_cost": 2.84, "network_cost": 1.10,
                "fixed_costs": 36.10, "fixed_fee": 24.00,
                "network_fixed_fee": 12.10, "taxable_amount": 40.43,
                "taxes_total": 8.76, "vat": 8.37, "excise": 0.39,
                "bill_total": 48.80,
            }
            for metric, value in expected.items():
                with self.subTest(metric=metric):
                    self.assertEqual(normalized[metric], value)


    def test_legacy_import_is_atomic_and_leaves_source_bytes_unchanged(self):
        import hashlib
        import sqlite3

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = root / "legacy database.sqlite"
            with closing(sqlite3.connect(legacy)) as conn, conn:
                conn.execute("""
                    CREATE TABLE bollette_gas_storico (
                        period_key TEXT PRIMARY KEY, period_label TEXT NOT NULL,
                        period_order INTEGER, captured_at TEXT, source TEXT,
                        totale_consumi_bimestrale REAL, totale_bolletta_stimata REAL
                    )
                """)
                conn.executemany(
                    "INSERT INTO bollette_gas_storico VALUES (?, ?, ?, ?, ?, ?, ?)",
                    [
                        ("2026-09", "SETTEMBRE-OTTOBRE 2026", 202609,
                         "2026-10-31T23:55:00", "legacy", 6.0, 48.8),
                        ("2026-10", "PERIODO NON CANONICO", 202610,
                         "2026-12-01T00:00:00", "legacy", 7.0, 50.0),
                    ],
                )

            original_digest = hashlib.sha256(legacy.read_bytes()).hexdigest()
            store = SnapshotStore(root / "new" / "history.db")

            with self.assertRaises(ValueError):
                import_legacy_database(legacy, "gas", store)

            self.assertEqual(store.list("gas"), [])
            self.assertEqual(
                hashlib.sha256(legacy.read_bytes()).hexdigest(),
                original_digest,
            )

    def test_legacy_import_upserts_duplicate_periods_without_duplicate_rows(self):
        import sqlite3

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = root / "bollette.db"
            with closing(sqlite3.connect(legacy)) as conn, conn:
                conn.execute("""
                    CREATE TABLE bollette_storico (
                        period_key TEXT PRIMARY KEY, period_label TEXT NOT NULL,
                        period_order INTEGER, captured_at TEXT, source TEXT,
                        totale_bolletta_stimata REAL
                    )
                """)
                conn.execute("""
                    INSERT INTO bollette_storico VALUES
                    ('2026-11', 'NOVEMBRE-DICEMBRE 2026', 202611,
                     '2026-12-31T23:55:00', 'legacy', 120.5)
                """)
            store = SnapshotStore(root / "history.db")

            self.assertEqual(import_legacy_database(legacy, "electricity", store), 1)
            self.assertEqual(import_legacy_database(legacy, "electricity", store), 1)
            records = store.list("electricity")

            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]["values"]["totale_bolletta_stimata"], 120.5)


class MetricContractTests(unittest.TestCase):
    def test_every_metric_has_a_legacy_entity_binding(self):
        for supply, metrics in METRICS.items():
            with self.subTest(supply=supply):
                self.assertEqual(set(metrics), set(LEGACY_ENTITY_DEFAULTS[supply]))
                self.assertTrue(all(
                    entity_id.startswith("sensor.")
                    for entity_id in LEGACY_ENTITY_DEFAULTS[supply].values()
                ))

    def test_gas_fixed_fee_metrics_match_legacy_live_entities(self):
        self.assertIn("fixed_fee", METRICS["gas"])
        self.assertIn("network_fixed_fee", METRICS["gas"])
        self.assertEqual(
            LEGACY_ENTITY_DEFAULTS["gas"]["fixed_fee"],
            "sensor.bolletta_gas_commercializzazione_fissa",
        )
        self.assertEqual(
            LEGACY_ENTITY_DEFAULTS["gas"]["network_fixed_fee"],
            "sensor.bolletta_gas_rete_fissa",
        )


class HistoryViewTests(unittest.TestCase):
    def _record(self, key, total):
        return {
            "period_key": key,
            "period_label": f"Periodo {key}",
            "captured_at": f"{key}-28T23:59:00",
            "source": "automatic",
            "values": {"bill_total": total, "consumption": 10},
        }

    def test_builds_chronological_chart_from_newest_first_records(self):
        records = [self._record("2026-05", 30), self._record("2026-03", 20),
                   self._record("2026-01", 10)]
        view = build_history_view(records, count=2)
        self.assertEqual([item["period_key"] for item in view["chart"]],
                         ["2026-03", "2026-05"])
        self.assertEqual(view["selected"]["period_key"], "2026-05")
        self.assertEqual([item["total"] for item in view["chart"]], [20.0, 30.0])

    def test_selects_exact_period_without_fallback(self):
        records = [self._record("2026-01", 10), self._record("2026-03", 20)]
        view = build_history_view(records, "2026-01")
        self.assertEqual(view["selected"]["period_key"], "2026-01")
        missing = build_history_view(records, "2025-11")
        self.assertIsNone(missing["selected"])

    def test_invalid_totals_are_null_in_chart(self):
        records = [self._record("2026-01", float("nan")),
                   self._record("2026-03", "not-a-number")]
        view = build_history_view(records)
        self.assertEqual([item["total"] for item in view["chart"]], [None, None])

    def test_rejects_non_positive_chart_count(self):
        with self.assertRaises(ValueError):
            build_history_view([], count=0)

    def test_normalizes_legacy_import_fields_for_card_contract(self):
        records = [{
            "period_key": "2026-09",
            "period_label": "SETTEMBRE-OTTOBRE 2026",
            "values": {
                "totale_consumi_bimestrale": 6,
                "quota_vendita_gas": 2.84,
                "quota_fissa_commercializzazione": 24.00,
                "quota_fissa_rete_oneri": 12.10,
                "totale_imposte_e_iva": 4.12,
                "totale_bolletta_stimata": 48.80,
            },
        }]
        normalized = normalize_history_records(records)[0]
        self.assertEqual(normalized["values"]["consumption"], 6)
        self.assertEqual(normalized["values"]["supply_cost"], 2.84)
        self.assertEqual(normalized["values"]["fixed_fee"], 24.00)
        self.assertEqual(normalized["values"]["network_fixed_fee"], 12.10)
        self.assertEqual(normalized["values"]["taxes_total"], 4.12)
        self.assertEqual(normalized["values"]["bill_total"], 48.80)
        self.assertEqual(records[0]["values"]["totale_bolletta_stimata"], 48.80)


if __name__ == "__main__":
    unittest.main()

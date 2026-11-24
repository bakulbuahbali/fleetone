"""Run with Python, without Odoo; exercises the actual pure policy/adapters."""

import importlib.util
import json
from pathlib import Path
import sys
import types
import unittest
from datetime import date, datetime, timedelta

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "fleetone_bridge_policy_tests"
if PACKAGE not in sys.modules:
    package = types.ModuleType(PACKAGE)
    package.__path__ = [str(ROOT)]
    sys.modules[PACKAGE] = package
from fleetone_bridge_policy_tests.services.policy import (
    Decision,
    date_decision,
    stale_decision,
    predicate,
    fingerprint,
)
from fleetone_bridge_policy_tests.adapters.evaluator import evaluate


class Record:
    def __init__(self, **values):
        self._fields = dict.fromkeys(values)
        self.__dict__.update(values)

    def __getitem__(self, name):
        return getattr(self, name)


SETTINGS = {
    "timezone": "Asia/Makassar",
    "lead_days": 30,
    "soon_days": 7,
    "sla_hours": 2,
    "distance_margin": 2000,
    "hours_margin": 50,
    "tread_margin": 1,
    "age_days": 1825,
    "variance_percent": 20,
}
RULES = {
    row["code"]: row
    for row in json.loads((ROOT / "data/reminder_catalogue.json").read_text())
}
NOW = datetime(2026, 11, 1, 0, 0)


def run_rule(code, record, settings=None, now=NOW):
    return evaluate(record, RULES[code]["spec"], settings or SETTINGS, now)


class PolicyTests(unittest.TestCase):
    def test_01_catalogue_complete(self):
        self.assertEqual(len(RULES), 125)
        for n in range(1, 117):
            self.assertIn("FO-RMD-%03d" % n, RULES)

    def test_02_four_real_source_gaps_explicit(self):
        self.assertEqual(
            [n for n, r in RULES.items() if r["spec"]["kind"] == "source_gap"],
            ["FO-RMD-110", "FO-RMD-113", "FO-RMD-115", "FO-RMD-116"],
        )

    def test_03_date_before_window(self):
        self.assertEqual(
            date_decision(date(2027, 1, 1), NOW, 30, 7, "Asia/Makassar").level, 0
        )

    def test_04_date_upcoming(self):
        self.assertEqual(
            date_decision(date(2026, 11, 20), NOW, 30, 7, "Asia/Makassar").level, 1
        )

    def test_05_date_due_soon(self):
        self.assertEqual(
            date_decision(date(2026, 11, 5), NOW, 30, 7, "Asia/Makassar").level, 2
        )

    def test_06_date_due_day_is_not_overdue_at_noon(self):
        self.assertEqual(
            date_decision(
                date(2026, 11, 1), NOW + timedelta(hours=4), 30, 7, "Asia/Makassar"
            ).level,
            3,
        )

    def test_07_date_overdue_next_local_day(self):
        self.assertEqual(
            date_decision(date(2026, 10, 31), NOW, 30, 7, "Asia/Makassar").level, 4
        )

    def test_08_datetime_overdue_immediately(self):
        self.assertEqual(
            date_decision(
                NOW - timedelta(minutes=1), NOW, 30, 7, "Asia/Makassar"
            ).level,
            4,
        )

    def test_09_timezone_eight_am(self):
        self.assertEqual(
            date_decision(date(2026, 11, 1), NOW, 30, 7, "Asia/Makassar").due, NOW
        )

    def test_10_stale_window_not_reached(self):
        self.assertEqual(stale_decision(NOW, NOW, 2, "Asia/Makassar").level, 0)

    def test_11_stale_window_reached(self):
        self.assertEqual(
            stale_decision(NOW - timedelta(hours=3), NOW, 2, "Asia/Makassar").level, 4
        )

    def test_12_predicate_nested(self):
        row = Record(state="active", paid=False)
        self.assertTrue(
            predicate(
                row,
                {
                    "all": [
                        {"field": "state", "op": "=", "value": "active"},
                        {"field": "paid", "op": "truth", "value": False},
                    ]
                },
                SETTINGS,
            )
        )

    def test_13_field_comparison(self):
        self.assertTrue(
            predicate(
                Record(quantity=5, minimum=10),
                {"field": "quantity", "op": "<", "value": {"field": "minimum"}},
                SETTINGS,
            )
        )

    def test_14_unknown_operator_rejected(self):
        with self.assertRaises(ValueError):
            predicate(
                Record(value=1),
                {"field": "value", "op": "exec", "value": "danger"},
                SETTINGS,
            )

    def test_15_nonfinite_source_rejected(self):
        with self.assertRaises(ValueError):
            predicate(
                Record(value=float("nan")),
                {"field": "value", "op": ">", "value": 0},
                SETTINGS,
            )

    def test_16_fingerprint_stable_and_sensitive_to_cycle(self):
        self.assertEqual(fingerprint([NOW, 10000]), fingerprint([NOW, 10000]))
        self.assertNotEqual(fingerprint([NOW, 10000]), fingerprint([NOW, 20000]))

    def test_17_paid_premium_clears(self):
        self.assertEqual(
            run_rule("FO-RMD-073", Record(paid=True, due_date=date(2026, 10, 1))).level,
            0,
        )

    def test_18_unpaid_premium_alerts(self):
        self.assertEqual(
            run_rule(
                "FO-RMD-073", Record(paid=False, due_date=date(2026, 10, 1))
            ).level,
            4,
        )

    def test_19_archived_source_clears(self):
        self.assertEqual(
            run_rule(
                "FO-RMD-073",
                Record(active=False, paid=False, due_date=date(2026, 10, 1)),
            ).level,
            0,
        )

    def test_20_fluid_owner_status_whichever_first(self):
        row = Record(
            status="due",
            service_point="Engine Oil",
            remaining_km=0,
            remaining_hours=0,
            last_replacement_id=False,
            next_due_date=date(2027, 4, 14),
            next_due_km=135587,
            next_due_hours=0,
            current_vehicle_id=False,
        )
        self.assertEqual(run_rule("FO-RMD-013", row).level, 3)

    def test_21_fluid_unknown_baseline_does_not_false_resolve(self):
        row = Record(
            status="no_baseline",
            last_replacement_id=False,
            next_due_date=False,
            next_due_km=0,
            next_due_hours=0,
            current_vehicle_id=False,
        )
        with self.assertRaises(ValueError):
            run_rule("FO-RMD-013", row)

    def test_22_pm_owner_status_uses_owner_units(self):
        row = Record(
            state="active",
            due_status="overdue",
            current_miles=101,
            current_hours=0,
            service_distance_uom="miles",
            next_due_date=False,
            next_due_miles=100,
            next_due_hours=0,
            next_due_fuel=0,
            next_due_other=0,
            vehicle_id=False,
        )
        self.assertEqual(run_rule("FO-RMD-029", row).level, 4)

    def test_23_tread_below_minimum(self):
        self.assertEqual(
            run_rule(
                "FO-RMD-045",
                Record(
                    state="mounted",
                    current_tread_depth=3,
                    minimum_tread_depth=4,
                    vehicle_id=False,
                ),
            ).level,
            4,
        )

    def test_24_tread_normal(self):
        self.assertEqual(
            run_rule(
                "FO-RMD-045",
                Record(
                    state="mounted",
                    current_tread_depth=12,
                    minimum_tread_depth=4,
                    vehicle_id=False,
                ),
            ).level,
            0,
        )

    def test_25_tire_scrapped_no_operational_alert(self):
        self.assertEqual(
            run_rule(
                "FO-RMD-045",
                Record(
                    state="scrapped",
                    current_tread_depth=0,
                    minimum_tread_depth=4,
                    vehicle_id=False,
                ),
            ).level,
            0,
        )

    def test_26_critical_finding_stays_active_when_deferred(self):
        result = run_rule(
            "FO-RMD-118",
            Record(di_finding=True, di_critical=True, di_status="deferred"),
        )
        self.assertEqual(result.level, 4)

    def test_27_verified_finding_clears(self):
        self.assertEqual(
            run_rule(
                "FO-RMD-118",
                Record(di_finding=True, di_critical=True, di_status="verified"),
            ).level,
            0,
        )

    def test_28_generic_tickler_excludes_di_duplicates(self):
        self.assertEqual(run_rule("FO-RMD-058", Record(di_finding=True)).level, 0)

    def test_29_completed_inspection_obligation_clears(self):
        self.assertEqual(
            run_rule(
                "FO-RMD-117", Record(state="done", due_at=NOW - timedelta(hours=3))
            ).level,
            0,
        )

    def test_30_pending_obligation_overdue(self):
        self.assertEqual(
            run_rule(
                "FO-RMD-117", Record(state="pending", due_at=NOW - timedelta(hours=3))
            ).level,
            4,
        )

    def test_31_sold_vehicle_suppresses_pm(self):
        self.assertEqual(
            run_rule(
                "FO-RMD-029",
                Record(vehicle_id=Record(fleetone_vehicle_lifecycle_state="sold")),
            ).level,
            0,
        )

    def test_32_fine_is_not_suppressed_by_vehicle_sale(self):
        self.assertEqual(
            run_rule(
                "FO-RMD-078",
                Record(balance_amount=1000, fine_due_date=date(2026, 10, 1)),
            ).level,
            4,
        )

    def test_33_cost_variance(self):
        self.assertEqual(
            run_rule("FO-RMD-086", Record(unit_cost=130, average_cost=100)).level, 3
        )

    def test_34_zero_cost_baseline_not_invented(self):
        self.assertEqual(
            run_rule("FO-RMD-086", Record(unit_cost=130, average_cost=0)).level, 0
        )

    def test_35_inactive_native_rule_not_monitored(self):
        self.assertEqual(run_rule("FO-RMD-109", Record(active=False)).level, 0)

    def test_36_native_condition_rule_does_not_self_evaluate(self):
        self.assertEqual(
            run_rule("FO-RMD-109", Record(active=True, trigger_type="condition")).level,
            0,
        )

    def test_37_vehicle_warranty_uses_native_odometer_unit(self):
        row = Record(
            fleetone_vehicle_lifecycle_state="active",
            odometer=100,
            odometer_unit="miles",
            fleetone_hour_meter=0,
            fleetone_standard_warranty_end=False,
            fleetone_extended_warranty_end=False,
            fleetone_standard_warranty_odometer_limit=110,
            fleetone_extended_warranty_odometer_limit=0,
            fleetone_standard_warranty_hour_limit=0,
            fleetone_extended_warranty_hour_limit=0,
        )
        settings = {**SETTINGS, "distance_margin": 20}
        self.assertEqual(run_rule("FO-RMD-044", row, settings).level, 2)

    def test_38_source_gap_never_fake_success(self):
        with self.assertRaises(ValueError):
            run_rule("FO-RMD-110", Record())

    def test_39_failed_rule_configurations_are_json_data_not_code(self):
        for rule in RULES.values():
            self.assertIsInstance(rule["spec"], dict)

    def test_40_medical_private_result_not_copied(self):
        result = run_rule(
            "FO-RMD-003", Record(result_state="unfit", expiry_date=date(2027, 1, 1))
        )
        self.assertNotIn("unfit", result.summary)

    def test_41_primary_expiry_does_not_double_count_renewal_notice(self):
        row = Record(
            state="active",
            expiry_date=date(2026, 11, 30),
            renewal_due_date=date(2026, 10, 31),
        )
        self.assertEqual(
            run_rule("FO-RMD-001", row, {**SETTINGS, "date_basis": "primary"}).level, 1
        )

    def test_42_earliest_action_deadline_is_explicit_choice(self):
        row = Record(
            state="active",
            expiry_date=date(2026, 11, 30),
            renewal_due_date=date(2026, 10, 31),
        )
        self.assertEqual(
            run_rule("FO-RMD-001", row, {**SETTINGS, "date_basis": "earliest"}).level, 4
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

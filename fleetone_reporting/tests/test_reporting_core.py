
# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo.exceptions import AccessError, ValidationError

from .common import ReportingCase
from ..models.common import REPORT_TYPE_CODES


class TestReportingCore(ReportingCase):
    def test_01_catalog_has_all_fixed_report_types(self):
        self.assertEqual(set(self.Report.search([("company_id", "=", False)]).mapped("code")), REPORT_TYPE_CODES)

    def test_02_catalog_fixed_type_count(self):
        self.assertEqual(len(REPORT_TYPE_CODES), 33)

    def test_03_seed_catalog_entries_are_active(self):
        self.assertFalse(self.Report.search([("company_id", "=", False), ("state", "!=", "active")], limit=1))

    def test_04_report_state_contract(self):
        self.assertEqual(set(dict(self.Report._fields["state"].selection)), {"draft", "active", "retired"})

    def test_05_run_state_contract(self):
        self.assertEqual(set(dict(self.Run._fields["state"].selection)), {"draft", "running", "done", "failed", "cancelled"})

    def test_06_run_report_type_is_related(self):
        self.assertEqual(self.Run._fields["report_type"].related, "report_id.code")

    def test_07_run_name_uses_sequence(self):
        run = self.make_run()
        self.assertNotEqual(run.name, "New")

    def test_08_run_date_range_validation(self):
        with self.assertRaises(ValidationError):
            self.make_run(date_from=self.today, date_to=self.today - timedelta(days=1))

    def test_09_run_extreme_range_validation(self):
        with self.assertRaises(ValidationError):
            self.make_run(date_from=self.today - timedelta(days=3652), date_to=self.today)

    def test_10_report_default_range_validation_low(self):
        with self.assertRaises(ValidationError):
            self.Report.create({"name": "Bad Low", "code": "unit_overview", "company_id": self.company.id, "default_range_days": 0})

    def test_11_report_default_range_validation_high(self):
        with self.assertRaises(ValidationError):
            self.Report.create({"name": "Bad High", "code": "component", "company_id": self.company.id, "default_range_days": 3651})

    def test_12_line_current_totals(self):
        run = self.make_run()
        self.make_internal_line(run, quantity=2.0, amount=10.0, is_exception=True)
        self.make_internal_line(run, quantity=3.0, amount=5.0)
        self.assertEqual(run.line_count, 2)
        self.assertEqual(run.exception_count, 1)
        self.assertEqual(run.quantity_total, 5.0)
        self.assertEqual(run.amount_total, 15.0)

    def test_13_previous_lines_not_in_current_amount_total(self):
        run = self.make_run()
        self.make_internal_line(run, amount=11.0)
        self.make_internal_line(run, period_key="previous", amount=99.0)
        self.assertEqual(run.amount_total, 11.0)

    def test_14_line_source_lineage_required(self):
        self.assertTrue(self.Line._fields["source_model"].required)
        self.assertTrue(self.Line._fields["source_res_id"].required)

    def test_15_line_period_contract(self):
        self.assertEqual(set(dict(self.Line._fields["period_key"].selection)), {"current", "previous"})

    def test_16_line_severity_contract(self):
        self.assertEqual(set(dict(self.Line._fields["severity"].selection)), {"info", "warning", "critical"})

    def test_17_only_exception_filter(self):
        run = self.make_run(only_exceptions=True)
        rows = [{"is_exception": False}, {"is_exception": True}]
        self.assertEqual(run._filter_exception_rows(rows), [{"is_exception": True}])

    def test_18_source_limit_lower_bound(self):
        self.env["ir.config_parameter"].sudo().set_param("fleetone_reporting.run_line_limit", "1")
        self.assertEqual(self.make_run()._source_limit(), 100)

    def test_19_source_limit_upper_bound(self):
        self.env["ir.config_parameter"].sudo().set_param("fleetone_reporting.run_line_limit", "999999")
        self.assertEqual(self.make_run()._source_limit(), 20000)

    def test_20_source_limit_invalid_falls_back(self):
        self.env["ir.config_parameter"].sudo().set_param("fleetone_reporting.run_line_limit", "not-a-number")
        self.assertEqual(self.make_run()._source_limit(), 5000)

    def test_21_adapter_registry_matches_catalog(self):
        self.assertEqual(set(self.Run._ADAPTER_METHODS), REPORT_TYPE_CODES)

    def test_22_every_adapter_method_exists_on_registry_model(self):
        run = self.make_run()
        for method_name in self.Run._ADAPTER_METHODS.values():
            self.assertTrue(callable(getattr(run, method_name, None)), method_name)

    def test_23_cancel_draft_run(self):
        run = self.make_run().sudo().with_context(fleetone_reporting_internal_token=None)
        # Workflow permissions are tested separately; internal engine transition is deterministic.
        run = run.with_context(**__import__("odoo.addons.fleetone_reporting.models.common", fromlist=["internal_context"]).internal_context())
        run.action_cancel()
        self.assertEqual(run.state, "cancelled")

    def test_24_print_report_action_targets_run_model(self):
        action = self.env.ref("fleetone_reporting.action_report_reporting_run")
        self.assertEqual(action.model, "fleetone.reporting.run")

    def test_25_fuel_driver_source_is_hr_employee(self):
        self.assertEqual(self.env["fleetone.fuel.ticket"]._fields["driver_id"].comodel_name, "hr.employee")

    def test_26_reporting_line_driver_is_fleetone_driver(self):
        self.assertEqual(self.Line._fields["driver_id"].comodel_name, "fleetone.driver")

    def test_27_driver_projection_bridge_is_callable(self):
        from ..models.common import fleetone_driver_id
        self.assertTrue(callable(fleetone_driver_id))

    def test_28_relation_target_preflight_is_callable(self):
        self.assertTrue(callable(getattr(self.make_run(), "_assert_line_relation_targets", None)))




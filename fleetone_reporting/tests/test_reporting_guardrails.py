
# -*- coding: utf-8 -*-
from .common import ReportingCase
from ..models.common import REPORT_TYPE_CODES


class TestReportingGuardrails(ReportingCase):
    def test_01_owned_persistent_model_registry(self):
        expected = {"fleetone.reporting.report", "fleetone.reporting.run", "fleetone.reporting.line", "fleetone.reporting.saved.filter", "fleetone.reporting.schedule", "fleetone.reporting.kpi", "fleetone.reporting.kpi.snapshot", "fleetone.tracker.rate.report.bridge"}
        self.assertFalse([name for name in expected if not self.env.registry.get(name)])

    def test_02_owned_transient_model_registry(self):
        expected = {"fleetone.reporting.run.wizard", "fleetone.reporting.kpi.refresh.wizard", "fleetone.reporting.schedule.wizard"}
        self.assertFalse([name for name in expected if not self.env.registry.get(name)])

    def test_03_report_type_count_guardrail(self): self.assertEqual(len(REPORT_TYPE_CODES), 33)
    def test_04_adapter_count_guardrail(self): self.assertEqual(len(self.Run._ADAPTER_METHODS), 33)
    def test_05_catalog_count_guardrail(self): self.assertEqual(self.Report.search_count([("company_id", "=", False)]), 33)
    def test_06_kpi_count_guardrail(self): self.assertEqual(self.Kpi.search_count([("company_id", "=", False)]), 15)
    def test_07_schedule_frequency_contract(self): self.assertEqual(set(dict(self.env["fleetone.reporting.schedule"]._fields["frequency"].selection)), {"daily", "weekly", "monthly"})
    def test_08_kpi_frequency_contract(self): self.assertEqual(set(dict(self.Kpi._fields["frequency"].selection)), {"daily", "weekly", "monthly"})
    def test_09_report_has_mail_thread(self): self.assertIn("message_ids", self.Report._fields)
    def test_10_run_has_mail_thread(self): self.assertIn("message_ids", self.Run._fields)
    def test_11_schedule_has_mail_thread(self): self.assertIn("message_ids", self.env["fleetone.reporting.schedule"]._fields)
    def test_12_kpi_has_mail_thread(self): self.assertIn("message_ids", self.Kpi._fields)
    def test_13_line_company_is_related(self): self.assertEqual(self.Line._fields["company_id"].related, "run_id.company_id")
    def test_14_line_report_is_related(self): self.assertEqual(self.Line._fields["report_id"].related, "run_id.report_id")
    def test_15_line_report_type_is_related(self): self.assertEqual(self.Line._fields["report_type"].related, "run_id.report_type")



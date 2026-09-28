# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install", "fleetone_workshop")
class TestWorkshopUISecurity(TransactionCase):
    def _ref(self, xmlid): return self.env.ref(xmlid, raise_if_not_found=False)
    def test_01_viewer_group(self): self.assertTrue(self._ref("fleetone_workshop.group_fleetone_workshop_viewer"))
    def test_02_technician_group(self): self.assertTrue(self._ref("fleetone_workshop.group_fleetone_workshop_technician"))
    def test_03_planner_group(self): self.assertTrue(self._ref("fleetone_workshop.group_fleetone_workshop_planner"))
    def test_04_supervisor_group(self): self.assertTrue(self._ref("fleetone_workshop.group_fleetone_workshop_supervisor"))
    def test_05_auditor_group(self): self.assertTrue(self._ref("fleetone_workshop.group_fleetone_workshop_auditor"))
    def test_06_manager_group(self): self.assertTrue(self._ref("fleetone_workshop.group_fleetone_workshop_manager"))
    def test_07_admin_group(self): self.assertTrue(self._ref("fleetone_workshop.group_fleetone_workshop_admin"))
    def test_08_order_action(self): self.assertTrue(self._ref("fleetone_workshop.action_workshop_orders"))
    def test_09_order_form(self): self.assertTrue(self._ref("fleetone_workshop.view_workshop_order_form"))
    def test_10_assignment_calendar(self): self.assertTrue(self._ref("fleetone_workshop.view_workshop_assignment_calendar"))
    def test_11_report_job_card(self): self.assertTrue(self._ref("fleetone_workshop.action_report_workshop_job_card"))
    def test_12_cron(self): self.assertTrue(self._ref("fleetone_workshop.ir_cron_workshop_overdue_orders"))

    def test_13_default_qa_seed_data_loaded(self):
        for xmlid in (
            "fleetone_workshop.qa_item_work_quality",
            "fleetone_workshop.qa_item_leak_safety",
            "fleetone_workshop.qa_item_tools_parts",
            "fleetone_workshop.qa_item_function_test",
            "fleetone_workshop.qa_item_housekeeping",
        ):
            self.assertTrue(self._ref(xmlid), f"Missing default Workshop QA seed: {xmlid}")
    def test_14_overdue_computed_field_is_searchable(self):
        field = self.env["fleetone.workshop.order"]._fields["overdue"]
        self.assertTrue(field.search, "Computed Workshop overdue flag must define a search method.")
        # Regression for Odoo 19 view validation: this exact filter domain must be executable.
        self.env["fleetone.workshop.order"].search([("overdue", "=", True)], limit=1)



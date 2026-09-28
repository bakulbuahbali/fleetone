# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install", "fleetone_workshop")
class TestWorkshopStructure(TransactionCase):
    def test_01_order_model_loaded(self): self.assertIn("fleetone.workshop.order", self.env)
    def test_02_assignment_model_loaded(self): self.assertIn("fleetone.workshop.assignment", self.env)
    def test_03_time_model_loaded(self): self.assertIn("fleetone.workshop.time.entry", self.env)
    def test_04_part_request_model_loaded(self): self.assertIn("fleetone.workshop.part.request", self.env)
    def test_05_estimate_model_loaded(self): self.assertIn("fleetone.workshop.estimate", self.env)
    def test_06_qa_models_loaded(self): self.assertIn("fleetone.workshop.qa.item", self.env); self.assertIn("fleetone.workshop.qa.check", self.env)
    def test_07_site_resources_loaded(self):
        for model in ("fleetone.workshop.site", "fleetone.workshop.bay", "fleetone.workshop.shift", "fleetone.workshop.team", "fleetone.workshop.skill"): self.assertIn(model, self.env)
    def test_08_event_model_loaded(self): self.assertIn("fleetone.workshop.event", self.env)
    def test_09_order_links_repair(self): self.assertEqual(self.env["fleetone.workshop.order"]._fields["repair_order_id"].comodel_name, "fleetone.repair.order")
    def test_10_assignment_links_repair_job(self): self.assertEqual(self.env["fleetone.workshop.assignment"]._fields["repair_job_id"].comodel_name, "fleetone.repair.job")
    def test_11_time_links_repair_labor(self): self.assertEqual(self.env["fleetone.workshop.time.entry"]._fields["repair_labor_id"].comodel_name, "fleetone.repair.labor")
    def test_12_part_line_links_repair_part(self): self.assertEqual(self.env["fleetone.workshop.part.request.line"]._fields["repair_part_id"].comodel_name, "fleetone.repair.part")


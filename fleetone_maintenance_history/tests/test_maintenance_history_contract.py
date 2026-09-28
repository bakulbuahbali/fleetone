# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install", "fleetone_maintenance_history")
class TestMaintenanceHistoryContract(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.History = cls.env["fleetone.maintenance.history"]

    def test_core_models_and_fields_exist(self):
        self.assertIn("repair_order_id", self.History._fields)
        self.assertIn("vehicle_id", self.History._fields)
        self.assertIn("repair_code_ids", self.History._fields)
        self.assertIn("assembly_ids", self.History._fields)
        self.assertIn("cost_code_ids", self.History._fields)
        self.assertIn("job_line_ids", self.History._fields)
        self.assertIn("labor_line_ids", self.History._fields)
        self.assertIn("part_line_ids", self.History._fields)
        self.assertIn("workshop_order_id", self.History._fields)
        self.assertIn("total_amount", self.History._fields)

    def test_predecessor_bridges_exist(self):
        self.assertIn("maintenance_history_ids", self.env["fleetone.repair.order"]._fields)
        self.assertIn("maintenance_history_count", self.env["fleetone.workshop.order"]._fields)
        self.assertIn("fleetone_maintenance_history_ids", self.env["fleet.vehicle"]._fields)
        self.assertIn("fleetone_maintenance_total_cost", self.env["fleet.vehicle"]._fields)


    def test_bulk_print_vehicle_relation_name_is_postgresql_safe(self):
        wizard = self.env["fleetone.maintenance.history.bulk.print.wizard"]
        field = wizard._fields["vehicle_ids"]
        self.assertEqual(field.relation, "fo_mh_bulk_vehicle_rel")
        self.assertLessEqual(len(field.relation.encode("utf-8")), 63)
        self.assertEqual(field.column1, "wizard_id")
        self.assertEqual(field.column2, "vehicle_id")

    def test_detail_models_link_back_to_history(self):
        for model_name in (
            "fleetone.maintenance.history.job",
            "fleetone.maintenance.history.labor",
            "fleetone.maintenance.history.part",
        ):
            self.assertIn("history_id", self.env[model_name]._fields)


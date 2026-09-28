# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install", "fleetone_workshop")
class TestWorkshopContracts(TransactionCase):
    def test_01_repair_order_bridge(self): self.assertIn("action_create_workshop_order", dir(self.env["fleetone.repair.order"]))
    def test_02_repair_job_bridge(self): self.assertIn("action_view_workshop_assignments", dir(self.env["fleetone.repair.job"]))
    def test_03_vehicle_bridge(self): self.assertIn("action_view_fleetone_workshop_orders", dir(self.env["fleet.vehicle"]))
    def test_04_driver_skill_bridge(self): self.assertIn("workshop_skill_ids", self.env["fleetone.driver"]._fields)
    def test_05_maintenance_equipment_fields(self):
        for f in ("fleet_vehicle_id", "fleet_vehicle_license_plate", "fleet_vehicle_model_name", "fleet_vehicle_vin_sn", "fleetone_vehicle_master_id", "is_fleetone_vehicle_equipment"): self.assertIn(f, self.env["maintenance.equipment"]._fields)
    def test_06_maintenance_equipment_methods(self):
        for m in ("_constrains_one_equipment_per_vehicle", "_constrains_vehicle_company", "_fleetone_sync_from_vehicle", "_onchange_fleet_vehicle_id"): self.assertTrue(hasattr(self.env["maintenance.equipment"], m))
    def test_07_maintenance_request_fields(self):
        for f in ("fleet_vehicle_id", "fleetone_origin", "fleetone_reference", "fleetone_vehicle_master_id"): self.assertIn(f, self.env["maintenance.request"]._fields)
    def test_08_maintenance_request_methods(self):
        for m in ("_fleetone_get_or_create_vehicle_equipment", "_fleetone_sync_request_links", "_onchange_fleet_vehicle_id"): self.assertTrue(hasattr(self.env["maintenance.request"], m))
    def test_09_repair_is_canonical(self): self.assertNotIn("fleetone_workshop.repair_order", self.env)
    def test_10_stock_authority_not_duplicated(self): self.assertNotIn("fleetone.workshop.stock.move", self.env)
    def test_11_account_authority_not_duplicated(self): self.assertNotIn("fleetone.workshop.invoice", self.env)
    def test_12_later_history_not_owned(self): self.assertNotIn("fleetone.maintenance.history", self.env)
    def test_13_inventory_master_is_cost_authority(self):
        line = self.env["fleetone.workshop.part.request.line"]
        self.assertTrue(hasattr(line, "_inventory_master"))
        self.assertIn("fleetone.inventory.master", self.env)

    def test_14_historical_acl_xmlid_preserved(self):
        acl = self.env.ref("fleetone_workshop.access_fleetone_workshop_fleetone_workshop", raise_if_not_found=False)
        self.assertTrue(acl)
        self.assertEqual(acl.model_id.model, "fleetone.workshop.order")
        self.assertFalse(acl.perm_unlink)


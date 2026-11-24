

# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase
class TestFleetOneRepairFlow(TransactionCase):
    def test_01_repair_models_registered(self):
        for model_name in ["fleetone.repair.order","fleetone.repair.job","fleetone.repair.labor","fleetone.repair.part","fleetone.repair.part.transaction","fleetone.repair.update.log"]: self.assertIn(model_name,self.env)
    def test_02_shared_repair_code_authority(self): self.assertIn("fleetone.pm.repair.code",self.env); self.assertNotIn("fleetone.repair.code",self.env)
    def test_03_cost_code_authority_reused(self): self.assertIn("fleetone.cost.code",self.env)
    def test_04_part_authority_reused(self): self.assertIn("fleetone.part",self.env)
    def test_05_vendor_authority_reused(self): self.assertIn("fleetone.vendor",self.env)
    def test_06_pm_owner_present(self): self.assertIn("fleetone.vehicle.pm.schedule",self.env)
    def test_07_tickler_owner_present(self): self.assertIn("fleetone.vehicle.tickler",self.env)
    def test_08_inventory_ledger_present(self): self.assertIn("fleetone.inventory.transaction",self.env)
    def test_09_tracker_bridge_method_preserved(self): self.assertTrue(hasattr(self.env["fleetone.tracker.unit"],"_prepare_repair_bridge_payload"))
    def test_10_four_work_areas(self):
        f=self.env["fleetone.repair.order"]._fields
        for x in ("job_ids","labor_ids","part_ids","vehicle_id"): self.assertIn(x,f)
    def test_11_pm_tickler_handoff(self):
        f=self.env["fleetone.repair.order"]._fields; self.assertIn("pm_schedule_ids",f); self.assertIn("tickler_ids",f)
    def test_12_financial_totals(self):
        f=self.env["fleetone.repair.order"]._fields
        for x in ("labor_total","part_total","tax_amount","total_amount"): self.assertIn(x,f)
    def test_13_tire_procedure_semantic(self): self.assertIn("is_tire_procedure",self.env["fleetone.pm.repair.code"]._fields)
    def test_14_vendor_history_helper(self): self.assertTrue(hasattr(self.env["fleetone.vendor.history"],"log_event"))
    def test_15_reverse_pm_navigation(self): self.assertTrue(hasattr(self.env["fleetone.vehicle.pm.schedule"],"action_view_repair_orders"))
    def test_16_reverse_tickler_navigation(self): self.assertTrue(hasattr(self.env["fleetone.vehicle.tickler"],"action_view_repair_orders"))
    def test_17_pending_part_states_are_registered(self):
        selection = dict(self.env["fleetone.repair.part"]._fields["state"].selection)
        self.assertIn("pending_issue", selection)
        self.assertIn("pending_return", selection)

    def test_18_repair_uses_base_system_control_defaults(self):
        self.assertIn("fleetone_default_ro_note", self.env["res.company"]._fields)
        self.assertNotIn("fleetone_repair_default_note", self.env["res.company"]._fields)

    def test_19_repair_consumption_location_is_repair_owned(self):
        self.assertIn("fleetone_repair_consumption_location_id", self.env["res.company"]._fields)

    def test_20_meter_owner_contract_is_available(self):
        self.assertTrue(hasattr(self.env["fleetone.vehicle.meter"], "create_reading_from_source"))

    def test_21_driver_mechanic_bridge_is_available(self):
        self.assertIn("fleetone.driver", self.env)
        self.assertIn("is_mechanic", self.env["fleetone.driver"]._fields)
        self.assertIn("ro_billing_rate", self.env["fleetone.driver"]._fields)
        self.assertIn("mechanic_id", self.env["fleetone.repair.labor"]._fields)

    def test_22_repair_order_tracks_meter_evidence(self):
        self.assertIn("meter_reading_ids", self.env["fleetone.repair.order"]._fields)

    def test_23_taxable_amount_is_explicit(self):
        self.assertIn("taxable_amount", self.env["fleetone.repair.order"]._fields)



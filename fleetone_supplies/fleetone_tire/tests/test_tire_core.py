
# -*- coding: utf-8 -*-

from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase

from odoo.addons.fleetone_tire.models.common import _TIRE_INTERNAL_TOKEN


@tagged("post_install", "-at_install", "fleetone_tire")
class TestFleetOneTireCore(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        Brand = cls.env["fleet.vehicle.model.brand"]
        cls.brand = Brand.search([], limit=1) or Brand.create({"name": "FleetOne Tire Test Brand"})
        VehicleModel = cls.env["fleet.vehicle.model"]
        cls.vehicle_model = VehicleModel.search([], limit=1) or VehicleModel.create({
            "name": "FleetOne Tire Test Model", "brand_id": cls.brand.id,
        })
        cls.vehicle = cls.env["fleet.vehicle"].with_context(fleetone_vehicle_master_action=True).create({
            "model_id": cls.vehicle_model.id, "fleetone_unit_id": "TIRE-UNIT-01",
        })
        cls.vehicle2 = cls.env["fleet.vehicle"].with_context(fleetone_vehicle_master_action=True).create({
            "model_id": cls.vehicle_model.id, "fleetone_unit_id": "TIRE-UNIT-02",
        })
        cls.definition = cls.env["fleetone.tire.definition"].create({
            "company_id": cls.company.id, "code": "TEST-DEF", "name": "Test 11R22.5",
            "size": "11R22.5", "application": "all_position", "new_tread_depth": 16,
            "minimum_tread_depth": 3, "anticipated_distance": 100000, "distance_uom": "kilometers",
        })
        cls.manufacturer = cls.env["fleetone.tire.manufacturer"].create({
            "company_id": cls.company.id, "code": "TEST-MFG", "name": "Test Tire Manufacturer",
        })
        cls.inventory_location = cls.env["fleetone.tire.location"].create({
            "company_id": cls.company.id, "code": "TEST-INV", "name": "Test Tire Inventory",
            "is_mounted": False, "location_kind": "inventory",
        })
        cls.spare_location = cls.env["fleetone.tire.location"].create({
            "company_id": cls.company.id, "code": "TEST-SPARE", "name": "Test Spare",
            "is_mounted": False, "location_kind": "spare",
        })
        cls.left_location = cls.env["fleetone.tire.location"].create({
            "company_id": cls.company.id, "code": "TEST-A1L", "name": "Axle 1 Left",
            "is_mounted": True, "location_kind": "vehicle", "axle_number": 1,
            "side": "left", "wheel_position": "single",
        })
        cls.right_location = cls.env["fleetone.tire.location"].create({
            "company_id": cls.company.id, "code": "TEST-A1R", "name": "Axle 1 Right",
            "is_mounted": True, "location_kind": "vehicle", "axle_number": 1,
            "side": "right", "wheel_position": "single",
        })

    def _tire(self, tire_id="New", location=None, **extra):
        vals = {
            "tire_id": tire_id,
            "company_id": self.company.id,
            "definition_id": self.definition.id,
            "manufacturer_id": self.manufacturer.id,
            "location_id": (location or self.inventory_location).id,
        }
        vals.update(extra)
        return self.env["fleetone.tire"].create(vals)

    def test_01_required_tire_models_exist(self):
        for model in (
            "fleetone.tire", "fleetone.tire.definition", "fleetone.tire.manufacturer",
            "fleetone.tire.location", "fleetone.tire.move", "fleetone.tire.flat",
            "fleetone.tire.retread", "fleetone.tire.inspection",
        ):
            self.assertIn(model, self.env)

    def test_02_unit_authority_is_native_fleet_vehicle(self):
        self.assertIn("fleetone_unit_id", self.env["fleet.vehicle"]._fields)
        self.assertNotIn("fleetone.vehicle.master", self.env)

    def test_03_new_tire_uses_base_tire_sequence(self):
        tire = self._tire()
        self.assertTrue(tire.tire_id)
        self.assertNotEqual(tire.tire_id, "New")
        self.assertLessEqual(len(tire.tire_id), 15)

    def test_04_tire_id_maximum_15_characters(self):
        with self.assertRaises(ValidationError):
            self._tire("THIS-ID-IS-TOO-LONG")

    def test_05_new_tire_must_start_unmounted(self):
        with self.assertRaises(ValidationError):
            self._tire("TIRE-MOUNT-BAD", location=self.left_location)

    def test_06_location_mounted_requires_vehicle_kind_and_axle(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.tire.location"].create({
                "company_id": self.company.id, "code": "BAD-POS", "name": "Bad Position",
                "is_mounted": True, "location_kind": "spare", "axle_number": 0,
            })

    def test_07_definition_defaults_seed_tire_life_fields(self):
        tire = self._tire("TIRE-DEF-01")
        self.assertEqual(tire.anticipated_distance, self.definition.anticipated_distance)
        self.assertEqual(tire.original_tread_depth, self.definition.new_tread_depth)
        self.assertEqual(tire.current_tread_depth, self.definition.new_tread_depth)
        self.assertEqual(tire.minimum_tread_depth, self.definition.minimum_tread_depth)

    def test_08_direct_placement_write_is_blocked(self):
        tire = self._tire("TIRE-DIRECT")
        with self.assertRaises(AccessError):
            tire.write({"vehicle_id": self.vehicle.id})

    def test_09_mount_workflow_creates_immutable_move(self):
        tire = self._tire("TIRE-MOUNT-01")
        move = tire._apply_placement(self.vehicle, self.left_location, "mount", fields.Datetime.now(), "test")
        self.assertEqual(tire.state, "mounted")
        self.assertEqual(tire.vehicle_id, self.vehicle)
        self.assertEqual(tire.location_id, self.left_location)
        self.assertEqual(move.operation, "mount")
        with self.assertRaises(AccessError):
            move.write({"note": "tamper"})

    def test_10_two_tires_cannot_occupy_same_unit_position(self):
        first = self._tire("TIRE-POS-01")
        second = self._tire("TIRE-POS-02")
        first._apply_placement(self.vehicle, self.left_location, "mount")
        with self.assertRaises(ValidationError):
            second._apply_placement(self.vehicle, self.left_location, "mount")

    def test_11_rotation_swap_is_atomic_business_operation(self):
        left = self._tire("TIRE-ROT-L")
        right = self._tire("TIRE-ROT-R")
        left._apply_placement(self.vehicle, self.left_location, "mount")
        right._apply_placement(self.vehicle, self.right_location, "mount")
        left._apply_rotation_swap(right, note="rotation test")
        self.assertEqual(left.location_id, self.right_location)
        self.assertEqual(right.location_id, self.left_location)
        self.assertEqual(self.env["fleetone.tire.move"].search_count([
            ("operation", "=", "rotate"), ("tire_id", "in", (left | right).ids)
        ]), 2)

    def test_12_dismount_returns_tire_to_inventory_state(self):
        tire = self._tire("TIRE-DISMOUNT")
        tire._apply_placement(self.vehicle, self.left_location, "mount")
        tire._apply_placement(False, self.spare_location, "dismount")
        self.assertEqual(tire.state, "inventory")
        self.assertFalse(tire.vehicle_id)
        self.assertEqual(tire.location_id, self.spare_location)

    def test_13_flat_post_snapshots_unit_location_and_cost(self):
        tire = self._tire("TIRE-FLAT")
        tire._apply_placement(self.vehicle, self.left_location, "mount")
        flat = self.env["fleetone.tire.flat"].create({
            "company_id": self.company.id, "tire_id": tire.id, "cost": 125.0,
            "cause": "puncture", "repairable": True,
        })
        flat.action_post()
        self.assertEqual(flat.state, "posted")
        self.assertEqual(flat.vehicle_id, self.vehicle)
        self.assertEqual(flat.location_id, self.left_location)
        self.assertEqual(tire.flat_count, 1)
        with self.assertRaises(AccessError):
            flat.write({"cost": 1.0})

    def test_14_inspection_updates_current_tread(self):
        tire = self._tire("TIRE-INSP")
        inspection = self.env["fleetone.tire.inspection"].create({
            "company_id": self.company.id, "tire_id": tire.id,
            "tread_depth": 11.5, "condition": "good", "recommendation": "continue",
        })
        inspection.action_post()
        self.assertEqual(inspection.state, "posted")
        self.assertEqual(tire.current_tread_depth, 11.5)

    def test_15_retread_preserves_prior_distance_and_extends_target(self):
        tire = self._tire("TIRE-RETREAD")
        tire.with_context(_fleetone_tire_internal_token=_TIRE_INTERNAL_TOKEN).write({"distance_accumulated": 1000.0})
        Vendor = self.env["fleetone.vendor"]
        vendor = Vendor.search([("company_id", "=", self.company.id)], limit=1)
        if not vendor:
            partner = self.env["res.partner"].create({"name": "Tire Retread Test Vendor", "is_company": True})
            vendor = Vendor.create({
                "company_id": self.company.id, "code": "TIRE-RETREAD-VND", "partner_id": partner.id,
                "is_parts_supplier": True,
            })
        retread = self.env["fleetone.tire.retread"].create({
            "company_id": self.company.id, "tire_id": tire.id, "vendor_id": vendor.id,
            "cost": 500.0, "tread_depth_after": 15.0, "anticipated_distance_after": 50000.0,
        })
        retread.action_post()
        self.assertEqual(retread.state, "posted")
        self.assertEqual(tire.distance_accumulated, 1000.0)
        self.assertEqual(tire.anticipated_distance, 51000.0)
        self.assertEqual(tire.current_tread_depth, 15.0)
        self.assertTrue(self.env["fleetone.vendor.history"].search_count([
            ("vendor_id", "=", vendor.id), ("source_model", "=", "fleetone.tire.retread"),
            ("source_res_id", "=", retread.id), ("event_type", "=", "service"),
        ]))

    def test_16_manual_distance_metrics_do_not_go_negative(self):
        tire = self._tire("TIRE-KPI")
        tire.with_context(_fleetone_tire_internal_token=_TIRE_INTERNAL_TOKEN).write({"distance_accumulated": 150000.0})
        self.assertEqual(tire.distance_remaining_estimate, 0.0)
        self.assertEqual(tire.distance_life_percent, 100.0)

    def test_17_lifecycle_cost_includes_posted_flat_and_retread_only(self):
        tire = self._tire("TIRE-COST", purchase_cost=1000.0)
        draft_flat = self.env["fleetone.tire.flat"].create({
            "company_id": self.company.id, "tire_id": tire.id, "cost": 50.0,
        })
        self.assertEqual(tire.lifecycle_cost, 1000.0)
        draft_flat.action_post()
        self.assertEqual(tire.lifecycle_cost, 1050.0)

    def test_18_tire_with_history_cannot_be_deleted(self):
        tire = self._tire("TIRE-KEEP")
        tire._apply_placement(self.vehicle, self.left_location, "mount")
        with self.assertRaises(UserError):
            tire.unlink()

    def test_19_standard_duplicate_clears_lifecycle_evidence(self):
        tire = self._tire("TIRE-COPY")
        tire._apply_placement(self.vehicle, self.left_location, "mount")
        duplicate = tire.copy()
        self.assertNotEqual(duplicate.tire_id, tire.tire_id)
        self.assertEqual(duplicate.state, "inventory")
        self.assertFalse(duplicate.vehicle_id)
        self.assertFalse(duplicate.purchase_order_line_id)
        self.assertFalse(duplicate.move_ids)

    def test_20_mounted_slot_key_is_stored_only_while_mounted(self):
        tire = self._tire("TIRE-SLOT")
        self.assertFalse(tire.mounted_slot_key)
        tire._apply_placement(self.vehicle, self.left_location, "mount")
        self.assertTrue(tire.mounted_slot_key)
        tire._apply_placement(False, self.spare_location, "dismount")
        self.assertFalse(tire.mounted_slot_key)


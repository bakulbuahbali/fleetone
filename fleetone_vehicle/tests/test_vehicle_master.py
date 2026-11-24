



# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase
from odoo.exceptions import AccessError, UserError, ValidationError


class TestFleetOneVehicleMaster(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Vehicle = cls.env["fleet.vehicle"]
        Brand = cls.env["fleet.vehicle.model.brand"]
        cls.brand = Brand.search([], limit=1) or Brand.create({"name": "FleetOne Test Brand"})
        Model = cls.env["fleet.vehicle.model"]
        cls.vehicle_model = Model.search([], limit=1) or Model.create({
            "name": "FleetOne Test Model",
            "brand_id": cls.brand.id,
        })

    def _new_vehicle(self, **extra):
        vals = {"model_id": self.vehicle_model.id}
        vals.update(extra)
        return self.Vehicle.with_context(fleetone_vehicle_master_action=True).create(vals)

    def _onboard(self, vehicle):
        stage = self.env.ref('fleet.fleet_vehicle_state_registered')
        self.env['fleetone.vehicle.governance.wizard'].create({
            'vehicle_id': vehicle.id, 'operation': 'stage', 'target_state_id': stage.id,
            'correction': True, 'reason': 'Existing vehicle onboarding', 'reference': 'TEST-ONBOARD',
        }).action_confirm()

    def _lifecycle(self, vehicle, target):
        self.env['fleetone.vehicle.governance.wizard'].create({
            'vehicle_id': vehicle.id, 'operation': 'lifecycle', 'target_lifecycle': target,
            'reason': 'Lifecycle test', 'confirmed': True,
        }).action_confirm()

    def test_01_vehicle_uses_native_fleet_vehicle_master(self):
        self.assertEqual(self.Vehicle._name, "fleet.vehicle")
        self.assertIn("fleetone_unit_id", self.Vehicle._fields)
        self.assertNotIn("fleetone.vehicle.master", self.env)

    def test_02_unit_id_normalizes_and_is_required_in_fleetone_action(self):
        with self.assertRaises(ValidationError):
            self.Vehicle.with_context(fleetone_vehicle_master_action=True).create({"model_id": self.vehicle_model.id})

    def test_03_unit_id_format_rejects_invalid_characters(self):
        with self.assertRaises(ValidationError):
            self.Vehicle.with_context(fleetone_vehicle_master_action=True).create({"model_id": self.vehicle_model.id, "fleetone_unit_id": "BAD ID"})

    def test_04_direct_unit_id_change_is_blocked(self):
        vehicle = self._new_vehicle(fleetone_unit_id="UNIT-001")
        with self.assertRaises(UserError):
            vehicle.write({"fleetone_unit_id": "UNIT-002"})

    def test_05_controlled_unit_id_change_preserves_record(self):
        vehicle = self._new_vehicle(fleetone_unit_id="UNIT-003")
        old_id = vehicle.id
        vehicle.fleetone_change_unit_id("UNIT-004", "Renumbering test")
        self.assertEqual(vehicle.id, old_id)
        self.assertEqual(vehicle.fleetone_unit_id, "UNIT-004")

    def test_06_lifecycle_transition_updates_state(self):
        vehicle = self._new_vehicle(fleetone_unit_id="UNIT-005")
        self._onboard(vehicle)
        self._lifecycle(vehicle, 'active')
        self.assertEqual(vehicle.fleetone_vehicle_lifecycle_state, "active")
        self.assertTrue(vehicle.fleetone_in_service_date)

    def test_07_direct_lifecycle_write_is_blocked(self):
        vehicle = self._new_vehicle(fleetone_unit_id="UNIT-006")
        with self.assertRaises(AccessError):
            vehicle.write({"fleetone_vehicle_lifecycle_state": "retired"})

    def test_08_copy_clears_unit_identity(self):
        vehicle = self._new_vehicle(fleetone_unit_id="UNIT-007")
        copy = vehicle.copy()
        self.assertFalse(copy.fleetone_unit_id)
        self.assertEqual(copy.fleetone_vehicle_lifecycle_state, "draft")

    def test_09_condition_company_is_enforced(self):
        condition = self.env["fleetone.vehicle.condition"].create({"code": "TEST", "name": "Test", "company_id": self.env.company.id})
        self.assertEqual(condition.company_id, self.env.company)

    def test_10_acquisition_vendor_syncs_base_partner(self):
        vendor = self.env["fleetone.vendor"].search([("company_id", "=", self.env.company.id), ("is_vehicle_supplier", "=", True)], limit=1)
        if vendor:
            vehicle = self._new_vehicle(fleetone_unit_id="UNIT-008", fleetone_acquisition_vendor_id=vendor.id)
            self.assertEqual(vehicle.fleetone_purchase_vendor_id, vendor.partner_id)

    def test_23_fleetone_master_allows_unit_id_only_business_input(self):
        vehicle = self.Vehicle.with_context(
            fleetone_vehicle_master_action=True
        ).create({"fleetone_unit_id": "unit-011"})
        self.assertEqual(vehicle.fleetone_unit_id, "UNIT-011")
        self.assertEqual(
            vehicle.model_id,
            self.env.ref("fleetone_vehicle.fleetone_vehicle_model_unspecified"),
        )

    def test_19_unit_type_preserves_fleetwise_equipment_scope(self):
        vehicle = self._new_vehicle(fleetone_unit_id="UNIT-009", fleetone_unit_type="equipment")
        self.assertEqual(vehicle.fleetone_unit_type, "equipment")

    def test_20_blocking_condition_prevents_put_in_service(self):
        condition = self.env["fleetone.vehicle.condition"].create({
            "code": "BLOCK", "name": "Blocked", "blocks_operation": True,
            "company_id": self.env.company.id,
        })
        vehicle = self._new_vehicle(
            fleetone_unit_id="UNIT-010", fleetone_vehicle_condition_id=condition.id
        )
        self._onboard(vehicle)
        with self.assertRaises(ValidationError):
            self._lifecycle(vehicle, 'active')
    def test_24_managed_unit_cannot_be_deleted(self):
        vehicle = self._new_vehicle(fleetone_unit_id="UNIT-012")
        with self.assertRaises(UserError):
            vehicle.unlink()

    def test_25_unmanaged_native_vehicle_keeps_standard_delete_behavior(self):
        vehicle = self.Vehicle.create({"model_id": self.vehicle_model.id})
        vehicle_id = vehicle.id
        vehicle.unlink()
        self.assertFalse(self.Vehicle.browse(vehicle_id).exists())

    def test_26_managed_unit_must_retire_before_archive(self):
        vehicle = self._new_vehicle(fleetone_unit_id="UNIT-013")
        with self.assertRaises(ValidationError):
            vehicle.write({"active": False})
        self._onboard(vehicle)
        self._lifecycle(vehicle, 'active')
        self._lifecycle(vehicle, 'retired')
        vehicle.write({"active": False})
        self.assertFalse(vehicle.active)

    def test_27_managed_unit_company_change_is_blocked(self):
        vehicle = self._new_vehicle(fleetone_unit_id="UNIT-014")
        other_company = self.env["res.company"].create({"name": "FleetOne Vehicle Other Company"})
        with self.assertRaises(UserError):
            vehicle.write({"company_id": other_company.id})







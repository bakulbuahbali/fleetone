



# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.fields import Command


class TestFleetOneVehicleSecurity(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.fleetone_user = cls.env["res.users"].create({
            "name": "FleetOne Vehicle Test User",
            "login": "fleetone.vehicle.test.user",
            "company_id": cls.env.company.id,
            "company_ids": [Command.set(cls.env.company.ids)],
            "group_ids": [Command.set([cls.env.ref("fleetone_base.group_fleetone_user").id])],
        })
        Model = cls.env["fleet.vehicle.model"]
        cls.vehicle_model = Model.search([], limit=1)
        if not cls.vehicle_model:
            brand = cls.env["fleet.vehicle.model.brand"].create({"name": "FleetOne Security Test Brand"})
            cls.vehicle_model = Model.create({"name": "FleetOne Security Test Model", "brand_id": brand.id})

    def _managed_vehicle(self, unit_id):
        return self.env["fleet.vehicle"].with_context(
            fleetone_vehicle_master_action=True
        ).create({"model_id": self.vehicle_model.id, "fleetone_unit_id": unit_id})

    def test_11_picture_model_has_company_rule(self):
        rules = self.env["ir.rule"].search([("model_id.model", "=", "fleetone.vehicle.picture")])
        self.assertTrue(rules)

    def test_12_condition_model_has_no_user_unlink_acl(self):
        acl = self.env["ir.model.access"].search([
            ("model_id.model", "=", "fleetone.vehicle.condition"),
            ("group_id", "=", self.env.ref("fleetone_base.group_fleetone_user").id),
        ], limit=1)
        self.assertTrue(acl)
        self.assertFalse(acl.perm_unlink)

    def test_13_security_audit_mixin_is_present(self):
        self.assertTrue(hasattr(self.env["fleet.vehicle"], "_log_security_event"))

    def test_14_unit_id_change_requires_reason(self):
        Model = self.env["fleet.vehicle.model"]
        model = Model.search([], limit=1)
        vehicle = self.env["fleet.vehicle"].with_context(fleetone_vehicle_master_action=True).create({"model_id": model.id, "fleetone_unit_id": "SEC-001"})
        with self.assertRaises(ValidationError):
            vehicle.fleetone_change_unit_id("SEC-002", "")


    def test_21_picture_user_acl_cannot_delete(self):
        acl = self.env["ir.model.access"].search([
            ("model_id.model", "=", "fleetone.vehicle.picture"),
            ("group_id", "=", self.env.ref("fleetone_base.group_fleetone_user").id),
        ], limit=1)
        self.assertTrue(acl.perm_create)
        self.assertTrue(acl.perm_write)
        self.assertFalse(acl.perm_unlink)
    def test_28_fleetone_user_cannot_write_vehicle_owned_master_field_by_rpc(self):
        vehicle = self._managed_vehicle("SEC-028")
        owner = self.env["res.partner"].create({"name": "FleetOne Security Owner", "is_company": True})
        with self.assertRaises(AccessError):
            vehicle.with_user(self.fleetone_user).write({
                "fleetone_vehicle_owner_id": owner.id,
            })

    def test_29_fleetone_user_cannot_write_native_master_identity_on_managed_unit(self):
        vehicle = self._managed_vehicle("SEC-029")
        with self.assertRaises(AccessError):
            vehicle.with_user(self.fleetone_user).write({
                "license_plate": "USER-BYPASS",
            })

    def test_30_unmanaged_odoo_vehicle_keeps_native_user_write_behavior(self):
        vehicle = self.env["fleet.vehicle"].create({
            "model_id": self.vehicle_model.id,
            "license_plate": "UNMANAGED-1",
        })
        with self.assertRaises(UserError):
            vehicle.with_user(self.fleetone_user).write({"license_plate": "UNMANAGED-2"})
        self.assertEqual(vehicle.license_plate, "UNMANAGED-1")








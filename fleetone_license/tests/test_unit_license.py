# -*- coding: utf-8 -*-
from odoo.exceptions import UserError
from odoo.tests.common import tagged

from .common import FleetOneLicenseCommon


@tagged("post_install", "-at_install")
class TestFleetOneUnitLicense(FleetOneLicenseCommon):

    def test_01_vehicle_license_uses_shared_unit_master(self):
        self.assertTrue(self.vehicle_license.unit_license_id)
        self.assertEqual(self.vehicle_license.unit_license_id.vehicle_id, self.vehicle)

    def test_02_permit_uses_shared_unit_master(self):
        self.assertTrue(self.permit.unit_license_id)
        self.assertEqual(self.permit.unit_license_id.document_type, "permit")

    def test_03_combined_register_contains_both_specializations(self):
        records = self.env["fleetone.unit.license"].search([("vehicle_id", "=", self.vehicle.id)])
        self.assertIn(self.vehicle_license.unit_license_id, records)
        self.assertIn(self.permit.unit_license_id, records)

    def test_04_license_type_identity_is_locked(self):
        other = self.license_type.copy({"name": "Other Vehicle License", "code": "OTHVLIC"})
        with self.assertRaises(UserError):
            self.vehicle_license.write({"license_type_id": other.id})

    def test_05_vehicle_identity_is_locked(self):
        model = self.env.ref("fleetone_vehicle.fleetone_vehicle_model_unspecified")
        other_vehicle = self.env["fleet.vehicle"].create({
            "model_id": model.id,
            "fleetone_unit_id": "UNIT-LIC-901",
        })
        with self.assertRaises(UserError):
            self.vehicle_license.write({"vehicle_id": other_vehicle.id})

    def test_06_original_license_mixin_api_exists(self):
        for method in (
            "action_mark_active",
            "action_mark_suspended",
            "action_mark_cancelled",
            "action_reset_to_draft",
            "action_archive_document",
            "action_restore_document",
            "action_renew_document",
        ):
            self.assertTrue(hasattr(self.vehicle_license.unit_license_id, method))

    def test_07_unit_register_open_specialized_record(self):
        action = self.vehicle_license.unit_license_id.action_open_specialized_record()
        self.assertEqual(action["res_model"], "fleetone.vehicle.license")
        self.assertEqual(action["res_id"], self.vehicle_license.id)

    def test_08_unit_document_numbers_are_preserved(self):
        self.assertEqual(self.vehicle_license.license_number, "REG-900")
        self.assertEqual(self.permit.license_number, "PERMIT-900")

    def test_09_no_legacy_vehicle_master_model_is_required(self):
        self.assertEqual(self.vehicle.fleetone_vehicle_master_id, self.vehicle)

    def test_10_unit_document_company_follows_vehicle(self):
        self.assertEqual(self.vehicle_license.company_id, self.vehicle.company_id)
        self.assertEqual(self.permit.company_id, self.vehicle.company_id)


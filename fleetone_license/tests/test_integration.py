# -*- coding: utf-8 -*-
from odoo.tests.common import tagged

from .common import FleetOneLicenseCommon


@tagged("post_install", "-at_install")
class TestFleetOneLicenseIntegration(FleetOneLicenseCommon):

    def test_21_license_type_is_owned_by_predecessor_identity(self):
        self.assertEqual(self.env["fleetone.license.type"]._name, "fleetone.license.type")
        self.assertTrue(hasattr(self.license_type, "action_open_vehicle_licenses"))

    def test_22_vehicle_license_counts(self):
        self.vehicle._compute_fleetone_license_cert_counts()
        self.assertGreaterEqual(self.vehicle.vehicle_license_count, 1)
        self.assertGreaterEqual(self.vehicle.permit_count, 1)

    def test_23_vehicle_combined_register_count(self):
        self.vehicle._compute_fleetone_license_summary()
        self.assertGreaterEqual(self.vehicle.fleetone_license_count, 2)

    def test_24_vehicle_license_action(self):
        action = self.vehicle.action_view_vehicle_licenses()
        self.assertEqual(action["res_model"], "fleetone.vehicle.license")

    def test_25_vehicle_permit_action(self):
        action = self.vehicle.action_view_permits()
        self.assertEqual(action["res_model"], "fleetone.permit")

    def test_26_primary_vehicle_document_actions(self):
        self.vehicle._compute_primary_vehicle_documents()
        self.assertTrue(self.vehicle.primary_vehicle_license_id)
        self.assertTrue(self.vehicle.primary_permit_id)

    def test_27_partner_forward_counts_are_live(self):
        partner = self.env["res.partner"].create({"name": "License Owner Test"})
        self.vehicle_license.write({"ownership_partner_id": partner.id})
        partner._compute_license_cert_counts()
        self.assertGreaterEqual(partner.vehicle_license_count, 1)

    def test_28_employee_compatibility_model_is_sql_view(self):
        self.assertFalse(self.env["fleetone.employee.license"]._auto)

    def test_29_employee_compatibility_is_not_parallel_engine(self):
        fields_map = self.env["fleetone.employee.license"]._fields
        self.assertIn("source_model", fields_map)
        self.assertIn("source_id", fields_map)

    def test_30_settings_contract_is_present(self):
        settings = self.env["res.config.settings"]._fields
        for name in (
            "fleetone_license_expiring_soon_days",
            "fleetone_license_enable_auto_activity",
            "fleetone_license_enable_unit_documents",
            "fleetone_license_default_document_priority",
        ):
            self.assertIn(name, settings)


# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneVehicleCost(TransactionCase):

    def test_01_native_service_model_enriched(self):
        fields_map = self.env["fleet.vehicle.log.services"]._fields
        for field_name in (
            "cost_code_id",
            "department_id",
            "location_id",
            "internal_reference",
            "note_internal",
            "is_large_cost",
            "large_cost_threshold",
            "approval_required",
        ):
            self.assertIn(field_name, fields_map)

    def test_02_native_contract_model_enriched(self):
        fields_map = self.env["fleet.vehicle.log.contract"]._fields
        for field_name in (
            "cost_code_id",
            "department_id",
            "location_id",
            "internal_reference",
            "note_internal",
            "is_large_cost",
            "large_cost_threshold",
            "approval_required",
        ):
            self.assertIn(field_name, fields_map)

    def test_03_native_company_currency_contract_preserved(self):
        for model_name in ("fleet.vehicle.log.services", "fleet.vehicle.log.contract"):
            fields_map = self.env[model_name]._fields
            self.assertIn("company_id", fields_map)
            self.assertIn("currency_id", fields_map)

    def test_04_company_cost_settings_exist(self):
        fields_map = self.env["res.company"]._fields
        for field_name in (
            "fleetone_cost_large_cost_threshold",
            "fleetone_cost_default_cost_code_id",
            "fleetone_cost_analytics_months_back",
            "fleetone_cost_enable_large_cost_alert",
        ):
            self.assertIn(field_name, fields_map)


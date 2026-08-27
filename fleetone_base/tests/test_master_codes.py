from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneMasterCodes(TransactionCase):
    def test_master_models_exist(self):
        models = [
            "fleetone.class.code", "fleetone.cost.code", "fleetone.department",
            "fleetone.highway.tax.code", "fleetone.location", "fleetone.pm.group",
            "fleetone.price.level", "fleetone.tax.code", "fleetone.terms.code",
            "fleetone.unit.status",
        ]
        for model_name in models:
            self.assertIn(model_name, self.env)
            model = self.env[model_name]
            for field_name in ("code", "name", "active", "sequence", "description", "company_id"):
                self.assertIn(field_name, model._fields)

    def test_code_normalization_and_company_uniqueness(self):
        Department = self.env["fleetone.department"].with_context(active_test=False)
        record = Department.create({"code": "  ops-x  ", "name": "Operations X"})
        self.assertEqual(record.code, "OPS-X")
        with self.assertRaises(ValidationError):
            Department.create({"code": "ops-x", "name": "Duplicate"})

    def test_shared_code_uniqueness(self):
        Status = self.env["fleetone.unit.status"].with_context(active_test=False)
        Status.create({"code": "SHARED-X", "name": "Shared X", "company_id": False})
        with self.assertRaises(ValidationError):
            Status.create({"code": "shared-x", "name": "Shared X Duplicate", "company_id": False})

    def test_original_default_xmlids_still_resolve(self):
        for xmlid in (
            "fleetone_base.fleetone_class_code_light_duty",
            "fleetone_base.fleetone_unit_status_active",
            "fleetone_base.fleetone_department_operations",
            "fleetone_base.fleetone_location_main_yard",
            "fleetone_base.fleetone_pm_group_a_service",
            "fleetone_base.fleetone_cost_code_pm",
            "fleetone_base.fleetone_tax_code_standard",
            "fleetone_base.fleetone_terms_code_net_30",
            "fleetone_base.fleetone_price_level_standard",
        ):
            self.assertTrue(self.env.ref(xmlid, raise_if_not_found=False), xmlid)

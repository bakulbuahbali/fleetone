from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneVehicleAndSettings(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.vehicle_brand = cls.env["fleet.vehicle.model.brand"].create({
            "name": "FleetOne Test Brand",
        })
        cls.vehicle_model = cls.env["fleet.vehicle.model"].create({
            "name": "FleetOne Test Model",
            "brand_id": cls.vehicle_brand.id,
        })

    def test_unit_master_contract_fields_exist(self):
        Vehicle = self.env["fleet.vehicle"]
        expected = {
            "fleetone_unit_id", "fleetone_class_id", "fleetone_status_id",
            "fleetone_department_id", "fleetone_location_id", "fleetone_customer_id",
            "fleetone_purchase_vendor_id", "fleetone_pm_group_id", "fleetone_cost_code_id",
            "fleetone_tax_code_id", "fleetone_terms_code_id", "fleetone_price_level_id",
            "fleetone_gvw", "fleetone_axle_count", "fleetone_primary_meter_type",
            "fleetone_tank_capacity", "fleetone_highway_tax_code_id",
            "fleetone_purchase_date", "fleetone_disposal_date", "fleetone_insurance_expiry",
            "fleetone_warranty_start", "fleetone_warranty_end", "fleetone_internal_notes",
        }
        self.assertFalse(expected - set(Vehicle._fields))

    def test_company_master_default_is_company_specific(self):
        class_code = self.env["fleetone.class.code"].create({
            "code": "DEF-X", "name": "Default X", "company_id": self.env.company.id,
        })
        settings = self.env["res.config.settings"].create({})
        settings.fleetone_default_class_id = class_code
        self.assertEqual(self.env.company.fleetone_default_class_id, class_code)

    def test_professional_base_views_are_loaded(self):
        for xmlid in (
            "fleetone_base.fleet_vehicle_view_form_inherit_fleetone_base",
            "fleetone_base.fleet_vehicle_view_tree_inherit_fleetone_base",
            "fleetone_base.fleet_vehicle_view_search_inherit_fleetone_base",
            "fleetone_base.view_partner_form_inherit_fleetone_base",
            "fleetone_base.view_company_form_inherit_fleetone",
            "fleetone_base.res_config_settings_view_form_fleetone",
        ):
            self.assertTrue(self.env.ref(xmlid, raise_if_not_found=False), xmlid)

    def test_unit_id_normalization_and_validation(self):
        vehicle = self.env["fleet.vehicle"].create({
            "model_id": self.vehicle_model.id,
            "fleetone_unit_id": "  unit-01  ",
        })
        self.assertEqual(vehicle.fleetone_unit_id, "UNIT-01")
        with self.assertRaises(ValidationError):
            self.env["fleet.vehicle"].create({
                "model_id": vehicle.model_id.id,
                "fleetone_unit_id": "ABCDEFGHIJKLM",
            })

    def test_vehicle_lifecycle_date_validation(self):
        with self.assertRaises(ValidationError):
            self.env["fleet.vehicle"].create({
                "model_id": self.vehicle_model.id,
                "fleetone_unit_id": "DATE-ERR",
                "fleetone_purchase_date": "2026-06-01",
                "fleetone_disposal_date": "2026-05-01",
            })

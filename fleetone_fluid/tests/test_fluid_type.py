# -*- coding: utf-8 -*-
from odoo.exceptions import ValidationError
from odoo.tests import tagged

from .common import FluidCommonCase


@tagged("post_install", "-at_install")
class TestFluidType(FluidCommonCase):
    def test_01_code_is_normalized(self):
        self.assertEqual(self.fluid_type.code, "TEST_COOLANT")

    def test_02_type_defaults_to_current_company(self):
        rec = self.env["fleetone.fluid.type"].create({
            "name": "Brake Fluid", "code": "brake", "category": "brake",
            "uom_id": self.uom.id, "integration_mode": "external", "meter_required": False,
        })
        self.assertEqual(rec.company_id, self.company)

    def test_03_shared_type_is_supported(self):
        rec = self.env["fleetone.fluid.type"].create({
            "name": "Shared Washer", "code": "WASHER_SHARED", "company_id": False,
            "category": "washer", "uom_id": self.uom.id, "integration_mode": "external",
            "meter_required": False,
        })
        self.assertFalse(rec.company_id)

    def test_04_invalid_code_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.fluid.type"].create({
                "name": "Bad", "code": "###", "category": "other",
                "uom_id": self.uom.id, "integration_mode": "external", "meter_required": False,
            })

    def test_05_duplicate_company_code_is_rejected(self):
        with self.assertRaises(Exception):
            self.env["fleetone.fluid.type"].create({
                "name": "Duplicate", "code": self.fluid_type.code,
                "company_id": self.company.id, "category": "coolant",
                "uom_id": self.uom.id, "integration_mode": "external", "meter_required": False,
            })

    def test_06_negative_quantity_threshold_rejected(self):
        with self.assertRaises(Exception):
            self.fluid_type.write({"max_quantity_per_ticket": -1})

    def test_07_negative_meter_delta_threshold_rejected(self):
        with self.assertRaises(Exception):
            self.fluid_type.write({"minimum_meter_delta": -1})

    def test_08_negative_consumption_threshold_rejected(self):
        with self.assertRaises(Exception):
            self.fluid_type.write({"max_consumption_per_100": -1})

    def test_09_fuel_categories_are_not_owned_here(self):
        keys = dict(self.env["fleetone.fluid.type"]._fields["category"].selection)
        self.assertNotIn("diesel", keys)
        self.assertNotIn("gasoline", keys)
        self.assertNotIn("fuel", keys)

    def test_10_type_has_inventory_and_external_modes(self):
        keys = dict(self.env["fleetone.fluid.type"]._fields["integration_mode"].selection)
        self.assertIn("stock", keys)
        self.assertIn("external", keys)

    def test_11_seed_engine_oil_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.fluid_type_engine_oil"))

    def test_12_seed_def_exists_without_fuel_engine(self):
        self.assertEqual(self.env.ref("fleetone_fluid.fluid_type_def").category, "def")

    def test_13_odoo19_volume_uoms_share_common_reference(self):
        millilitre = self.env.ref("uom.product_uom_milliliter")
        self.assertTrue(self.uom._has_common_reference(millilitre))

    def test_14_odoo19_incompatible_uom_is_rejected_by_reference_contract(self):
        unit = self.env.ref("uom.product_uom_unit")
        self.assertFalse(self.uom._has_common_reference(unit))



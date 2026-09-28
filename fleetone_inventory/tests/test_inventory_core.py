# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, ValidationError
from odoo.tests.common import tagged

from .common import FleetOneInventoryCase


@tagged("post_install", "-at_install")
class TestFleetOneInventoryCore(FleetOneInventoryCase):
    def test_01_required_models_registered(self):
        for model in (
            "fleetone.part", "fleetone.inventory.bin", "fleetone.inventory.master",
            "fleetone.inventory.adjustment", "fleetone.inventory.quick.receive",
            "fleetone.inventory.return", "fleetone.inventory.transaction",
        ):
            self.assertTrue(self.env.registry.get(model), model)

    def test_02_part_created_draft_then_activated(self):
        self.assertEqual(self.part.state, "active")

    def test_03_part_cannot_be_created_active(self):
        product = self.env["product.product"].create({
            "name": "Bypass Part", "default_code": "F13-BYPASS", "is_storable": True,
            "company_id": self.company.id,
        })
        with self.assertRaises(AccessError):
            self.env["fleetone.part"].create({
                "product_id": product.id, "company_id": self.company.id, "state": "active",
            })

    def test_04_part_requires_stockable_product(self):
        product = self.env["product.product"].create({
            "name": "Non Stock Part", "default_code": "F13-NONSTOCK",
            "is_storable": False, "company_id": self.company.id,
        })
        with self.assertRaises(ValidationError):
            self.env["fleetone.part"].create({"product_id": product.id, "company_id": self.company.id})

    def test_05_duplicate_product_profile_rejected(self):
        with self.assertRaises(Exception):
            self.env["fleetone.part"].create({
                "product_id": self.product.id, "company_id": self.company.id,
            })

    def test_06_part_code_is_product_internal_reference(self):
        self.assertEqual(self.part.code, self.product.default_code)

    def test_07_bin_code_normalized(self):
        bin_rec = self.env["fleetone.inventory.bin"].create({
            "company_id": self.company.id, "location_id": self.location.id,
            "code": " a-01 ", "name": "Aisle A Shelf 01",
        })
        self.assertEqual(bin_rec.code, "A-01")

    def test_08_bin_rejects_non_internal_location(self):
        supplier = self.env.ref("stock.stock_location_suppliers")
        with self.assertRaises(ValidationError):
            self.env["fleetone.inventory.bin"].create({
                "company_id": self.company.id, "location_id": supplier.id,
                "code": "BAD", "name": "Bad Bin",
            })

    def test_09_inventory_master_unique_per_part_location(self):
        self.env["fleetone.inventory.master"].create({
            "company_id": self.company.id, "part_id": self.part.id, "location_id": self.location.id,
        })
        with self.assertRaises(Exception):
            self.env["fleetone.inventory.master"].create({
                "company_id": self.company.id, "part_id": self.part.id, "location_id": self.location.id,
            })

    def test_10_inventory_master_rejects_high_below_low(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.inventory.master"].create({
                "company_id": self.company.id, "part_id": self.part.id,
                "location_id": self.location.id, "low_level": 10.0, "high_level": 5.0,
            })

    def test_11_inventory_master_uses_company_defaults(self):
        self.company.write({
            "fleetone_inventory_default_low_level": 2.0,
            "fleetone_inventory_default_high_level": 8.0,
        })
        profile = self.env["fleetone.inventory.master"].create({
            "company_id": self.company.id, "part_id": self.part.id, "location_id": self.location.id,
        })
        self.assertEqual(profile.low_level, 2.0)
        self.assertEqual(profile.high_level, 8.0)

    def test_12_company_default_high_must_not_be_below_low(self):
        with self.assertRaises(ValidationError):
            self.company.write({
                "fleetone_inventory_default_low_level": 9.0,
                "fleetone_inventory_default_high_level": 3.0,
            })

@tagged("post_install", "-at_install")
class TestFleetOneInventoryCoreHardening(FleetOneInventoryCase):
    def test_13_inventory_master_owns_location_average_cost(self):
        profile = self.env["fleetone.inventory.master"].create({
            "company_id": self.company.id,
            "part_id": self.part.id,
            "location_id": self.location.id,
        })
        self.assertIn("average_cost", profile._fields)
        self.assertIn("cost_quantity_basis", profile._fields)
        self.assertGreaterEqual(profile.average_cost, 0.0)

    def test_14_inventory_master_cost_direct_write_denied(self):
        profile = self.env["fleetone.inventory.master"].create({
            "company_id": self.company.id,
            "part_id": self.part.id,
            "location_id": self.location.id,
        })
        with self.assertRaises(AccessError):
            profile.write({"average_cost": 99.0})

    def test_15_active_part_product_identity_cannot_bypass_part_guard(self):
        with self.assertRaises(AccessError):
            self.product.write({"default_code": "F13-BYPASS-ACTIVE"})

    def test_16_bin_requires_fleetone_enabled_internal_location(self):
        location = self.env["stock.location"].create({
            "name": "Inventory Not Enabled",
            "location_id": self.warehouse.view_location_id.id,
            "usage": "internal",
            "company_id": self.company.id,
        })
        with self.assertRaises(ValidationError):
            self.env["fleetone.inventory.bin"].create({
                "company_id": self.company.id,
                "location_id": location.id,
                "code": "NO-F13",
                "name": "Not Enabled",
            })

    def test_17_location_cannot_disable_with_active_inventory_profile(self):
        self.env["fleetone.inventory.master"].create({
            "company_id": self.company.id,
            "part_id": self.part.id,
            "location_id": self.location.id,
        })
        with self.assertRaises(ValidationError):
            self.location.write({"fleetone_inventory_enabled": False})

    def test_18_inventory_master_primary_and_alternate_supplier_fields(self):
        self.assertIn("preferred_vendor_id", self.env["fleetone.inventory.master"]._fields)
        self.assertIn("alternate_vendor_id", self.env["fleetone.inventory.master"]._fields)


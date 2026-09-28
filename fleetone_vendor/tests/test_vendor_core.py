
# -*- coding: utf-8 -*-
from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneVendorCore(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.partner = cls.env["res.partner"].create(
            {"name": "Vendor Core Test", "is_company": True, "zip": "80231"}
        )
        cls.vendor = cls.env["fleetone.vendor"].create(
            {
                "partner_id": cls.partner.id,
                "company_id": cls.company.id,
                "code": " v-test ",
                "is_outside_repair_vendor": True,
            }
        )

    def test_01_vendor_code_normalized(self):
        self.assertEqual(self.vendor.code, "V-TEST")

    def test_02_partner_becomes_supplier(self):
        self.assertGreaterEqual(self.partner.supplier_rank, 1)

    def test_03_duplicate_vendor_code_rejected(self):
        partner2 = self.env["res.partner"].create({"name": "Vendor Duplicate", "is_company": True})
        with self.assertRaises(Exception):
            self.env["fleetone.vendor"].create(
                {"partner_id": partner2.id, "company_id": self.company.id, "code": "v-test"}
            )

    def test_04_partial_zip_lookup(self):
        result = self.env["fleetone.vendor"].find_vendors_by_zip("802")
        self.assertIn(self.vendor, result)

    def test_05_zip_coverage_prefix_lookup(self):
        self.env["fleetone.vendor.zip.coverage"].create(
            {
                "vendor_id": self.vendor.id,
                "company_id": self.company.id,
                "coverage_type": "zip_single",
                "zip": "94107",
            }
        )
        result = self.env["fleetone.vendor"].find_vendors_by_zip("941")
        self.assertIn(self.vendor, result)

    def test_06_price_level_pricing(self):
        level = self.env["fleetone.vendor.price.level"].create(
            {
                "code": "TST",
                "name": "Test Pricing",
                "company_id": self.company.id,
                "labor_rate": 100.0,
                "parts_markup_pct": 20.0,
            }
        )
        self.assertEqual(level.parts_markup_percent, 20.0)
        self.assertAlmostEqual(level.compute_parts_sale_price(100.0), 120.0, places=2)
        self.assertAlmostEqual(level.compute_labor_amount(2.5), 250.0, places=2)

    def test_07_terms_due_date(self):
        terms = self.env["fleetone.vendor.terms"].create(
            {
                "code": "N15X",
                "name": "Net 15 Test",
                "company_id": self.company.id,
                "terms_type": "net",
                "due_days": 15,
            }
        )
        self.assertEqual(
            terms.compute_due_date(fields.Date.from_string("2026-01-01")),
            fields.Date.from_string("2026-01-16"),
        )

    def test_08_vendor_tax_reference_onchange_semantics(self):
        base_tax = self.env["fleetone.tax.code"].create(
            {
                "code": "VTX",
                "name": "Vendor Base Tax",
                "company_id": self.company.id,
                "tax_rate": 11.0,
            }
        )
        self.vendor.tax_code_id = base_tax
        self.vendor._onchange_tax_code_id()
        self.assertEqual(self.vendor.tax_rate, 11.0)


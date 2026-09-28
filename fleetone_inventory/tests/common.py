# -*- coding: utf-8 -*-
"""Reusable runtime fixtures for FleetOne Inventory tests."""

from odoo.tests.common import TransactionCase


class FleetOneInventoryCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.warehouse = cls.env["stock.warehouse"].search(
            [("company_id", "=", cls.company.id)], limit=1
        )
        if not cls.warehouse:
            cls.warehouse = cls.env["stock.warehouse"].create(
                {"name": "Inventory Test Warehouse", "code": "F13T", "company_id": cls.company.id}
            )
        cls.location = cls.warehouse.lot_stock_id
        cls.location.write({"fleetone_inventory_enabled": True})

        cls.vendor_partner = cls.env["res.partner"].create(
            {"name": "FleetOne Inventory Test Supplier", "is_company": True}
        )
        cls.vendor = cls.env["fleetone.vendor"].create(
            {
                "partner_id": cls.vendor_partner.id,
                "company_id": cls.company.id,
                "code": "INV-TST",
                "is_parts_supplier": True,
            }
        )

        cls.product = cls.env["product.product"].create(
            {
                "name": "FleetOne Inventory Test Part",
                "default_code": "F13-PART-001",
                "is_storable": True,
                "company_id": cls.company.id,
            }
        )
        cls.part = cls.env["fleetone.part"].create(
            {
                "company_id": cls.company.id,
                "product_id": cls.product.id,
                "preferred_vendor_id": cls.vendor.id,
            }
        )
        cls.part.action_activate()


# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase


class ToolInventoryCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.Category = cls.env["fleetone.tool.category"].sudo()
        cls.Tool = cls.env["fleetone.tool.inventory"].sudo()
        cls.category = cls.Category.create({
            "name": "Runtime Test Tools", "code": "RT-TOOLS",
            "company_id": cls.company.id, "requires_serial": True,
            "requires_inspection": True, "inspection_interval_days": 30,
            "requires_calibration": True, "calibration_interval_days": 90,
        })
        cls.stock_location = cls.env["stock.location"].sudo().search([
            ("usage", "=", "internal"), "|", ("company_id", "=", False), ("company_id", "=", cls.company.id)
        ], limit=1)
        cls.tool = cls.Tool.create({
            "name": "Runtime Test Diagnostic Meter",
            "company_id": cls.company.id,
            "category_id": cls.category.id,
            "category": "measurement",
            "tool_type": "meter",
            "serial_number": "RT-SN-0001",
            "asset_tag": "RT-ASSET-0001",
            "criticality": "high",
            "stock_location_id": cls.stock_location.id if cls.stock_location else False,
            "purchase_price": 100.0,
            "replacement_cost": 150.0,
        })

    def new_tool(self, suffix, **extra):
        vals = {
            "name": f"Runtime Tool {suffix}",
            "company_id": self.company.id,
            "category_id": self.category.id,
            "serial_number": f"RT-SN-{suffix}",
            "asset_tag": f"RT-ASSET-{suffix}",
            "stock_location_id": self.stock_location.id if self.stock_location else False,
        }
        vals.update(extra)
        return self.Tool.create(vals)

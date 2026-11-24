

# -*- coding: utf-8 -*-
from odoo import fields, models, _
from .common import require_repair_viewer

class FleetOneVendor(models.Model):
    _inherit = "fleetone.vendor"

    repair_order_count = fields.Integer(compute="_compute_repair_order_count")

    def _compute_repair_order_count(self):
        Order = self.env["fleetone.repair.order"]
        Labor = self.env["fleetone.repair.labor"]
        for vendor in self:
            order_ids = set(Order.search([("vendor_id","=",vendor.id)]).ids)
            order_ids.update(Labor.search([("vendor_id","=",vendor.id)]).mapped("repair_order_id").ids)
            vendor.repair_order_count = len(order_ids)

    def action_view_repair_orders(self):
        self.ensure_one(); require_repair_viewer(self.env)
        labor_order_ids = self.env["fleetone.repair.labor"].search([("vendor_id","=",self.id)]).mapped("repair_order_id").ids
        return {"type":"ir.actions.act_window","name":_("Vendor Repair Orders"),
                "res_model":"fleetone.repair.order","view_mode":"list,form",
                "domain":["|",("vendor_id","=",self.id),("id","in",labor_order_ids)]}



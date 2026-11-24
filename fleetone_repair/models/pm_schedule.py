

# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError
from .common import require_repair_viewer, require_repair_user
from odoo.fields import Command

class FleetOneVehiclePMSchedule(models.Model):
    _inherit = "fleetone.vehicle.pm.schedule"

    repair_order_count = fields.Integer(compute="_compute_repair_order_count")

    def _compute_repair_order_count(self):
        Order = self.env["fleetone.repair.order"]
        for rec in self:
            rec.repair_order_count = Order.search_count([("pm_schedule_ids", "in", rec.id)])

    def action_view_repair_orders(self):
        self.ensure_one()
        require_repair_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Repair Orders"),
            "res_model": "fleetone.repair.order",
            "view_mode": "list,form",
            "domain": [("pm_schedule_ids", "in", self.id)],
        }

    def action_create_repair_order(self):
        require_repair_user(self.env)
        return {"type": "ir.actions.act_window", "name": _("Selected PM — Generate / Reuse Repair Orders"),
                "res_model": "fleetone.repair.due.pm.wizard", "view_mode": "form", "target": "new",
                "context": {"default_schedule_ids": [Command.set(self.ids)]}}



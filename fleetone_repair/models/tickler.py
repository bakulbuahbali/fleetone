

# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError
from .common import require_repair_viewer, require_repair_user
from odoo.fields import Command

class FleetOneVehicleTickler(models.Model):
    _inherit = "fleetone.vehicle.tickler"

    repair_order_count = fields.Integer(compute="_compute_repair_order_count")

    def _compute_repair_order_count(self):
        Order = self.env["fleetone.repair.order"]
        for rec in self:
            rec.repair_order_count = Order.search_count([("tickler_ids", "in", rec.id)])

    def action_view_repair_orders(self):
        self.ensure_one()
        require_repair_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Repair Orders"),
            "res_model": "fleetone.repair.order",
            "view_mode": "list,form",
            "domain": [("tickler_ids", "in", self.id)],
        }

    def action_create_repair_order(self):
        self.ensure_one()
        require_repair_user(self.env)
        if self.state != "open":
            raise UserError(_("Only an Open Tickler can create a Repair Order."))
        payload = self._prepare_repair_bridge_payload()
        order = self.env["fleetone.repair.order"].create({
            "company_id": self.company_id.id,
            "vehicle_id": self.vehicle_id.id,
            "tickler_ids": [Command.set(self.ids)],
            "job_ids": [Command.create({
                "repair_code_id": payload["repair_code_id"],
                "tickler_id": self.id,
                "description": payload.get("description") or payload.get("name"),
            })],
        })
        self._create_event("repair_handoff", _("Repair Order %s created from Tickler.") % order.name)
        return {"type": "ir.actions.act_window", "name": _("Repair Order"),
                "res_model": "fleetone.repair.order", "res_id": order.id,
                "view_mode": "form", "target": "current"}



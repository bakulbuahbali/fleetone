

# -*- coding: utf-8 -*-
"""Consume the Tickler-owned repair handoff package after Repair is installed."""

from collections import defaultdict

from odoo import fields, models, _
from odoo.exceptions import UserError
from odoo.fields import Command

from .common import require_repair_user


class FleetOneTicklerRepairPackageWizard(models.TransientModel):
    _inherit = "fleetone.tickler.repair.package.wizard"

    repair_type = fields.Selection([("inside", "Inside Repair"), ("outside", "Outside Repair")], required=True,
        default=lambda self: self.env["fleetone.repair.order"]._default_repair_type())
    vendor_id = fields.Many2one("fleetone.vendor", domain="[('active','=',True),('is_outside_repair_vendor','=',True)]")

    def action_create_repair_orders(self):
        """Create one Repair Order per Unit from the selected Tickler handoff set."""
        self.ensure_one()
        require_repair_user(self.env)
        selected = self.line_ids.filtered("selected").mapped("tickler_id")
        if not selected:
            raise UserError(_("Select at least one Tickler."))

        by_vehicle = defaultdict(lambda: self.env["fleetone.vehicle.tickler"])
        for tickler in selected:
            by_vehicle[tickler.vehicle_id.id] |= tickler
        order_ids = set()
        for vehicle_id in sorted(by_vehicle):
            action = self.env["fleetone.repair.due.tickler.wizard"].create({
                "vehicle_id": vehicle_id, "repair_type": self.repair_type, "vendor_id": self.vendor_id.id,
                "tickler_ids": [Command.set(by_vehicle[vehicle_id].ids)],
            }).action_create_repair_order()
            if action.get("res_id"):
                order_ids.add(action["res_id"])
            else:
                order_ids.update(action["domain"][0][2])
        orders = self.env["fleetone.repair.order"].browse(sorted(order_ids))
        if len(orders) == 1:
            return {
                "type": "ir.actions.act_window",
                "name": _("Repair Order"),
                "res_model": "fleetone.repair.order",
                "res_id": orders.id,
                "view_mode": "form",
                "target": "current",
            }
        return {
            "type": "ir.actions.act_window",
            "name": _("Repair Orders from Ticklers"),
            "res_model": "fleetone.repair.order",
            "view_mode": "list,form",
            "domain": [("id", "in", orders.ids)],
            "target": "current",
        }



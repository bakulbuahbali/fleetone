# -*- coding: utf-8 -*-
"""Consume the Tickler-owned repair handoff package after Repair is installed."""

from collections import defaultdict

from odoo import models, _
from odoo.exceptions import UserError
from odoo.fields import Command

from .common import require_repair_user


class FleetOneTicklerRepairPackageWizard(models.TransientModel):
    _inherit = "fleetone.tickler.repair.package.wizard"

    def action_create_repair_orders(self):
        """Create one Repair Order per Unit from the selected Tickler handoff set."""
        self.ensure_one()
        require_repair_user(self.env)
        selected = self.line_ids.filtered("selected").mapped("tickler_id")
        if not selected:
            raise UserError(_("Select at least one Tickler."))

        by_vehicle = defaultdict(lambda: self.env["fleetone.vehicle.tickler"])
        for tickler in selected:
            if tickler.state != "open":
                raise UserError(_("Only Open Ticklers can be converted to Repair Orders."))
            by_vehicle[tickler.vehicle_id.id] |= tickler

        orders = self.env["fleetone.repair.order"]
        for vehicle_id, ticklers in by_vehicle.items():
            vehicle = self.env["fleet.vehicle"].browse(vehicle_id)
            commands = []
            for tickler in ticklers:
                payload = tickler._prepare_repair_bridge_payload()
                commands.append(Command.create({
                    "repair_code_id": payload["repair_code_id"],
                    "tickler_id": tickler.id,
                    "description": payload.get("description") or payload.get("name"),
                }))
            order = self.env["fleetone.repair.order"].create({
                "company_id": vehicle.company_id.id,
                "vehicle_id": vehicle.id,
                "tickler_ids": [Command.set(ticklers.ids)],
                "job_ids": commands,
            })
            orders |= order
            ticklers._create_event(
                "repair_handoff",
                _("Repair Order %s created from Tickler handoff package.") % order.name,
            )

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


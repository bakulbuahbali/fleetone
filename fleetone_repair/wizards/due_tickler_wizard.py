# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.addons.fleetone_repair.models.common import require_repair_user

class FleetOneRepairDueTicklerWizard(models.TransientModel):
    _name = "fleetone.repair.due.tickler.wizard"
    _description = "Create Repair Order from Due Ticklers"

    vehicle_id = fields.Many2one("fleet.vehicle", required=True, domain="[('fleetone_unit_id','!=',False)]")
    tickler_ids = fields.Many2many(
        "fleetone.vehicle.tickler", string="Due Ticklers",
        domain="[('vehicle_id','=',vehicle_id),('state','=','open'),('status','in',['warning','due','overdue','escalated'])]",
    )

    def action_create_repair_order(self):
        self.ensure_one(); require_repair_user(self.env)
        if not self.tickler_ids:
            raise UserError(_("Select at least one Due Tickler."))
        order = self.env["fleetone.repair.order"].create({
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.vehicle_id.company_id.id,
            "tickler_ids": [Command.set(self.tickler_ids.ids)],
            "job_ids": [Command.create({
                "repair_code_id": t.repair_code_id.id,
                "tickler_id": t.id,
                "description": t.description or t.name,
            }) for t in self.tickler_ids],
        })
        return {"type":"ir.actions.act_window","res_model":"fleetone.repair.order","res_id":order.id,"view_mode":"form"}


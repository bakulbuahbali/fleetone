# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError
from ..models.common import require_workshop_supervisor


class FleetOneWorkshopCompleteWizard(models.TransientModel):
    _name = "fleetone.workshop.complete.wizard"
    _description = "Complete Workshop Execution"

    workshop_order_id = fields.Many2one("fleetone.workshop.order", required=True, readonly=True)
    completion_note = fields.Text(required=True)
    open_repair_close_after = fields.Boolean(default=True, string="Open Repair Close Workflow")

    def action_confirm(self):
        self.ensure_one()
        require_workshop_supervisor(self.env)
        order = self.workshop_order_id
        if order.state != "qa":
            raise UserError(_("Workshop Order must be in Quality Check."))
        order.with_context(_fleetone_workshop_state_write=True).write({"completion_note": self.completion_note})
        order.action_complete()
        if self.open_repair_close_after:
            return order.action_open_repair_close()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.workshop.order", "res_id": order.id, "view_mode": "form", "target": "current"}


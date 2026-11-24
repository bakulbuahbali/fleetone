
# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError

from ..models.common import require_tickler_user


class FleetOneTicklerCloseWizard(models.TransientModel):
    _name = "fleetone.tickler.close.wizard"
    _description = "Resolve FleetOne Tickler"

    resolution_note = fields.Text(required=True, string="Resolution / Evidence")

    def action_confirm(self):
        self.ensure_one()
        require_tickler_user(self.env)
        if self.env.context.get("active_model") != "fleetone.vehicle.tickler":
            raise UserError(_("Resolve Tickler wizard must be opened from Ticklers."))
        ticklers = self.env["fleetone.vehicle.tickler"].browse(self.env.context.get("active_ids", [])).exists()
        if not ticklers:
            raise UserError(_("Select at least one Tickler."))
        ticklers._action_resolve(note=self.resolution_note)
        return {"type": "ir.actions.act_window_close"}




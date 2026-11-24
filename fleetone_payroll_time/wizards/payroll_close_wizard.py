# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError
from ..models.common import require_payroll_manager

class FleetOnePayrollCloseWizard(models.TransientModel):
    _name = "fleetone.payroll.close.wizard"
    _description = "FleetOne Payroll Period Close Wizard"

    period_id = fields.Many2one("fleetone.payroll.period", required=True, ondelete="cascade")
    close_reason = fields.Text(required=True, string="Closing / Sign-off Note")

    def action_close_period(self):
        self.ensure_one(); require_payroll_manager(self.env)
        if self.period_id.state != "validated":
            raise UserError(_("Only a Validated Payroll Period can be closed."))
        self.period_id._close_period(self.close_reason)
        return {"type":"ir.actions.act_window","res_model":"fleetone.payroll.period","res_id":self.period_id.id,"view_mode":"form","target":"current"}


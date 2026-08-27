# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError, ValidationError

from ..models.common import internal_context, require_violation_user


class FleetOneViolationAppealWizard(models.TransientModel):
    _name = "fleetone.violation.appeal.wizard"
    _description = "Submit FleetOne Violation Appeal"

    violation_id = fields.Many2one("fleetone.driver.violation", required=True, readonly=True)
    appeal_date = fields.Date(required=True, default=fields.Date.context_today)
    requested_outcome = fields.Selection(
        [("dismiss","Dismiss Violation"),("reduce","Reduce Fine / Points"),("review","Review Evidence")],
        default="review", required=True,
    )
    reason = fields.Text(required=True)

    def action_submit(self):
        self.ensure_one(); require_violation_user(self.env)
        violation=self.violation_id
        if violation.state not in ("confirmed","settled","paid"):
            raise UserError(_("Only a confirmed Violation can be appealed."))
        if violation.appeal_deadline and self.appeal_date>violation.appeal_deadline:
            raise ValidationError(_("Appeal Date is later than the documented Appeal Deadline."))
        appeal=self.env["fleetone.violation.appeal"].sudo().with_context(**internal_context()).create({
            "violation_id":violation.id,
            "appeal_date":self.appeal_date,
            "requested_outcome":self.requested_outcome,
            "reason":self.reason.strip(),
        })
        violation._set_state("appealed")
        violation._create_event("appealed",_("Appeal %s submitted.") % appeal.name,reason=self.reason.strip())
        return {"type":"ir.actions.act_window","name":_("Violation Appeal"),"res_model":"fleetone.violation.appeal","res_id":appeal.id,"view_mode":"form","target":"current"}

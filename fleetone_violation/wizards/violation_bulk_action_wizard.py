# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError

from ..models.common import require_violation_manager, require_violation_user


class FleetOneViolationBulkActionWizard(models.TransientModel):
    _name = "fleetone.violation.bulk.action.wizard"
    _description = "FleetOne Violation Bulk Action"

    violation_ids = fields.Many2many(
        "fleetone.driver.violation",
        "f1_violation_bulk_wiz_rel",
        "wizard_id",
        "violation_id",
        string="Violations",
        required=True,
    )
    action_type = fields.Selection(
        [("submit_review","Submit for Review"),("confirm","Confirm"),("close","Close Eligible"),("reassign_owner","Reassign Case Owner")],
        required=True,
        default="submit_review",
    )
    responsible_user_id = fields.Many2one("res.users", domain="[('share', '=', False)]")
    reason = fields.Text(required=True)

    def action_apply(self):
        self.ensure_one(); require_violation_user(self.env)
        if not self.violation_ids:
            raise UserError(_("Select at least one Violation."))
        if self.action_type=="submit_review":
            self.violation_ids.action_submit_review()
        elif self.action_type=="confirm":
            self.violation_ids.action_confirm()
        elif self.action_type=="close":
            self.violation_ids.action_close()
        elif self.action_type=="reassign_owner":
            require_violation_manager(self.env)
            if not self.responsible_user_id:
                raise UserError(_("Select a new Case Owner."))
            for violation in self.violation_ids:
                if violation.state in ("closed","cancelled"):
                    continue
                violation.write({"responsible_user_id":self.responsible_user_id.id})
                violation._create_event("reassigned",_("Case Owner reassigned through bulk action."),reason=self.reason.strip())
        return {"type":"ir.actions.act_window_close"}

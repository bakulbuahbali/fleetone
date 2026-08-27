# -*- coding: utf-8 -*-
"""Immutable workflow/audit events for violation cases."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import is_internal_violation_operation, require_violation_viewer


class FleetOneViolationEvent(models.Model):
    _name = "fleetone.violation.event"
    _description = "FleetOne Violation Event"
    _order = "event_datetime desc, id desc"
    _rec_name = "message"
    _check_company_auto = True

    violation_id = fields.Many2one("fleetone.driver.violation", required=True, readonly=True, ondelete="cascade", index=True)
    line_id = fields.Many2one("fleetone.driver.violation.line", readonly=True, ondelete="set null", index=True)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    event_type = fields.Selection(
        [
            ("created","Created"),("updated","Updated"),("detail_added","Detail Added"),
            ("submitted","Submitted for Review"),("confirmed","Confirmed"),("appealed","Appealed"),
            ("appeal_review","Appeal Review"),("appeal_decided","Appeal Decided"),
            ("settlement_posted","Settlement Posted"),("paid","Paid"),("closed","Closed"),
            ("cancelled","Cancelled"),("reset","Reset to Draft"),("reassigned","Reassigned"),
            ("context_resolved","Operational Context Resolved"),
        ],
        required=True,
        readonly=True,
        index=True,
    )
    event_datetime = fields.Datetime(required=True, readonly=True, default=fields.Datetime.now, index=True)
    user_id = fields.Many2one("res.users", required=True, readonly=True, default=lambda self:self.env.user, ondelete="restrict")
    message = fields.Text(required=True, readonly=True)
    reason = fields.Text(readonly=True)

    @api.constrains("company_id","violation_id","line_id")
    def _check_scope(self):
        for event in self:
            if event.violation_id.company_id != event.company_id:
                raise ValidationError(_("Violation Event company must match its Violation."))
            if event.line_id and event.line_id.violation_id != event.violation_id:
                raise ValidationError(_("Violation Event Detail must belong to its Violation."))

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_violation_operation(self.env):
            raise AccessError(_("Violation Events are created only by controlled workflows."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Violation Events are immutable."))

    def unlink(self):
        raise AccessError(_("Violation Events are immutable."))

    def action_open_violation(self):
        self.ensure_one(); require_violation_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Violation"),"res_model":"fleetone.driver.violation","res_id":self.violation_id.id,"view_mode":"form","target":"current"}

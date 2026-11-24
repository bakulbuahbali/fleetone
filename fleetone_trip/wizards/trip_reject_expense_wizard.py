



# -*- coding: utf-8 -*-

from odoo import fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import internal_context, require_trip_manager


class FleetOneTripRejectExpenseWizard(models.TransientModel):
    _name = "fleetone.trip.reject.expense.wizard"
    _description = "Reject FleetOne Trip Expense"

    expense_id = fields.Many2one("fleetone.trip.expense", required=True, readonly=True)
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one(); require_trip_manager(self.env)
        if not self.reason or not self.reason.strip():
            raise ValidationError(_("A rejection reason is required."))
        expense = self.expense_id
        expense.with_context(**internal_context()).write({"state": "rejected", "rejection_reason": self.reason.strip(), "approved_by_id": self.env.user.id, "approved_at": fields.Datetime.now()})
        expense.trip_id._create_event("expense", _("Trip expense rejected: %s") % expense.display_name, reason=self.reason.strip(), expense=expense)
        return {"type": "ir.actions.act_window_close"}





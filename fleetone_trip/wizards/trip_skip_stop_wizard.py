



# -*- coding: utf-8 -*-

from odoo import fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import internal_context, require_trip_user


class FleetOneTripSkipStopWizard(models.TransientModel):
    _name = "fleetone.trip.skip.stop.wizard"
    _description = "Skip FleetOne Trip Stop"

    stop_id = fields.Many2one("fleetone.trip.stop", required=True, readonly=True)
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one(); require_trip_user(self.env)
        if not self.reason or not self.reason.strip():
            raise ValidationError(_("A skip reason is required."))
        stop = self.stop_id
        stop.with_context(**internal_context()).write({"state": "skipped", "skip_reason": self.reason.strip()})
        stop.trip_id._create_event("stop", _("Stop skipped: %s") % stop.display_name, reason=self.reason.strip(), stop=stop)
        return {"type": "ir.actions.act_window_close"}





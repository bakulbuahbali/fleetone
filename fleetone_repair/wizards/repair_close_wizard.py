

# -*- coding: utf-8 -*-
import math
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class FleetOneRepairCloseWizard(models.TransientModel):
    _name = "fleetone.repair.close.wizard"
    _description = "Close FleetOne Repair Order"

    repair_order_id = fields.Many2one("fleetone.repair.order", required=True, readonly=True)
    close_date = fields.Date(required=True, default=fields.Date.context_today)
    close_datetime = fields.Datetime(string="Actual Completion", required=True, default=fields.Datetime.now)
    actual_downtime_hours = fields.Float(string="Actual Downtime (Hours)", default=0.0)
    odometer = fields.Float(digits=(16, 2))
    hours = fields.Float(digits=(16, 2))
    other_meter = fields.Float(digits=(16, 2))
    complete_pm = fields.Boolean(default=True)
    resolve_ticklers = fields.Boolean(default=True)
    post_meter_reading = fields.Boolean(
        string="Post All Unit Meter Dimensions",
        default=True,
        help=(
            "Post each configured Unit meter dimension through FleetOne Meter. Inputs are lifetime summaries. "
            "Odometer uses Odometer/Distance, Hour Meter uses Hours, and Other/Cycles uses Other Meter."
        ),
    )
    note = fields.Text()

    @api.model_create_multi
    def create(self, vals_list):
        from datetime import datetime, time
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("close_date") and "close_datetime" not in vals:
                day = fields.Date.to_date(vals["close_date"])
                now = fields.Datetime.now()
                vals["close_datetime"] = now if day == now.date() else datetime.combine(day, time.max).replace(microsecond=0)
            prepared.append(vals)
        return super().create(prepared)

    def action_confirm(self):
        self.ensure_one()
        if any(not math.isfinite(v) or v < 0 for v in (self.odometer, self.hours, self.other_meter, self.actual_downtime_hours)):
            raise ValidationError(_("Meter values cannot be negative."))
        self.repair_order_id._close_from_wizard(self)
        return {"type":"ir.actions.act_window_close"}



# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import ValidationError

class FleetOneRepairCloseWizard(models.TransientModel):
    _name = "fleetone.repair.close.wizard"
    _description = "Close FleetOne Repair Order"

    repair_order_id = fields.Many2one("fleetone.repair.order", required=True, readonly=True)
    close_date = fields.Date(required=True, default=fields.Date.context_today)
    odometer = fields.Float(digits=(16, 2))
    hours = fields.Float(digits=(16, 2))
    other_meter = fields.Float(digits=(16, 2))
    complete_pm = fields.Boolean(default=True)
    resolve_ticklers = fields.Boolean(default=True)
    post_meter_reading = fields.Boolean(
        string="Post Primary Meter Reading",
        default=True,
        help=(
            "Post the value matching the Unit's active primary Meter through FleetOne Meter. "
            "Odometer uses Odometer/Distance, Hour Meter uses Hours, and Other/Cycles uses Other Meter."
        ),
    )
    note = fields.Text()

    def action_confirm(self):
        self.ensure_one()
        if min(self.odometer, self.hours, self.other_meter) < 0:
            raise ValidationError(_("Meter values cannot be negative."))
        self.repair_order_id._close_from_wizard(self)
        return {"type":"ir.actions.act_window_close"}


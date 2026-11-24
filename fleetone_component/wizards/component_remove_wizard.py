# -*- coding: utf-8 -*-

from odoo import fields, models, _
from odoo.exceptions import ValidationError


class FleetOneComponentRemoveWizard(models.TransientModel):
    _name = "fleetone.component.remove.wizard"
    _description = "Remove FleetOne Component"

    registry_id = fields.Many2one("fleetone.component.registry", required=True, readonly=True)
    vehicle_id = fields.Many2one(related="registry_id.vehicle_id", readonly=True)
    remove_date = fields.Date(default=fields.Date.context_today, required=True)
    odometer_km = fields.Float(string="Odometer Snapshot (km)")
    hour_meter = fields.Float(string="Hour Meter Snapshot")
    reason = fields.Char(required=True)
    condition = fields.Selection(
        [("serviceable", "Serviceable"), ("repair", "Needs Repair"), ("overhaul", "Needs Overhaul"), ("scrap_candidate", "Scrap Candidate")],
        default="serviceable",
        required=True,
    )
    note = fields.Text(string="Removal Notes")

    def action_confirm(self):
        self.ensure_one()
        if self.odometer_km < 0 or self.hour_meter < 0:
            raise ValidationError(_("Meter snapshots cannot be negative."))
        detail = "%s\n%s" % (dict(self._fields["condition"].selection).get(self.condition), self.note or "")
        self.registry_id._action_remove_component(
            self.remove_date,
            self.odometer_km,
            self.hour_meter,
            self.reason,
            detail.strip(),
        )
        return {"type": "ir.actions.act_window_close"}





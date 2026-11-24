# -*- coding: utf-8 -*-

from odoo import fields, models, _
from odoo.exceptions import ValidationError


class FleetOneComponentReplaceWizard(models.TransientModel):
    _name = "fleetone.component.replace.wizard"
    _description = "Replace FleetOne Component"

    old_registry_id = fields.Many2one("fleetone.component.registry", string="Installed Component", required=True, readonly=True)
    company_id = fields.Many2one(related="old_registry_id.company_id", readonly=True)
    vehicle_id = fields.Many2one(related="old_registry_id.vehicle_id", readonly=True)
    new_registry_id = fields.Many2one(
        "fleetone.component.registry",
        string="Replacement Component",
        required=True,
        domain="[('company_id', '=', company_id), ('state', 'in', ['in_stock', 'removed']), ('id', '!=', old_registry_id)]",
    )
    event_date = fields.Date(default=fields.Date.context_today, required=True)
    odometer_km = fields.Float(string="Odometer Snapshot (km)")
    hour_meter = fields.Float(string="Hour Meter Snapshot")
    reason = fields.Char(required=True)
    note = fields.Text(string="Replacement Notes")

    def action_confirm(self):
        self.ensure_one()
        if self.odometer_km < 0 or self.hour_meter < 0:
            raise ValidationError(_("Meter snapshots cannot be negative."))
        self.old_registry_id._action_replace_component(
            self.new_registry_id,
            self.event_date,
            self.odometer_km,
            self.hour_meter,
            self.reason,
            self.note,
        )
        return {"type": "ir.actions.act_window_close"}





# -*- coding: utf-8 -*-

from odoo import fields, models, _
from odoo.exceptions import ValidationError


class FleetOneComponentInstallWizard(models.TransientModel):
    _name = "fleetone.component.install.wizard"
    _description = "Install FleetOne Component"

    registry_id = fields.Many2one("fleetone.component.registry", required=True, readonly=True)
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="FleetOne Unit",
        required=True,
        domain="[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False), ('fleetone_vehicle_lifecycle_state', 'not in', ['retired', 'sold'])]",
    )
    company_id = fields.Many2one(related="registry_id.company_id", readonly=True)
    position_id = fields.Many2one("fleetone.component.position", string="Installation Position")
    install_date = fields.Date(default=fields.Date.context_today, required=True)
    odometer_km = fields.Float(string="Odometer Snapshot (km)")
    hour_meter = fields.Float(string="Hour Meter Snapshot")
    note = fields.Text(string="Installation Notes")

    def action_confirm(self):
        self.ensure_one()
        if self.odometer_km < 0 or self.hour_meter < 0:
            raise ValidationError(_("Meter snapshots cannot be negative."))
        from ..models.component_lifecycle_common import scope
        self.registry_id._lock_lifecycle()
        scope(self.registry_id,self.position_id)
        self.registry_id._lifecycle_write({'position_id':self.position_id.id})
        self.registry_id._action_install_component(
            self.vehicle_id,
            self.install_date,
            self.odometer_km,
            self.hour_meter,
            self.note,
        )
        return {"type": "ir.actions.act_window_close"}









# -*- coding: utf-8 -*-
"""Controlled FleetWise-style Change Unit ID wizard."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneVehicleChangeUnitIdWizard(models.TransientModel):
    _name = "fleetone.vehicle.change.unit.id.wizard"
    _description = "FleetOne Change Unit ID"

    vehicle_id = fields.Many2one("fleet.vehicle", string="Unit", required=True, readonly=True)
    old_unit_id = fields.Char(string="Current Unit ID", readonly=True)
    new_unit_id = fields.Char(string="New Unit ID", required=True)
    reason = fields.Text(string="Reason", required=True)

    @api.model
    def default_get(self, field_names):
        values = super().default_get(field_names)
        if not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("FleetOne Manager access is required to change Unit ID."))
        vehicle_id = self.env.context.get("active_id")
        if vehicle_id:
            vehicle = self.env["fleet.vehicle"].browse(vehicle_id).exists()
            if vehicle:
                values.update({"vehicle_id": vehicle.id, "old_unit_id": vehicle.fleetone_unit_id})
        return values

    @api.constrains("new_unit_id")
    def _check_new_unit_id(self):
        for wizard in self:
            if wizard.new_unit_id and len(wizard.new_unit_id.strip()) > 12:
                raise ValidationError(_("New Unit ID cannot exceed 12 characters."))

    def action_apply(self):
        self.ensure_one()
        self.vehicle_id.fleetone_change_unit_id(self.new_unit_id, self.reason)
        return {"type": "ir.actions.act_window_close"}






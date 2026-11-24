# -*- coding: utf-8 -*-
"""Immutable Tire movement evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import _TIRE_MOVE_CREATE_TOKEN


class FleetOneTireMove(models.Model):
    _name = "fleetone.tire.move"
    _description = "FleetOne Tire Movement"
    _order = "move_date desc, id desc"

    name = fields.Char(required=True, default="New", readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    tire_id = fields.Many2one("fleetone.tire", required=True, readonly=True, ondelete="restrict", index=True)
    move_date = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, index=True)
    operation = fields.Selection(
        [("mount", "Mount"), ("dismount", "Dismount"), ("rotate", "Rotate"), ("transfer", "Transfer"), ("scrap", "Scrap"), ("relocate", "Relocate Unmounted")],
        required=True, readonly=True, index=True,
    )
    from_vehicle_id = fields.Many2one("fleet.vehicle", readonly=True, ondelete="set null", index=True)
    to_vehicle_id = fields.Many2one("fleet.vehicle", readonly=True, ondelete="set null", index=True)
    from_location_id = fields.Many2one("fleetone.tire.location", readonly=True, ondelete="set null", index=True)
    to_location_id = fields.Many2one("fleetone.tire.location", readonly=True, ondelete="set null", index=True)
    distance_delta = fields.Float(digits=(16, 4), readonly=True)
    distance_uom = fields.Selection([("kilometers", "Kilometers"), ("miles", "Miles")], readonly=True)
    meter_id = fields.Many2one("fleetone.vehicle.meter", readonly=True, ondelete="set null")
    meter_lifetime_value = fields.Float(digits=(16, 4), readonly=True)
    responsible_user_id = fields.Many2one("res.users", readonly=True)
    note = fields.Text(readonly=True)

    _name_company_unique = models.Constraint(
        "UNIQUE(name, company_id)", "Tire Movement number must be unique per company."
    )
    _distance_nonnegative = models.Constraint(
        "CHECK(distance_delta >= 0)", "Tire movement distance cannot be negative."
    )

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("_fleetone_tire_move_create_token") is not _TIRE_MOVE_CREATE_TOKEN:
            raise AccessError(_("Tire Movement history can only be created by controlled Tire actions."))
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.tire.move") or "New"
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Tire Movement history is immutable."))

    def unlink(self):
        raise AccessError(_("Tire Movement history cannot be deleted."))

    def copy(self, default=None):
        raise AccessError(_("Tire Movement history cannot be duplicated."))

    def action_open_tire(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.tire", "res_id": self.tire_id.id, "view_mode": "form"}

    def action_open_from_unit(self):
        self.ensure_one()
        if not self.from_vehicle_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleet.vehicle",
            "res_id": self.from_vehicle_id.id,
            "view_mode": "form",
        }

    def action_open_to_unit(self):
        self.ensure_one()
        if not self.to_vehicle_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleet.vehicle",
            "res_id": self.to_vehicle_id.id,
            "view_mode": "form",
        }

    def action_open_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }



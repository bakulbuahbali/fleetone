



# -*- coding: utf-8 -*-
"""FleetWise Model Code efficiency defaults on Odoo's canonical fleet.vehicle.model."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetVehicleModel(models.Model):
    _inherit = "fleet.vehicle.model"

    fleetone_expected_mpg_min = fields.Float(string="Default MPG Min", digits=(16, 4))
    fleetone_expected_mpg_max = fields.Float(string="Default MPG Max", digits=(16, 4))
    fleetone_expected_gph_min = fields.Float(string="Default GPH Min", digits=(16, 4))
    fleetone_expected_gph_max = fields.Float(string="Default GPH Max", digits=(16, 4))

    @api.constrains(
        "fleetone_expected_mpg_min", "fleetone_expected_mpg_max",
        "fleetone_expected_gph_min", "fleetone_expected_gph_max",
    )
    def _check_fleetone_efficiency_defaults(self):
        for record in self:
            values = (
                record.fleetone_expected_mpg_min,
                record.fleetone_expected_mpg_max,
                record.fleetone_expected_gph_min,
                record.fleetone_expected_gph_max,
            )
            if any(value < 0 for value in values):
                raise ValidationError(_("Model efficiency defaults cannot be negative."))
            if record.fleetone_expected_mpg_min and record.fleetone_expected_mpg_max:
                if record.fleetone_expected_mpg_min >= record.fleetone_expected_mpg_max:
                    raise ValidationError(_("Default MPG Min must be less than Default MPG Max."))
            if record.fleetone_expected_gph_min and record.fleetone_expected_gph_max:
                if record.fleetone_expected_gph_min >= record.fleetone_expected_gph_max:
                    raise ValidationError(_("Default GPH Min must be less than Default GPH Max."))


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_expected_gph_min = fields.Float(
        string="Expected GPH Min",
        digits=(16, 4),
        tracking=True,
        help="Optional Unit-specific GPH override. Zero uses Model/Fuel Type/System defaults.",
    )
    fleetone_expected_gph_max = fields.Float(
        string="Expected GPH Max",
        digits=(16, 4),
        tracking=True,
        help="Optional Unit-specific GPH override. Zero uses Model/Fuel Type/System defaults.",
    )

    @api.onchange("model_id")
    def _onchange_fleetone_model_efficiency_defaults(self):
        for record in self:
            model = record.model_id
            if not model:
                continue
            if not record.fleetone_expected_mpg_min:
                record.fleetone_expected_mpg_min = model.fleetone_expected_mpg_min
            if not record.fleetone_expected_mpg_max:
                record.fleetone_expected_mpg_max = model.fleetone_expected_mpg_max
            if not record.fleetone_expected_gph_min:
                record.fleetone_expected_gph_min = model.fleetone_expected_gph_min
            if not record.fleetone_expected_gph_max:
                record.fleetone_expected_gph_max = model.fleetone_expected_gph_max

    @api.constrains("fleetone_expected_gph_min", "fleetone_expected_gph_max")
    def _check_fleetone_unit_gph_range(self):
        for record in self:
            if record.fleetone_expected_gph_min < 0 or record.fleetone_expected_gph_max < 0:
                raise ValidationError(_("Unit GPH limits cannot be negative."))
            if record.fleetone_expected_gph_min and record.fleetone_expected_gph_max:
                if record.fleetone_expected_gph_min >= record.fleetone_expected_gph_max:
                    raise ValidationError(_("Expected GPH Min must be less than Expected GPH Max."))

    def action_fleetone_apply_model_efficiency_defaults(self):
        if not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("FleetOne Manager access is required to apply Model efficiency defaults."))
        for record in self:
            if not record.model_id:
                raise ValidationError(_("Select a Vehicle Model before applying Model efficiency defaults."))
            model = record.model_id
            record.write({
                "fleetone_expected_mpg_min": model.fleetone_expected_mpg_min,
                "fleetone_expected_mpg_max": model.fleetone_expected_mpg_max,
                "fleetone_expected_gph_min": model.fleetone_expected_gph_min,
                "fleetone_expected_gph_max": model.fleetone_expected_gph_max,
            })
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Efficiency Defaults Applied"),
                "message": _("The Unit MPG/GPH range now follows the selected Vehicle Model defaults."),
                "type": "success",
                "sticky": False,
            },
        }





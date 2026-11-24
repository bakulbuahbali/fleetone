



# -*- coding: utf-8 -*-
"""Vehicle picture gallery owned by FleetOne Vehicle."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneVehiclePicture(models.Model):
    _name = "fleetone.vehicle.picture"
    _description = "FleetOne Unit Picture"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_taken desc, sequence, id desc"

    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True, tracking=True)
    picture_code = fields.Char(
        string="Picture Code", required=True, copy=False, default="New", index=True, tracking=True
    )
    name = fields.Char(string="Title", required=True, tracking=True)
    vehicle_id = fields.Many2one(
        "fleet.vehicle", string="Unit", required=True, ondelete="restrict", index=True, tracking=True
    )
    company_id = fields.Many2one(
        "res.company", related="vehicle_id.company_id", store=True, index=True, readonly=True
    )
    picture_type = fields.Selection(
        [
            ("general", "General"),
            ("condition", "Condition"),
            ("damage", "Damage / Accident"),
            ("inspection", "Inspection"),
            ("handover", "Handover"),
            ("other", "Other"),
        ],
        default="general",
        required=True,
        tracking=True,
    )
    image_1920 = fields.Image(string="Picture", required=True, max_width=1920, max_height=1920)
    date_taken = fields.Datetime(default=fields.Datetime.now, tracking=True)
    taken_by_id = fields.Many2one("res.users", string="Taken / Uploaded By", default=lambda self: self.env.user)
    description = fields.Text()

    _picture_code_company_unique = models.Constraint(
        "UNIQUE (picture_code, company_id)",
        "Picture Code must be unique per company.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        self._require_user()
        clean = []
        for source in vals_list:
            vals = dict(source)
            if not vals.get("picture_code") or vals.get("picture_code") == "New":
                vals["picture_code"] = self.env["ir.sequence"].next_by_code("fleetone.vehicle.picture") or "New"
            clean.append(vals)
        return super().create(clean)

    def write(self, vals):
        self._require_user()
        return super().write(vals)

    def unlink(self):
        self._require_manager()
        return super().unlink()

    def _require_user(self):
        if not self.env.user.has_group("fleetone_base.group_fleetone_user"):
            raise AccessError(_("FleetOne User access is required to maintain Unit pictures."))
        return True

    def _require_manager(self):
        if not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("FleetOne Manager access is required to delete Unit pictures."))
        return True

    @api.constrains("vehicle_id", "company_id")
    def _check_company(self):
        for record in self:
            if record.vehicle_id.company_id != record.company_id:
                raise ValidationError(_("Picture company must match the Unit company."))

    def action_open_picture(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.display_name,
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }







# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneTireManufacturer(models.Model):
    _name = "fleetone.tire.manufacturer"
    _description = "FleetOne Tire Manufacturer"
    _inherit = ["mail.thread"]
    _order = "code, name"

    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    code = fields.Char(required=True, index=True, tracking=True)
    name = fields.Char(required=True, tracking=True)
    website = fields.Char()
    note = fields.Text()
    tire_count = fields.Integer(compute="_compute_tire_count")

    _code_company_unique = models.Constraint(
        "UNIQUE(code, company_id)", "Tire Manufacturer Code must be unique per company."
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
            raise AccessError(_("FleetOne Tire Manager access is required to create Tire Manufacturers."))
        for vals in vals_list:
            if vals.get("code"):
                vals["code"] = vals["code"].strip().upper()
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
            raise AccessError(_("FleetOne Tire Manager access is required to maintain Tire Manufacturers."))
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        return super().write(vals)

    def unlink(self):
        if not self.env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
            raise AccessError(_("FleetOne Tire Manager access is required for destructive Tire master maintenance."))
        if self.env["fleetone.tire"].search_count([("manufacturer_id", "in", self.ids)]):
            raise ValidationError(_("Used Tire Manufacturers must be archived, not deleted."))
        return super().unlink()

    def _compute_tire_count(self):
        Tire = self.env["fleetone.tire"]
        for rec in self:
            rec.tire_count = Tire.search_count([("manufacturer_id", "=", rec.id)])

    def action_view_tires(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Tires"), "res_model": "fleetone.tire", "view_mode": "list,form", "domain": [("manufacturer_id", "=", self.id)]}


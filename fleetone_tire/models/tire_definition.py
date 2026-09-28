
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneTireDefinition(models.Model):
    _name = "fleetone.tire.definition"
    _description = "FleetOne Tire Definition"
    _inherit = ["mail.thread"]
    _order = "code, name"

    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    code = fields.Char(required=True, index=True, tracking=True)
    name = fields.Char(required=True, tracking=True)
    size = fields.Char(required=True, tracking=True, help="Commercial tire size, for example 11R22.5.")
    application = fields.Selection(
        [("steer", "Steer"), ("drive", "Drive"), ("trailer", "Trailer"), ("all_position", "All Position"), ("other", "Other")],
        default="all_position", required=True, tracking=True,
    )
    ply_rating = fields.Char(string="Ply / Load Range")
    load_index = fields.Char()
    speed_rating = fields.Char()
    tread_uom = fields.Selection([("mm", "Millimeters"), ("32nds", "32nds Inch")], default="mm", required=True)
    new_tread_depth = fields.Float(digits=(16, 3), tracking=True)
    minimum_tread_depth = fields.Float(digits=(16, 3), tracking=True)
    anticipated_distance = fields.Float(digits=(16, 2), tracking=True, help="Default expected tire life for newly created Tire records.")
    distance_uom = fields.Selection([("kilometers", "Kilometers"), ("miles", "Miles")], default="kilometers", required=True)
    note = fields.Text()
    tire_count = fields.Integer(compute="_compute_tire_count")

    _code_company_unique = models.Constraint(
        "UNIQUE(code, company_id)", "Tire Definition Code must be unique per company."
    )
    _nonnegative_new_tread = models.Constraint(
        "CHECK(new_tread_depth >= 0)", "New tread depth cannot be negative."
    )
    _nonnegative_min_tread = models.Constraint(
        "CHECK(minimum_tread_depth >= 0)", "Minimum tread depth cannot be negative."
    )
    _nonnegative_anticipated = models.Constraint(
        "CHECK(anticipated_distance >= 0)", "Anticipated tire distance cannot be negative."
    )

    @api.constrains("new_tread_depth", "minimum_tread_depth")
    def _check_tread_contract(self):
        for rec in self:
            if rec.new_tread_depth and rec.minimum_tread_depth > rec.new_tread_depth:
                raise ValidationError(_("Minimum tread depth cannot exceed new tread depth."))

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
            raise AccessError(_("FleetOne Tire Manager access is required to create Tire Definitions."))
        for vals in vals_list:
            if vals.get("code"):
                vals["code"] = vals["code"].strip().upper()
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
            raise AccessError(_("FleetOne Tire Manager access is required to maintain Tire Definitions."))
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        return super().write(vals)

    def unlink(self):
        if not self.env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
            raise AccessError(_("FleetOne Tire Manager access is required for destructive Tire master maintenance."))
        if self.env["fleetone.tire"].search_count([("definition_id", "in", self.ids)]):
            raise ValidationError(_("Used Tire Definitions must be archived, not deleted."))
        return super().unlink()

    def _compute_tire_count(self):
        Tire = self.env["fleetone.tire"]
        for rec in self:
            rec.tire_count = Tire.search_count([("definition_id", "=", rec.id)])

    def action_view_tires(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Tires"), "res_model": "fleetone.tire", "view_mode": "list,form", "domain": [("definition_id", "=", self.id)]}


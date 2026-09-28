
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneTireLocation(models.Model):
    _name = "fleetone.tire.location"
    _description = "FleetOne Tire Location Code"
    _inherit = ["mail.thread"]
    _order = "is_mounted desc, axle_number, sequence, code"

    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    code = fields.Char(required=True, index=True, tracking=True)
    name = fields.Char(required=True, tracking=True)
    is_mounted = fields.Boolean(string="Mounted Position", default=False, tracking=True,
        help="Only Tire records in mounted locations collect distance.")
    location_kind = fields.Selection(
        [("vehicle", "Vehicle Position"), ("spare", "Spare"), ("inventory", "Inventory"), ("repair", "Repair / Retread"), ("other", "Other")],
        default="vehicle", required=True, tracking=True,
    )
    axle_number = fields.Integer(default=0, tracking=True)
    side = fields.Selection([("left", "Left"), ("right", "Right"), ("center", "Center / Spare"), ("na", "Not Applicable")], default="na")
    wheel_position = fields.Selection([("single", "Single"), ("inner", "Inner"), ("outer", "Outer"), ("spare", "Spare"), ("na", "Not Applicable")], default="na")
    sequence = fields.Integer(default=10)
    stock_location_id = fields.Many2one(
        "stock.location", string="Related Odoo Stock Location", ondelete="restrict",
        domain="[('usage','=','internal'), ('company_id','in',(False,company_id))]",
        help="Optional navigation context for unmounted inventory/spare locations. Tire placement does not directly mutate Odoo stock.",
    )
    note = fields.Text()
    tire_count = fields.Integer(compute="_compute_tire_count")

    _code_company_unique = models.Constraint(
        "UNIQUE(code, company_id)", "Tire Location Code must be unique per company."
    )
    _axle_nonnegative = models.Constraint(
        "CHECK(axle_number >= 0)", "Tire axle number cannot be negative."
    )

    @api.constrains("is_mounted", "location_kind", "axle_number", "stock_location_id", "company_id")
    def _check_location_contract(self):
        for rec in self:
            if rec.is_mounted and rec.location_kind != "vehicle":
                raise ValidationError(_("Mounted Tire locations must use Vehicle Position kind."))
            if rec.is_mounted and rec.axle_number <= 0:
                raise ValidationError(_("Mounted Tire locations require a positive axle number."))
            if rec.stock_location_id and rec.stock_location_id.company_id and rec.stock_location_id.company_id != rec.company_id:
                raise ValidationError(_("Related stock location must belong to the Tire Location company."))

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
            raise AccessError(_("FleetOne Tire Manager access is required to create Tire Locations."))
        for vals in vals_list:
            if vals.get("code"):
                vals["code"] = vals["code"].strip().upper()
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
            raise AccessError(_("FleetOne Tire Manager access is required to maintain Tire Locations."))
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        if {"is_mounted", "location_kind", "axle_number", "side", "wheel_position"}.intersection(vals):
            if self.env["fleetone.tire"].search_count([("location_id", "in", self.ids)]):
                raise ValidationError(_("Archive and replace a used Tire Location instead of changing its placement semantics."))
        return super().write(vals)

    def unlink(self):
        if not self.env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
            raise AccessError(_("FleetOne Tire Manager access is required for destructive Tire master maintenance."))
        if self.env["fleetone.tire"].search_count([("location_id", "in", self.ids)]):
            raise ValidationError(_("Used Tire Locations must be archived, not deleted."))
        return super().unlink()

    def _compute_tire_count(self):
        Tire = self.env["fleetone.tire"]
        for rec in self:
            rec.tire_count = Tire.search_count([("location_id", "=", rec.id), ("state", "!=", "scrapped")])

    def action_view_tires(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Tires at Location"), "res_model": "fleetone.tire", "view_mode": "list,form", "domain": [("location_id", "=", self.id)]}


# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import require_workshop_manager, require_workshop_planner


class FleetOneWorkshopSite(models.Model):
    _name = "fleetone.workshop.site"
    _description = "FleetOne Workshop Site"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, code, id"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, index=True, tracking=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    location_id = fields.Many2one(
        "fleetone.location", string="Fleet Location", required=True, ondelete="restrict", tracking=True,
        domain="[('active','=',True),('is_workshop','=',True)]",
    )
    manager_user_id = fields.Many2one("res.users", string="Workshop Manager", ondelete="restrict", domain="[('share','=',False)]")
    daily_capacity_hours = fields.Float(default=8.0, digits=(16, 2), tracking=True)
    notes = fields.Text()
    bay_ids = fields.One2many("fleetone.workshop.bay", "site_id", string="Bays")
    shift_ids = fields.One2many("fleetone.workshop.shift", "site_id", string="Shifts")
    team_ids = fields.One2many("fleetone.workshop.team", "site_id", string="Teams")
    bay_count = fields.Integer(compute="_compute_counts")
    open_order_count = fields.Integer(compute="_compute_counts")

    _code_company_unique = models.Constraint(
        "UNIQUE(code, company_id)",
        "Workshop Site code must be unique per company.",
    )
    _location_company_unique = models.Constraint(
        "UNIQUE(location_id, company_id)",
        "A Fleet Location can only be configured once as a Workshop Site per company.",
    )

    @api.depends("bay_ids")
    def _compute_counts(self):
        Order = self.env["fleetone.workshop.order"]
        for rec in self:
            rec.bay_count = len(rec.bay_ids)
            rec.open_order_count = Order.search_count([
                ("site_id", "=", rec.id),
                ("state", "not in", ["done", "cancelled"]),
            ])

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_manager(self.env)
        vals_list = [dict(vals, code=(vals.get("code") or "").strip().upper()) for vals in vals_list]
        records = super().create(vals_list)
        records._validate_site()
        return records

    def write(self, vals):
        require_workshop_manager(self.env)
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = (vals.get("code") or "").strip().upper()
        result = super().write(vals)
        self._validate_site()
        return result

    def unlink(self):
        require_workshop_manager(self.env)
        if self.env["fleetone.workshop.order"].search_count([("site_id", "in", self.ids)]):
            raise AccessError(_("Workshop Sites referenced by Workshop Orders cannot be deleted. Archive them instead."))
        return super().unlink()

    @api.constrains("code", "location_id", "company_id", "daily_capacity_hours")
    def _validate_site(self):
        for rec in self:
            if rec.daily_capacity_hours <= 0:
                raise ValidationError(_("Daily Capacity Hours must be greater than zero."))
            if not rec.location_id.active or not rec.location_id.is_workshop:
                raise ValidationError(_("Workshop Site requires an active Fleet Location marked as Workshop."))
            if rec.location_id.company_id and rec.location_id.company_id != rec.company_id:
                raise ValidationError(_("Workshop Site and Fleet Location must be company-compatible."))

    def action_view_bays(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Workshop Bays"), "res_model": "fleetone.workshop.bay", "view_mode": "list,form", "domain": [("site_id", "=", self.id)], "context": {"default_site_id": self.id}}

    def action_view_open_orders(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Open Workshop Orders"), "res_model": "fleetone.workshop.order", "view_mode": "list,kanban,form", "domain": [("site_id", "=", self.id), ("state", "not in", ["done", "cancelled"])], "context": {"default_site_id": self.id}}


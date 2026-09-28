# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import require_workshop_manager


class FleetOneWorkshopBay(models.Model):
    _name = "fleetone.workshop.bay"
    _description = "FleetOne Workshop Bay"
    _order = "site_id, sequence, code, id"

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    site_id = fields.Many2one("fleetone.workshop.site", required=True, ondelete="restrict", index=True)
    company_id = fields.Many2one(related="site_id.company_id", store=True, readonly=True, index=True)
    bay_type = fields.Selection([
        ("general", "General Repair"), ("heavy", "Heavy Repair"), ("electrical", "Electrical"),
        ("tire", "Tire"), ("inspection", "Inspection / QA"), ("wash", "Wash / Detail"),
    ], default="general", required=True, index=True)
    capacity_units = fields.Integer(default=1)
    max_gvw = fields.Float(string="Maximum GVW")
    unavailable = fields.Boolean(string="Temporarily Unavailable")
    notes = fields.Text()
    current_order_count = fields.Integer(compute="_compute_current_order_count")

    _site_code_unique = models.Constraint(
        "UNIQUE(site_id, code)",
        "Workshop Bay code must be unique inside a Workshop Site.",
    )

    def _compute_current_order_count(self):
        Order = self.env["fleetone.workshop.order"]
        for rec in self:
            rec.current_order_count = Order.search_count([
                ("bay_id", "=", rec.id),
                ("state", "in", ["planned", "ready", "in_progress", "qa"]),
            ])

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_manager(self.env)
        vals_list = [dict(vals, code=(vals.get("code") or "").strip().upper()) for vals in vals_list]
        records = super().create(vals_list)
        records._validate_bay()
        return records

    def write(self, vals):
        require_workshop_manager(self.env)
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = (vals.get("code") or "").strip().upper()
        result = super().write(vals)
        self._validate_bay()
        return result

    def unlink(self):
        require_workshop_manager(self.env)
        if self.env["fleetone.workshop.order"].search_count([("bay_id", "in", self.ids)]):
            raise AccessError(_("Workshop Bays referenced by Workshop Orders cannot be deleted. Archive them instead."))
        return super().unlink()

    @api.constrains("code", "capacity_units", "max_gvw")
    def _validate_bay(self):
        for rec in self:
            if rec.capacity_units <= 0:
                raise ValidationError(_("Bay capacity must be greater than zero."))
            if rec.max_gvw < 0:
                raise ValidationError(_("Maximum GVW cannot be negative."))

    def action_view_orders(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Bay Workshop Orders"), "res_model": "fleetone.workshop.order", "view_mode": "list,kanban,form", "domain": [("bay_id", "=", self.id)], "context": {"default_site_id": self.site_id.id, "default_bay_id": self.id}}


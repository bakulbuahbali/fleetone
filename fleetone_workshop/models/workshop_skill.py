# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .common import require_workshop_manager


class FleetOneWorkshopSkill(models.Model):
    _name = "fleetone.workshop.skill"
    _description = "FleetOne Workshop Skill"
    _order = "sequence, code, id"

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    description = fields.Text()

    _code_company_unique = models.Constraint(
        "UNIQUE(code, company_id)",
        "Workshop Skill code must be unique per company.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_manager(self.env)
        vals_list = [dict(vals, code=(vals.get("code") or "").strip().upper()) for vals in vals_list]
        return super().create(vals_list)

    def write(self, vals):
        require_workshop_manager(self.env)
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = (vals.get("code") or "").strip().upper()
        return super().write(vals)

    def unlink(self):
        require_workshop_manager(self.env)
        if self.env["fleetone.workshop.assignment"].search_count([("skill_ids", "in", self.ids)]):
            raise AccessError(_("Workshop Skills used by assignments cannot be deleted. Archive them instead."))
        return super().unlink()


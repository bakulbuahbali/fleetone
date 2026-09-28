# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import require_workshop_manager


class FleetOneWorkshopTeam(models.Model):
    _name = "fleetone.workshop.team"
    _description = "FleetOne Workshop Team"
    _inherit = ["mail.thread"]
    _order = "site_id, sequence, code, id"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, index=True, tracking=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True, tracking=True)
    site_id = fields.Many2one("fleetone.workshop.site", required=True, ondelete="restrict", index=True, tracking=True)
    company_id = fields.Many2one(related="site_id.company_id", store=True, readonly=True, index=True)
    lead_mechanic_id = fields.Many2one("fleetone.driver", string="Team Lead", ondelete="restrict", check_company=True, domain="[('active','=',True),('is_mechanic','=',True)]")
    member_ids = fields.Many2many(
        "fleetone.driver", "fleetone_workshop_team_driver_rel", "team_id", "driver_id",
        string="Mechanics", domain="[('active','=',True),('is_mechanic','=',True),('company_id','=',company_id)]",
    )
    skill_ids = fields.Many2many(
        "fleetone.workshop.skill", "fleetone_workshop_team_skill_rel", "team_id", "skill_id",
        string="Team Skills", domain="[('active','=',True),('company_id','=',company_id)]",
    )
    notes = fields.Text()
    active_assignment_count = fields.Integer(compute="_compute_active_assignment_count")

    _site_code_unique = models.Constraint(
        "UNIQUE(site_id, code)",
        "Workshop Team code must be unique inside a Workshop Site.",
    )

    def _compute_active_assignment_count(self):
        Assignment = self.env["fleetone.workshop.assignment"]
        for rec in self:
            rec.active_assignment_count = Assignment.search_count([
                ("team_id", "=", rec.id),
                ("state", "in", ["planned", "ready", "in_progress", "paused"]),
            ])

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_manager(self.env)
        vals_list = [dict(vals, code=(vals.get("code") or "").strip().upper()) for vals in vals_list]
        records = super().create(vals_list)
        records._validate_team()
        return records

    def write(self, vals):
        require_workshop_manager(self.env)
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = (vals.get("code") or "").strip().upper()
        result = super().write(vals)
        self._validate_team()
        return result

    def unlink(self):
        require_workshop_manager(self.env)
        if self.env["fleetone.workshop.assignment"].search_count([("team_id", "in", self.ids)]):
            raise AccessError(_("Workshop Teams referenced by assignments cannot be deleted. Archive them instead."))
        return super().unlink()

    @api.constrains("code", "lead_mechanic_id", "member_ids", "company_id")
    def _validate_team(self):
        for rec in self:
            mechanics = rec.member_ids | rec.lead_mechanic_id
            if mechanics.filtered(lambda mechanic: mechanic.company_id != rec.company_id or not mechanic.active or not mechanic.is_mechanic):
                raise ValidationError(_("All Workshop Team members must be active mechanics in the same company."))

    def action_view_assignments(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Team Assignments"), "res_model": "fleetone.workshop.assignment", "view_mode": "list,calendar,form", "domain": [("team_id", "=", self.id)], "context": {"default_team_id": self.id}}


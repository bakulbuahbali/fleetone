# -*- coding: utf-8 -*-
"""Personal saved Dashboard period choices."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import ensure_company_access, require_viewer


class FleetoneDashboardSavedView(models.Model):
    _name = "fleetone.dashboard.saved.view"
    _description = "FleetOne Dashboard Saved View"
    _order = "is_default desc, name, id"

    name = fields.Char(required=True)
    workspace_id = fields.Many2one("fleetone.dashboard.workspace", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self:self.env.company, index=True)
    user_id = fields.Many2one("res.users", required=True, default=lambda self:self.env.user, ondelete="cascade", index=True)
    period_key = fields.Selection([
        ("today","Today"),("wtd","Week to Date"),("mtd","Month to Date"),("qtd","Quarter to Date"),("ytd","Year to Date"),("last_30","Last 30 Days"),("last_90","Last 90 Days"),("previous_month","Previous Month"),("custom","Custom")
    ], required=True, default="mtd")
    date_from = fields.Date()
    date_to = fields.Date()
    is_default = fields.Boolean()
    notes = fields.Text()

    _uniq_dashboard_saved_view_user_name = models.Constraint(
        "UNIQUE(user_id, company_id, name)", "Saved Dashboard View name must be unique for the user/company."
    )

    @api.constrains("workspace_id","company_id","user_id","period_key","date_from","date_to")
    def _check_scope(self):
        for rec in self:
            if rec.company_id not in rec.user_id.company_ids:
                raise ValidationError(_("Saved View user must have access to its company."))
            if rec.workspace_id.company_id and rec.workspace_id.company_id != rec.company_id:
                raise ValidationError(_("Saved View Workspace must match its company."))
            if rec.period_key == "custom" and (not rec.date_from or not rec.date_to):
                raise ValidationError(_("Custom Saved Views require both start and end dates."))
            if rec.date_from and rec.date_to and rec.date_from > rec.date_to:
                raise ValidationError(_("Saved View start date cannot be after end date."))

    @api.model_create_multi
    def create(self, vals_list):
        require_viewer(self.env)
        for vals in vals_list:
            user=self.env["res.users"].browse(vals.get("user_id") or self.env.user.id)
            if user != self.env.user and not self.env.user.has_group("fleetone_dashboard.group_fleetone_dashboard_manager"):
                raise AccessError(_("You may only create Saved Views for yourself."))
        return super().create(vals_list)

    def write(self, vals):
        require_viewer(self.env)
        if any(rec.user_id != self.env.user for rec in self) and not self.env.user.has_group("fleetone_dashboard.group_fleetone_dashboard_manager"):
            raise AccessError(_("You may only edit your own Saved Views."))
        return super().write(vals)

    def unlink(self):
        require_viewer(self.env)
        if any(rec.user_id != self.env.user for rec in self) and not self.env.user.has_group("fleetone_dashboard.group_fleetone_dashboard_manager"):
            raise AccessError(_("You may only delete your own Saved Views."))
        return super().unlink()

    def action_open_dashboard(self):
        self.ensure_one(); require_viewer(self.env); ensure_company_access(self.env,self.company_id)
        return {
            "type":"ir.actions.client","name":self.name,"tag":"fleetone_dashboard.enterprise_dashboard",
            "params":{"workspace_id":self.workspace_id.id,"period":self.period_key,"date_from":fields.Date.to_string(self.date_from) if self.date_from else False,"date_to":fields.Date.to_string(self.date_to) if self.date_to else False},
        }


# -*- coding: utf-8 -*-
"""Immutable evidence of each dashboard refresh operation."""
from odoo import SUPERUSER_ID, api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import is_internal, require_viewer


class FleetoneDashboardRefreshRun(models.Model):
    _name = "fleetone.dashboard.refresh.run"
    _description = "FleetOne Dashboard Refresh Run"
    _order = "started_at desc, id desc"

    name = fields.Char(required=True, readonly=True, copy=False, index=True)
    workspace_id = fields.Many2one("fleetone.dashboard.workspace", required=True, ondelete="restrict", index=True, readonly=True)
    company_id = fields.Many2one("res.company", required=True, index=True, readonly=True)
    requested_by_id = fields.Many2one("res.users", required=True, readonly=True, index=True)
    started_at = fields.Datetime(required=True, readonly=True, index=True)
    finished_at = fields.Datetime(readonly=True, index=True)
    state = fields.Selection([("running","Running"),("done","Done"),("error","Error")], required=True, default="running", readonly=True, index=True)
    period_key = fields.Selection([
        ("today","Today"),("wtd","Week to Date"),("mtd","Month to Date"),("qtd","Quarter to Date"),("ytd","Year to Date"),("last_30","Last 30 Days"),("last_90","Last 90 Days"),("previous_month","Previous Month")
    ], required=True, readonly=True)
    date_from = fields.Date(required=True, readonly=True)
    date_to = fields.Date(required=True, readonly=True)
    tile_count = fields.Integer(readonly=True)
    snapshot_count = fields.Integer(readonly=True)
    error_message = fields.Text(readonly=True)
    snapshot_ids = fields.One2many("fleetone.dashboard.metric.snapshot", "refresh_run_id", readonly=True)

    @api.constrains("workspace_id","company_id","requested_by_id")
    def _check_company_scope(self):
        for run in self:
            if run.workspace_id.company_id and run.workspace_id.company_id != run.company_id:
                raise ValidationError(_("Refresh Run company must match a company-specific Workspace."))
            if (
                run.requested_by_id
                and run.requested_by_id.id != SUPERUSER_ID
                and run.company_id not in run.requested_by_id.company_ids
            ):
                # Scheduled refreshes run as Odoo superuser and may legitimately
                # produce evidence for every company. Human requesters remain
                # constrained to their explicitly allowed companies.
                raise ValidationError(_("Refresh requester must have access to the Refresh Run company."))

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env):
            raise AccessError(_("Dashboard Refresh Runs are created only by the governed refresh engine."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal(self.env):
            raise AccessError(_("Dashboard Refresh Run evidence is controlled by the refresh engine."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Dashboard Refresh Runs are retained as operational evidence."))

    def action_open_workspace(self):
        self.ensure_one(); require_viewer(self.env)
        return self.workspace_id.action_open_dashboard()

    def action_view_snapshots(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Refresh Metric Snapshots"),"res_model":"fleetone.dashboard.metric.snapshot","view_mode":"list,graph,pivot,form","domain":[("refresh_run_id","=",self.id)]}


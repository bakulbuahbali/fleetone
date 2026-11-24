# -*- coding: utf-8 -*-
from odoo import fields, models
from ..models.common import ensure_company_access, require_analyst


class FleetoneDashboardRefreshWizard(models.TransientModel):
    _name = "fleetone.dashboard.refresh.wizard"
    _description = "FleetOne Dashboard Refresh"

    workspace_id = fields.Many2one("fleetone.dashboard.workspace", required=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self:self.env.company)
    period_key = fields.Selection([("today","Today"),("wtd","Week to Date"),("mtd","Month to Date"),("qtd","Quarter to Date"),("ytd","Year to Date"),("last_30","Last 30 Days"),("last_90","Last 90 Days"),("previous_month","Previous Month")],required=True,default="mtd")
    persist_snapshot = fields.Boolean(default=True)

    def action_refresh(self):
        self.ensure_one(); require_analyst(self.env); ensure_company_access(self.env,self.company_id)
        self.workspace_id._refresh_workspace(self.company_id,self.period_key,persist_snapshot=self.persist_snapshot)
        return self.workspace_id.action_open_dashboard()


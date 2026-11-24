
# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import AccessError


class FleetoneReportingKpiRefreshWizard(models.TransientModel):
    _name = "fleetone.reporting.kpi.refresh.wizard"
    _description = "FleetOne Reporting KPI Refresh Wizard"

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    snapshot_date = fields.Date(required=True, default=fields.Date.context_today)
    kpi_ids = fields.Many2many("fleetone.reporting.kpi", "f1_rpt_kpi_refresh_rel", "wizard_id", "kpi_id", string="KPIs")

    def action_refresh(self):
        self.ensure_one()
        if not self.env.user.has_group("fleetone_reporting.group_fleetone_reporting_manager"):
            raise AccessError(_("FleetOne Reporting Manager access is required to refresh KPI snapshots."))
        kpis = self.kpi_ids or self.env["fleetone.reporting.kpi"].search([
            ("active", "=", True), "|", ("company_id", "=", False), ("company_id", "=", self.company_id.id)
        ])
        snapshots = kpis.refresh_snapshot(self.snapshot_date, self.company_id)
        action = self.env.ref("fleetone_reporting.action_reporting_kpi_snapshot").read()[0]
        action["domain"] = [("id", "in", snapshots.ids)]
        return action



# -*- coding: utf-8 -*-
"""Preserved Tracker Rate Dashboard Bridge, hardened for Dashboard #37."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import internal_context, is_internal, require_analyst, require_viewer


class FleetoneTrackerRateDashboardBridge(models.Model):
    _name = "fleetone.tracker.rate.dashboard.bridge"
    _description = "FleetOne Tracker Rate Dashboard Bridge"
    _order = "snapshot_date desc, company_id, id"

    # Original fields preserved exactly by name and business meaning.
    company_id = fields.Many2one("res.company", string="Company", required=True, default=lambda self:self.env.company, index=True)
    currency_id = fields.Many2one("res.currency", string="Currency", related="company_id.currency_id", store=True, readonly=True)
    snapshot_date = fields.Date(string="Snapshot Date", required=True, default=lambda self:fields.Date.context_today(self), index=True)
    total_history_count = fields.Integer(string="Total History Count", default=0)
    total_should_have_earned = fields.Monetary(string="Total Should Have Earned", currency_field="currency_id", default=0.0)
    total_billable_units = fields.Float(string="Total Billable Units", digits=(16,4), default=0.0)
    average_should_have_earned = fields.Monetary(string="Average Should Have Earned", currency_field="currency_id", compute="_compute_average_should_have_earned", store=True)
    highest_location_id = fields.Many2one("fleetone.tracker.location", string="Top Location", help="Location with the highest should-have-earned amount for the snapshot.")
    highest_location_amount = fields.Monetary(string="Top Location Amount", currency_field="currency_id", default=0.0)
    highest_rate_id = fields.Many2one("fleetone.tracker.rate", string="Top Rate", help="Tracker rate contributing the highest should-have-earned amount.")
    highest_rate_amount = fields.Monetary(string="Top Rate Amount", currency_field="currency_id", default=0.0)
    prepared_for_variance_analysis = fields.Boolean(string="Prepared for Variance Analysis", default=True, help="Safe placeholder for expected vs actual variance dashboard widgets.")

    # Dashboard #37 enterprise completion from Reporting #36 facts.
    total_actual_revenue_amount = fields.Monetary(string="Total Actual Revenue", currency_field="currency_id", default=0.0, readonly=True)
    total_revenue_variance_amount = fields.Monetary(string="Revenue Variance", currency_field="currency_id", default=0.0, readonly=True)
    revenue_capture_percent = fields.Float(string="Revenue Capture %", digits=(16,2), compute="_compute_revenue_capture", store=True)
    last_built_at = fields.Datetime(readonly=True, copy=False)

    _uniq_tracker_rate_dashboard_day = models.Constraint(
        "UNIQUE(company_id, snapshot_date)", "Only one Tracker Dashboard snapshot may exist per company/day."
    )

    @api.depends("total_history_count","total_should_have_earned")
    def _compute_average_should_have_earned(self):
        for record in self:
            record.average_should_have_earned = record.total_should_have_earned / record.total_history_count if record.total_history_count else 0.0

    @api.depends("total_should_have_earned","total_actual_revenue_amount")
    def _compute_revenue_capture(self):
        for record in self:
            record.revenue_capture_percent = (record.total_actual_revenue_amount / record.total_should_have_earned * 100.0) if record.total_should_have_earned else 0.0

    @api.constrains("company_id","highest_location_id")
    def _check_company_scope(self):
        for record in self:
            if record.highest_location_id and "company_id" in record.highest_location_id._fields and record.highest_location_id.company_id and record.highest_location_id.company_id != record.company_id:
                raise ValidationError(_("Top Tracker Location must belong to the Dashboard snapshot company."))

    @api.model
    def rebuild_snapshot(self, target_date=False, company=False):
        """Preserve the original public rebuild API; recompute idempotently from Reporting."""
        if not is_internal(self.env):
            require_analyst(self.env)
        company = company or self.env.company
        if not self.env.is_superuser() and company not in self.env.user.company_ids and not is_internal(self.env):
            raise AccessError(_("You cannot rebuild Tracker Dashboard evidence for this company."))
        target_date = fields.Date.to_date(target_date or fields.Date.context_today(self))
        Report = self.env["fleetone.tracker.rate.report.bridge"].sudo().with_company(company)
        lines = Report.search([("company_id","=",company.id),("report_date","=",target_date)])
        location_amounts={}; rate_amounts={}
        for line in lines:
            if line.location_id: location_amounts[line.location_id.id]=location_amounts.get(line.location_id.id,0.0)+line.total_should_have_earned
            if line.tracker_rate_id: rate_amounts[line.tracker_rate_id.id]=rate_amounts.get(line.tracker_rate_id.id,0.0)+line.total_should_have_earned
        loc_id=max(location_amounts,key=location_amounts.get) if location_amounts else False
        rate_id=max(rate_amounts,key=rate_amounts.get) if rate_amounts else False
        vals={
            "company_id":company.id,"snapshot_date":target_date,
            "total_history_count":sum(lines.mapped("history_count")),
            "total_should_have_earned":sum(lines.mapped("total_should_have_earned")),
            "total_billable_units":sum(lines.mapped("total_billable_units")),
            "highest_location_id":loc_id or False,"highest_location_amount":location_amounts.get(loc_id,0.0) if loc_id else 0.0,
            "highest_rate_id":rate_id or False,"highest_rate_amount":rate_amounts.get(rate_id,0.0) if rate_id else 0.0,
            "total_actual_revenue_amount":sum(lines.mapped("total_actual_revenue_amount")),
            "total_revenue_variance_amount":sum(lines.mapped("total_revenue_variance_amount")),
            "prepared_for_variance_analysis":True,"last_built_at":fields.Datetime.now(),
        }
        bridge=self.sudo().with_context(**internal_context())
        existing=bridge.search([("company_id","=",company.id),("snapshot_date","=",target_date)],limit=1)
        if existing:
            existing.write(vals); return existing
        return bridge.create(vals)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env):
            raise AccessError(_("Tracker Dashboard Bridge rows are generated by the governed rebuild service."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal(self.env):
            raise AccessError(_("Tracker Dashboard Bridge totals are generated evidence."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Tracker Dashboard Bridge snapshots are retained as analytical evidence."))

    def action_rebuild_snapshot(self):
        self.ensure_one(); require_analyst(self.env)
        self.rebuild_snapshot(self.snapshot_date,self.company_id); return True

    def action_open_reporting_bridge(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Tracker Revenue Facts"),"res_model":"fleetone.tracker.rate.report.bridge","view_mode":"list,graph,pivot,form","domain":[("company_id","=",self.company_id.id),("report_date","=",self.snapshot_date)]}


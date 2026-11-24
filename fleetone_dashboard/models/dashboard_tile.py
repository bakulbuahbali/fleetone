# -*- coding: utf-8 -*-
"""Dashboard presentation tiles backed only by fixed, code-owned sources."""

from datetime import datetime, time

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import is_internal, iso, require_manager, require_viewer, source_action


SOURCE_SELECTION = [
    ("reporting_kpi", "Reporting KPI"),
    ("tracker_expected_revenue", "Tracker Expected Revenue"),
    ("tracker_actual_revenue", "Tracker Actual Revenue"),
    ("tracker_revenue_variance", "Tracker Revenue Variance"),
    ("tracker_billable_units", "Tracker Billable Units"),
    ("open_alerts", "Open Alerts"),
    ("critical_alerts", "Critical Alerts"),
    ("overdue_alerts", "Overdue Alerts"),
    ("completed_report_runs", "Completed Report Runs"),
    ("failed_report_runs", "Failed Report Runs"),
    ("report_exceptions", "Reporting Exceptions"),
]


class FleetoneDashboardTile(models.Model):
    _name = "fleetone.dashboard.tile"
    _description = "FleetOne Dashboard KPI Tile"
    _order = "workspace_id, sequence, name, id"

    workspace_id = fields.Many2one("fleetone.dashboard.workspace", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="workspace_id.company_id", store=True, index=True)
    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    source_type = fields.Selection(SOURCE_SELECTION, required=True, default="reporting_kpi", index=True)
    reporting_kpi_id = fields.Many2one("fleetone.reporting.kpi", ondelete="restrict")
    display_type = fields.Selection(
        [("number", "Number"), ("monetary", "Monetary"), ("percentage", "Percentage"), ("decimal", "Decimal")],
        required=True, default="number",
    )
    unit_label = fields.Char(default="Count")
    icon_class = fields.Char(default="fa fa-chart-line")
    show_trend = fields.Boolean(default=True)
    show_target = fields.Boolean(default=True)
    warning_threshold = fields.Float(digits=(16, 4))
    critical_threshold = fields.Float(digits=(16, 4))
    threshold_direction = fields.Selection(
        [("above", "Worse Above Threshold"), ("below", "Worse Below Threshold"), ("none", "No Local Threshold")],
        default="none", required=True,
    )
    description = fields.Text()
    snapshot_ids = fields.One2many("fleetone.dashboard.metric.snapshot", "tile_id", readonly=True)
    snapshot_count = fields.Integer(compute="_compute_snapshot_count")

    _uniq_dashboard_tile_code_workspace = models.Constraint(
        "UNIQUE(workspace_id, code)", "Dashboard Tile code must be unique inside a Workspace."
    )

    @api.depends("snapshot_ids")
    def _compute_snapshot_count(self):
        for tile in self:
            tile.snapshot_count = len(tile.snapshot_ids)

    @api.constrains("source_type", "reporting_kpi_id")
    def _check_fixed_source(self):
        for tile in self:
            if tile.source_type == "reporting_kpi" and not tile.reporting_kpi_id:
                raise ValidationError(_("Reporting KPI tiles require a Reporting KPI."))
            if tile.reporting_kpi_id and tile.reporting_kpi_id.company_id and tile.workspace_id.company_id and tile.reporting_kpi_id.company_id != tile.workspace_id.company_id:
                raise ValidationError(_("Reporting KPI and Dashboard Workspace must use compatible company scope."))

    @api.constrains("warning_threshold", "critical_threshold", "threshold_direction")
    def _check_thresholds(self):
        for tile in self:
            if tile.threshold_direction != "none" and tile.critical_threshold == tile.warning_threshold:
                raise ValidationError(_("Warning and Critical thresholds must differ when local thresholds are enabled."))

    @api.model_create_multi
    def create(self, vals_list):
        require_manager(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming); vals["code"]=(vals.get("code") or "").strip().upper(); prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if not is_internal(self.env):
            require_manager(self.env)
        vals=dict(vals)
        if "code" in vals: vals["code"]=(vals.get("code") or "").strip().upper()
        return super().write(vals)

    def unlink(self):
        require_manager(self.env)
        if any(tile.snapshot_count for tile in self):
            raise UserError(_("Tiles with historical snapshots cannot be deleted. Archive them instead."))
        return super().unlink()

    def _metric_value(self, company, start, end):
        self.ensure_one()
        source = self.source_type
        if source == "reporting_kpi":
            kpi = self.reporting_kpi_id.sudo().with_company(company)
            value, monetary, count = kpi._compute_source_value(company)
            return {
                "value": value, "monetary": monetary, "count": count,
                "unit_label": self.unit_label or kpi.unit_label or "Count",
                "target_enabled": bool(kpi.target_enabled), "target": kpi.target_value,
                "direction": kpi.direction, "source_label": kpi.name,
            }

        if source.startswith("tracker_"):
            Bridge = self.env["fleetone.tracker.rate.report.bridge"].sudo().with_company(company)
            lines = Bridge.search([("company_id", "=", company.id), ("report_date", ">=", start), ("report_date", "<=", end)])
            if source == "tracker_expected_revenue":
                value = sum(lines.mapped("total_should_have_earned")); label = _("Tracker Expected Revenue")
            elif source == "tracker_actual_revenue":
                value = sum(lines.mapped("total_actual_revenue_amount")); label = _("Tracker Actual Revenue")
            elif source == "tracker_revenue_variance":
                value = sum(lines.mapped("total_revenue_variance_amount")); label = _("Tracker Revenue Variance")
            else:
                value = sum(lines.mapped("total_billable_units")); label = _("Tracker Billable Units")
            return {"value": value, "monetary": value if source != "tracker_billable_units" else 0.0, "count": len(lines), "unit_label": self.unit_label, "target_enabled": False, "target": 0.0, "direction": "neutral", "source_label": label}

        if source in {"open_alerts", "critical_alerts", "overdue_alerts"}:
            Alert = self.env["fleetone.alert.event"].sudo().with_company(company)
            domain=[("company_id","=",company.id),("state","in",("open","acknowledged"))]
            if source == "critical_alerts": domain += [("severity","=","critical")]
            if source == "overdue_alerts": domain += [("due_date","!=",False),("due_date","<",fields.Date.context_today(self))]
            count=Alert.search_count(domain)
            return {"value": float(count), "monetary": 0.0, "count": count, "unit_label": self.unit_label or "Count", "target_enabled": False, "target": 0.0, "direction": "lower", "source_label": dict(SOURCE_SELECTION)[source]}

        if source in {"completed_report_runs", "failed_report_runs"}:
            Run=self.env["fleetone.reporting.run"].sudo().with_company(company)
            state="done" if source=="completed_report_runs" else "failed"
            start_dt = datetime.combine(start, time.min)
            end_dt = datetime.combine(end, time.max)
            domain=[("company_id","=",company.id),("state","=",state),("requested_at",">=",start_dt),("requested_at","<=",end_dt)]
            count=Run.search_count(domain)
            return {"value": float(count), "monetary":0.0,"count":count,"unit_label":self.unit_label or "Count","target_enabled":False,"target":0.0,"direction":"higher" if state=="done" else "lower","source_label":dict(SOURCE_SELECTION)[source]}

        if source == "report_exceptions":
            Line=self.env["fleetone.reporting.line"].sudo().with_company(company)
            count=Line.search_count([("company_id","=",company.id),("bucket_date",">=",start),("bucket_date","<=",end),("is_exception","=",True)])
            return {"value":float(count),"monetary":0.0,"count":count,"unit_label":self.unit_label or "Count","target_enabled":False,"target":0.0,"direction":"lower","source_label":_("Reporting Exceptions")}
        raise UserError(_("No fixed Dashboard adapter exists for %s.") % source)

    def _trend(self, company, end, limit=12):
        self.ensure_one()
        if self.source_type == "reporting_kpi" and self.reporting_kpi_id:
            Snapshot=self.env["fleetone.reporting.kpi.snapshot"].sudo().with_company(company)
            rows=Snapshot.search([("kpi_id","=",self.reporting_kpi_id.id),("company_id","=",company.id),("snapshot_date","<=",end)],order="snapshot_date desc,id desc",limit=limit)
            return [{"date":iso(r.snapshot_date),"value":r.value} for r in reversed(rows)]
        Snapshot=self.env["fleetone.dashboard.metric.snapshot"].sudo().with_company(company)
        rows=Snapshot.search([("tile_id","=",self.id),("company_id","=",company.id),("snapshot_date","<=",end)],order="generated_at desc,id desc",limit=limit)
        return [{"date":iso(r.snapshot_date),"value":r.value} for r in reversed(rows)]

    def _status(self, metric):
        self.ensure_one()
        value=metric["value"]
        if metric.get("target_enabled"):
            target=metric.get("target",0.0); direction=metric.get("direction")
            if direction=="higher": return "good" if value >= target else "warning"
            if direction=="lower": return "good" if value <= target else "warning"
        if self.threshold_direction == "above":
            if value >= self.critical_threshold: return "critical"
            if value >= self.warning_threshold: return "warning"
        elif self.threshold_direction == "below":
            if value <= self.critical_threshold: return "critical"
            if value <= self.warning_threshold: return "warning"
        return "neutral"

    def _drilldown_action(self, company, start, end):
        self.ensure_one()
        source=self.source_type
        if source=="reporting_kpi":
            return source_action("fleetone.reporting.kpi.snapshot",[("kpi_id","=",self.reporting_kpi_id.id),("company_id","=",company.id)],self.name,"list,graph,pivot,form")
        if source.startswith("tracker_"):
            return source_action("fleetone.tracker.rate.report.bridge",[("company_id","=",company.id),("report_date",">=",start),("report_date","<=",end)],self.name,"list,graph,pivot,form")
        if source in {"open_alerts","critical_alerts","overdue_alerts"}:
            domain=[("company_id","=",company.id),("state","in",("open","acknowledged"))]
            if source=="critical_alerts": domain += [("severity","=","critical")]
            if source=="overdue_alerts": domain += [("due_date","!=",False),("due_date","<",fields.Date.context_today(self))]
            return source_action("fleetone.alert.event",domain,self.name,"list,kanban,form")
        if source in {"completed_report_runs","failed_report_runs"}:
            state="done" if source=="completed_report_runs" else "failed"
            return source_action("fleetone.reporting.run",[("company_id","=",company.id),("state","=",state)],self.name,"list,form,pivot,graph")
        if source=="report_exceptions":
            return source_action("fleetone.reporting.line",[("company_id","=",company.id),("bucket_date",">=",start),("bucket_date","<=",end),("is_exception","=",True)],self.name,"list,pivot,graph,form")
        return False

    def _client_payload(self, company, start, end):
        self.ensure_one()
        metric=self._metric_value(company,start,end)
        return {
            "id":self.id,"name":self.name,"code":self.code,"source_type":self.source_type,
            "source_label":metric["source_label"],"value":metric["value"],"display_type":self.display_type,
            "unit_label":metric["unit_label"],"status":self._status(metric),"icon_class":self.icon_class,
            "target_enabled":metric.get("target_enabled",False),"target":metric.get("target",0.0),
            "trend":self._trend(company,end) if self.show_trend else [],
            "action":self._drilldown_action(company,start,end),
        }

    def _snapshot_vals(self, company, start, end, metric, run):
        self.ensure_one()
        return {
            "workspace_id":self.workspace_id.id,"tile_id":self.id,"refresh_run_id":run.id,
            "company_id":company.id,"snapshot_date":end,"period_key":run.period_key,
            "date_from":start,"date_to":end,"generated_by_id":self.env.user.id,
            "value":metric["value"],"monetary_value":metric["monetary"],"count_value":metric["count"],
            "unit_label":metric["unit_label"],"source_label":metric["source_label"],"status":self._status(metric),
        }

    def action_open_drilldown(self):
        self.ensure_one(); require_viewer(self.env)
        today = fields.Date.context_today(self)
        return self._drilldown_action(self.env.company, today, today)

    def action_view_snapshots(self):
        self.ensure_one(); require_viewer(self.env)
        return source_action("fleetone.dashboard.metric.snapshot",[("tile_id","=",self.id)],_("Tile Snapshots"),"list,graph,pivot,form")


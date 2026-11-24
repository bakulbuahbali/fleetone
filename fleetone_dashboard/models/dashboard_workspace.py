# -*- coding: utf-8 -*-
"""Governed dashboard workspace and client-action service."""

import base64
import csv
import io

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    ensure_company_access, internal_context, is_internal, iso, period_bounds,
    require_analyst, require_manager, require_viewer,
)


class FleetoneDashboardWorkspace(models.Model):
    _name = "fleetone.dashboard.workspace"
    _description = "FleetOne Dashboard Workspace"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, name, id"

    name = fields.Char(required=True, tracking=True, index=True)
    code = fields.Char(required=True, tracking=True, index=True)
    company_id = fields.Many2one(
        "res.company", index=True,
        help="Leave empty to make this presentation workspace available to all allowed companies.",
    )
    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=10)
    state = fields.Selection(
        [("draft", "Draft"), ("active", "Active"), ("archived", "Archived")],
        default="draft", required=True, tracking=True, index=True,
    )
    default_period = fields.Selection(
        [
            ("today", "Today"), ("wtd", "Week to Date"), ("mtd", "Month to Date"),
            ("qtd", "Quarter to Date"), ("ytd", "Year to Date"),
            ("last_30", "Last 30 Days"), ("last_90", "Last 90 Days"),
        ], default="mtd", required=True,
    )
    auto_refresh = fields.Boolean(default=True)
    refresh_minutes = fields.Integer(default=60)
    description = fields.Text()
    tile_ids = fields.One2many("fleetone.dashboard.tile", "workspace_id", string="Dashboard Tiles")
    refresh_run_ids = fields.One2many("fleetone.dashboard.refresh.run", "workspace_id", readonly=True)
    metric_snapshot_ids = fields.One2many("fleetone.dashboard.metric.snapshot", "workspace_id", readonly=True)
    tile_count = fields.Integer(compute="_compute_counts")
    refresh_run_count = fields.Integer(compute="_compute_counts")
    snapshot_count = fields.Integer(compute="_compute_counts")
    last_refresh_at = fields.Datetime(compute="_compute_last_refresh")
    last_refresh_state = fields.Selection(
        [("running", "Running"), ("done", "Done"), ("error", "Error")],
        compute="_compute_last_refresh",
    )

    _uniq_dashboard_workspace_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Dashboard Workspace code must be unique inside its company scope.",
    )

    @api.depends("tile_ids", "refresh_run_ids", "metric_snapshot_ids")
    def _compute_counts(self):
        for workspace in self:
            workspace.tile_count = len(workspace.tile_ids)
            workspace.refresh_run_count = len(workspace.refresh_run_ids)
            workspace.snapshot_count = len(workspace.metric_snapshot_ids)

    def _compute_last_refresh(self):
        Run = self.env["fleetone.dashboard.refresh.run"]
        for workspace in self:
            latest = Run.search([("workspace_id", "=", workspace.id)], order="started_at desc,id desc", limit=1)
            workspace.last_refresh_at = latest.finished_at or latest.started_at if latest else False
            workspace.last_refresh_state = latest.state if latest else False

    @api.constrains("code", "company_id")
    def _check_code_scope(self):
        for record in self:
            code = (record.code or "").strip().upper()
            if not code or not code.replace("_", "").replace("-", "").isalnum():
                raise ValidationError(_("Workspace code may contain letters, numbers, underscore and hyphen only."))
            scope = [("company_id", "=", record.company_id.id if record.company_id else False)]
            if self.search_count([("id", "!=", record.id), ("code", "=", code)] + scope):
                raise ValidationError(_("Dashboard Workspace code must be unique inside its company/shared scope."))

    @api.constrains("refresh_minutes")
    def _check_refresh_minutes(self):
        for record in self:
            if record.refresh_minutes < 5 or record.refresh_minutes > 1440:
                raise ValidationError(_("Refresh Minutes must be between 5 and 1440."))

    @api.model_create_multi
    def create(self, vals_list):
        require_manager(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            vals["code"] = (vals.get("code") or "").strip().upper()
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if not is_internal(self.env):
            require_manager(self.env)
            if "state" in vals:
                raise AccessError(_("Use Dashboard Workspace lifecycle actions to change status."))
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = (vals.get("code") or "").strip().upper()
        return super().write(vals)

    def unlink(self):
        require_manager(self.env)
        for workspace in self:
            if workspace.state != "draft" or workspace.refresh_run_count or workspace.snapshot_count:
                raise UserError(_("Only Draft Workspaces without history can be deleted. Archive historical Workspaces instead."))
        return super().unlink()

    def action_activate(self):
        require_manager(self.env)
        for workspace in self:
            if not workspace.tile_ids:
                raise UserError(_("Add at least one Dashboard Tile before activation."))
            workspace.with_context(**internal_context()).write({"state": "active", "active": True})
        return True

    def action_archive(self):
        require_manager(self.env)
        self.with_context(**internal_context()).write({"state": "archived", "active": False})
        return True

    def action_restore_draft(self):
        require_manager(self.env)
        self.with_context(**internal_context()).write({"state": "draft", "active": True})
        return True

    def action_open_dashboard(self):
        self.ensure_one()
        require_viewer(self.env)
        return {
            "type": "ir.actions.client",
            "name": self.display_name,
            "tag": "fleetone_dashboard.enterprise_dashboard",
            "params": {"workspace_id": self.id, "period": self.default_period},
        }

    def action_refresh_now(self):
        self.ensure_one()
        require_analyst(self.env)
        self._refresh_workspace(company=self.env.company, period=self.default_period, persist_snapshot=True)
        return True

    def action_view_refresh_runs(self):
        self.ensure_one(); require_viewer(self.env)
        return {
            "type": "ir.actions.act_window", "name": _("Dashboard Refresh Runs"),
            "res_model": "fleetone.dashboard.refresh.run", "view_mode": "list,form,graph,pivot",
            "domain": [("workspace_id", "=", self.id)],
        }

    def action_view_metric_snapshots(self):
        self.ensure_one(); require_viewer(self.env)
        return {
            "type": "ir.actions.act_window", "name": _("Dashboard Metric Snapshots"),
            "res_model": "fleetone.dashboard.metric.snapshot", "view_mode": "list,form,graph,pivot",
            "domain": [("workspace_id", "=", self.id)],
        }

    def action_print_summary(self):
        self.ensure_one(); require_viewer(self.env)
        return self.env.ref("fleetone_dashboard.action_report_dashboard_workspace").report_action(self)

    @api.model
    def list_available_workspaces(self):
        require_viewer(self.env)
        workspaces = self.search([("state", "=", "active"), "|", ("company_id", "=", False), ("company_id", "=", self.env.company.id)])
        return [{"id": w.id, "name": w.name, "code": w.code, "default_period": w.default_period} for w in workspaces]

    @api.model
    def get_dashboard_payload(self, workspace_id=False, period="mtd", date_from=False, date_to=False):
        require_viewer(self.env)
        company = ensure_company_access(self.env, self.env.company)
        workspace = self.browse(workspace_id).exists() if workspace_id else self.search([
            ("state", "=", "active"), "|", ("company_id", "=", False), ("company_id", "=", company.id)
        ], order="sequence,name", limit=1)
        if not workspace:
            raise UserError(_("No active Dashboard Workspace is available for this company."))
        if workspace.company_id and workspace.company_id != company:
            raise AccessError(_("This Dashboard Workspace belongs to another company."))
        start, end = period_bounds(self.env, period or workspace.default_period, date_from, date_to)
        tiles = [tile._client_payload(company, start, end) for tile in workspace.tile_ids.filtered(lambda t: t.active).sorted("sequence")]

        Alert = self.env["fleetone.alert.event"].sudo().with_company(company)
        alert_domain = [("company_id", "=", company.id), ("state", "in", ("open", "acknowledged"))]
        alert_summary = {
            "open": Alert.search_count(alert_domain),
            "critical": Alert.search_count(alert_domain + [("severity", "=", "critical")]),
            "overdue": Alert.search_count(alert_domain + [("due_date", "!=", False), ("due_date", "<", fields.Date.context_today(self))]),
        }

        Run = self.env["fleetone.reporting.run"].sudo().with_company(company)
        recent = Run.search([("company_id", "=", company.id)], order="requested_at desc,id desc", limit=5)
        recent_runs = [{
            "id": r.id, "name": r.name, "report": r.report_id.name, "state": r.state,
            "requested_at": fields.Datetime.to_string(r.requested_at) if r.requested_at else False,
        } for r in recent]

        return {
            "workspace": {"id": workspace.id, "name": workspace.name, "code": workspace.code},
            "company": {"id": company.id, "name": company.name, "currency": company.currency_id.name},
            "period": {"key": period, "date_from": iso(start), "date_to": iso(end)},
            "tiles": tiles,
            "alerts": alert_summary,
            "recent_runs": recent_runs,
            "permissions": {
                "can_refresh": bool(
                    self.env.is_superuser()
                    or self.env.user.has_group("fleetone_dashboard.group_fleetone_dashboard_analyst")
                ),
                "can_manage": bool(
                    self.env.is_superuser()
                    or self.env.user.has_group("fleetone_dashboard.group_fleetone_dashboard_manager")
                ),
            },
            "refreshed_at": fields.Datetime.to_string(fields.Datetime.now()),
        }

    def _refresh_workspace(self, company, period="mtd", date_from=False, date_to=False, persist_snapshot=True):
        self.ensure_one()
        require_analyst(self.env)
        company = ensure_company_access(self.env, company)
        if self.company_id and self.company_id != company:
            raise AccessError(_("Workspace and refresh company must match."))
        start, end = period_bounds(self.env, period, date_from, date_to)
        Run = self.env["fleetone.dashboard.refresh.run"].sudo().with_context(**internal_context())
        run = Run.create({
            "name": self.env["ir.sequence"].next_by_code("fleetone.dashboard.refresh.run") or "DBRUN",
            "workspace_id": self.id,
            "company_id": company.id,
            "requested_by_id": self.env.user.id,
            "started_at": fields.Datetime.now(),
            "state": "running",
            "period_key": period,
            "date_from": start,
            "date_to": end,
        })
        created = 0
        try:
            # Preserve the original Tracker dashboard snapshot contract as part of every refresh.
            self.env["fleetone.tracker.rate.dashboard.bridge"].sudo().with_context(**internal_context()).rebuild_snapshot(end, company)
            Snapshot = self.env["fleetone.dashboard.metric.snapshot"].sudo().with_context(**internal_context())
            for tile in self.tile_ids.filtered(lambda t: t.active).sorted("sequence"):
                metric = tile._metric_value(company, start, end)
                if persist_snapshot:
                    Snapshot.create(tile._snapshot_vals(company, start, end, metric, run))
                    created += 1
            run.write({
                "state": "done", "finished_at": fields.Datetime.now(),
                "tile_count": len(self.tile_ids.filtered(lambda t: t.active)),
                "snapshot_count": created,
            })
        except Exception as exc:
            run.write({"state": "error", "finished_at": fields.Datetime.now(), "error_message": str(exc)})
            raise
        return run

    def _csv_attachment(self, period="mtd", date_from=False, date_to=False):
        self.ensure_one()
        require_analyst(self.env)
        payload = self.get_dashboard_payload(self.id, period=period, date_from=date_from, date_to=date_to)
        stream = io.StringIO()
        writer = csv.writer(stream)
        writer.writerow(["FleetOne Dashboard", payload["workspace"]["name"]])
        writer.writerow(["Company", payload["company"]["name"]])
        writer.writerow(["Period", payload["period"]["date_from"], payload["period"]["date_to"]])
        writer.writerow([])
        writer.writerow(["Tile", "Value", "Unit", "Status", "Source"])
        for tile in payload["tiles"]:
            writer.writerow([tile["name"], tile["value"], tile["unit_label"], tile["status"], tile["source_label"]])
        data = base64.b64encode(stream.getvalue().encode("utf-8-sig"))
        attachment = self.env["ir.attachment"].create({
            "name": f"FleetOne_Dashboard_{self.code}_{payload['period']['date_to']}.csv",
            "datas": data,
            "mimetype": "text/csv",
            "res_model": self._name,
            "res_id": self.id,
        })
        return attachment

    @api.model
    def _cron_refresh_dashboards(self):
        enabled = str(self.env["ir.config_parameter"].sudo().get_param("fleetone_dashboard.auto_refresh", "True")).lower() in {"1", "true", "yes", "on"}
        if not enabled:
            return True
        companies = self.env["res.company"].sudo().search([])
        workspaces = self.sudo().search([("state", "=", "active"), ("auto_refresh", "=", True)])
        for company in companies:
            for workspace in workspaces.filtered(lambda w: not w.company_id or w.company_id == company):
                try:
                    workspace.sudo().with_company(company)._refresh_workspace(company, workspace.default_period, persist_snapshot=True)
                except Exception:
                    # The persisted Refresh Run records the error; one workspace must not block others.
                    continue
        return True


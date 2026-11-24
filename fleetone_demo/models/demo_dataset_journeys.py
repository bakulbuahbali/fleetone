# -*- coding: utf-8 -*-
"""Control Center actions for the Model-by-Model / Bounded-Journey engine."""
from odoo import api, fields, models, _

from .demo_internal import require_demo_viewer


class FleetOneDemoDatasetJourneys(models.Model):
    _inherit = "fleetone.demo.dataset"

    journey_ids = fields.One2many(
        "fleetone.demo.journey", "dataset_id", string="Execution Journeys", readonly=True
    )
    journey_engine_version = fields.Char(
        string="Journey Engine",
        compute="_compute_journey_progress",
    )
    journey_count = fields.Integer(compute="_compute_journey_progress")
    journey_pass_count = fields.Integer(compute="_compute_journey_progress")
    journey_remaining_count = fields.Integer(compute="_compute_journey_progress")
    journey_waiting_count = fields.Integer(compute="_compute_journey_progress")
    journey_ready_count = fields.Integer(compute="_compute_journey_progress")
    journey_partial_count = fields.Integer(compute="_compute_journey_progress")
    journey_blocked_count = fields.Integer(compute="_compute_journey_progress")
    journey_failed_count = fields.Integer(compute="_compute_journey_progress")
    journey_progress_percent = fields.Float(compute="_compute_journey_progress")
    journey_progress_label = fields.Char(compute="_compute_journey_progress")
    journey_progress_summary = fields.Char(compute="_compute_journey_progress")
    current_journey_position = fields.Integer(compute="_compute_journey_progress")
    current_journey_id = fields.Many2one(
        "fleetone.demo.journey", compute="_compute_journey_progress"
    )
    current_journey_state = fields.Selection(
        related="current_journey_id.state", string="Current Journey State", readonly=True
    , depends=['journey_ids.state', 'journey_ids.active_catalog', 'journey_ids.sequence'])

    @api.depends("journey_ids.state", "journey_ids.active_catalog", "journey_ids.sequence")
    def _compute_journey_progress(self):
        engine_version = self.env["fleetone.demo.journey.engine"].CATALOG_VERSION
        for dataset in self:
            rows = dataset.journey_ids.filtered("active_catalog").sorted(
                lambda row: (row.sequence, row.id)
            )
            passed = rows.filtered(lambda row: row.state == "pass")
            waiting = rows.filtered(lambda row: row.state == "waiting")
            ready = rows.filtered(lambda row: row.state == "ready")
            partial = rows.filtered(lambda row: row.state == "partial")
            blocked = rows.filtered(lambda row: row.state == "blocked")
            failed = rows.filtered(lambda row: row.state == "failed")
            current = rows.filtered(lambda row: row.state != "pass")[:1]
            total = len(rows)
            pass_count = len(passed)
            remaining = max(total - pass_count, 0)
            current_position = 0
            if current:
                for position, row in enumerate(rows, start=1):
                    if row.id == current.id:
                        current_position = position
                        break
            progress = (100.0 * pass_count / total) if total else 0.0
            dataset.journey_engine_version = engine_version
            dataset.journey_count = total
            dataset.journey_pass_count = pass_count
            dataset.journey_remaining_count = remaining
            dataset.journey_waiting_count = len(waiting)
            dataset.journey_ready_count = len(ready)
            dataset.journey_partial_count = len(partial)
            dataset.journey_blocked_count = len(blocked)
            dataset.journey_failed_count = len(failed)
            dataset.journey_progress_percent = progress
            dataset.journey_progress_label = _(
                "%(passed)s/%(total)s PASS · %(remaining)s LEFT",
                passed=pass_count, total=total, remaining=remaining,
            )
            if current:
                dataset.journey_progress_summary = _(
                    "%(percent).2f%% complete · Current %(position)s/%(total)s: %(name)s [%(state)s]",
                    percent=progress,
                    position=current_position,
                    total=total,
                    name=current.journey_name,
                    state=(current.state or "").upper(),
                )
            else:
                dataset.journey_progress_summary = _(
                    "100.00%% complete · All %(total)s Journeys PASS",
                    total=total,
                ) if total else _("Journey catalog is not initialized.")
            dataset.current_journey_position = current_position
            dataset.current_journey_id = current

    def action_open_journeys_progress(self):
        """Open the active Journey catalog with a live progress/remaining summary."""
        self.ensure_one()
        require_demo_viewer(self.env)
        self.env["fleetone.demo.journey.engine"].ensure_catalog(self)
        self.invalidate_recordset([
            "journey_count", "journey_pass_count", "journey_remaining_count",
            "journey_waiting_count", "journey_ready_count", "journey_partial_count",
            "journey_blocked_count", "journey_failed_count", "journey_progress_percent",
            "journey_progress_label", "journey_progress_summary",
            "current_journey_position", "current_journey_id",
        ])
        return {
            "type": "ir.actions.act_window",
            "name": _(
                "Journeys Progress — %(passed)s/%(total)s PASS · %(remaining)s Remaining",
                passed=self.journey_pass_count,
                total=self.journey_count,
                remaining=self.journey_remaining_count,
            ),
            "res_model": "fleetone.demo.journey",
            "view_mode": "list,form",
            "domain": [("dataset_id", "=", self.id), ("active_catalog", "=", True)],
            "context": {"search_default_not_pass": 1},
        }

    def action_open_journeys(self):
        self.ensure_one()
        require_demo_viewer(self.env)
        self.env["fleetone.demo.journey.engine"].ensure_catalog(self)
        return {
            "type": "ir.actions.act_window",
            "name": _("Model-by-Model / Bounded Journeys"),
            "res_model": "fleetone.demo.journey",
            "view_mode": "list,form",
            "domain": [("dataset_id", "=", self.id), ("active_catalog", "=", True)],
            "context": {"search_default_not_pass": 1},
        }

    def action_reconcile_existing_dataset(self):
        self.ensure_one()
        return self.env["fleetone.demo.journey.engine"].reconcile(self)

    def action_execute_current(self):
        self.ensure_one()
        return self.env["fleetone.demo.journey.engine"].execute_current(self)

    def action_execute_next(self):
        self.ensure_one()
        return self.env["fleetone.demo.journey.engine"].execute_next(self)

    def action_execute_next_10(self):
        self.ensure_one()
        return self.env["fleetone.demo.journey.engine"].execute_next_batch(self, limit=10)

    def action_download_last_batch_diagnostic(self):
        self.ensure_one()
        require_demo_viewer(self.env)
        attachment = self.last_batch_diagnostic_attachment_id
        if not attachment:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("FleetOne Demo Batch Diagnostic"),
                    "message": _("No Execute Next batch diagnostic has been generated yet."),
                    "type": "warning",
                    "sticky": False,
                },
            }
        if attachment.res_model != "fleetone.demo.dataset" or attachment.res_id != self.id:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("FleetOne Demo Batch Diagnostic"),
                    "message": _("The stored diagnostic attachment binding is invalid."),
                    "type": "danger",
                    "sticky": True,
                },
            }
        return {
            "type": "ir.actions.act_url",
            "url": "/web/content/%s?download=true" % attachment.id,
            "target": "self",
        }

    def action_generate_full(self):
        self.ensure_one()
        return self.env["fleetone.demo.journey.engine"].generate_full(self)

    def action_generate(self):
        """Legacy button/API compatibility: Generate now orchestrates the shared Journey Engine."""
        self.ensure_one()
        return self.action_generate_full()

    def action_run_source_preflight(self):
        """Legacy compatibility: source validation is Journey 01, never a second engine."""
        self.ensure_one()
        return self.env["fleetone.demo.journey.engine"].validate_source_contract(self)

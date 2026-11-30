from odoo import _, api, fields, models
from odoo.exceptions import AccessError


class QueryOneScenarioRun(models.Model):
    """Immutable-ish operational record for one scenario run."""

    _name = "queryone.scenario.run"
    _description = "QueryOne Scenario Run"
    _order = "started_at desc, id desc"

    name = fields.Char(required=True, copy=False, index=True)
    scenario_id = fields.Many2one("queryone.scenario", required=True, ondelete="restrict", index=True)
    user_id = fields.Many2one("res.users", required=True, ondelete="restrict", index=True)
    company_id = fields.Many2one("res.company", required=True, ondelete="restrict", index=True)
    database_name = fields.Char(required=True, readonly=True, index=True)
    environment_type = fields.Selection(
        [
            ("development", "Development"),
            ("test", "Test"),
            ("demo", "Demo"),
            ("staging", "Staging"),
            ("production", "Production"),
        ],
        required=True,
        readonly=True,
        index=True,
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("running", "Running"),
            ("success", "Success"),
            ("partial", "Partial"),
            ("failed", "Failed"),
            ("reset", "Reset"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        default="draft",
        readonly=True,
        index=True,
    )
    atomicity = fields.Selection(
        [("step", "Atomic per Step"), ("scenario", "Atomic Whole Scenario")],
        readonly=True,
        required=True,
    )
    rerun_policy = fields.Selection(
        [
            ("block", "Block"),
            ("skip", "Skip Existing"),
            ("update", "Update Existing"),
            ("recreate", "Recreate"),
        ],
        readonly=True,
        required=True,
    )
    parameter_snapshot = fields.Json(readonly=True)
    started_at = fields.Datetime(readonly=True, required=True)
    finished_at = fields.Datetime(readonly=True)
    duration_ms = fields.Integer(readonly=True)
    created_record_count = fields.Integer(readonly=True)
    updated_record_count = fields.Integer(readonly=True)
    execution_count = fields.Integer(compute="_compute_counts")
    failed_execution_count = fields.Integer(compute="_compute_counts")
    demo_record_count = fields.Integer(compute="_compute_counts")
    execution_ids = fields.One2many("queryone.query.execution", "scenario_run_id", string="Executions")
    demo_record_ids = fields.One2many("queryone.demo.record", "scenario_run_id", string="Demo Records")
    message = fields.Text(readonly=True)
    error_message = fields.Text(readonly=True)
    reset_at = fields.Datetime(readonly=True)
    reset_by = fields.Many2one("res.users", readonly=True, ondelete="set null")

    running_lock_key = fields.Char(
        readonly=True,
        copy=False,
        help="Internal unique key populated only while a run is active to prevent concurrent execution.",
    )

    _name_unique = models.Constraint(
        "UNIQUE(name)",
        "The QueryOne scenario run number must be unique.",
    )
    _running_lock_unique = models.Constraint(
        "UNIQUE(running_lock_key)",
        "This QueryOne scenario is already running for the selected company.",
    )

    def _compute_counts(self):
        Execution = self.env["queryone.query.execution"]
        for record in self:
            record.execution_count = Execution.search_count([("scenario_run_id", "=", record.id)])
            record.failed_execution_count = Execution.search_count(
                [("scenario_run_id", "=", record.id), ("state", "in", ["failed", "blocked", "rolled_back"])]
            )
            record.demo_record_count = self.env["queryone.demo.record"].search_count(
                [("scenario_run_id", "=", record.id)]
            )

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get("queryone_internal_run"):
            raise AccessError(_("Scenario run records can only be created by QueryOne runtime services."))
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.context.get("queryone_internal_run"):
            raise AccessError(_("Scenario run records are managed by QueryOne runtime services."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Scenario run audit records cannot be deleted through normal operations."))

    @api.model
    def _create_internal(self, values):
        values = dict(values)
        values.setdefault("name", self.env["ir.sequence"].sudo().next_by_code("queryone.scenario.run") or "QRUN/New")
        return self.sudo().with_context(queryone_internal_run=True).create(values)

    def _write_internal(self, values):
        return self.sudo().with_context(queryone_internal_run=True).write(values)

    def action_open_scenario(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "queryone.scenario",
            "res_id": self.scenario_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_executions(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("queryone.action_queryone_execution")
        action["domain"] = [("scenario_run_id", "=", self.id)]
        return action

    def action_open_demo_records(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("queryone.action_queryone_demo_record")
        action["domain"] = [("scenario_run_id", "=", self.id)]
        return action

    guided_error = fields.Text(compute="_compute_guided_error", compute_sudo=False)

    def _compute_guided_error(self):
        # Never elevate rights to show errors from another user's execution.
        Execution = self.env["queryone.query.execution"]
        for run in self:
            failed = Execution.search([("scenario_run_id", "=", run.id),
                                       ("state", "in", ["failed", "blocked", "rolled_back"])], order="id", limit=20)
            details = ["%s | %s | %s\n%s: %s" % (
                item.name, item.scenario_step_id.name or item.query_name_snapshot,
                item.state, item.error_type or "", item.error_message or item.message or "—")
                for item in failed]
            run.guided_error = "\n\n".join(details) or run.error_message or _("No visible detailed execution error. Ask a QueryOne Manager to review this run.")

    def action_guided_results(self):
        self.ensure_one()
        self.check_access("read")
        results = self.env["queryone.query.result"].search([
            ("execution_id.scenario_run_id", "=", self.id),
            ("execution_id.state", "=", "success"),
        ])
        if len(results) == 1:
            return {"type": "ir.actions.act_window", "res_model": "queryone.query.result",
                    "res_id": results.id, "view_mode": "form", "target": "current"}
        action = self.env["ir.actions.actions"]._for_xml_id("queryone.action_queryone_result")
        action["domain"] = [("id", "in", results.ids)]
        return action

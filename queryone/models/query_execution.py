from odoo import _, api, fields, models
from odoo.exceptions import AccessError


class QueryOneQueryExecution(models.Model):
    """Immutable audit evidence for every QueryOne execution attempt."""

    _name = "queryone.query.execution"
    _description = "QueryOne Execution"
    _order = "started_at desc, id desc"
    _rec_name = "name"

    name = fields.Char(required=True, copy=False, index=True)
    query_id = fields.Many2one(
        "queryone.query",
        required=True,
        ondelete="restrict",
        index=True,
    )
    query_name_snapshot = fields.Char(required=True, readonly=True)
    query_code_snapshot = fields.Char(required=True, readonly=True)
    query_version = fields.Integer(required=True, readonly=True)
    query_checksum = fields.Char(readonly=True)

    scenario_id = fields.Many2one("queryone.scenario", ondelete="set null", index=True)
    scenario_step_id = fields.Many2one("queryone.scenario.step", ondelete="set null", index=True)
    scenario_run_id = fields.Many2one("queryone.scenario.run", ondelete="set null", index=True)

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

    execution_mode = fields.Selection(
        [
            ("sql", "SQL"),
            ("orm", "Odoo ORM"),
            ("handler", "Registered Handler"),
        ],
        required=True,
        readonly=True,
        index=True,
    )
    operation_type = fields.Selection(
        [
            ("select", "SELECT"),
            ("insert", "INSERT"),
            ("update", "UPDATE"),
            ("delete", "DELETE"),
            ("create", "ORM Create"),
            ("write", "ORM Write"),
            ("unlink", "ORM Delete"),
            ("handler", "Registered Handler"),
        ],
        required=True,
        readonly=True,
        index=True,
    )
    risk_level = fields.Selection(
        [
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
            ("critical", "Critical"),
        ],
        required=True,
        readonly=True,
        index=True,
    )
    state = fields.Selection(
        [
            ("queued", "Queued"),
            ("running", "Running"),
            ("success", "Success"),
            ("failed", "Failed"),
            ("blocked", "Blocked"),
            ("rolled_back", "Rolled Back"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        default="queued",
        readonly=True,
        copy=False,
        index=True,
    )
    is_preview = fields.Boolean(readonly=True)
    request_origin = fields.Selection(
        [
            ("manual", "Manual"),
            ("scenario", "Scenario"),
            ("api", "API"),
            ("system", "System"),
        ],
        required=True,
        default="manual",
        readonly=True,
        index=True,
    )

    started_at = fields.Datetime(required=True, readonly=True, index=True)
    finished_at = fields.Datetime(readonly=True)
    duration_ms = fields.Integer(readonly=True)
    affected_rows = fields.Integer(readonly=True)
    result_row_count = fields.Integer(readonly=True)
    result_truncated = fields.Boolean(readonly=True)

    parameter_snapshot = fields.Json(readonly=True)
    query_snapshot = fields.Text(readonly=True)
    definition_snapshot = fields.Json(readonly=True)

    error_type = fields.Char(readonly=True, index=True)
    error_message = fields.Text(readonly=True)
    technical_trace = fields.Text(
        readonly=True,
        groups="queryone.group_queryone_admin",
    )
    message = fields.Text(readonly=True)

    result_id = fields.Many2one(
        "queryone.query.result",
        readonly=True,
        ondelete="set null",
    )

    _name_unique = models.Constraint(
        "UNIQUE(name)",
        "The QueryOne execution number must be unique.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get("queryone_internal_audit"):
            raise AccessError(_("Execution audit records can only be created by QueryOne runtime services."))
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.context.get("queryone_internal_audit"):
            raise AccessError(_("Execution audit records are immutable."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Execution audit records cannot be deleted through normal application operations."))

    @api.model
    def _create_internal(self, values):
        """Explicit sudo boundary: audit creation must work even for read-only operators.

        User identity is passed in ``values`` before elevating, so sudo never
        changes who is recorded as the real executor.
        """
        sequence = self.env["ir.sequence"].sudo()
        values = dict(values)
        values.setdefault("name", sequence.next_by_code("queryone.execution") or "QEX/New")
        return self.sudo().with_context(queryone_internal_audit=True).create(values)

    def _write_internal(self, values):
        return self.sudo().with_context(queryone_internal_audit=True).write(values)

    def action_open_query(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "queryone.query",
            "res_id": self.query_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_result(self):
        self.ensure_one()
        if not self.result_id:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("No stored result"),
                    "message": _("This execution did not persist a result preview."),
                    "type": "info",
                    "sticky": False,
                },
            }
        return {
            "type": "ir.actions.act_window",
            "res_model": "queryone.query.result",
            "res_id": self.result_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_scenario_run(self):
        self.ensure_one()
        if not self.scenario_run_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "queryone.scenario.run",
            "res_id": self.scenario_run_id.id,
            "view_mode": "form",
            "target": "current",
        }

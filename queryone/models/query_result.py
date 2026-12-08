from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import AccessError


class QueryOneQueryResult(models.Model):
    """Bounded preview result stored for audit/review, never as a data warehouse."""

    _name = "queryone.query.result"
    _description = "QueryOne Query Result"
    _order = "create_date desc, id desc"

    name = fields.Char(required=True, readonly=True)
    execution_id = fields.Many2one(
        "queryone.query.execution",
        required=True,
        ondelete="cascade",
        index=True,
    )
    query_id = fields.Many2one(
        related="execution_id.query_id",
        store=True,
        readonly=True,
        index=True,
    )
    column_metadata_json = fields.Json(readonly=True)
    preview_json = fields.Json(readonly=True)
    row_count = fields.Integer(readonly=True)
    truncated = fields.Boolean(readonly=True)
    storage_mode = fields.Selection(
        [("preview", "Preview")],
        required=True,
        default="preview",
        readonly=True,
    )
    expires_at = fields.Datetime(readonly=True, index=True)

    _execution_unique = models.Constraint(
        "UNIQUE(execution_id)",
        "Only one persisted preview result is allowed per execution.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get("queryone_internal_result"):
            raise AccessError(_("Query results can only be created by QueryOne runtime services."))
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.context.get("queryone_internal_result"):
            raise AccessError(_("Stored query results are immutable."))
        return super().write(vals)

    def unlink(self):
        if not self.env.context.get("queryone_retention_cleanup"):
            raise AccessError(_("Stored query results are removed only by the configured retention process."))
        return super().unlink()

    @api.model
    def _create_internal(self, values):
        values = dict(values)
        retention_days = self.env["queryone.policy.service"]._config_int(
            "queryone.result_retention_days", default=30, minimum=0
        )
        if retention_days > 0:
            values.setdefault("expires_at", fields.Datetime.now() + timedelta(days=retention_days))
        return self.sudo().with_context(queryone_internal_result=True).create(values)

    @api.model
    def _cron_cleanup_expired_results(self):
        now = fields.Datetime.now()
        expired = self.sudo().search([("expires_at", "!=", False), ("expires_at", "<", now)])
        if expired:
            expired.with_context(queryone_retention_cleanup=True).unlink()
        return True

    guided_can_execute = fields.Boolean(related="execution_id.can_continue_preview", compute_sudo=False)
    guided_is_preview = fields.Boolean(related="execution_id.is_preview", readonly=True)
    guided_has_scenario = fields.Boolean(compute="_compute_guided_has_scenario", compute_sudo=False)

    def _compute_guided_has_scenario(self):
        for result in self:
            result.guided_has_scenario = bool(result.execution_id.scenario_run_id)

    def action_guided_run(self):
        self.ensure_one()
        self.check_access("read")
        self.execution_id.check_access("read")
        self.execution_id.scenario_run_id.check_access("read")
        return self.execution_id.action_open_scenario_run()

    guided_table = fields.Html(compute="_compute_guided_table", sanitize=True, compute_sudo=False)

    @api.depends("column_metadata_json", "preview_json")
    def _compute_guided_table(self):
        from html import escape
        import json

        def cell(value):
            if value is None:
                return "—"
            if isinstance(value, (dict, list)):
                value = json.dumps(value, ensure_ascii=False)
            value = str(value)
            return escape(value[:1000] + ("…" if len(value) > 1000 else ""))

        for result in self:
            columns = result.column_metadata_json or []
            rows = result.preview_json or []
            if not isinstance(columns, list) or not isinstance(rows, list):
                result.guided_table = "<p>Result format unavailable. See raw JSON tabs.</p>"
                continue
            headers = [c.get("name", "") if isinstance(c, dict) else c for c in columns[:50]]
            parts = ["<p>Showing up to 200 stored rows, 50 columns and 1,000 characters per cell. Full stored JSON remains below.</p>",
                     '<table class="table table-sm table-bordered"><thead><tr>']
            parts.extend("<th>" + cell(c) + "</th>" for c in headers)
            parts.append("</tr></thead><tbody>")
            for row in rows[:200]:
                if not isinstance(row, (list, tuple)):
                    continue
                parts.append("<tr>")
                parts.extend("<td>" + cell(row[i] if i < len(row) else None) + "</td>" for i in range(len(headers)))
                parts.append("</tr>")
            parts.append("</tbody></table>")
            result.guided_table = "".join(parts)

    def action_guided_definition(self):
        self.ensure_one()
        self.check_access("read")
        self.execution_id.check_access("read")
        self.query_id.check_access("read")
        return self.execution_id.action_open_query()

    def action_guided_scenarios(self):
        self.ensure_one()
        self.check_access("read")
        return self.query_id.action_guided_scenarios()

    def action_guided_execution(self):
        self.ensure_one()
        self.check_access("read")
        self.execution_id.check_access("read")
        return {"type": "ir.actions.act_window", "res_model": "queryone.query.execution",
                "res_id": self.execution_id.id, "view_mode": "form", "target": "current"}

    def action_guided_execute(self):
        self.ensure_one()
        self.check_access("read")
        self.query_id.check_access("read")
        if not self.execution_id.is_preview or self.execution_id.state != "success":
            from odoo.exceptions import UserError
            raise UserError(_("Open the definition to start a new execution."))
        # Always reopen the existing parameter and confirmation workflow.
        return self.execution_id.action_execute_preview()

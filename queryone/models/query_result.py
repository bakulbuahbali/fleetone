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

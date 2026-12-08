from odoo import _, api, fields, models
from odoo.exceptions import UserError


class QueryOneConfirmWriteWizard(models.TransientModel):
    """Second explicit confirmation for database-changing operations."""

    _name = "queryone.confirm.write.wizard"
    _description = "QueryOne Confirm Write Wizard"

    execute_wizard_id = fields.Many2one("queryone.execute.wizard", required=True, readonly=True)
    query_id = fields.Many2one(related="execute_wizard_id.query_id", readonly=True)
    environment_type = fields.Char(compute="_compute_summary", readonly=True)
    database_name = fields.Char(compute="_compute_summary", readonly=True)
    summary = fields.Text(compute="_compute_summary", readonly=True)
    requires_phrase = fields.Boolean(compute="_compute_summary", readonly=True)
    confirmation_text = fields.Char(string="Type EXECUTE to Confirm")
    acknowledged = fields.Boolean(string="I understand this action can modify the active database")

    @api.depends("execute_wizard_id")
    def _compute_summary(self):
        policy = self.env["queryone.policy.service"]
        for record in self:
            query = record.query_id
            record.environment_type = policy._environment()
            record.database_name = self.env.cr.dbname
            record.requires_phrase = bool(query and (query.risk_level == "critical" or
                (query.risk_level == "high" and policy._environment() in {"production", "staging"})))
            record.summary = _(
                "Database: %(db)s\n"
                "Environment: %(environment)s\n"
                "Definition: %(query)s\n"
                "Operation: %(operation)s\n"
                "Risk: %(risk)s"
            ) % {
                "db": self.env.cr.dbname,
                "environment": policy._environment(),
                "query": query.display_name if query else "-",
                "operation": query.operation_type.upper() if query else "-",
                "risk": query.risk_level.upper() if query else "-",
            }

    def action_confirm(self):
        self.ensure_one()
        if not self.acknowledged:
            raise UserError(_("Acknowledge the database-write warning before execution."))
        if self.requires_phrase and (self.confirmation_text or "").strip().upper() != "EXECUTE":
            raise UserError(_("Type EXECUTE exactly to confirm this high-risk operation."))
        return self.execute_wizard_id._run_execute()

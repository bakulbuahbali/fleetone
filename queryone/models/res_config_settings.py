from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    """Global QueryOne safety settings stored as system parameters."""

    _inherit = "res.config.settings"

    queryone_environment = fields.Selection(
        [
            ("development", "Development"),
            ("test", "Test"),
            ("demo", "Demo"),
            ("staging", "Staging"),
            ("production", "Production"),
        ],
        string="QueryOne Environment",
        required=True,
        default="production",
        config_parameter="queryone.environment",
    )
    queryone_allow_sql_write = fields.Boolean(
        string="Allow Raw SQL Write",
        config_parameter="queryone.allow_sql_write",
        help="Additional global switch. Execution policy and query approval are still required.",
    )
    queryone_allow_orm_unlink = fields.Boolean(
        string="Allow ORM Delete",
        config_parameter="queryone.allow_orm_unlink",
        help="Additional global switch for ORM unlink operations.",
    )
    queryone_allow_scenario_reset = fields.Boolean(
        string="Allow Scenario Reset",
        config_parameter="queryone.allow_scenario_reset",
    )
    queryone_max_preview_rows = fields.Integer(
        string="Maximum Preview Rows",
        default=200,
        config_parameter="queryone.max_preview_rows",
    )
    queryone_result_retention_days = fields.Integer(
        string="Result Preview Retention (Days)",
        default=30,
        config_parameter="queryone.result_retention_days",
    )
    queryone_blocked_orm_models = fields.Char(
        string="Blocked ORM Models",
        default="res.users,res.groups,ir.model.access,ir.rule,ir.config_parameter",
        config_parameter="queryone.blocked_orm_models",
        help="Comma-separated security-sensitive technical model names blocked by default.",
    )

    @api.constrains("queryone_max_preview_rows", "queryone_result_retention_days")
    def _check_queryone_limits(self):
        for record in self:
            if record.queryone_max_preview_rows <= 0:
                raise ValidationError("QueryOne Maximum Preview Rows must be greater than zero.")
            if record.queryone_result_retention_days < 0:
                raise ValidationError("QueryOne Result Retention Days cannot be negative.")

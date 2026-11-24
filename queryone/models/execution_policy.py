from odoo import api, fields, models
from odoo.exceptions import ValidationError


class QueryOneExecutionPolicy(models.Model):
    """Environment-specific hard gate used before every execution."""

    _name = "queryone.execution.policy"
    _description = "QueryOne Execution Policy"
    _order = "environment_type, execution_mode, operation_type"

    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
    environment_type = fields.Selection(
        [
            ("development", "Development"),
            ("test", "Test"),
            ("demo", "Demo"),
            ("staging", "Staging"),
            ("production", "Production"),
        ],
        required=True,
        index=True,
    )
    execution_mode = fields.Selection(
        [
            ("sql", "SQL"),
            ("orm", "Odoo ORM"),
            ("handler", "Registered Handler"),
        ],
        required=True,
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
        index=True,
    )
    enabled = fields.Boolean(default=False)
    required_group_xmlid = fields.Char(
        required=True,
        default="queryone.group_queryone_admin",
        help="External ID checked server-side with user.has_group().",
    )
    require_approval = fields.Boolean(default=True)
    require_confirmation = fields.Boolean(default=True)
    max_rows = fields.Integer(default=5000)
    timeout_ms = fields.Integer(default=10000)
    lock_timeout_ms = fields.Integer(default=3000)
    note = fields.Text()

    _policy_unique = models.Constraint(
        "UNIQUE(environment_type, execution_mode, operation_type)",
        "Only one active policy definition is allowed for an environment, mode, and operation.",
    )
    _max_rows_positive = models.Constraint(
        "CHECK(max_rows > 0)",
        "Policy row limit must be greater than zero.",
    )
    _timeout_positive = models.Constraint(
        "CHECK(timeout_ms > 0)",
        "Policy statement timeout must be greater than zero.",
    )
    _lock_timeout_positive = models.Constraint(
        "CHECK(lock_timeout_ms > 0)",
        "Policy lock timeout must be greater than zero.",
    )

    @api.constrains("required_group_xmlid")
    def _check_required_group(self):
        for record in self:
            try:
                group = self.env.ref(record.required_group_xmlid, raise_if_not_found=False)
            except ValueError:
                group = False
            if not group or group._name != "res.groups":
                raise ValidationError("Required Group XML ID must reference an existing res.groups record.")

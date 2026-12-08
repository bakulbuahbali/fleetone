import hashlib
import json

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


EXECUTION_MODES = [
    ("sql", "SQL"),
    ("orm", "Odoo ORM"),
    ("handler", "Registered Handler"),
]

OPERATION_TYPES = [
    ("select", "SELECT"),
    ("insert", "INSERT"),
    ("update", "UPDATE"),
    ("delete", "DELETE"),
    ("create", "ORM Create"),
    ("write", "ORM Write"),
    ("unlink", "ORM Delete"),
    ("handler", "Registered Handler"),
]

RISK_LEVELS = [
    ("low", "Low"),
    ("medium", "Medium"),
    ("high", "High"),
    ("critical", "Critical"),
]


class QueryOneQuery(models.Model):
    """Versioned, approved execution definition.

    The model deliberately stores *definitions* only. Execution, policy, SQL,
    ORM, and scenario orchestration live in dedicated service models so this
    file stays readable and safe to maintain manually.
    """

    _name = "queryone.query"
    _description = "QueryOne Query"
    _order = "sequence, name, id"
    _check_company_auto = True

    name = fields.Char(required=True)
    code = fields.Char(required=True, default="New", copy=False, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    description = fields.Text()
    category_id = fields.Many2one(
        "queryone.query.category",
        ondelete="restrict",
        index=True,
    )
    tag_ids = fields.Many2many(
        "queryone.query.tag",
        "queryone_query_tag_rel",
        "query_id",
        "tag_id",
        string="Tags",
    )

    execution_mode = fields.Selection(
        EXECUTION_MODES,
        required=True,
        default="sql",
        index=True,
    )
    operation_type = fields.Selection(
        OPERATION_TYPES,
        required=True,
        default="select",
        index=True,
    )

    sql_text = fields.Text(
        string="SQL Statement",
        help="One PostgreSQL statement. Runtime values must use named placeholders such as %(company_id)s.",
    )
    orm_model = fields.Char(
        string="Odoo Model",
        help="Technical model name, for example res.partner.",
    )
    orm_values_json = fields.Text(
        string="ORM Values JSON",
        default="{}",
        help='JSON object for create/write. Runtime values may use {"$param": "parameter_name"}.',
    )
    domain_json = fields.Text(
        string="ORM Domain JSON",
        default="[]",
        help='JSON search domain for write/unlink. Runtime values may use {"$param": "parameter_name"}.',
    )
    handler_code = fields.Char(
        help=(
            "Code registered in Python by a trusted bridge addon. "
            "QueryOne never evaluates Python stored in the database."
        ),
    )

    parameter_ids = fields.One2many(
        "queryone.query.parameter",
        "query_id",
        string="Runtime Parameters",
        copy=True,
    )

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("validated", "Validated"),
            ("approved", "Approved"),
            ("disabled", "Disabled"),
        ],
        required=True,
        default="draft",
        copy=False,
        index=True,
    )
    risk_level = fields.Selection(RISK_LEVELS, required=True, default="low", copy=False, index=True)
    is_demo_query = fields.Boolean(
        string="Demo Data Definition",
        help="Marks a definition intended to participate in demo-data scenarios.",
    )
    allow_production = fields.Boolean(
        string="Explicitly Allow in Production",
        groups="queryone.group_queryone_admin",
        help="This does not bypass policy. It is an additional explicit opt-in for non-read operations in Production.",
    )
    allow_full_table_write = fields.Boolean(
        groups="queryone.group_queryone_admin",
        help=(
            "Allows an UPDATE/DELETE without a top-level WHERE only when policy also allows it. "
            "Keep disabled by default."
        ),
    )
    allow_sensitive_model = fields.Boolean(
        groups="queryone.group_queryone_admin",
        help="Allows ORM access to a model classified as security-sensitive. Policy and access rights still apply.",
    )
    require_confirmation = fields.Boolean(default=False)
    max_rows = fields.Integer(
        string="Row / Record Limit",
        default=0,
        help="0 uses the applicable execution policy limit.",
    )
    timeout_ms = fields.Integer(
        string="Statement Timeout (ms)",
        default=0,
        help="0 uses the applicable execution policy timeout.",
    )

    owner_id = fields.Many2one(
        "res.users",
        required=True,
        default=lambda self: self.env.user,
        ondelete="restrict",
        index=True,
    )
    visibility = fields.Selection(
        [
            ("private", "Private"),
            ("shared", "Shared"),
            ("system", "System"),
        ],
        required=True,
        default="private",
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        default=lambda self: self.env.company,
        index=True,
        help="Leave empty only for intentionally global technical definitions.",
    )

    version = fields.Integer(default=1, readonly=True, copy=False)
    checksum = fields.Char(compute="_compute_checksum", store=True, copy=False, index=True)
    last_executed_at = fields.Datetime(readonly=True, copy=False)
    last_execution_id = fields.Many2one(
        "queryone.query.execution",
        readonly=True,
        copy=False,
        ondelete="set null",
    )
    note = fields.Text(string="Technical Notes")

    execution_ids = fields.One2many("queryone.query.execution", "query_id", string="Executions")
    execution_count = fields.Integer(compute="_compute_execution_count")
    scenario_step_ids = fields.One2many("queryone.scenario.step", "query_id", string="Scenario Steps")
    scenario_step_count = fields.Integer(compute="_compute_scenario_step_count")

    _code_unique = models.Constraint(
        "UNIQUE(code)",
        "The QueryOne query code must be unique.",
    )
    _max_rows_non_negative = models.Constraint(
        "CHECK(max_rows >= 0)",
        "Row limit cannot be negative.",
    )
    _timeout_non_negative = models.Constraint(
        "CHECK(timeout_ms >= 0)",
        "Timeout cannot be negative.",
    )

    _MATERIAL_FIELDS = {
        "name",
        "description",
        "category_id",
        "tag_ids",
        "execution_mode",
        "operation_type",
        "sql_text",
        "orm_model",
        "orm_values_json",
        "domain_json",
        "handler_code",
        "is_demo_query",
        "allow_production",
        "allow_full_table_write",
        "allow_sensitive_model",
        "require_confirmation",
        "max_rows",
        "timeout_ms",
        "owner_id",
        "visibility",
        "company_id",
    }

    @api.depends(
        "execution_mode",
        "operation_type",
        "sql_text",
        "orm_model",
        "orm_values_json",
        "domain_json",
        "handler_code",
        "is_demo_query",
        "allow_production",
        "allow_full_table_write",
        "allow_sensitive_model",
        "require_confirmation",
        "max_rows",
        "timeout_ms",
        "company_id",
        "parameter_ids.sequence",
        "parameter_ids.name",
        "parameter_ids.label",
        "parameter_ids.data_type",
        "parameter_ids.required",
        "parameter_ids.default_value",
        "parameter_ids.model_name",
        "parameter_ids.sensitive",
    )
    def _compute_checksum(self):
        for record in self:
            payload = {
                "execution_mode": record.execution_mode,
                "operation_type": record.operation_type,
                "sql_text": record.sql_text or "",
                "orm_model": record.orm_model or "",
                "orm_values_json": record.orm_values_json or "",
                "domain_json": record.domain_json or "",
                "handler_code": record.handler_code or "",
                "is_demo_query": bool(record.is_demo_query),
                "allow_production": bool(record.allow_production),
                "allow_full_table_write": bool(record.allow_full_table_write),
                "allow_sensitive_model": bool(record.allow_sensitive_model),
                "require_confirmation": bool(record.require_confirmation),
                "max_rows": record.max_rows or 0,
                "timeout_ms": record.timeout_ms or 0,
                "company_id": record.company_id.id or False,
                "parameters": [
                    {
                        "sequence": parameter.sequence,
                        "name": parameter.name,
                        "label": parameter.label,
                        "data_type": parameter.data_type,
                        "required": bool(parameter.required),
                        "default_value": parameter.default_value or "",
                        "model_name": parameter.model_name or "",
                        "sensitive": bool(parameter.sensitive),
                    }
                    for parameter in record.parameter_ids.sorted(lambda item: (item.sequence, item.id))
                ],
            }
            canonical = json.dumps(payload, sort_keys=True, ensure_ascii=True)
            record.checksum = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def _compute_execution_count(self):
        Execution = self.env["queryone.query.execution"]
        for record in self:
            record.execution_count = Execution.search_count([("query_id", "=", record.id)])

    def _compute_scenario_step_count(self):
        Step = self.env["queryone.scenario.step"]
        for record in self:
            record.scenario_step_count = Step.search_count([("query_id", "=", record.id)])

    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env["ir.sequence"]
        for vals in vals_list:
            if not vals.get("code") or vals.get("code") == "New":
                vals["code"] = sequence.next_by_code("queryone.query") or "New"
        return super().create(vals_list)

    def write(self, vals):
        if self.env.context.get("queryone_runtime_update"):
            return super().write(vals)

        material_change = bool(self._MATERIAL_FIELDS.intersection(vals))
        if material_change:
            # A material definition change invalidates prior validation/approval.
            for record in self:
                if record.state in {"validated", "approved"}:
                    # Write per record so each definition receives its own version increment.
                    local_vals = dict(vals, state="draft", version=record.version + 1)
                    super(QueryOneQuery, record).write(local_vals)
                else:
                    local_vals = dict(vals, version=record.version + 1)
                    super(QueryOneQuery, record).write(local_vals)
            return True
        return super().write(vals)

    @api.constrains("execution_mode", "operation_type")
    def _check_mode_operation_pair(self):
        valid = {
            "sql": {"select", "insert", "update", "delete"},
            "orm": {"create", "write", "unlink"},
            "handler": {"handler"},
        }
        for record in self:
            if record.operation_type not in valid.get(record.execution_mode, set()):
                raise ValidationError(
                    _("Operation %(operation)s is not valid for execution mode %(mode)s.")
                    % {
                        "operation": record.operation_type,
                        "mode": record.execution_mode,
                    }
                )

    def action_validate(self):
        self.ensure_one()
        self._check_manager_authority()
        if self.state == "disabled":
            raise UserError(_("A disabled definition must be reopened before validation."))
        validator = self.env["queryone.validator"]
        result = validator._validate_definition(self)
        self.write({"state": "validated", "risk_level": result["risk_level"]})
        return self._notification(_("Validation passed"), result["message"] + "\n" + _("Next: click Approve."), "success")

    def action_approve(self):
        self.ensure_one()
        self._check_manager_authority()
        if self.state not in {"validated", "approved"}:
            raise UserError(_("Validate the definition before approval."))

        result = self.env["queryone.validator"]._validate_definition(self)
        risk = result["risk_level"]
        if risk == "critical":
            raise UserError(_("Critical definitions are blocked from normal QueryOne runtime."))
        if risk == "high" and not self.env.user.has_group("queryone.group_queryone_admin"):
            raise AccessError(_("High-risk definitions require QueryOne Administrator approval."))

        self.write({"state": "approved", "risk_level": risk})
        return self._notification(
            _("Definition approved"),
            _("Next: click Preview. Enter parameters only when required. Review the result and click Execute."),
            "success",
        )

    def action_prepare(self):
        """Validate and authorize in one action, with existing approval checks."""
        self.ensure_one()
        self.action_validate()
        return self.action_approve()

    def action_reopen_draft(self):
        self.ensure_one()
        self._check_manager_authority()
        self.write({"state": "draft"})
        return True

    def action_disable(self):
        self.ensure_one()
        self._check_manager_authority()
        self.write({"state": "disabled"})
        return True

    def action_preview(self):
        self.ensure_one()
        self._check_execute_authority()
        return self._open_execution_wizard(preview=True)

    def action_execute(self):
        self.ensure_one()
        self._check_execute_authority()
        return self._open_execution_wizard(preview=False)

    def _open_execution_wizard(self, preview=False):
        self.check_access("read")
        if self.state != "approved":
            raise UserError(_("Only approved definitions can be executed."))
        if not self.parameter_ids:
            wizard = self.env["queryone.execute.wizard"].create({
                "query_id": self.id, "is_preview": preview,
            })
            return wizard.action_continue()
        return {
            "type": "ir.actions.act_window",
            "name": _("Preview Query") if preview else _("Execute Query"),
            "res_model": "queryone.execute.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_query_id": self.id,
                "default_is_preview": preview,
            },
        }

    def action_open_executions(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("queryone.action_queryone_execution")
        action["domain"] = [("query_id", "=", self.id)]
        action["context"] = {"default_query_id": self.id}
        return action

    def action_open_scenario_steps(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("queryone.action_queryone_scenario_step")
        action["domain"] = [("query_id", "=", self.id)]
        return action

    def _check_execute_authority(self):
        if not self.env.user.has_group("queryone.group_queryone_user"):
            raise AccessError(_("QueryOne Query User access is required for execution actions."))

    def _check_manager_authority(self):
        if not self.env.user.has_group("queryone.group_queryone_manager"):
            raise AccessError(_("QueryOne Manager access is required for this action."))

    def _queryone_definition_child_changed(self):
        """Invalidate approval when a child definition (for example a parameter) changes."""
        for record in self:
            if not record.exists():
                continue
            values = {"version": record.version + 1}
            if record.state in {"validated", "approved"}:
                values["state"] = "draft"
            super(QueryOneQuery, record).write(values)
        return True

    def _set_last_execution(self, execution):
        """Internal runtime metadata update; never changes definition version."""
        self.ensure_one()
        self.sudo().with_context(queryone_runtime_update=True).write(
            {
                "last_executed_at": fields.Datetime.now(),
                "last_execution_id": execution.id,
            }
        )

    @staticmethod
    def _notification(title, message, notification_type="info"):
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": title,
                "message": message,
                "type": notification_type,
                "sticky": False,
                # A notification alone leaves the open form's state snapshot stale.
                # Reload after Validate/Approve so statusbar and action visibility
                # reflect the committed server state; never force approval in the UI.
                "next": {"type": "ir.actions.client", "tag": "reload"},
            },
        }

    def action_guided_scenarios(self):
        """Navigate only to scenarios visible under the caller's existing rules."""
        self.ensure_one()
        self.check_access("read")
        if not self.env.user.has_group("queryone.group_queryone_operator"):
            raise AccessError(_("QueryOne Operator access is required."))
        scenarios = self.env["queryone.scenario"].search([
            ("step_ids.query_id", "=", self.id),
        ])
        if len(scenarios) == 1:
            return {"type": "ir.actions.act_window", "res_model": "queryone.scenario",
                    "res_id": scenarios.id, "view_mode": "form", "target": "current"}
        action = self.env["ir.actions.actions"]._for_xml_id("queryone.action_queryone_scenario")
        action["domain"] = [("id", "in", scenarios.ids)]
        return action

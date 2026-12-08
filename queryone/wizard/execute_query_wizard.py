import json

from odoo import _, Command, api, fields, models
from odoo.exceptions import UserError, ValidationError


class QueryOneExecuteWizard(models.TransientModel):
    """Human-friendly runtime parameter entry before a QueryOne execution."""

    _name = "queryone.execute.wizard"
    _description = "QueryOne Execute Wizard"

    query_id = fields.Many2one("queryone.query", required=True, readonly=True)
    is_preview = fields.Boolean(default=False, readonly=True)
    preview_execution_id = fields.Many2one("queryone.query.execution", readonly=True, ondelete="set null")
    execution_mode = fields.Selection(related="query_id.execution_mode", readonly=True)
    operation_type = fields.Selection(related="query_id.operation_type", readonly=True)
    risk_level = fields.Selection(related="query_id.risk_level", readonly=True)
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company, readonly=True)
    parameter_line_ids = fields.One2many(
        "queryone.execute.wizard.line",
        "wizard_id",
        string="Runtime Parameters",
    )

    @api.model
    def default_get(self, field_list):
        values = super().default_get(field_list)
        query_id = values.get("query_id") or self.env.context.get("default_query_id")
        if query_id and "parameter_line_ids" in field_list:
            query = self.env["queryone.query"].browse(query_id).exists()
            commands = []
            for parameter in query.parameter_ids:
                line_values = {
                    "parameter_id": parameter.id,
                    "name": parameter.name,
                    "label": parameter.label,
                    "data_type": parameter.data_type,
                    "required": parameter.required,
                    "sensitive": parameter.sensitive,
                    "help": parameter.help,
                }
                self._apply_default_to_values(parameter, line_values)
                commands.append(Command.create(line_values))
            values["parameter_line_ids"] = commands
        return values

    @api.model
    def _apply_default_to_values(self, parameter, values):
        raw = parameter.default_value
        if raw in (False, None, ""):
            return
        try:
            if parameter.data_type == "string":
                values["value_char"] = raw
            elif parameter.data_type == "integer":
                values["value_integer"] = int(raw)
            elif parameter.data_type == "float":
                values["value_float"] = float(raw)
            elif parameter.data_type == "boolean":
                values["value_boolean"] = str(raw).strip().lower() in {"1", "true", "yes", "on"}
            elif parameter.data_type == "date":
                values["value_date"] = fields.Date.to_date(raw)
            elif parameter.data_type == "datetime":
                values["value_datetime"] = fields.Datetime.to_datetime(raw)
            elif parameter.data_type == "many2one":
                values["value_integer"] = int(raw)
            elif parameter.data_type == "json":
                values["value_text"] = raw
        except (TypeError, ValueError):
            values["value_text"] = raw

    def action_continue(self):
        self.ensure_one()
        if self.is_preview:
            return self._run_execute()

        # Confirmation is UX, not the authorization boundary.  Still honor the
        # applicable server policy so administrators cannot configure a required
        # confirmation that the wizard silently ignores.
        policy_result = self.env["queryone.policy.service"]._check_execution(
            self.query_id, preview=False
        )
        if self.query_id.operation_type != "select" or policy_result["require_confirmation"]:
            return {
                "type": "ir.actions.act_window",
                "name": _("Confirm QueryOne Execution"),
                "res_model": "queryone.confirm.write.wizard",
                "view_mode": "form",
                "target": "new",
                "context": {"default_execute_wizard_id": self.id},
            }
        return self._run_execute()

    def _check_parameter_lines(self):
        """Reject stale/incomplete dialogs before binding user values to a query."""
        self.ensure_one()
        expected = set(self.query_id.parameter_ids.ids)
        actual = self.parameter_line_ids.mapped("parameter_id").ids
        if set(actual) != expected or len(self.parameter_line_ids) != len(expected):
            raise ValidationError(_(
                "Parameter definitions changed or the dialog is incomplete. "
                "Close this dialog and open Execute / Preview again."
            ))
        self.parameter_line_ids._check_parameter_owner()

    def _run_execute(self):
        self.ensure_one()
        self._check_parameter_lines()
        parameters = {
            line.parameter_id.name: line._typed_value()
            for line in self.parameter_line_ids
        }
        execution = self.env["queryone.execution.service"]._run_query(
            self.query_id,
            parameters,
            preview=self.is_preview,
            origin="manual",
        )
        if self.is_preview:
            self.preview_execution_id = execution.id
        return {
            "type": "ir.actions.act_window",
            "res_model": "queryone.query.execution",
            "res_id": execution.id,
            "view_mode": "form",
            "target": "current",
        }


class QueryOneExecuteWizardLine(models.TransientModel):
    _name = "queryone.execute.wizard.line"
    _description = "QueryOne Execute Wizard Parameter"
    _order = "parameter_id, id"

    wizard_id = fields.Many2one("queryone.execute.wizard", required=True, ondelete="cascade")
    parameter_id = fields.Many2one("queryone.query.parameter", required=True, readonly=True)
    name = fields.Char(readonly=True)
    label = fields.Char(readonly=True)
    data_type = fields.Selection(
        [
            ("string", "Text"),
            ("integer", "Integer"),
            ("float", "Decimal"),
            ("boolean", "Boolean"),
            ("date", "Date"),
            ("datetime", "Date & Time"),
            ("many2one", "Record ID"),
            ("json", "JSON"),
        ],
        readonly=True,
    )
    required = fields.Boolean(readonly=True)
    sensitive = fields.Boolean(readonly=True)
    help = fields.Char(readonly=True)

    value_char = fields.Char(string="Text Value")
    value_integer = fields.Integer(string="Integer / Record ID")
    value_float = fields.Float(string="Decimal Value")
    value_boolean = fields.Boolean(string="Boolean Value")
    value_date = fields.Date(string="Date Value")
    value_datetime = fields.Datetime(string="Date & Time Value")
    value_text = fields.Text(string="JSON / Raw Value")

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for incoming in vals_list:
            values = dict(incoming)
            parameter = self.env["queryone.query.parameter"].browse(
                values.get("parameter_id")
            ).exists()
            if not parameter:
                raise ValidationError(_(
                    "Parameter reference is missing. Close this dialog, refresh "
                    "the page and open Execute / Preview again."
                ))
            parameter.check_access("read")
            # Read-only metadata may be dropped by the browser on x2many save.
            # Derive it from the saved definition; never trust client type/name.
            values.update({
                "name": parameter.name,
                "label": parameter.label,
                "data_type": parameter.data_type,
                "required": parameter.required,
                "sensitive": parameter.sensitive,
                "help": parameter.help,
            })
            prepared.append(values)
        records = super().create(prepared)
        records._check_parameter_owner()
        return records

    @api.constrains("parameter_id", "wizard_id")
    def _check_parameter_owner(self):
        for line in self:
            if not line.parameter_id or line.parameter_id.query_id != line.wizard_id.query_id:
                raise ValidationError(_(
                    "Runtime parameter must belong to the query selected in this dialog."
                ))

    def action_use_default(self):
        self.ensure_one()
        values = {
            "value_char": False,
            "value_integer": 0,
            "value_float": 0.0,
            "value_boolean": False,
            "value_date": False,
            "value_datetime": False,
            "value_text": False,
        }
        self.wizard_id._apply_default_to_values(self.parameter_id, values)
        self.write(values)
        return True

    def _typed_value(self):
        self.ensure_one()
        self._check_parameter_owner()
        self.parameter_id.check_access("read")
        parameter = self.parameter_id
        if parameter.data_type == "string":
            value = self.value_char
        elif parameter.data_type in {"integer", "many2one"}:
            value = self.value_integer
        elif parameter.data_type == "float":
            value = self.value_float
        elif parameter.data_type == "boolean":
            value = self.value_boolean
        elif parameter.data_type == "date":
            value = self.value_date
        elif parameter.data_type == "datetime":
            value = self.value_datetime
        elif parameter.data_type == "json":
            value = self.value_text
            if value not in (False, None, ""):
                try:
                    json.loads(value)
                except ValueError as exc:
                    raise ValidationError(_("Parameter '%s' contains invalid JSON.") % parameter.label) from exc
        else:
            value = self.value_text

        if parameter.required and (value is None or value == "" or (value is False and parameter.data_type != "boolean") or (parameter.data_type == "many2one" and not value)):
            raise UserError(_("Required parameter '%s' is empty.") % parameter.label)
        return value

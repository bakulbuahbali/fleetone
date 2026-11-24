from odoo import api, fields, models
from odoo.exceptions import ValidationError


PARAMETER_TYPES = [
    ("string", "Text"),
    ("integer", "Integer"),
    ("float", "Decimal"),
    ("boolean", "Boolean"),
    ("date", "Date"),
    ("datetime", "Date & Time"),
    ("many2one", "Record ID"),
    ("json", "JSON"),
]


class QueryOneQueryParameter(models.Model):
    """Typed runtime parameter definition for a saved QueryOne query."""

    _name = "queryone.query.parameter"
    _description = "QueryOne Query Parameter"
    _order = "sequence, id"

    query_id = fields.Many2one(
        "queryone.query",
        required=True,
        ondelete="cascade",
        index=True,
    )
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True, help="Technical name used by SQL named placeholders or ORM templates.")
    label = fields.Char(required=True, translate=True)
    data_type = fields.Selection(PARAMETER_TYPES, required=True, default="string")
    required = fields.Boolean(default=False)
    default_value = fields.Text(
        help="Text representation of the default. QueryOne converts it using the selected data type."
    )
    model_name = fields.Char(
        help="For Record ID parameters, documents which Odoo model the integer ID is expected to reference."
    )
    sensitive = fields.Boolean(
        default=False,
        help="Sensitive values are masked in execution audit snapshots.",
    )
    help = fields.Char(translate=True)

    _query_name_unique = models.Constraint(
        "UNIQUE(query_id, name)",
        "Parameter technical names must be unique inside a query.",
    )

    @api.constrains("name")
    def _check_name(self):
        for record in self:
            value = (record.name or "").strip()
            if not value:
                raise ValidationError("Parameter technical name cannot be empty.")
            if not value.replace("_", "a").isalnum() or value[0].isdigit():
                raise ValidationError(
                    "Parameter technical name must be a valid identifier using letters, numbers, and underscores."
                )

    @api.constrains("data_type", "model_name")
    def _check_many2one_model(self):
        for record in self:
            if record.data_type == "many2one" and not record.model_name:
                raise ValidationError("Record ID parameters must document their target Odoo model.")

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records.mapped("query_id")._queryone_definition_child_changed()
        return records

    def write(self, vals):
        # Keep both sides when a parameter is moved between definitions.  Otherwise
        # the old query could remain approved even though one of its parameters left.
        queries_before = self.mapped("query_id")
        result = super().write(vals)
        (queries_before | self.mapped("query_id"))._queryone_definition_child_changed()
        return result

    def unlink(self):
        queries = self.mapped("query_id")
        result = super().unlink()
        queries._queryone_definition_child_changed()
        return result

from odoo import fields, models


class QueryOneQueryCategory(models.Model):
    """Functional grouping for saved QueryOne definitions."""

    _name = "queryone.query.category"
    _description = "QueryOne Query Category"
    _order = "sequence, name"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    parent_id = fields.Many2one(
        "queryone.query.category",
        string="Parent Category",
        ondelete="restrict",
        index=True,
    )
    child_ids = fields.One2many(
        "queryone.query.category",
        "parent_id",
        string="Child Categories",
    )
    description = fields.Text()

    _code_unique = models.Constraint(
        "UNIQUE(code)",
        "The QueryOne category code must be unique.",
    )

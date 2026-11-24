from odoo import fields, models


class QueryOneQueryTag(models.Model):
    """Lightweight labels used to organize query definitions."""

    _name = "queryone.query.tag"
    _description = "QueryOne Query Tag"
    _order = "name"

    name = fields.Char(required=True, translate=True)
    color = fields.Integer(default=0)
    active = fields.Boolean(default=True)

    _name_unique = models.Constraint(
        "UNIQUE(name)",
        "The QueryOne tag name must be unique.",
    )





# -*- coding: utf-8 -*-
"""Trip classification tags."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneTripTag(models.Model):
    _name = "fleetone.trip.tag"
    _description = "FleetOne Trip Tag"
    _order = "name, id"

    name = fields.Char(required=True, index=True)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Leave empty to share this tag across companies.",
    )
    color = fields.Integer(default=0)
    active = fields.Boolean(default=True)

    _uniq_trip_tag_name_company = models.Constraint(
        "UNIQUE(name, company_id)",
        "Trip Tag name must be unique inside its company scope.",
    )

    @api.constrains("name", "company_id")
    def _check_name_scope(self):
        for record in self:
            scope = [("company_id", "=", record.company_id.id)] if record.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", record.id), ("name", "=", record.name)] + scope):
                raise ValidationError(_("Trip Tag name must be unique inside its company/shared scope."))







# -*- coding: utf-8 -*-
"""Repair-specific company policy.

FleetOne Base remains the owner of Default RO Note, default inside/outside mode,
default Repair Location Code and default Parts Inventory Location.  Repair adds
only the physical consumption destination needed by its Odoo Stock workflow.
"""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResCompany(models.Model):
    _inherit = "res.company"

    fleetone_repair_consumption_location_id = fields.Many2one(
        "stock.location",
        string="Repair Consumption Location",
        domain="[('usage','=','inventory'),('company_id','in',[False,id])]",
        help=(
            "Virtual Inventory/Loss destination for Parts physically consumed by Repair Orders. "
            "The source location remains FleetOne Base / Inventory's default Parts location "
            "or the explicit Repair Part line location."
        ),
    )

    @api.constrains("fleetone_repair_consumption_location_id")
    def _check_repair_consumption_location(self):
        for company in self:
            location = company.fleetone_repair_consumption_location_id
            if not location:
                continue
            if not location.active or location.usage != "inventory":
                raise ValidationError(
                    _("Repair Consumption Location must be an active Inventory/Loss location.")
                )
            if location.company_id and location.company_id != company:
                raise ValidationError(
                    _("Repair Consumption Location must be shared or belong to the company.")
                )



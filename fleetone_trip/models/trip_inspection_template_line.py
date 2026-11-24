



# -*- coding: utf-8 -*-
"""Inspection checklist items."""

from odoo import fields, models


class FleetOneTripInspectionTemplateLine(models.Model):
    _name = "fleetone.trip.inspection.template.line"
    _description = "FleetOne Trip Inspection Template Line"
    _order = "sequence, id"

    template_id = fields.Many2one("fleetone.trip.inspection.template", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="template_id.company_id", store=True, readonly=True, index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True)
    category = fields.Selection(
        [("safety", "Safety"), ("lights", "Lights"), ("brakes", "Brakes"), ("tires", "Tires"), ("fluids", "Fluids"), ("body", "Body"), ("documents", "Documents"), ("other", "Other")],
        default="safety",
        required=True,
    )
    required = fields.Boolean(default=True)
    repair_code_id = fields.Many2one("fleetone.pm.repair.code", string="Repair Code on Failure", ondelete="restrict", domain="[('active', '=', True)]")
    instructions = fields.Text()





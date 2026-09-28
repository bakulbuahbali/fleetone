
# -*- coding: utf-8 -*-
"""Company-level FleetOne Fluid policy."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResCompanyFluid(models.Model):
    _inherit = "res.company"

    fleetone_fluid_default_source_location_id = fields.Many2one(
        "stock.location",
        string="Default Fluid Stock Location",
        ondelete="restrict",
        domain="[('usage', '=', 'internal'), ('fleetone_inventory_enabled', '=', True), ('company_id', 'in', (False, id))]",
    )
    fleetone_fluid_consumption_location_id = fields.Many2one(
        "stock.location",
        string="Fluid Consumption Location",
        ondelete="restrict",
        help="Non-internal destination used to represent physical fluid consumption in Odoo Stock.",
    )
    fleetone_fluid_default_cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Default Fluid Cost Code",
        ondelete="restrict",
        domain="['&', ('applies_to_fluid', '=', True), '|', ('company_id', '=', False), ('company_id', '=', id)]",
    )
    fleetone_fluid_require_meter = fields.Boolean(
        string="Require Meter on Fluid Tickets",
        default=True,
    )
    fleetone_fluid_post_meter_reading = fields.Boolean(
        string="Post Fluid Meter Evidence",
        default=True,
        help="When enabled, Fluid posting creates and posts an authoritative Meter reading through fleetone_meter.",
    )
    fleetone_fluid_prevent_negative_stock = fields.Boolean(
        string="Prevent Negative Fluid Stock",
        default=True,
    )
    fleetone_fluid_block_quantity_outlier = fields.Boolean(
        string="Block Quantity Outliers",
        default=False,
        help="If disabled, quantity threshold breaches remain visible warnings instead of hard posting errors.",
    )
    fleetone_fluid_block_consumption_outlier = fields.Boolean(
        string="Block Consumption Outliers",
        default=False,
    )
    fleetone_fluid_stale_review_days = fields.Integer(
        string="Pending Review After (Days)",
        default=2,
        help="Validated/waiting tickets older than this are scheduled for review.",
    )

    @api.constrains(
        "fleetone_fluid_default_source_location_id",
        "fleetone_fluid_consumption_location_id",
        "fleetone_fluid_default_cost_code_id",
        "fleetone_fluid_stale_review_days",
    )
    def _check_fleetone_fluid_company_policy(self):
        for company in self:
            source = company.fleetone_fluid_default_source_location_id
            destination = company.fleetone_fluid_consumption_location_id
            if source:
                if source.usage != "internal" or not source.fleetone_inventory_enabled:
                    raise ValidationError(_("Default Fluid Stock Location must be an enabled internal FleetOne Inventory Location."))
                if source.company_id and source.company_id != company:
                    raise ValidationError(_("Default Fluid Stock Location must belong to the company/shared scope."))
            if destination:
                if destination.usage == "internal":
                    raise ValidationError(_("Fluid Consumption Location must be non-internal."))
                if destination.company_id and destination.company_id != company:
                    raise ValidationError(_("Fluid Consumption Location must belong to the company/shared scope."))
            if company.fleetone_fluid_default_cost_code_id and company.fleetone_fluid_default_cost_code_id.company_id:
                if company.fleetone_fluid_default_cost_code_id.company_id != company:
                    raise ValidationError(_("Default Fluid Cost Code must belong to the company/shared scope."))
            if company.fleetone_fluid_stale_review_days < 0:
                raise ValidationError(_("Pending Review Days cannot be negative."))


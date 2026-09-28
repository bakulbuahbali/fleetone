
# -*- coding: utf-8 -*-
"""Company-level FleetOne Supplies defaults exposed through Odoo Settings."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResCompany(models.Model):
    _inherit = "res.company"

    fleetone_supplies_default_source_location_id = fields.Many2one(
        "stock.location",
        string="Default Supplies Source",
        domain="[('usage', '=', 'internal'), ('fleetone_inventory_enabled', '=', True), ('company_id', 'in', (False, id))]",
        help="Default FleetOne Inventory location used when a new Supplies Issue is created.",
    )
    fleetone_supplies_consumption_location_id = fields.Many2one(
        "stock.location",
        string="Supplies Consumption Location",
        domain="[('usage', '=', 'inventory'), ('company_id', 'in', (False, id))]",
        help="Virtual Inventory/Loss location that receives supplies issued to employees.",
    )
    fleetone_supplies_default_cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Default Supplies Cost Code",
        domain="[('company_id', 'in', (False, id)), ('active', '=', True)]",
    )
    fleetone_supplies_require_vehicle_reference = fields.Boolean(
        string="Require Unit on Supplies Issue",
        default=False,
        help="When enabled, every Supplies Issue must identify a FleetOne Unit in addition to the employee.",
    )

    @api.constrains(
        "fleetone_supplies_default_source_location_id",
        "fleetone_supplies_consumption_location_id",
        "fleetone_supplies_default_cost_code_id",
    )
    def _check_fleetone_supplies_locations(self):
        for company in self:
            source = company.fleetone_supplies_default_source_location_id
            destination = company.fleetone_supplies_consumption_location_id
            if source:
                if not source.active or source.usage != "internal" or not source.fleetone_inventory_enabled:
                    raise ValidationError(
                        _("The default Supplies Source must be an internal FleetOne Inventory location.")
                    )
                if source.company_id and source.company_id != company:
                    raise ValidationError(_("The default Supplies Source must belong to this company."))
            if destination:
                if not destination.active or destination.usage != "inventory":
                    raise ValidationError(_("The Supplies Consumption Location must be an active Inventory/Loss location."))
                if destination.company_id and destination.company_id != company:
                    raise ValidationError(_("The Supplies Consumption Location must belong to this company."))
            cost_code = company.fleetone_supplies_default_cost_code_id
            if cost_code and cost_code.company_id and cost_code.company_id != company:
                raise ValidationError(_("The default Supplies Cost Code must be shared or belong to this company."))


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_supplies_default_source_location_id = fields.Many2one(
        related="company_id.fleetone_supplies_default_source_location_id",
        readonly=False,
    )
    fleetone_supplies_consumption_location_id = fields.Many2one(
        related="company_id.fleetone_supplies_consumption_location_id",
        readonly=False,
    )
    fleetone_supplies_default_cost_code_id = fields.Many2one(
        related="company_id.fleetone_supplies_default_cost_code_id",
        readonly=False,
    )
    fleetone_supplies_require_vehicle_reference = fields.Boolean(
        related="company_id.fleetone_supplies_require_vehicle_reference",
        readonly=False,
    )


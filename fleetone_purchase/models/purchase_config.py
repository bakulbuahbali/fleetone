
# -*- coding: utf-8 -*-
"""Company-level defaults for FleetOne Purchase."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResCompany(models.Model):
    _inherit = "res.company"

    fleetone_purchase_default_location_id = fields.Many2one(
        "stock.location",
        string="Default FleetOne PO Receipt Location",
        domain="[('usage', '=', 'internal'), ('fleetone_inventory_enabled', '=', True)]",
        help="Default FleetOne-enabled internal location used by Automated PO and new FleetOne Purchase Orders.",
    )
    fleetone_purchase_require_receipt_approver = fields.Boolean(
        string="Require Receipt Approver",
        default=False,
        help="If enabled, at least one receipt approver must be captured before a FleetOne PO receipt can post.",
    )
    fleetone_purchase_reorder_to_high = fields.Boolean(
        string="Automated PO Reorder to High Level",
        default=True,
        help="Use Inventory Master suggested quantity (normally replenishment toward High Level) in Automated PO.",
    )

    @api.constrains("fleetone_purchase_default_location_id")
    def _check_fleetone_purchase_default_location(self):
        for company in self:
            location = company.fleetone_purchase_default_location_id
            if not location:
                continue
            if not location.active or location.usage != "internal" or not location.fleetone_inventory_enabled:
                raise ValidationError(
                    _("Default FleetOne PO Receipt Location must be an active enabled internal inventory location.")
                )
            if location.company_id and location.company_id != company:
                raise ValidationError(
                    _("Default FleetOne PO Receipt Location must belong to the configured company.")
                )


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_purchase_default_location_id = fields.Many2one(
        related="company_id.fleetone_purchase_default_location_id",
        readonly=False,
    )
    fleetone_purchase_require_receipt_approver = fields.Boolean(
        related="company_id.fleetone_purchase_require_receipt_approver",
        readonly=False,
    )
    fleetone_purchase_reorder_to_high = fields.Boolean(
        related="company_id.fleetone_purchase_reorder_to_high",
        readonly=False,
    )


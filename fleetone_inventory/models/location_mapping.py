# -*- coding: utf-8 -*-
"""Inventory owns the explicit shop/site to Odoo stock source mapping."""
from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError


class FleetOneLocation(models.Model):
    _inherit = "fleetone.location"

    fleetone_inventory_source_location_id = fields.Many2one(
        "stock.location", string="Default Inventory Source", ondelete="restrict",
        domain="[('usage', '=', 'internal'), ('fleetone_inventory_enabled', '=', True), ('company_id', 'in', [False, company_id])]",
        help="Explicit source for operational work at this shop/site. An unmapped shop is not silently assigned to another shop.",
    )

    @api.constrains("fleetone_inventory_source_location_id", "company_id")
    def _check_inventory_source_mapping(self):
        for record in self:
            source = record.fleetone_inventory_source_location_id
            if source and (not source.active or source.usage != "internal" or not source.fleetone_inventory_enabled):
                raise ValidationError(_("Default Inventory Source must be an active FleetOne internal stock location."))
            if source.company_id and source.company_id != record.company_id:
                raise ValidationError(_("Operational Location and Inventory Source must belong to the same company."))

    def write(self, vals):
        if "fleetone_inventory_source_location_id" in vals and not self.env.su:
            if not self.env.user.has_group("fleetone_inventory.group_fleetone_inventory_manager"):
                raise AccessError(_("Inventory Manager access is required to configure Inventory Source mappings."))
        return super().write(vals)

    @api.model_create_multi
    def create(self, vals_list):
        if any(v.get("fleetone_inventory_source_location_id") for v in vals_list) and not self.env.su:
            if not self.env.user.has_group("fleetone_inventory.group_fleetone_inventory_manager"):
                raise AccessError(_("Inventory Manager access is required to configure Inventory Source mappings."))
        return super().create(vals_list)

    def _get_inventory_source_location(self, required=False):
        self.ensure_one()
        self.check_access("read")
        source = self.fleetone_inventory_source_location_id
        if source:
            source.check_access("read")
            self._check_inventory_source_mapping()
        elif required:
            raise ValidationError(_("Configure Default Inventory Source on operational Location %s.") % self.display_name)
        return source

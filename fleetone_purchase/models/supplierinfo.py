
# -*- coding: utf-8 -*-
"""FleetOne metadata on Odoo's authoritative product.supplierinfo vendor-price engine."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import require_purchase_manager


class ProductSupplierInfo(models.Model):
    _inherit = "product.supplierinfo"

    fleetone_vendor_id = fields.Many2one(
        "fleetone.vendor",
        string="FleetOne Vendor",
        ondelete="restrict",
        index=True,
        check_company=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('is_parts_supplier', '=', True)]",
        help="Optional FleetOne vendor profile matching the standard Odoo supplier.",
    )
    fleetone_part_id = fields.Many2one(
        "fleetone.part",
        string="FleetOne Part",
        ondelete="restrict",
        index=True,
        check_company=True,
        domain="[('company_id', '=', company_id), ('state', '=', 'active')]",
        help="Optional FleetOne Part profile for this standard Odoo vendor price.",
    )
    fleetone_warranty_days = fields.Integer(
        string="Warranty Days",
        default=0,
        help="Supplier-specific warranty hint for this Part.",
    )
    fleetone_return_days = fields.Integer(
        string="Return Window (Days)",
        default=0,
        help="Supplier-specific return-window hint.",
    )
    fleetone_supplier_note = fields.Text(string="FleetOne Supplier Note")

    _fleetone_warranty_nonnegative = models.Constraint(
        "CHECK(fleetone_warranty_days >= 0)",
        "FleetOne warranty days cannot be negative.",
    )
    _fleetone_return_nonnegative = models.Constraint(
        "CHECK(fleetone_return_days >= 0)",
        "FleetOne return-window days cannot be negative.",
    )


    _FLEETONE_METADATA_FIELDS = {
        "fleetone_vendor_id",
        "fleetone_part_id",
        "fleetone_warranty_days",
        "fleetone_return_days",
        "fleetone_supplier_note",
    }

    @api.model_create_multi
    def create(self, vals_list):
        if any(self._FLEETONE_METADATA_FIELDS.intersection(vals) for vals in vals_list):
            require_purchase_manager(self.env)
        return super().create(vals_list)

    def write(self, vals):
        if self._FLEETONE_METADATA_FIELDS.intersection(vals):
            require_purchase_manager(self.env)
        return super().write(vals)

    def unlink(self):
        if self.filtered(lambda rec: rec.fleetone_vendor_id or rec.fleetone_part_id):
            require_purchase_manager(self.env)
        return super().unlink()

    @api.onchange("fleetone_vendor_id")
    def _onchange_fleetone_vendor_id(self):
        for rec in self:
            if rec.fleetone_vendor_id:
                rec.partner_id = rec.fleetone_vendor_id.partner_id
                if not rec.company_id:
                    rec.company_id = rec.fleetone_vendor_id.company_id

    @api.onchange("fleetone_part_id")
    def _onchange_fleetone_part_id(self):
        for rec in self:
            if rec.fleetone_part_id:
                rec.product_id = rec.fleetone_part_id.product_id
                rec.product_tmpl_id = rec.fleetone_part_id.product_id.product_tmpl_id
                if not rec.company_id:
                    rec.company_id = rec.fleetone_part_id.company_id

    @api.constrains(
        "fleetone_vendor_id",
        "fleetone_part_id",
        "partner_id",
        "product_id",
        "product_tmpl_id",
        "company_id",
    )
    def _check_fleetone_supplier_contract(self):
        for rec in self:
            if rec.fleetone_vendor_id or rec.fleetone_part_id:
                if not rec.company_id:
                    raise ValidationError(
                        _("FleetOne-linked supplier pricing must belong to an explicit company.")
                    )
            if rec.fleetone_vendor_id:
                if not rec.fleetone_vendor_id.active or not rec.fleetone_vendor_id.is_parts_supplier:
                    raise ValidationError(_("FleetOne Vendor must be an active Parts Supplier."))
                if rec.partner_id != rec.fleetone_vendor_id.partner_id:
                    raise ValidationError(
                        _("Odoo supplier must match the selected FleetOne Vendor.")
                    )
                if rec.company_id and rec.fleetone_vendor_id.company_id != rec.company_id:
                    raise ValidationError(
                        _("FleetOne Vendor and supplier price must belong to the same company.")
                    )
            if rec.fleetone_part_id:
                if rec.fleetone_part_id.state != "active":
                    raise ValidationError(_("FleetOne Part on supplier pricing must be Active."))
                product = rec.fleetone_part_id.product_id
                if rec.product_id and rec.product_id != product:
                    raise ValidationError(_("Supplier price product must match the FleetOne Part."))
                if rec.product_tmpl_id != product.product_tmpl_id:
                    raise ValidationError(_("Supplier price template must match the FleetOne Part."))
                if rec.company_id and rec.fleetone_part_id.company_id != rec.company_id:
                    raise ValidationError(
                        _("FleetOne Part and supplier price must belong to the same company.")
                    )


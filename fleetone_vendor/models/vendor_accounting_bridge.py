
# -*- coding: utf-8 -*-
"""Bridges FleetWise-style vendor references to Odoo accounting masters.

FleetOne keeps its reference semantics while Odoo accounting models remain the
authoritative transaction engine.
"""

from odoo import api, fields, models, _


class FleetOneVendorTermsAccountingBridge(models.Model):
    _inherit = "fleetone.vendor.terms"

    account_payment_term_id = fields.Many2one(
        "account.payment.term",
        string="Odoo Payment Term",
        tracking=True,
        help="Optional Odoo accounting payment-term bridge used by later transaction addons.",
    )

    def action_open_payment_term(self):
        self.ensure_one()
        if not self.account_payment_term_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Payment Term"),
            "res_model": "account.payment.term",
            "res_id": self.account_payment_term_id.id,
            "view_mode": "form",
            "target": "current",
        }


class FleetOneVendorTaxAccountingBridge(models.Model):
    _inherit = "fleetone.vendor.tax.code"

    fleetone_tax_code_id = fields.Many2one(
        "fleetone.tax.code",
        string="FleetOne Base Tax Code",
        tracking=True,
        help="Optional link to the shared FleetOne tax reference.",
    )
    purchase_tax_id = fields.Many2one(
        "account.tax",
        string="Odoo Purchase Tax",
        tracking=True,
        domain="[('type_tax_use', 'in', ('purchase', 'none')), ('company_id', '=', company_id)]",
        help="Optional Odoo accounting tax used by later purchase/bill integrations.",
    )
    fiscal_position_id = fields.Many2one(
        "account.fiscal.position",
        string="Fiscal Position",
        tracking=True,
        domain="[('company_id', '=', company_id)]",
    )


class FleetOneVendorAccountingBridge(models.Model):
    _inherit = "fleetone.vendor"

    vendor_tax_code_id = fields.Many2one(
        "fleetone.vendor.tax.code",
        string="Vendor Tax Profile",
        tracking=True,
        domain="[('company_id', '=', company_id), ('active', '=', True)]",
    )
    account_payment_term_id = fields.Many2one(
        "account.payment.term",
        string="Odoo Payment Term",
        related="terms_id.account_payment_term_id",
        store=True,
        readonly=True,
    )
    purchase_tax_id = fields.Many2one(
        "account.tax",
        string="Odoo Purchase Tax",
        related="vendor_tax_code_id.purchase_tax_id",
        store=True,
        readonly=True,
    )

    @api.onchange("vendor_tax_code_id")
    def _onchange_vendor_tax_code_id(self):
        for rec in self:
            if rec.vendor_tax_code_id:
                rec.tax_rate = rec.vendor_tax_code_id.default_tax_rate or 0.0


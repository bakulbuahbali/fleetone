# -*- coding: utf-8 -*-
from odoo import fields, models


class FleetOneHighwayTaxMonthlyRate(models.Model):
    """Prorated July-to-June rate schedule owned by a Highway Tax Code."""

    _name = "fleetone.highway.tax.monthly.rate"
    _description = "FleetOne Highway Tax Monthly Rate"
    _order = "tax_code_id, month_sequence"

    tax_code_id = fields.Many2one(
        "fleetone.highway.tax.code",
        string="Highway Tax Code",
        required=True,
        ondelete="cascade",
        index=True,
    )
    company_id = fields.Many2one(
        related="tax_code_id.company_id",
        store=True,
        index=True,
        readonly=True,
    )
    currency_id = fields.Many2one(
        related="tax_code_id.currency_id",
        store=True,
        readonly=True,
    )
    service_month = fields.Selection(
        [
            ("07", "July"), ("08", "August"), ("09", "September"),
            ("10", "October"), ("11", "November"), ("12", "December"),
            ("01", "January"), ("02", "February"), ("03", "March"),
            ("04", "April"), ("05", "May"), ("06", "June"),
        ],
        string="First Month in Service",
        required=True,
        index=True,
    )
    month_sequence = fields.Integer(required=True, readonly=True)
    remaining_months = fields.Integer(required=True, readonly=True)
    prorated_amount = fields.Monetary(
        string="Prorated Tax",
        required=True,
        currency_field="currency_id",
    )

    _tax_month_unique = models.Constraint(
        "UNIQUE (tax_code_id, service_month)",
        "Only one monthly rate is allowed per Highway Tax Code and service month.",
    )

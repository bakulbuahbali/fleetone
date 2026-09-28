# -*- coding: utf-8 -*-
from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    fleetone_cost_large_cost_threshold = fields.Monetary(
        string="FleetOne Large Cost Threshold",
        currency_field="currency_id",
        default=0.0,
    )
    fleetone_cost_default_cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Default FleetOne Cost Code",
    )
    fleetone_cost_analytics_months_back = fields.Integer(
        string="Cost Analytics Months Back",
        default=6,
    )
    fleetone_cost_enable_large_cost_alert = fields.Boolean(
        string="Enable Large Cost Email Action",
        default=False,
    )


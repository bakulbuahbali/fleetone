# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_cost_currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        readonly=True,
        string='FleetOne Cost Currency',
    )
    fleetone_cost_large_cost_threshold = fields.Monetary(
        related="company_id.fleetone_cost_large_cost_threshold",
        readonly=False,
        currency_field="fleetone_cost_currency_id",
    )
    fleetone_cost_default_cost_code_id = fields.Many2one(
        related="company_id.fleetone_cost_default_cost_code_id",
        readonly=False,
    )
    fleetone_cost_analytics_months_back = fields.Integer(
        related="company_id.fleetone_cost_analytics_months_back",
        readonly=False,
    )
    fleetone_cost_enable_large_cost_alert = fields.Boolean(
        related="company_id.fleetone_cost_enable_large_cost_alert",
        readonly=False,
    )

    @api.constrains("fleetone_cost_large_cost_threshold", "fleetone_cost_analytics_months_back")
    def _check_fleetone_cost_settings(self):
        for settings in self:
            if settings.fleetone_cost_large_cost_threshold < 0:
                raise ValidationError(_("Large Cost Threshold cannot be negative."))
            if not 1 <= settings.fleetone_cost_analytics_months_back <= 60:
                raise ValidationError(_("Analytics Months Back must be between 1 and 60."))


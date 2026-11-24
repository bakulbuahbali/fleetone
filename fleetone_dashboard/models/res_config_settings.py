# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_dashboard_auto_refresh = fields.Boolean(string="Auto-refresh FleetOne Dashboard Snapshots", config_parameter="fleetone_dashboard.auto_refresh", default=True)
    fleetone_dashboard_retention_days = fields.Integer(string="Dashboard Snapshot Retention Days", config_parameter="fleetone_dashboard.retention_days", default=365)
    fleetone_dashboard_default_period = fields.Selection([
        ("today","Today"),("wtd","Week to Date"),("mtd","Month to Date"),("qtd","Quarter to Date"),("ytd","Year to Date"),("last_30","Last 30 Days"),("last_90","Last 90 Days")
    ], string="Default Dashboard Period", config_parameter="fleetone_dashboard.default_period", default="mtd")

    @api.constrains("fleetone_dashboard_retention_days")
    def _check_dashboard_retention(self):
        for settings in self:
            if settings.fleetone_dashboard_retention_days < 30 or settings.fleetone_dashboard_retention_days > 3650:
                raise ValidationError(_("Dashboard Snapshot Retention Days must be between 30 and 3650."))


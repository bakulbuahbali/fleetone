
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_reporting_default_range_days = fields.Integer(
        string="Default Reporting Range (Days)", config_parameter="fleetone_reporting.default_range_days", default=30,
    )
    fleetone_reporting_run_line_limit = fields.Integer(
        string="Maximum Lines per Adapter", config_parameter="fleetone_reporting.run_line_limit", default=5000,
    )
    fleetone_reporting_auto_kpi_snapshot = fields.Boolean(
        string="Automatic KPI Snapshots", config_parameter="fleetone_reporting.auto_kpi_snapshot", default=True,
    )
    fleetone_reporting_auto_schedule = fields.Boolean(
        string="Automatic Scheduled Reports", config_parameter="fleetone_reporting.auto_schedule", default=True,
    )

    @api.constrains("fleetone_reporting_default_range_days", "fleetone_reporting_run_line_limit")
    def _check_reporting_settings(self):
        for record in self:
            if not 1 <= record.fleetone_reporting_default_range_days <= 3650:
                raise ValidationError(_("Default Reporting Range must be between 1 and 3650 days."))
            if not 100 <= record.fleetone_reporting_run_line_limit <= 20000:
                raise ValidationError(_("Maximum Reporting Lines must be between 100 and 20,000."))



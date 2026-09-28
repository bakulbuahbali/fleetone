# -*- coding: utf-8 -*-
"""Small configuration surface for history review defaults."""

from odoo import fields, models

from .common import require_mh_manager


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_mh_default_years = fields.Integer(
        string="Default History Window (Years)",
        default=3,
        config_parameter="fleetone_maintenance_history.default_years",
        help="Default date window proposed by the Maintenance History review wizard. Use 0 for all history.",
    )
    fleetone_mh_recent_limit = fields.Integer(
        string="Recent History Review Limit",
        default=250,
        config_parameter="fleetone_maintenance_history.recent_limit",
        help="Soft limit used by the quick review wizard when no date window is selected.",
    )
    fleetone_mh_include_cancelled = fields.Boolean(
        string="Include Cancelled Repair Orders by Default",
        default=False,
        config_parameter="fleetone_maintenance_history.include_cancelled",
    )

    def action_rebuild_maintenance_history(self):
        require_mh_manager(self.env)
        self.env["fleetone.maintenance.history"].reconcile_all()
        return {"type": "ir.actions.client", "tag": "display_notification", "params": {
            "title": "Maintenance History",
            "message": "Maintenance History reconciliation completed.",
            "type": "success",
            "sticky": False,
        }}


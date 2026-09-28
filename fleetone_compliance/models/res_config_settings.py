# -*- coding: utf-8 -*-
"""FleetOne Compliance operator defaults.

These settings only control planning convenience and scheduled evaluation.
Business truth still comes from explicit Compliance Requirements and the
predecessor records they evaluate.
"""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_compliance_default_due_days = fields.Integer(
        string="Default Compliance Due Days",
        default=30,
        config_parameter="fleetone_compliance.default_due_days",
        help="Default number of days from today when assigning Requirements to a target.",
    )
    fleetone_compliance_default_audit_days = fields.Integer(
        string="Default Audit Planning Days",
        default=14,
        config_parameter="fleetone_compliance.default_audit_days",
        help="Default number of days from today for a newly scheduled Compliance Audit.",
    )
    fleetone_compliance_auto_evaluate = fields.Boolean(
        string="Auto-evaluate Due Compliance Tasks",
        default=True,
        config_parameter="fleetone_compliance.auto_evaluate",
        help=(
            "When enabled, the daily Compliance review job refreshes supported "
            "source-system evidence before scheduling review activities."
        ),
    )

    @api.constrains(
        "fleetone_compliance_default_due_days",
        "fleetone_compliance_default_audit_days",
    )
    def _check_compliance_planning_days(self):
        for settings in self:
            for value, label in (
                (
                    settings.fleetone_compliance_default_due_days,
                    _("Default Compliance Due Days"),
                ),
                (
                    settings.fleetone_compliance_default_audit_days,
                    _("Default Audit Planning Days"),
                ),
            ):
                if value < 0 or value > 3650:
                    raise ValidationError(
                        _("%(label)s must be between 0 and 3650 days.", label=label)
                    )


# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import AccessError, ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_demo_allow_generation = fields.Boolean(
        string="Enable Demo Generation",
        config_parameter="fleetone_demo.allow_generation",
        default=False,
    )
    fleetone_demo_allow_destructive_actions = fields.Boolean(
        string="Enable Demo Reset / Rebuild",
        config_parameter="fleetone_demo.allow_destructive_actions",
        default=False,
    )

    def set_values(self):
        if not (
            self.env.is_superuser()
            or self.env.user.has_group("base.group_system")
        ):
            raise AccessError(
                _("Only a System Administrator may change FleetOne Demo safety latches.")
            )

        # Keep the standard config_parameter mechanism, then perform an explicit
        # backend write/readback so the checkbox can never appear saved while the
        # runtime safety service still sees the old value.
        result = super().set_values()
        params = self.env["ir.config_parameter"].sudo()
        params.set_param(
            "fleetone_demo.allow_generation",
            "True" if self.fleetone_demo_allow_generation else "False",
        )
        params.set_param(
            "fleetone_demo.allow_destructive_actions",
            "True" if self.fleetone_demo_allow_destructive_actions else "False",
        )

        safety = self.env["fleetone.demo.safety"]
        if safety.generation_enabled() != bool(self.fleetone_demo_allow_generation):
            raise ValidationError(_("FleetOne Demo Generation safety latch did not persist."))
        if safety.destructive_enabled() != bool(self.fleetone_demo_allow_destructive_actions):
            raise ValidationError(_("FleetOne Demo Reset/Rebuild safety latch did not persist."))
        return result








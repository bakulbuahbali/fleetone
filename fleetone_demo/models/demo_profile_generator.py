# -*- coding: utf-8 -*-
from odoo import api, models, _
from odoo.exceptions import ValidationError


class FleetOneDemoProfileGenerator(models.AbstractModel):
    _name = "fleetone.demo.profile.generator"
    _description = "FleetOne Demo Dataset Profile Orchestrator"

    @api.model
    def generate_profile(self, dataset, clock):
        dataset.ensure_one()
        if dataset.profile == "quick":
            foundation = self.env["fleetone.demo.foundation.service"].bootstrap_for_quick(
                dataset, clock
            )
            scope = self.env["fleetone.demo.company.scope"].activate_for_generation(
                foundation.company_id
            )
            scoped_dataset = dataset.with_env(scope.env)
            scoped_clock = clock.with_env(scope.env)
            return scope.env["fleetone.demo.quick.composite"].assemble_quick_payload(
                scoped_dataset, scoped_clock
            )
        if dataset.profile in ("sales", "full", "training"):
            return self.env[
                "fleetone.demo.enterprise.profile"
            ].generate_enterprise_baseline(dataset, clock)
        raise ValidationError(_("Unsupported Dataset profile: %s") % dataset.profile)








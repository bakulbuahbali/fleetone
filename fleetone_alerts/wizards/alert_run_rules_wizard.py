# -*- coding: utf-8 -*-
"""Bounded manual execution of configured Alert Rules."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import require_alert_operator


class FleetOneAlertRunRulesWizard(models.TransientModel):
    _name = "fleetone.alert.run.rules.wizard"
    _description = "Run FleetOne Alert Rules"

    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
    )
    rule_ids = fields.Many2many(
        "fleetone.alert.rule",
        "fo_alert_run_rule_rel",
        "wizard_id",
        "rule_id",
        required=True,
        domain="[('active','=',True),('company_id','=',company_id)]",
    )
    notify = fields.Boolean(
        default=True,
        help=(
            "Rule execution always creates or updates Alert Events. Enabled "
            "delivery channels are then processed subject to cooldown."
        ),
    )

    @api.constrains("company_id", "rule_ids")
    def _check_company_scope(self):
        for wizard in self:
            if wizard.company_id not in self.env.user.company_ids and not self.env.is_superuser():
                raise ValidationError(_("You do not have access to the selected company."))
            if any(rule.company_id != wizard.company_id for rule in wizard.rule_ids):
                raise ValidationError(_("Every selected Alert Rule must belong to the selected company."))

    def action_run(self):
        self.ensure_one()
        require_alert_operator(self.env)
        self._check_company_scope()

        for rule in self.rule_ids:
            rule._run_rule(manual=True, notify=self.notify)

        return {
            "type": "ir.actions.act_window",
            "name": _("Open Alerts"),
            "res_model": "fleetone.alert.event",
            "view_mode": "list,form,kanban",
            "domain": [
                ("company_id", "=", self.company_id.id),
                ("state", "in", ("open", "acknowledged")),
            ],
        }


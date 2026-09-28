# -*- coding: utf-8 -*-
"""Prepare an auditable one-company Alert Digest snapshot."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import internal_context, require_alert_operator


class FleetOneAlertSendDigestWizard(models.TransientModel):
    _name = "fleetone.alert.send.digest.wizard"
    _description = "Prepare FleetOne Alert Digest"

    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
    )
    recipient_user_id = fields.Many2one(
        "res.users",
        required=True,
        default=lambda self: self.env.user,
        domain="[('share','=',False),('company_ids','in',[company_id])]",
    )
    minimum_severity = fields.Selection(
        [("info", "Info"), ("warning", "Warning"), ("critical", "Critical")],
        required=True,
        default="warning",
    )
    include_acknowledged = fields.Boolean(default=True)

    @api.constrains("company_id", "recipient_user_id")
    def _check_company_scope(self):
        for wizard in self:
            if wizard.company_id not in self.env.user.company_ids and not self.env.is_superuser():
                raise ValidationError(_("You do not have access to the selected company."))
            if wizard.company_id not in wizard.recipient_user_id.company_ids:
                raise ValidationError(_("Digest recipient must have access to the selected company."))

    def action_prepare(self):
        self.ensure_one()
        require_alert_operator(self.env)
        self._check_company_scope()

        severity_rank = {"info": 10, "warning": 20, "critical": 30}
        minimum_rank = severity_rank[self.minimum_severity]
        states = ["open", "acknowledged"] if self.include_acknowledged else ["open"]

        events = self.env["fleetone.alert.event"].search(
            [
                ("company_id", "=", self.company_id.id),
                ("state", "in", states),
            ]
        )
        events = events.filtered(
            lambda event: severity_rank[event.severity] >= minimum_rank
        )

        digest = self.env["fleetone.alert.digest"].sudo().with_context(
            **internal_context()
        ).create(
            {
                "name": self.env["ir.sequence"].next_by_code("fleetone.alert.digest")
                or "DIGEST",
                "company_id": self.company_id.id,
                "generated_by_id": self.env.user.id,
                "recipient_user_id": self.recipient_user_id.id,
                "minimum_severity": self.minimum_severity,
                "event_ids": [(6, 0, events.ids)],
            }
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Alert Digest"),
            "res_model": "fleetone.alert.digest",
            "res_id": digest.id,
            "view_mode": "form",
            "target": "current",
        }


# -*- coding: utf-8 -*-
"""Explicit subscriptions; no arbitrary domains or Python expressions."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from .common import require_alert_manager, require_alert_viewer, source_action


class FleetOneAlertSubscription(models.Model):
    _name = "fleetone.alert.subscription"
    _description = "FleetOne Alert Subscription"
    _order = "sequence, id"

    name = fields.Char(required=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    user_id = fields.Many2one("res.users", required=True, ondelete="cascade", index=True, domain="[('share','=',False)]")
    rule_id = fields.Many2one("fleetone.alert.rule", required=True, ondelete="cascade", index=True, domain="[('company_id', '=', company_id)]")
    minimum_severity = fields.Selection(
        [("info", "Info"), ("warning", "Warning"), ("critical", "Critical")],
        required=True,
        default="warning",
    )
    channel_ids = fields.Many2many(
        "fleetone.alert.channel",
        "fo_alert_sub_channel_rel",
        "subscription_id",
        "channel_id",
        string="Delivery Channels",
    )
    vehicle_id = fields.Many2one("fleet.vehicle", ondelete="cascade", index=True, help="Optional Unit-specific subscription.")
    driver_id = fields.Many2one("fleetone.driver", ondelete="cascade", index=True, help="Optional Driver-specific subscription.")
    notes = fields.Text()

    _uniq_alert_subscription_scope = models.Constraint(
        "UNIQUE(company_id, user_id, rule_id, vehicle_id, driver_id)",
        "The same user/rule/Unit/Driver subscription may only exist once per company.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        require_alert_manager(self.env)
        return super().create(vals_list)

    def write(self, vals):
        require_alert_manager(self.env)
        return super().write(vals)

    def unlink(self):
        require_alert_manager(self.env)
        return super().unlink()


    @api.constrains("company_id", "user_id", "rule_id", "vehicle_id", "driver_id")
    def _check_semantic_duplicate(self):
        for sub in self:
            domain = [
                ("id", "!=", sub.id),
                ("company_id", "=", sub.company_id.id),
                ("user_id", "=", sub.user_id.id),
                ("rule_id", "=", sub.rule_id.id if sub.rule_id else False),
                ("vehicle_id", "=", sub.vehicle_id.id if sub.vehicle_id else False),
                ("driver_id", "=", sub.driver_id.id if sub.driver_id else False),
            ]
            if self.search_count(domain):
                raise ValidationError(_("The same Alert subscription scope already exists for this user."))

    @api.constrains("company_id", "user_id", "rule_id", "channel_ids", "vehicle_id", "driver_id")
    def _check_company_scope(self):
        for sub in self:
            if sub.company_id not in sub.user_id.company_ids:
                raise ValidationError(_("Subscribed User must have access to the Subscription company."))
            if sub.rule_id and sub.rule_id.company_id != sub.company_id:
                raise ValidationError(_("Subscription Rule must belong to the same company."))
            if any(channel.company_id and channel.company_id != sub.company_id for channel in sub.channel_ids):
                raise ValidationError(_("Subscription Channels must be shared or belong to the same company."))
            if sub.vehicle_id and sub.vehicle_id.company_id != sub.company_id:
                raise ValidationError(_("Subscription Unit must belong to the same company."))
            if sub.driver_id and sub.driver_id.company_id != sub.company_id:
                raise ValidationError(_("Subscription Driver must belong to the same company."))

    def action_open_user(self):
        self.ensure_one(); require_alert_viewer(self.env)
        return source_action("res.users", self.user_id.id, _("Subscribed User"))


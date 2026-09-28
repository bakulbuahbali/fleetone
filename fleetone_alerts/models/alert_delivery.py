# -*- coding: utf-8 -*-
"""Immutable notification delivery evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import is_internal_alert_operation, require_alert_viewer, source_action


class FleetOneAlertDelivery(models.Model):
    _name = "fleetone.alert.delivery"
    _description = "FleetOne Alert Delivery"
    _order = "sent_at desc, id desc"

    event_id = fields.Many2one("fleetone.alert.event", required=True, ondelete="cascade", index=True, readonly=True)
    company_id = fields.Many2one("res.company", related="event_id.company_id", store=True, index=True, readonly=True)
    channel_id = fields.Many2one("fleetone.alert.channel", required=True, ondelete="restrict", readonly=True)
    channel_type = fields.Selection(related="channel_id.channel_type", store=True, readonly=True)
    user_id = fields.Many2one("res.users", ondelete="set null", readonly=True, index=True)
    recipient = fields.Char(readonly=True)
    state = fields.Selection([("sent", "Sent"), ("skipped", "Skipped"), ("error", "Error")], required=True, readonly=True, index=True)
    sent_at = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, index=True)
    message = fields.Text(readonly=True)
    mail_id = fields.Many2one("mail.mail", ondelete="set null", readonly=True)
    activity_id = fields.Many2one("mail.activity", ondelete="set null", readonly=True)

    @api.constrains("event_id", "channel_id", "user_id")
    def _check_company_scope(self):
        for delivery in self:
            company = delivery.event_id.company_id
            if delivery.channel_id.company_id and delivery.channel_id.company_id != company:
                raise ValidationError(
                    _("Alert Delivery Channel must be shared or belong to the Event company.")
                )
            if delivery.user_id and company not in delivery.user_id.company_ids:
                raise ValidationError(
                    _("Alert Delivery recipient must have access to the Event company.")
                )

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_alert_operation(self.env):
            raise AccessError(_("Alert Delivery evidence is created only by the controlled delivery engine."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Alert Delivery evidence is immutable."))

    def unlink(self):
        raise AccessError(_("Alert Delivery evidence is immutable."))

    def action_open_event(self):
        self.ensure_one(); require_alert_viewer(self.env)
        return source_action("fleetone.alert.event", self.event_id.id, _("Alert Event"))


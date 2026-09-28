# -*- coding: utf-8 -*-
"""Alert delivery channel master."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from .common import require_alert_manager


class FleetOneAlertChannel(models.Model):
    _name = "fleetone.alert.channel"
    _description = "FleetOne Alert Channel"
    _order = "sequence, code, name"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one("res.company", index=True, help="Leave empty to share this channel across companies.")
    channel_type = fields.Selection(
        [("in_app", "In-App Alert"), ("activity", "Odoo Activity"), ("email", "Email")],
        required=True,
        default="in_app",
        index=True,
    )
    create_activity = fields.Boolean(default=False)
    send_email = fields.Boolean(default=False)
    activity_type_id = fields.Many2one("mail.activity.type", ondelete="restrict")
    mail_template_id = fields.Many2one("mail.template", ondelete="restrict", domain="[('model', '=', 'fleetone.alert.event')]")
    description = fields.Text()

    _uniq_alert_channel_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Alert Channel code must be unique inside its company scope.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        require_alert_manager(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            vals["code"]=(vals.get("code") or "").strip().upper()
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        require_alert_manager(self.env)
        vals=dict(vals)
        if "code" in vals:
            vals["code"]=(vals.get("code") or "").strip().upper()
        return super().write(vals)

    def unlink(self):
        require_alert_manager(self.env)
        for channel in self:
            if self.env["fleetone.alert.rule"].search_count([("channel_ids", "in", channel.id)]):
                raise UserError(_("Referenced Alert Channels cannot be deleted. Archive them instead."))
        return super().unlink()


    @api.constrains("code", "company_id")
    def _check_code_scope(self):
        for record in self:
            scope = [("company_id", "=", record.company_id.id)] if record.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", record.id), ("code", "=", record.code)] + scope):
                raise ValidationError(_("Alert Channel code must be unique inside its company/shared scope."))

    @api.constrains("channel_type", "create_activity", "send_email", "activity_type_id", "mail_template_id")
    def _check_channel_configuration(self):
        for channel in self:
            if channel.channel_type == "activity" and not channel.activity_type_id:
                raise ValidationError(_("Activity channels require an Activity Type."))
            if channel.channel_type == "email" and not channel.mail_template_id:
                raise ValidationError(_("Email channels require a Mail Template."))


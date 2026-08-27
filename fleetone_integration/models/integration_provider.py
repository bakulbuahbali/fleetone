# -*- coding: utf-8 -*-
"""External provider registry; credentials live on governed Channels, not Providers."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from .common import require_manager, require_viewer


class FleetOneIntegrationProvider(models.Model):
    _name = "fleetone.integration.provider"
    _description = "FleetOne Integration Provider"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, code, name"

    name = fields.Char(required=True, tracking=True, index=True)
    code = fields.Char(required=True, tracking=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    provider_type = fields.Selection([
        ("gps", "GPS / Telematics"), ("iot", "IoT Device Network"), ("fuel_pump", "Fuel Pump Controller"),
        ("edi", "EDI / Supplier Network"), ("erp", "External ERP"), ("data", "Data Warehouse / BI"),
        ("webhook", "Webhook Partner"), ("other", "Other API")
    ], required=True, default="other", tracking=True, index=True)
    active = fields.Boolean(default=True, tracking=True)
    website = fields.Char()
    support_email = fields.Char()
    technical_contact = fields.Char()
    description = fields.Text()
    channel_ids = fields.One2many("fleetone.integration.channel", "provider_id", readonly=True)
    channel_count = fields.Integer(compute="_compute_counts")
    active_channel_count = fields.Integer(compute="_compute_counts")

    _code_company_unique = models.Constraint("UNIQUE(code, company_id)", "Integration Provider code must be unique per company.")

    @api.model_create_multi
    def create(self, vals_list):
        require_manager(self.env)
        prepared = []
        for source in vals_list:
            vals = dict(source)
            vals["code"] = (vals.get("code") or "").strip().upper()
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        require_manager(self.env)
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = (vals.get("code") or "").strip().upper()
        return super().write(vals)

    def unlink(self):
        require_manager(self.env)
        if any(provider.channel_ids for provider in self):
            raise UserError(_("Providers with Channel history cannot be deleted. Archive them instead."))
        return super().unlink()

    @api.constrains("code")
    def _check_code(self):
        for rec in self:
            if not rec.code or len(rec.code) > 32:
                raise ValidationError(_("Provider Code is required and must not exceed 32 characters."))

    def _compute_counts(self):
        for rec in self:
            rec.channel_count = len(rec.channel_ids)
            rec.active_channel_count = len(rec.channel_ids.filtered(lambda c: c.state == "active"))

    def action_view_channels(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Provider Channels"),"res_model":"fleetone.integration.channel","view_mode":"list,form","domain":[("provider_id","=",self.id)]}


# -*- coding: utf-8 -*-
"""Immutable media metadata/evidence submitted from trusted Mobile Devices."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import is_internal_mobile_operation, source_action


class FleetOneMobileMedia(models.Model):
    _name = "fleetone.mobile.media"
    _description = "FleetOne Mobile Media Evidence"
    _order = "captured_at desc, id desc"

    name = fields.Char(required=True, readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    user_id = fields.Many2one("res.users", required=True, readonly=True, index=True)
    device_id = fields.Many2one("fleetone.mobile.device", required=True, ondelete="restrict", readonly=True, index=True)
    attachment_id = fields.Many2one("ir.attachment", required=True, ondelete="restrict", readonly=True)
    media_type = fields.Selection(
        [("photo", "Photo"), ("document", "Document"), ("receipt", "Receipt"), ("evidence", "Evidence")],
        required=True, default="evidence", readonly=True, index=True,
    )
    checksum = fields.Char(required=True, readonly=True, index=True)
    mime_type = fields.Char(readonly=True)
    file_size = fields.Integer(readonly=True)
    captured_at = fields.Datetime(required=True, readonly=True, index=True)
    received_at = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, index=True)
    latitude = fields.Float(readonly=True, digits=(10, 7))
    longitude = fields.Float(readonly=True, digits=(10, 7))
    source_model = fields.Char(readonly=True, index=True)
    source_res_id = fields.Integer(readonly=True, index=True)
    source_reference = fields.Char(readonly=True, index=True)
    note = fields.Text(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_mobile_operation(self.env):
            raise AccessError(_("Mobile Media evidence can only be created through the secured Mobile API."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Mobile Media evidence is immutable."))

    def unlink(self):
        raise AccessError(_("Mobile Media evidence is retained for auditability."))

    @api.constrains("company_id", "user_id", "device_id", "latitude", "longitude")
    def _check_evidence_scope(self):
        for record in self:
            if record.device_id.company_id != record.company_id or record.device_id.user_id != record.user_id:
                raise ValidationError(_("Mobile Media Device/User/company scope is inconsistent."))
            if record.latitude < -90 or record.latitude > 90:
                raise ValidationError(_("Latitude must be between -90 and 90."))
            if record.longitude < -180 or record.longitude > 180:
                raise ValidationError(_("Longitude must be between -180 and 180."))

    def action_open_source(self):
        self.ensure_one()
        return source_action(self.source_model, self.source_res_id, _("Media Source"))


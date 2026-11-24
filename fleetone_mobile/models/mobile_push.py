
# -*- coding: utf-8 -*-
"""Auditable Mobile Inbox / push delivery evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import internal_context, is_internal_mobile_operation, require_mobile_supervisor, source_action


class FleetOneMobilePush(models.Model):
    _name = "fleetone.mobile.push"
    _description = "FleetOne Mobile Inbox"
    _order = "created_at desc, id desc"

    name = fields.Char(required=True, readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    user_id = fields.Many2one("res.users", required=True, readonly=True, index=True)
    device_id = fields.Many2one("fleetone.mobile.device", ondelete="set null", readonly=True, index=True)
    category = fields.Selection(
        [("info", "Information"), ("assignment", "Assignment"), ("trip", "Trip"),
         ("workshop", "Workshop"), ("alert", "Alert"), ("system", "System")],
        required=True, default="info", readonly=True, index=True,
    )
    title = fields.Char(required=True, readonly=True)
    body = fields.Text(required=True, readonly=True)
    source_model = fields.Char(readonly=True, index=True)
    source_res_id = fields.Integer(readonly=True, index=True)
    source_reference = fields.Char(readonly=True, index=True)
    state = fields.Selection(
        [("queued", "Queued"), ("delivered", "Delivered"), ("read", "Read"), ("cancelled", "Cancelled")],
        required=True, default="queued", readonly=True, index=True,
    )
    created_at = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, index=True)
    delivered_at = fields.Datetime(readonly=True)
    read_at = fields.Datetime(readonly=True)
    cancelled_at = fields.Datetime(readonly=True)
    delivery_note = fields.Text(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_mobile_operation(self.env):
            raise AccessError(_("Mobile Inbox evidence is created only by the governed Mobile service."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_mobile_operation(self.env):
            raise AccessError(_("Mobile Inbox lifecycle is changed only by governed actions."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Mobile Inbox evidence is retained for auditability."))

    @api.constrains("company_id", "user_id", "device_id")
    def _check_company_scope(self):
        for record in self:
            if record.company_id not in record.user_id.company_ids:
                raise ValidationError(_("Mobile Inbox User must have access to the message company."))
            if record.device_id and (
                record.device_id.company_id != record.company_id or record.device_id.user_id != record.user_id
            ):
                raise ValidationError(_("Mobile Inbox Device must belong to the same User and company."))

    @api.model
    def _enqueue(self, *, user, company, title, body, category="info", device=None,
                 source_model=None, source_res_id=None, source_reference=None):
        return self.sudo().with_context(**internal_context()).create({
            "name": self.env["ir.sequence"].next_by_code("fleetone.mobile.push") or "MOBILE-INBOX",
            "company_id": company.id,
            "user_id": user.id,
            "device_id": device.id if device else False,
            "category": category,
            "title": title,
            "body": body,
            "source_model": source_model,
            "source_res_id": source_res_id or 0,
            "source_reference": source_reference,
            "state": "queued",
        })

    def _mark_delivered(self):
        for record in self.filtered(lambda item: item.state == "queued"):
            record.with_context(**internal_context()).write({
                "state": "delivered", "delivered_at": fields.Datetime.now()
            })
        return True

    def _mark_read(self):
        for record in self:
            if record.state not in ("queued", "delivered", "read"):
                continue
            vals = {"state": "read", "read_at": fields.Datetime.now()}
            if not record.delivered_at:
                vals["delivered_at"] = fields.Datetime.now()
            record.with_context(**internal_context()).write(vals)
        return True

    def action_mark_delivered(self):
        require_mobile_supervisor(self.env)
        return self._mark_delivered()

    def action_cancel(self):
        require_mobile_supervisor(self.env)
        for record in self.filtered(lambda item: item.state in ("queued", "delivered")):
            record.with_context(**internal_context()).write({
                "state": "cancelled",
                "cancelled_at": fields.Datetime.now(),
                "delivery_note": _("Cancelled from FleetOne backend."),
            })
        return True

    def action_open_source(self):
        self.ensure_one()
        return source_action(self.source_model, self.source_res_id, _("Mobile Message Source"))


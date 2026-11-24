
# -*- coding: utf-8 -*-
"""Trusted device registry and pairing lifecycle."""

import hmac
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    digest_secret,
    internal_context,
    is_internal_mobile_operation,
    require_mobile_manager,
    secure_code,
    source_action,
)


class FleetOneMobileDevice(models.Model):
    _name = "fleetone.mobile.device"
    _description = "FleetOne Mobile Device"
    _inherit = ["mail.thread"]
    _order = "last_seen_at desc, id desc"
    _rec_name = "name"

    name = fields.Char(required=True, tracking=True, index=True)
    code = fields.Char(required=True, readonly=True, copy=False, index=True, default="New")
    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company,
        index=True, tracking=True
    )
    user_id = fields.Many2one(
        "res.users", required=True, ondelete="restrict", index=True, tracking=True,
        domain="[('share','=',False)]"
    )
    driver_id = fields.Many2one("fleetone.driver", ondelete="set null", index=True, tracking=True)
    vehicle_id = fields.Many2one("fleet.vehicle", ondelete="set null", index=True, tracking=True)
    tracker_unit_id = fields.Many2one("fleetone.tracker.unit", ondelete="set null", index=True, tracking=True)

    platform = fields.Selection(
        [
            ("android", "Android"),
            ("ios", "iOS"),
            ("windows", "Windows"),
            ("browser", "Browser / PWA"),
            ("other", "Other"),
        ],
        default="browser", required=True, tracking=True,
    )
    device_uuid_hash = fields.Char(
        readonly=True, copy=False, index=True,
        groups="fleetone_mobile.group_fleetone_mobile_manager",
    )
    push_endpoint_hint = fields.Char(
        help="Non-secret operational hint only; no provider credential is stored here."
    )

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("pairing", "Pairing"),
            ("paired", "Paired"),
            ("suspended", "Suspended"),
            ("revoked", "Revoked"),
        ],
        required=True, default="draft", readonly=True, copy=False, tracking=True, index=True,
    )
    pairing_code_hash = fields.Char(readonly=True, copy=False)
    pairing_expires_at = fields.Datetime(readonly=True, copy=False, index=True)
    paired_at = fields.Datetime(readonly=True, copy=False)
    paired_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    last_seen_at = fields.Datetime(readonly=True, copy=False, index=True)
    last_ip = fields.Char(readonly=True, copy=False)
    last_user_agent = fields.Char(readonly=True, copy=False)
    suspended_at = fields.Datetime(readonly=True, copy=False)
    suspended_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    revoked_at = fields.Datetime(readonly=True, copy=False)
    revoked_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    revoke_reason = fields.Text(readonly=True, copy=False)
    notes = fields.Text()

    session_ids = fields.One2many("fleetone.mobile.session", "device_id", readonly=True)
    sync_ids = fields.One2many("fleetone.mobile.sync", "device_id", readonly=True)
    push_ids = fields.One2many("fleetone.mobile.push", "device_id", readonly=True)
    media_ids = fields.One2many("fleetone.mobile.media", "device_id", readonly=True)
    gps_ids = fields.One2many("fleetone.mobile.gps", "device_id", readonly=True)

    session_count = fields.Integer(compute="_compute_counts")
    active_session_count = fields.Integer(compute="_compute_counts")
    sync_count = fields.Integer(compute="_compute_counts")
    pending_sync_count = fields.Integer(compute="_compute_counts")
    inbox_count = fields.Integer(compute="_compute_counts")
    gps_count = fields.Integer(compute="_compute_counts")

    _uniq_mobile_device_code = models.Constraint(
        "UNIQUE(code)", "Mobile Device code must be unique."
    )
    _uniq_mobile_device_uuid_hash = models.Constraint(
        "UNIQUE(device_uuid_hash)", "This physical Mobile Device is already registered."
    )

    @api.depends("session_ids", "sync_ids", "push_ids", "gps_ids")
    def _compute_counts(self):
        Session = self.env["fleetone.mobile.session"]
        Sync = self.env["fleetone.mobile.sync"]
        Push = self.env["fleetone.mobile.push"]
        GPS = self.env["fleetone.mobile.gps"]
        for device in self:
            device.session_count = Session.search_count([("device_id", "=", device.id)])
            device.active_session_count = Session.search_count(
                [("device_id", "=", device.id), ("state", "=", "active")]
            )
            device.sync_count = Sync.search_count([("device_id", "=", device.id)])
            device.pending_sync_count = Sync.search_count(
                [("device_id", "=", device.id), ("state", "in", ("queued", "retry", "processing"))]
            )
            device.inbox_count = Push.search_count(
                [("device_id", "=", device.id), ("state", "in", ("queued", "delivered"))]
            )
            device.gps_count = GPS.search_count([("device_id", "=", device.id)])

    @api.model_create_multi
    def create(self, vals_list):
        require_mobile_manager(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("code", "New") == "New":
                vals["code"] = self.env["ir.sequence"].next_by_code("fleetone.mobile.device") or "MOBILE"
            vals["state"] = "draft"
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if not is_internal_mobile_operation(self.env):
            require_mobile_manager(self.env)
            protected = {
                "code", "state", "pairing_code_hash", "pairing_expires_at",
                "paired_at", "paired_by_id", "last_seen_at", "last_ip",
                "last_user_agent", "suspended_at", "suspended_by_id",
                "revoked_at", "revoked_by_id", "revoke_reason", "device_uuid_hash",
            }
            if protected.intersection(vals):
                raise AccessError(
                    _("Device lifecycle/evidence fields are changed only by governed Mobile actions.")
                )
        return super().write(vals)

    def unlink(self):
        require_mobile_manager(self.env)
        for device in self:
            if device.session_count or device.sync_count or device.gps_count:
                raise UserError(
                    _("Devices with Mobile evidence cannot be deleted. Revoke/archive them instead.")
                )
        return super().unlink()

    @api.constrains("company_id", "user_id", "driver_id", "vehicle_id", "tracker_unit_id")
    def _check_company_scope(self):
        for device in self:
            if device.company_id not in device.user_id.company_ids:
                raise ValidationError(
                    _("The assigned User must have access to the Device company.")
                )
            for record, label in (
                (device.driver_id, _("Driver")),
                (device.vehicle_id, _("Unit")),
                (device.tracker_unit_id, _("Tracker Unit")),
            ):
                if (
                    record
                    and "company_id" in record._fields
                    and record.company_id
                    and record.company_id != device.company_id
                ):
                    raise ValidationError(_("%s must belong to the Device company.") % label)
            if (
                device.tracker_unit_id
                and device.vehicle_id
                and device.tracker_unit_id.vehicle_id != device.vehicle_id
            ):
                raise ValidationError(
                    _("Tracker Unit and Unit must refer to the same vehicle.")
                )

    def _issue_pairing_code(self, minutes=10):
        self.ensure_one()
        require_mobile_manager(self.env)
        if self.state == "revoked":
            raise UserError(
                _("A revoked Device cannot be paired again. Create a new trusted-device record.")
            )
        raw = secure_code(8)
        self.with_context(**internal_context()).write({
            "state": "pairing",
            "pairing_code_hash": digest_secret(raw),
            "pairing_expires_at": fields.Datetime.now() + timedelta(minutes=int(minutes)),
        })
        return raw

    def _consume_pairing_code(
        self, raw_code, user, *, device_uuid=None, ip=None, user_agent=None
    ):
        self.ensure_one()
        if self.state != "pairing":
            raise ValidationError(_("This Device is not waiting for pairing."))
        if self.user_id != user:
            raise AccessError(_("This pairing code belongs to another FleetOne user."))
        if (
            not self.pairing_expires_at
            or self.pairing_expires_at <= fields.Datetime.now()
        ):
            raise ValidationError(_("The pairing code has expired."))
        expected = digest_secret((raw_code or "").strip().upper())
        if not self.pairing_code_hash or not hmac.compare_digest(self.pairing_code_hash, expected or ""):
            raise AccessError(_("Invalid pairing code."))

        if not (device_uuid or "").strip():
            raise ValidationError(_("A stable Device UUID is required for trusted-device pairing."))
        uuid_hash = digest_secret(device_uuid.strip())
        if uuid_hash:
            duplicate = self.sudo().search(
                [("id", "!=", self.id), ("device_uuid_hash", "=", uuid_hash)], limit=1
            )
            if duplicate:
                raise ValidationError(_("This physical Device is already registered."))

        self.with_context(**internal_context()).write({
            "state": "paired",
            "pairing_code_hash": False,
            "pairing_expires_at": False,
            "paired_at": fields.Datetime.now(),
            "paired_by_id": user.id,
            "device_uuid_hash": uuid_hash,
            "last_seen_at": fields.Datetime.now(),
            "last_ip": ip,
            "last_user_agent": (user_agent or "")[:512],
        })
        return True

    def _touch(self, *, ip=None, user_agent=None):
        self.with_context(**internal_context()).write({
            "last_seen_at": fields.Datetime.now(),
            "last_ip": ip,
            "last_user_agent": (user_agent or "")[:512],
        })

    def _prepare_mobile_identity_payload(self):
        self.ensure_one()
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "state": self.state,
            "platform": self.platform,
            "company_id": self.company_id.id,
            "user_id": self.user_id.id,
            "driver_id": self.driver_id.id if self.driver_id else False,
            "vehicle_id": self.vehicle_id.id if self.vehicle_id else False,
            "tracker_unit_id": self.tracker_unit_id.id if self.tracker_unit_id else False,
        }

    def action_suspend(self):
        require_mobile_manager(self.env)
        for device in self:
            if device.state != "paired":
                raise UserError(_("Only Paired Devices can be suspended."))
            device.with_context(**internal_context()).write({
                "state": "suspended",
                "suspended_at": fields.Datetime.now(),
                "suspended_by_id": self.env.user.id,
            })
            device.session_ids.filtered(lambda s: s.state == "active")._revoke(
                _("Device suspended.")
            )
        return True

    def action_resume(self):
        require_mobile_manager(self.env)
        for device in self:
            if device.state != "suspended":
                raise UserError(_("Only Suspended Devices can be resumed."))
            device.with_context(**internal_context()).write({
                "state": "paired",
                "suspended_at": False,
                "suspended_by_id": False,
            })
        return True

    def action_revoke(self):
        require_mobile_manager(self.env)
        for device in self:
            if device.state == "revoked":
                continue
            device.with_context(**internal_context()).write({
                "state": "revoked",
                "revoked_at": fields.Datetime.now(),
                "revoked_by_id": self.env.user.id,
                "revoke_reason": _("Revoked from FleetOne backend."),
                "pairing_code_hash": False,
                "pairing_expires_at": False,
            })
            device.session_ids.filtered(lambda s: s.state == "active")._revoke(
                _("Device revoked.")
            )
        return True

    def action_open_pairing_wizard(self):
        self.ensure_one()
        require_mobile_manager(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Device Pairing"),
            "res_model": "fleetone.mobile.device.pairing.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_device_id": self.id},
        }

    def action_open_test_push_wizard(self):
        self.ensure_one()
        from .common import require_mobile_supervisor
        require_mobile_supervisor(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Send Test Mobile Message"),
            "res_model": "fleetone.mobile.push.test.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_device_id": self.id},
        }

    def action_view_sessions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Mobile Sessions"),
            "res_model": "fleetone.mobile.session",
            "view_mode": "list,form",
            "domain": [("device_id", "=", self.id)],
        }

    def action_view_sync(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Offline Sync"),
            "res_model": "fleetone.mobile.sync",
            "view_mode": "list,form,pivot,graph",
            "domain": [("device_id", "=", self.id)],
        }

    def action_view_inbox(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Mobile Inbox"),
            "res_model": "fleetone.mobile.push",
            "view_mode": "list,form",
            "domain": [("device_id", "=", self.id)],
        }

    def action_view_gps(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Mobile GPS Evidence"),
            "res_model": "fleetone.mobile.gps",
            "view_mode": "list,form,pivot,graph",
            "domain": [("device_id", "=", self.id)],
        }

    def action_open_user(self):
        self.ensure_one()
        return source_action("res.users", self.user_id.id, _("Mobile User"))


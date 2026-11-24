
# -*- coding: utf-8 -*-
"""Revocable Mobile access/refresh session evidence."""

import hmac
import uuid

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    digest_secret,
    expiry_datetime,
    internal_context,
    is_internal_mobile_operation,
    issue_signed_token,
    random_token,
    require_mobile_manager,
    verify_signed_token,
)


class FleetOneMobileSession(models.Model):
    _name = "fleetone.mobile.session"
    _description = "FleetOne Mobile Session"
    _order = "issued_at desc, id desc"
    _rec_name = "name"

    name = fields.Char(required=True, readonly=True, copy=False, index=True)
    device_id = fields.Many2one(
        "fleetone.mobile.device", required=True, ondelete="cascade", index=True, readonly=True
    )
    user_id = fields.Many2one(
        "res.users", related="device_id.user_id", store=True, readonly=True, index=True
    )
    company_id = fields.Many2one(
        "res.company", related="device_id.company_id", store=True, readonly=True, index=True
    )
    state = fields.Selection(
        [("active", "Active"), ("revoked", "Revoked"), ("expired", "Expired")],
        required=True,
        default="active",
        readonly=True,
        index=True,
    )
    token_jti = fields.Char(required=True, readonly=True, copy=False, index=True)
    access_token_hash = fields.Char(
        required=True, readonly=True, copy=False,
        groups="fleetone_mobile.group_fleetone_mobile_manager",
    )
    refresh_token_hash = fields.Char(
        required=True, readonly=True, copy=False,
        groups="fleetone_mobile.group_fleetone_mobile_manager",
    )
    issued_at = fields.Datetime(required=True, readonly=True, default=fields.Datetime.now, index=True)
    access_expires_at = fields.Datetime(required=True, readonly=True, index=True)
    refresh_expires_at = fields.Datetime(required=True, readonly=True, index=True)
    last_seen_at = fields.Datetime(readonly=True, index=True)
    last_ip = fields.Char(readonly=True)
    last_user_agent = fields.Char(readonly=True)
    revoked_at = fields.Datetime(readonly=True)
    revoked_by_id = fields.Many2one("res.users", readonly=True)
    revoke_reason = fields.Text(readonly=True)

    _uniq_mobile_session_jti = models.Constraint(
        "UNIQUE(token_jti)", "Mobile Session token identity must be unique."
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_mobile_operation(self.env):
            raise AccessError(_("Mobile Session evidence can only be created by the authentication service."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_mobile_operation(self.env):
            raise AccessError(_("Mobile Session evidence can only be changed by governed session actions."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Mobile Session evidence is retained for auditability."))

    @api.model
    def _ttl_seconds(self, key, default, minimum, maximum):
        raw = self.env["ir.config_parameter"].sudo().get_param(key, str(default))
        try:
            value = int(raw)
        except (TypeError, ValueError):
            value = default
        return max(minimum, min(value, maximum))

    @api.model
    def _issue_for_device(self, device, *, ip=None, user_agent=None):
        device.ensure_one()
        if device.state != "paired":
            raise AccessError(_("Only Paired Devices may create a Mobile Session."))

        access_ttl = self._ttl_seconds("fleetone_mobile.access_ttl_seconds", 900, 60, 86400)
        refresh_ttl = self._ttl_seconds("fleetone_mobile.refresh_ttl_seconds", 2592000, 3600, 31536000)
        jti = uuid.uuid4().hex
        refresh_raw = random_token(48)
        base_payload = {
            "typ": "access",
            "uid": device.user_id.id,
            "did": device.id,
            "cid": device.company_id.id,
            "jti": jti,
        }
        access_raw, _payload = issue_signed_token(self.env, base_payload, access_ttl)
        session = self.sudo().with_context(**internal_context()).create({
            "name": self.env["ir.sequence"].next_by_code("fleetone.mobile.session") or "MOBILE-SESSION",
            "device_id": device.id,
            "state": "active",
            "token_jti": jti,
            "access_token_hash": digest_secret(access_raw),
            "refresh_token_hash": digest_secret(refresh_raw),
            "access_expires_at": expiry_datetime(access_ttl),
            "refresh_expires_at": expiry_datetime(refresh_ttl),
            "last_seen_at": fields.Datetime.now(),
            "last_ip": ip,
            "last_user_agent": (user_agent or "")[:512],
        })
        device._touch(ip=ip, user_agent=user_agent)
        return {
            "session_id": session.id,
            "access_token": access_raw,
            "refresh_token": refresh_raw,
            "access_expires_at": fields.Datetime.to_string(session.access_expires_at),
            "refresh_expires_at": fields.Datetime.to_string(session.refresh_expires_at),
        }

    @api.model
    def _authenticate_access_token(self, raw_token, *, ip=None, user_agent=None):
        if not raw_token:
            raise AccessError(_("Missing FleetOne Mobile bearer token."))
        payload = verify_signed_token(self.env, raw_token, expected_type="access")
        jti = payload.get("jti")
        session = self.sudo().search([("token_jti", "=", jti)], limit=1)
        if not session or session.state != "active":
            raise AccessError(_("Mobile Session is no longer active."))
        if session.access_expires_at <= fields.Datetime.now():
            session.with_context(**internal_context()).write({"state": "expired"})
            raise AccessError(_("Mobile Session access token has expired."))
        if not hmac.compare_digest(session.access_token_hash or "", digest_secret(raw_token) or ""):
            raise AccessError(_("Mobile access token does not match the active Session."))
        if payload.get("uid") != session.user_id.id or payload.get("did") != session.device_id.id:
            raise AccessError(_("Mobile token identity does not match the Session."))
        if payload.get("cid") != session.company_id.id:
            raise AccessError(_("Mobile token company does not match the Session."))
        if session.device_id.state != "paired" or not session.device_id.active:
            raise AccessError(_("The trusted Mobile Device is not active."))
        if not session.user_id.active or not session.user_id.has_group("fleetone_mobile.group_fleetone_mobile_user"):
            raise AccessError(_("The paired User no longer has FleetOne Mobile access."))
        if session.company_id not in session.user_id.company_ids:
            raise AccessError(_("The paired User no longer has access to the Session company."))
        session.with_context(**internal_context()).write({
            "last_seen_at": fields.Datetime.now(),
            "last_ip": ip,
            "last_user_agent": (user_agent or "")[:512],
        })
        session.device_id._touch(ip=ip, user_agent=user_agent)
        return session

    def _rotate_refresh_token(self, raw_refresh, *, ip=None, user_agent=None):
        self.ensure_one()
        if self.state != "active":
            raise AccessError(_("Mobile Session is not active."))
        if self.refresh_expires_at <= fields.Datetime.now():
            self.with_context(**internal_context()).write({"state": "expired"})
            raise AccessError(_("Mobile refresh token has expired."))
        if not hmac.compare_digest(self.refresh_token_hash or "", digest_secret(raw_refresh) or ""):
            raise AccessError(_("Invalid Mobile refresh token."))
        if self.device_id.state != "paired":
            raise AccessError(_("The trusted Mobile Device is not paired."))

        access_ttl = self._ttl_seconds("fleetone_mobile.access_ttl_seconds", 900, 60, 86400)
        access_raw, _payload = issue_signed_token(self.env, {
            "typ": "access",
            "uid": self.user_id.id,
            "did": self.device_id.id,
            "cid": self.company_id.id,
            "jti": self.token_jti,
            "sid": self.id,
        }, access_ttl)
        refresh_raw = random_token(48)
        self.with_context(**internal_context()).write({
            "access_token_hash": digest_secret(access_raw),
            "refresh_token_hash": digest_secret(refresh_raw),
            "access_expires_at": expiry_datetime(access_ttl),
            # refresh_expires_at is absolute for the Session; rotation does not extend it.
            "last_seen_at": fields.Datetime.now(),
            "last_ip": ip,
            "last_user_agent": (user_agent or "")[:512],
        })
        return {
            "session_id": self.id,
            "access_token": access_raw,
            "refresh_token": refresh_raw,
            "access_expires_at": fields.Datetime.to_string(self.access_expires_at),
            "refresh_expires_at": fields.Datetime.to_string(self.refresh_expires_at),
        }

    def _revoke(self, reason):
        now = fields.Datetime.now()
        for session in self.filtered(lambda record: record.state == "active"):
            session.with_context(**internal_context()).write({
                "state": "revoked",
                "revoked_at": now,
                "revoked_by_id": self.env.user.id,
                "revoke_reason": (reason or _("Revoked."))[:2000],
            })
        return True

    def action_revoke(self):
        require_mobile_manager(self.env)
        return self._revoke(_("Revoked from FleetOne backend."))

    def action_open_device(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Mobile Device"),
            "res_model": "fleetone.mobile.device",
            "res_id": self.device_id.id,
            "view_mode": "form",
            "target": "current",
        }

    @api.model
    def _cron_expire_sessions(self):
        now = fields.Datetime.now()
        sessions = self.sudo().search([
            ("state", "=", "active"),
            "|",
            ("refresh_expires_at", "<", now),
            ("device_id.state", "in", ("suspended", "revoked")),
        ])
        if sessions:
            sessions.with_context(**internal_context()).write({"state": "expired"})
        return True


# -*- coding: utf-8 -*-
"""Governed endpoint/channel configuration and inbound webhook boundary."""

import hashlib
import json
import secrets
from datetime import timedelta
from urllib.parse import urlparse

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_operation,
    redact_headers,
    redact_payload,
    require_manager,
    require_operator,
    require_viewer,
    safe_json_dumps,
)
from ..services.adapter_registry import INBOUND_SELECTION, INBOUND_TARGETS
from ..services.auth_signature import verify_api_key, verify_hmac


class FleetOneIntegrationChannel(models.Model):
    _name = "fleetone.integration.channel"
    _description = "FleetOne Integration Channel"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "provider_id, sequence, code"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, tracking=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company,
        index=True, tracking=True,
    )
    provider_id = fields.Many2one(
        "fleetone.integration.provider", required=True, ondelete="restrict",
        index=True, tracking=True, domain="[('company_id','=',company_id)]",
    )
    state = fields.Selection(
        [("draft", "Draft"), ("active", "Active"), ("suspended", "Suspended"), ("retired", "Retired")],
        default="draft", required=True, tracking=True, index=True,
    )
    direction = fields.Selection(
        [("inbound", "Inbound"), ("outbound", "Outbound"), ("bidirectional", "Bidirectional")],
        default="bidirectional", required=True, tracking=True,
    )
    inbound_adapter_type = fields.Selection(INBOUND_SELECTION, default="generic_webhook", tracking=True)
    run_as_user_id = fields.Many2one(
        "res.users", ondelete="restrict", domain="[('share','=',False)]", tracking=True,
        help="Normal internal user whose owner-model ACLs and record rules govern business writes.",
    )

    endpoint_url = fields.Char(tracking=True, help="Outbound endpoint. HTTPS is required unless the explicit development setting permits HTTP.")
    allowed_host = fields.Char(tracking=True, help="Exact hostname permitted for outbound calls. Redirect following is disabled.")
    webhook_key = fields.Char(
        required=True, default=lambda self: secrets.token_urlsafe(24),
        readonly=True, copy=False, index=True,
    )
    auth_type = fields.Selection(
        [("api_key", "API Key"), ("hmac_sha256", "HMAC SHA-256"), ("none", "No Authentication")],
        default="hmac_sha256", required=True, tracking=True,
    )
    api_key_header = fields.Char(default="X-API-Key")
    credential_secret = fields.Char(
        copy=False, groups="fleetone_integration.group_fleetone_integration_manager",
        help="Transport secret. It is never written into Event header or payload evidence.",
    )
    hmac_max_skew_seconds = fields.Integer(default=300)

    timeout_seconds = fields.Integer(default=20)
    rate_limit_per_minute = fields.Integer(
        default=120,
        help="Authenticated inbound events allowed per rolling minute.",
    )
    max_retries = fields.Integer(default=5)
    retry_delay_minutes = fields.Integer(default=15)
    auto_process_inbound = fields.Boolean(default=True)
    create_meter_reading = fields.Boolean(
        default=False,
        help="Telemetry may call the Meter-owned public API under Run As User permissions.",
    )
    auto_post_meter = fields.Boolean(
        default=False,
        help="If enabled, the Meter owner still authorizes posting under Run As User.",
    )
    mapping_id = fields.Many2one(
        "fleetone.integration.mapping", ondelete="restrict",
        domain="[('company_id','=',company_id),('direction','=','inbound'),('state','=','active')]",
        tracking=True,
    )
    notes = fields.Text()

    event_ids = fields.One2many("fleetone.integration.event", "channel_id", readonly=True)
    sync_profile_ids = fields.One2many("fleetone.integration.sync.profile", "channel_id", readonly=True)
    event_count = fields.Integer(compute="_compute_counts")
    pending_event_count = fields.Integer(compute="_compute_counts")
    failed_event_count = fields.Integer(compute="_compute_counts")
    last_event_at = fields.Datetime(compute="_compute_counts")

    _code_company_unique = models.Constraint(
        "UNIQUE(code, company_id)", "Integration Channel code must be unique per company."
    )
    _webhook_key_unique = models.Constraint(
        "UNIQUE(webhook_key)", "Integration Webhook Key must be globally unique."
    )
    _timeout_positive = models.Constraint(
        "CHECK(timeout_seconds > 0)", "Integration timeout must be positive."
    )

    @api.model_create_multi
    def create(self, vals_list):
        require_manager(self.env)
        prepared = []
        for source in vals_list:
            vals = dict(source)
            vals["code"] = (vals.get("code") or "").strip().upper()
            vals.setdefault("webhook_key", secrets.token_urlsafe(24))
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if not is_internal_operation(self.env):
            require_manager(self.env)
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = (vals.get("code") or "").strip().upper()
        if "allowed_host" in vals:
            vals["allowed_host"] = (vals.get("allowed_host") or "").strip().lower()
        if self.filtered(lambda channel: channel.state == "retired") and set(vals) - {"notes"}:
            raise AccessError(_("Retired Integration Channels cannot be modified."))
        return super().write(vals)

    def unlink(self):
        require_manager(self.env)
        if any(channel.event_count or channel.sync_profile_ids for channel in self):
            raise UserError(_("Channels with Integration history cannot be deleted. Retire them instead."))
        return super().unlink()

    @api.constrains("company_id", "provider_id", "run_as_user_id", "mapping_id", "inbound_adapter_type")
    def _check_company_scope(self):
        for channel in self:
            if channel.provider_id.company_id != channel.company_id:
                raise ValidationError(_("Channel and Provider must belong to the same company."))
            if channel.run_as_user_id and channel.company_id not in channel.run_as_user_id.company_ids:
                raise ValidationError(_("Run As User must have access to the Channel company."))
            if channel.mapping_id:
                if channel.mapping_id.company_id != channel.company_id:
                    raise ValidationError(_("Channel Mapping must belong to the same company."))
                if channel.mapping_id.direction != "inbound":
                    raise ValidationError(_("Channel Mapping must be an inbound Mapping."))
                if channel.mapping_id.adapter_type != channel.inbound_adapter_type:
                    raise ValidationError(_("Channel Mapping adapter must match the inbound adapter type."))

    @api.constrains(
        "state", "direction", "auth_type", "credential_secret", "endpoint_url", "allowed_host",
        "max_retries", "retry_delay_minutes", "hmac_max_skew_seconds", "auto_process_inbound",
        "run_as_user_id", "rate_limit_per_minute", "timeout_seconds", "inbound_adapter_type",
    )
    def _check_transport_policy(self):
        for channel in self:
            channel._validate_parameter_ranges()
            # Draft is intentionally editable/incomplete. Activation is the hard gate.
            if channel.state in ("active", "suspended"):
                channel._validate_operational_configuration()

    def _validate_parameter_ranges(self):
        self.ensure_one()
        if self.timeout_seconds < 1 or self.timeout_seconds > 120:
            raise ValidationError(_("Timeout must be between 1 and 120 seconds."))
        if self.rate_limit_per_minute < 1 or self.rate_limit_per_minute > 10000:
            raise ValidationError(_("Inbound Rate Limit must be between 1 and 10000 events/minute."))
        if self.max_retries < 0 or self.max_retries > 20:
            raise ValidationError(_("Max Retries must be between 0 and 20."))
        if self.retry_delay_minutes < 0 or self.retry_delay_minutes > 10080:
            raise ValidationError(_("Retry Delay must be between 0 and 10080 minutes."))
        if self.hmac_max_skew_seconds < 30 or self.hmac_max_skew_seconds > 3600:
            raise ValidationError(_("HMAC clock skew must be between 30 and 3600 seconds."))
        if self.inbound_adapter_type and self.inbound_adapter_type not in INBOUND_TARGETS:
            raise ValidationError(_("Unsupported fixed inbound adapter."))

    def _validate_operational_configuration(self):
        """Fail closed before a Channel can become operational."""
        self.ensure_one()
        inbound = self.direction in ("inbound", "bidirectional")
        outbound = self.direction in ("outbound", "bidirectional")
        if inbound and self.auth_type == "none":
            raise ValidationError(_("Inbound Integration Channels must use API Key or HMAC authentication."))
        if self.auth_type != "none" and not (self.credential_secret or "").strip():
            raise ValidationError(_("Authenticated Integration Channels require a Credential Secret."))
        if (inbound and self.auto_process_inbound or outbound) and not self.run_as_user_id:
            raise ValidationError(_("Auto-processed inbound and all outbound Channels require a Run As User."))
        if outbound:
            parsed = urlparse(self.endpoint_url or "")
            if not parsed.hostname:
                raise ValidationError(_("Outbound/Bidirectional Channels require an Endpoint URL with a host."))
            if not (self.allowed_host or "").strip():
                raise ValidationError(_("Outbound/Bidirectional Channels require an exact Allowed Host."))
            if parsed.hostname.lower() != self.allowed_host.lower():
                raise ValidationError(_("Endpoint host must match Allowed Host."))
        if self.mapping_id and self.mapping_id.state != "active":
            raise ValidationError(_("Inbound Mapping must be Active before Channel activation."))
        return True

    def _compute_counts(self):
        Event = self.env["fleetone.integration.event"]
        for channel in self:
            domain = [("channel_id", "=", channel.id)]
            channel.event_count = Event.search_count(domain)
            channel.pending_event_count = Event.search_count(
                domain + [("state", "in", ("received", "queued", "retry"))]
            )
            channel.failed_event_count = Event.search_count(
                domain + [("state", "in", ("failed", "dead_letter"))]
            )
            latest = Event.search(domain, order="received_at desc,id desc", limit=1)
            channel.last_event_at = latest.received_at if latest else False

    def action_activate(self):
        require_manager(self.env)
        for channel in self:
            channel._validate_parameter_ranges()
            channel._validate_operational_configuration()
            channel.with_context(**internal_context()).write({"state": "active"})
        return True

    def action_suspend(self):
        require_manager(self.env)
        for channel in self:
            if channel.state != "active":
                raise UserError(_("Only Active Channels can be suspended."))
            channel.with_context(**internal_context()).write({"state": "suspended"})
        return True

    def action_resume(self):
        require_manager(self.env)
        for channel in self:
            if channel.state != "suspended":
                raise UserError(_("Only Suspended Channels can be resumed."))
            channel._validate_operational_configuration()
            channel.with_context(**internal_context()).write({"state": "active"})
        return True

    def action_retire(self):
        require_manager(self.env)
        for channel in self:
            if channel.state == "retired":
                continue
            channel.with_context(**internal_context()).write({"state": "retired"})
        return True

    def action_rotate_secret(self):
        require_manager(self.env)
        for channel in self:
            channel.with_context(**internal_context()).write({
                "credential_secret": secrets.token_urlsafe(32),
                "webhook_key": secrets.token_urlsafe(24),
            })
            channel.message_post(body=_("Integration transport credential and webhook key were rotated."))
        return True

    def action_open_test_wizard(self):
        self.ensure_one()
        require_operator(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Test Integration Connection"),
            "res_model": "fleetone.integration.test.connection.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_channel_id": self.id},
        }

    def action_view_events(self):
        self.ensure_one()
        require_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Channel Events"),
            "res_model": "fleetone.integration.event",
            "view_mode": "list,form,kanban",
            "domain": [("channel_id", "=", self.id)],
        }

    def _authenticate_inbound(self, body, headers):
        self.ensure_one()
        if self.auth_type == "api_key":
            return verify_api_key(
                self.credential_secret,
                headers.get(self.api_key_header or "X-API-Key"),
            )
        if self.auth_type == "hmac_sha256":
            return verify_hmac(
                self.credential_secret,
                headers.get("X-FleetOne-Signature"),
                headers.get("X-FleetOne-Timestamp"),
                body,
                self.hmac_max_skew_seconds,
            )
        raise AccessError(_("Unauthenticated inbound Integration is forbidden."))

    def _max_payload_bytes(self):
        try:
            kilobytes = int(
                self.env["ir.config_parameter"].sudo().get_param(
                    "fleetone_integration.max_payload_kb", 2048
                )
                or 2048
            )
        except (TypeError, ValueError):
            kilobytes = 2048
        kilobytes = max(64, min(kilobytes, 10240))
        return kilobytes * 1024

    def _ingest_webhook(self, body, headers):
        """Controller-only ingress. Authentication precedes durable evidence creation."""
        self.ensure_one()
        if self.state != "active" or self.direction not in ("inbound", "bidirectional"):
            raise AccessError(_("Integration Channel is not active for inbound traffic."))
        self._authenticate_inbound(body, headers)

        recent_since = fields.Datetime.now() - timedelta(minutes=1)
        recent = self.env["fleetone.integration.event"].sudo().search_count([
            ("channel_id", "=", self.id),
            ("direction", "=", "inbound"),
            ("received_at", ">=", recent_since),
        ])
        if recent >= self.rate_limit_per_minute:
            raise AccessError(_("Integration Channel rate limit exceeded. Retry later."))

        max_bytes = self._max_payload_bytes()
        if len(body or b"") > max_bytes:
            raise ValidationError(
                _("Inbound payload exceeds the configured %(kb)s KiB safety limit.", kb=max_bytes // 1024)
            )
        try:
            payload = json.loads((body or b"{}").decode("utf-8"))
        except Exception as exc:
            raise ValidationError(_("Inbound webhook body must be valid UTF-8 JSON.")) from exc
        if not isinstance(payload, dict):
            raise ValidationError(_("Inbound webhook body must be a JSON object."))

        digest = hashlib.sha256(body or b"").hexdigest()
        external_id = str(
            headers.get("X-Event-Id") or payload.get("external_event_id") or ""
        ).strip()
        idempotency_key = external_id or digest
        Event = self.env["fleetone.integration.event"].sudo()
        existing = Event.search([
            ("channel_id", "=", self.id),
            ("idempotency_key", "=", idempotency_key),
        ], limit=1)
        if existing:
            return existing, False

        event = Event.with_context(**internal_context()).create({
            "company_id": self.company_id.id,
            "channel_id": self.id,
            "direction": "inbound",
            "adapter_type": self.inbound_adapter_type,
            "external_event_id": external_id or False,
            "idempotency_key": idempotency_key,
            "payload_hash": digest,
            # Store enough operational evidence while filtering common secrets.
            "payload_json": safe_json_dumps(redact_payload(payload)),
            "header_json": safe_json_dumps(redact_headers(headers, self.api_key_header)),
            "state": "received",
        })
        if self.auto_process_inbound:
            event.with_context(**internal_context())._process_event(from_scheduler=True)
        return event, True

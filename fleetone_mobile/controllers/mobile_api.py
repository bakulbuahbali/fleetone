
# -*- coding: utf-8 -*-
"""Small HTTP API surface for trusted FleetOne Mobile/PWA clients."""

import base64
import hashlib
import json
import logging

from odoo import fields, http, _
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.http import request

from ..models.common import internal_context, require_mobile_user

_logger = logging.getLogger(__name__)

MEDIA_SOURCE_MODELS = {
    "fleetone.assignment",
    "fleetone.trip",
    "fleetone.trip.inspection",
    "fleetone.workshop.assignment",
    "fleetone.fuel.ticket",
    "fleetone.alert.event",
    "fleet.vehicle",
}


def _json_payload():
    raw = request.httprequest.get_data(cache=False, as_text=True) or "{}"
    try:
        payload = json.loads(raw)
    except ValueError as exc:
        raise ValidationError(_("Request body must be valid JSON.")) from exc
    if not isinstance(payload, dict):
        raise ValidationError(_("Request JSON must be an object."))
    return payload


def _response(payload, status=200):
    return request.make_json_response(payload, status=status)


def _client_ip():
    return request.httprequest.remote_addr


def _user_agent():
    return request.httprequest.headers.get("User-Agent", "")[:512]


def _bearer_token():
    header = request.httprequest.headers.get("Authorization", "")
    if not header.lower().startswith("bearer "):
        raise AccessError(_("Missing FleetOne Mobile bearer token."))
    return header.split(None, 1)[1].strip()


def _session():
    return request.env["fleetone.mobile.session"]._authenticate_access_token(
        _bearer_token(), ip=_client_ip(), user_agent=_user_agent()
    )


def _same_origin_guard():
    """Require an AJAX-only same-origin pairing request.

    Pairing is intentionally CSRF-disabled because it consumes JSON, so this
    boundary requires a custom header and an Origin/Referer match. A hostile
    cross-site form cannot manufacture that combination.
    """
    if request.httprequest.headers.get("X-FleetOne-Mobile") != "pairing":
        raise AccessError(_("FleetOne Mobile pairing header is required."))
    host = request.httprequest.host_url.rstrip("/")
    origin = (request.httprequest.headers.get("Origin") or "").rstrip("/")
    referer = (request.httprequest.headers.get("Referer") or "").rstrip("/")
    if origin:
        if origin != host:
            raise AccessError(_("Cross-origin Mobile pairing is not allowed."))
    elif not referer.startswith(host + "/") and referer != host:
        raise AccessError(_("Mobile pairing requires a same-origin browser request."))
    return True


def _error_response(exc):
    if isinstance(exc, AccessError):
        return _response({"ok": False, "error": str(exc)}, 403)
    if isinstance(exc, (UserError, ValidationError)):
        return _response({"ok": False, "error": str(exc)}, 400)
    _logger.exception("Unexpected FleetOne Mobile API failure")
    return _response({"ok": False, "error": _("Unexpected Mobile service error.")}, 500)


def mobile_endpoint(function):
    def wrapped(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except Exception as exc:  # HTTP boundary: normalize without leaking traceback details.
            return _error_response(exc)
    wrapped.__name__ = function.__name__
    wrapped.__doc__ = function.__doc__
    return wrapped


class FleetOneMobileAPI(http.Controller):

    @http.route("/fleetone/mobile/pair", type="http", auth="user", methods=["POST"], csrf=False)
    @mobile_endpoint
    def pair(self, **kwargs):
        _same_origin_guard()
        require_mobile_user(request.env)
        payload = _json_payload()
        code = (payload.get("pairing_code") or "").strip().upper()
        device_uuid = (payload.get("device_uuid") or "").strip()
        if not code:
            raise ValidationError(_("Pairing code is required."))
        if not device_uuid:
            raise ValidationError(_("Device UUID is required."))
        Device = request.env["fleetone.mobile.device"]
        devices = Device.search([
            ("user_id", "=", request.env.user.id),
            ("state", "=", "pairing"),
            ("pairing_expires_at", ">", fields.Datetime.now()),
        ])
        matched = False
        for device in devices:
            try:
                device._consume_pairing_code(
                    code,
                    request.env.user,
                    device_uuid=device_uuid,
                    ip=_client_ip(),
                    user_agent=_user_agent(),
                )
                matched = device
                break
            except AccessError:
                continue
        if not matched:
            raise AccessError(_("Pairing code is invalid or expired."))
        tokens = request.env["fleetone.mobile.session"]._issue_for_device(
            matched, ip=_client_ip(), user_agent=_user_agent()
        )
        return _response({"ok": True, "device": matched._prepare_mobile_identity_payload(), **tokens})

    @http.route("/fleetone/mobile/refresh", type="http", auth="none", methods=["POST"], csrf=False)
    @mobile_endpoint
    def refresh(self, **kwargs):
        payload = _json_payload()
        session_id = int(payload.get("session_id") or 0)
        raw_refresh = payload.get("refresh_token") or ""
        session = request.env["fleetone.mobile.session"].sudo().browse(session_id).exists()
        if not session:
            raise AccessError(_("Mobile Session was not found."))
        tokens = session._rotate_refresh_token(raw_refresh, ip=_client_ip(), user_agent=_user_agent())
        return _response({"ok": True, **tokens})

    @http.route("/fleetone/mobile/bootstrap", type="http", auth="none", methods=["GET"], csrf=False)
    @mobile_endpoint
    def bootstrap(self, **kwargs):
        session = _session()
        user_env = request.env["res.users"].with_user(session.user_id).with_company(session.company_id).env
        data = {
            "ok": True,
            "user": {"id": session.user_id.id, "name": session.user_id.display_name},
            "company": {"id": session.company_id.id, "name": session.company_id.display_name},
            "device": session.device_id._prepare_mobile_identity_payload(),
            "tracker": session.device_id.tracker_unit_id._prepare_mobile_bridge_payload() if session.device_id.tracker_unit_id else False,
            "assignments": [], "trips": [], "workshop": [], "alerts": [],
        }
        # Each section is optional: Mobile access itself never grants a domain role.
        try:
            records = user_env["fleetone.assignment"].search([("state", "in", ("approved", "active", "on_hold"))], limit=50)
        except AccessError:
            records = user_env["fleetone.assignment"]
        for record in records:
            data["assignments"].append({"id": record.id, "name": record.display_name, "state": record.state})

        try:
            records = user_env["fleetone.trip"].search([("state", "not in", ("completed", "cancelled"))], limit=50)
        except AccessError:
            records = user_env["fleetone.trip"]
        for record in records:
            data["trips"].append({"id": record.id, "name": record.display_name, "state": record.state})

        try:
            records = user_env["fleetone.workshop.assignment"].search([("state", "not in", ("done", "cancelled"))], limit=50)
        except AccessError:
            records = user_env["fleetone.workshop.assignment"]
        for record in records:
            data["workshop"].append({"id": record.id, "name": record.display_name, "state": record.state})

        try:
            records = user_env["fleetone.alert.event"].search([("state", "in", ("open", "acknowledged"))], limit=50)
        except AccessError:
            records = user_env["fleetone.alert.event"]
        for record in records:
            data["alerts"].append({
                "id": record.id, "name": record.display_name, "state": record.state,
                "severity": record.severity, "title": record.title,
            })
        return _response(data)

    @http.route("/fleetone/mobile/sync", type="http", auth="none", methods=["POST"], csrf=False)
    @mobile_endpoint
    def sync(self, **kwargs):
        session = _session()
        payload = _json_payload()
        items = payload.get("items") or []
        if not isinstance(items, list) or len(items) > 100:
            raise ValidationError(_("Sync items must be a list with at most 100 operations."))
        results = []
        for incoming in items:
            if not isinstance(incoming, dict):
                raise ValidationError(_("Every Sync item must be a JSON object."))
            item = request.env["fleetone.mobile.sync"]._enqueue(session, incoming)
            if item.state in ("queued", "retry"):
                item._process_one()
            results.append({
                "id": item.id,
                "idempotency_key": item.idempotency_key,
                "operation": item.operation,
                "state": item.state,
                "result_model": item.result_model,
                "result_res_id": item.result_res_id,
                "result_reference": item.result_reference,
                "error": item.error_message if item.state == "dead_letter" else False,
            })
        return _response({"ok": True, "items": results})

    @http.route("/fleetone/mobile/inbox", type="http", auth="none", methods=["GET"], csrf=False)
    @mobile_endpoint
    def inbox(self, **kwargs):
        session = _session()
        Push = request.env["fleetone.mobile.push"].sudo()
        messages = Push.search([
            ("user_id", "=", session.user_id.id),
            ("company_id", "=", session.company_id.id),
            "|", ("device_id", "=", False), ("device_id", "=", session.device_id.id),
            ("state", "!=", "cancelled"),
        ], order="created_at desc,id desc", limit=100)
        messages.filtered(lambda m: m.state == "queued")._mark_delivered()
        return _response({"ok": True, "messages": [{
            "id": m.id, "title": m.title, "body": m.body, "category": m.category,
            "state": m.state, "created_at": fields.Datetime.to_string(m.created_at),
            "source_model": m.source_model, "source_res_id": m.source_res_id,
        } for m in messages]})

    @http.route("/fleetone/mobile/inbox/read", type="http", auth="none", methods=["POST"], csrf=False)
    @mobile_endpoint
    def inbox_read(self, **kwargs):
        session = _session()
        payload = _json_payload()
        message = request.env["fleetone.mobile.push"].sudo().browse(int(payload.get("message_id") or 0)).exists()
        if not message or message.user_id != session.user_id or message.company_id != session.company_id:
            raise AccessError(_("Mobile Inbox message is not available to this Session."))
        if message.device_id and message.device_id != session.device_id:
            raise AccessError(_("Mobile Inbox message belongs to another Device."))
        message._mark_read()
        return _response({"ok": True, "state": message.state})

    @http.route("/fleetone/mobile/gps", type="http", auth="none", methods=["POST"], csrf=False)
    @mobile_endpoint
    def gps(self, **kwargs):
        session = _session()
        payload = _json_payload()
        if payload.get("latitude") is None or payload.get("longitude") is None:
            raise ValidationError(_("GPS latitude and longitude are required."))
        device = session.device_id
        gps = request.env["fleetone.mobile.gps"].sudo().with_context(**internal_context()).create({
            "name": request.env["ir.sequence"].next_by_code("fleetone.mobile.gps") or "MOBILE-GPS",
            "company_id": session.company_id.id,
            "user_id": session.user_id.id,
            "device_id": device.id,
            "vehicle_id": device.vehicle_id.id if device.vehicle_id else False,
            "driver_id": device.driver_id.id if device.driver_id else False,
            "tracker_unit_id": device.tracker_unit_id.id if device.tracker_unit_id else False,
            "recorded_at": payload.get("recorded_at") or fields.Datetime.now(),
            "latitude": float(payload["latitude"]),
            "longitude": float(payload["longitude"]),
            "accuracy_m": float(payload.get("accuracy_m") or 0.0),
            "speed_kph": float(payload.get("speed_kph") or 0.0),
            "heading_deg": float(payload.get("heading_deg") or 0.0),
            "battery_percent": float(payload.get("battery_percent") or 0.0),
            "heartbeat": bool(payload.get("heartbeat", False)),
            "note": (payload.get("note") or "")[:255],
        })
        return _response({"ok": True, "gps_id": gps.id})

    @http.route("/fleetone/mobile/media", type="http", auth="none", methods=["POST"], csrf=False)
    @mobile_endpoint
    def media(self, **kwargs):
        session = _session()
        payload = _json_payload()
        encoded = payload.get("content_base64") or ""
        try:
            content = base64.b64decode(encoded, validate=True)
        except Exception as exc:
            raise ValidationError(_("Media content_base64 is invalid.")) from exc
        max_mb = int(request.env["ir.config_parameter"].sudo().get_param("fleetone_mobile.media_max_mb", "12"))
        if not content or len(content) > max_mb * 1024 * 1024:
            raise ValidationError(_("Mobile media must be non-empty and within the configured size limit."))

        source_model = payload.get("source_model") or False
        source_res_id = int(payload.get("source_res_id") or 0)
        source_reference = False
        if source_model:
            if source_model not in MEDIA_SOURCE_MODELS or not source_res_id:
                raise ValidationError(_("Unsupported Mobile media source."))
            user_model = request.env[source_model].with_user(session.user_id).with_company(session.company_id)
            source = user_model.browse(source_res_id).exists()
            if not source:
                raise UserError(_("Mobile media source no longer exists."))
            source.check_access("write")
            if "company_id" in source._fields and source.company_id and source.company_id != session.company_id:
                raise AccessError(_("Mobile media source belongs to another company."))
            source_reference = source.display_name

        filename = (payload.get("filename") or "mobile-evidence.bin")[:255]
        attachment = request.env["ir.attachment"].sudo().create({
            "name": filename,
            "datas": base64.b64encode(content),
            "mimetype": payload.get("mime_type") or "application/octet-stream",
        })
        media = request.env["fleetone.mobile.media"].sudo().with_context(**internal_context()).create({
            "name": request.env["ir.sequence"].next_by_code("fleetone.mobile.media") or "MOBILE-MEDIA",
            "company_id": session.company_id.id,
            "user_id": session.user_id.id,
            "device_id": session.device_id.id,
            "attachment_id": attachment.id,
            "media_type": payload.get("media_type") if payload.get("media_type") in ("photo", "document", "receipt", "evidence") else "evidence",
            "checksum": hashlib.sha256(content).hexdigest(),
            "mime_type": attachment.mimetype,
            "file_size": len(content),
            "captured_at": payload.get("captured_at") or fields.Datetime.now(),
            "latitude": float(payload.get("latitude") or 0.0),
            "longitude": float(payload.get("longitude") or 0.0),
            "source_model": source_model,
            "source_res_id": source_res_id,
            "source_reference": source_reference,
            "note": payload.get("note"),
        })
        attachment.sudo().write({"res_model": media._name, "res_id": media.id})
        return _response({"ok": True, "media_id": media.id, "checksum": media.checksum})


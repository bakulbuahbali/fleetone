# -*- coding: utf-8 -*-
"""Bounded standard-library HTTP transport for outbound Integration events.

Redirect following is deliberately disabled.  A configured endpoint is allowed to call
only its exact reviewed host; a 3xx response becomes ordinary failure evidence instead
of silently following the request to a different host.
"""

import socket
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

from odoo import _
from odoo.exceptions import ValidationError

from .auth_signature import sign_hmac
from ..models.common import config_bool


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def validate_endpoint(url, expected_host, allow_http=False):
    parsed = urlparse(url or "")
    allowed_schemes = {"https", "http"} if allow_http else {"https"}
    if parsed.scheme not in allowed_schemes:
        message = _("Integration endpoint must use HTTP or HTTPS.") if allow_http else _("Integration endpoint must use HTTPS.")
        raise ValidationError(message)
    if not parsed.hostname:
        raise ValidationError(_("Integration endpoint must include a host name."))
    if not expected_host:
        raise ValidationError(_("Outbound Integration Channels require an exact Allowed Host."))
    if parsed.hostname.lower() != expected_host.lower():
        raise ValidationError(_("Endpoint host does not match the Channel Allowed Host."))
    if parsed.username or parsed.password:
        raise ValidationError(_("Credentials must not be embedded in the Integration endpoint URL."))
    return parsed


def send_json(channel, payload_text):
    allow_http = config_bool(
        channel.env["ir.config_parameter"].sudo().get_param(
            "fleetone_integration.allow_insecure_http", "False"
        ),
        default=False,
    )
    validate_endpoint(channel.endpoint_url, channel.allowed_host, allow_http=allow_http)

    body = (payload_text or "{}").encode("utf-8")
    headers = {"Content-Type": "application/json", "User-Agent": "FleetOne-Integration/19"}
    if channel.auth_type == "api_key":
        headers[channel.api_key_header or "X-API-Key"] = channel.credential_secret or ""
    elif channel.auth_type == "hmac_sha256":
        timestamp = str(int(time.time()))
        headers["X-FleetOne-Timestamp"] = timestamp
        headers["X-FleetOne-Signature"] = sign_hmac(channel.credential_secret or "", timestamp, body)

    request = Request(channel.endpoint_url, data=body, headers=headers, method="POST")
    opener = build_opener(_NoRedirectHandler())
    started = time.monotonic()
    try:
        with opener.open(request, timeout=max(1, min(channel.timeout_seconds, 120))) as response:
            # Defense in depth. Redirects are disabled, but still reject host drift if a
            # transport implementation ever supplies a different final URL.
            final_host = urlparse(response.geturl() or channel.endpoint_url).hostname
            if not final_host or final_host.lower() != channel.allowed_host.lower():
                raise ValidationError(_("Outbound response host drift was rejected."))
            raw = response.read(1024 * 1024)
            return {
                "status": int(response.status),
                "body": raw.decode("utf-8", errors="replace"),
                "latency_ms": int((time.monotonic() - started) * 1000),
            }
    except HTTPError as exc:
        raw = exc.read(1024 * 1024) if hasattr(exc, "read") else b""
        return {
            "status": int(exc.code),
            "body": raw.decode("utf-8", errors="replace"),
            "latency_ms": int((time.monotonic() - started) * 1000),
        }
    except (URLError, socket.timeout, TimeoutError) as exc:
        raise ValidationError(_("Outbound Integration connection failed: %s") % exc) from exc

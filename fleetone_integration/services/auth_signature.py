# -*- coding: utf-8 -*-
"""HMAC/API-key verification shared by inbound and outbound transports."""

import hashlib
import hmac
import time

from odoo import _
from odoo.exceptions import AccessError, ValidationError


def _as_bytes(value):
    if isinstance(value, bytes):
        return value
    return str(value or "").encode("utf-8")


def sign_hmac(secret, timestamp, body):
    message = _as_bytes(f"{timestamp}.") + _as_bytes(body)
    return hmac.new(_as_bytes(secret), message, hashlib.sha256).hexdigest()


def verify_api_key(expected, supplied):
    if not expected or not supplied:
        raise AccessError(_("Missing Integration API key."))
    if not hmac.compare_digest(str(expected), str(supplied)):
        raise AccessError(_("Invalid Integration API key."))
    return True


def verify_hmac(secret, supplied_signature, timestamp, body, max_skew_seconds=300):
    if not secret or not supplied_signature or not timestamp:
        raise AccessError(_("Missing Integration HMAC credentials."))
    try:
        timestamp_int = int(timestamp)
    except (TypeError, ValueError) as exc:
        raise ValidationError(_("Invalid Integration HMAC timestamp.")) from exc
    if abs(int(time.time()) - timestamp_int) > int(max_skew_seconds):
        raise AccessError(_("Integration HMAC timestamp is outside the allowed clock skew."))
    expected = sign_hmac(secret, timestamp_int, body)
    if not hmac.compare_digest(expected, str(supplied_signature)):
        raise AccessError(_("Invalid Integration HMAC signature."))
    return True

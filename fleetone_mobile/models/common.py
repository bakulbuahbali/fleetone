
# -*- coding: utf-8 -*-
"""Small explicit helpers for FleetOne Mobile security and evidence boundaries."""

import base64
import hashlib
import hmac
import json
import secrets
import time
from datetime import timedelta

from odoo import _
from odoo.exceptions import AccessError, ValidationError

_MOBILE_INTERNAL_TOKEN = object()
_INTERNAL_CONTEXT_KEY = "_fleetone_mobile_internal_token"


def internal_context():
    """Return a process-local context marker that cannot be forged over RPC."""
    return {_INTERNAL_CONTEXT_KEY: _MOBILE_INTERNAL_TOKEN}


def is_internal_mobile_operation(env):
    return env.context.get(_INTERNAL_CONTEXT_KEY) is _MOBILE_INTERNAL_TOKEN


def require_mobile_user(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_mobile.group_fleetone_mobile_user"):
        raise AccessError(_("You need the FleetOne Mobile User role."))
    return True


def require_mobile_supervisor(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_mobile.group_fleetone_mobile_supervisor"):
        raise AccessError(_("You need the FleetOne Mobile Supervisor role."))
    return True


def require_mobile_manager(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_mobile.group_fleetone_mobile_manager"):
        raise AccessError(_("You need the FleetOne Mobile Manager role."))
    return True


def source_action(model_name, record_id, title):
    """Open a source record without sudo; source ACL/rules remain authoritative."""
    if not model_name or not record_id:
        return False
    return {
        "type": "ir.actions.act_window",
        "name": title,
        "res_model": model_name,
        "res_id": record_id,
        "view_mode": "form",
        "target": "current",
    }


def json_dumps(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def json_loads(value):
    if not value:
        return {}
    try:
        result = json.loads(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(_("Invalid JSON payload: %s") % exc) from exc
    if not isinstance(result, dict):
        raise ValidationError(_("Mobile JSON payload must be an object."))
    return result


def digest_secret(value):
    if not value:
        return False
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def secure_code(length=8):
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def random_token(size=32):
    return secrets.token_urlsafe(size)


def _b64url(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data):
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode((data + padding).encode("ascii"))


def get_token_secret(env):
    """Return the database-local signing secret, generating it once when absent."""
    params = env["ir.config_parameter"].sudo()
    secret = params.get_param("fleetone_mobile.token_secret")
    if not secret:
        secret = random_token(48)
        params.set_param("fleetone_mobile.token_secret", secret)
    return secret


def issue_signed_token(env, payload, ttl_seconds):
    now = int(time.time())
    body = dict(payload)
    body.update({"iat": now, "exp": now + int(ttl_seconds)})
    header = {"alg": "HS256", "typ": "FLEETONE-MOBILE"}
    encoded_header = _b64url(json_dumps(header).encode("utf-8"))
    encoded_body = _b64url(json_dumps(body).encode("utf-8"))
    signing_input = f"{encoded_header}.{encoded_body}".encode("ascii")
    signature = hmac.new(get_token_secret(env).encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{encoded_header}.{encoded_body}.{_b64url(signature)}", body


def verify_signed_token(env, token, expected_type=None):
    try:
        header_part, payload_part, signature_part = token.split(".", 2)
        signing_input = f"{header_part}.{payload_part}".encode("ascii")
        expected = hmac.new(get_token_secret(env).encode("utf-8"), signing_input, hashlib.sha256).digest()
        supplied = _b64url_decode(signature_part)
        if not hmac.compare_digest(expected, supplied):
            raise ValidationError(_("Invalid Mobile token signature."))
        header = json.loads(_b64url_decode(header_part).decode("utf-8"))
        if header.get("alg") != "HS256" or header.get("typ") != "FLEETONE-MOBILE":
            raise ValidationError(_("Unsupported Mobile token header."))
        payload = json.loads(_b64url_decode(payload_part).decode("utf-8"))
        if not isinstance(payload, dict):
            raise ValidationError(_("Malformed Mobile token payload."))
    except ValidationError:
        raise
    except Exception as exc:
        raise ValidationError(_("Malformed Mobile token.")) from exc
    if int(payload.get("exp") or 0) <= int(time.time()):
        raise ValidationError(_("Mobile token has expired."))
    if expected_type and payload.get("typ") != expected_type:
        raise ValidationError(_("Unexpected Mobile token type."))
    return payload


def expiry_datetime(seconds):
    from odoo import fields
    return fields.Datetime.now() + timedelta(seconds=int(seconds))


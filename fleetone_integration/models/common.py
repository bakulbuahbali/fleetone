# -*- coding: utf-8 -*-
"""Explicit authorization, evidence, JSON, and redaction helpers for Integration."""

import json

from odoo import _
from odoo.exceptions import AccessError, ValidationError

_INTEGRATION_INTERNAL_TOKEN = object()
_INTERNAL_CONTEXT_KEY = "_fleetone_integration_internal_token"

# Payload/header names that should never become long-lived Integration evidence.
_SECRET_KEYS = {
    "authorization", "api_key", "apikey", "access_token", "refresh_token", "token",
    "password", "passwd", "secret", "client_secret", "credential", "signature",
    "x-api-key", "x-fleetone-signature",
}


def internal_context():
    return {_INTERNAL_CONTEXT_KEY: _INTEGRATION_INTERNAL_TOKEN}


def is_internal_operation(env):
    return env.context.get(_INTERNAL_CONTEXT_KEY) is _INTEGRATION_INTERNAL_TOKEN


def _has(env, xmlid):
    return env.is_superuser() or env.user.has_group(xmlid)


def require_viewer(env):
    if not _has(env, "fleetone_integration.group_fleetone_integration_viewer"):
        raise AccessError(_("FleetOne Integration Viewer access is required."))
    return True


def require_operator(env):
    if not _has(env, "fleetone_integration.group_fleetone_integration_operator"):
        raise AccessError(_("FleetOne Integration Operator access is required."))
    return True


def require_manager(env):
    if not _has(env, "fleetone_integration.group_fleetone_integration_manager"):
        raise AccessError(_("FleetOne Integration Manager access is required."))
    return True


def require_admin(env):
    if not _has(env, "fleetone_integration.group_fleetone_integration_admin"):
        raise AccessError(_("FleetOne Integration Administrator access is required."))
    return True


def ensure_company_access(env, company):
    if company not in env.user.company_ids and not env.is_superuser():
        raise AccessError(_("You do not have access to this Integration company."))
    return company


def config_bool(value, default=False):
    """Parse an ir.config_parameter value without Python truthiness surprises."""
    if value in (None, False, ""):
        return bool(default)
    return str(value).strip().lower() in {"1", "true", "yes", "y", "on"}


def safe_json_dumps(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def safe_json_loads(value):
    if isinstance(value, dict):
        return value
    if value in (None, False, ""):
        return {}
    try:
        result = json.loads(value)
    except Exception as exc:
        raise ValidationError(_("The payload is not valid JSON: %s") % exc) from exc
    if not isinstance(result, dict):
        raise ValidationError(_("Integration payload must be a JSON object."))
    return result


def redact_payload(value):
    """Recursively redact common credential keys before payload evidence is stored."""
    if isinstance(value, dict):
        clean = {}
        for key, item in value.items():
            key_text = str(key)
            if key_text.strip().lower() in _SECRET_KEYS:
                clean[key_text] = "***REDACTED***"
            else:
                clean[key_text] = redact_payload(item)
        return clean
    if isinstance(value, list):
        return [redact_payload(item) for item in value]
    return value


def redact_headers(headers, api_key_header=False):
    hidden = set(_SECRET_KEYS)
    if api_key_header:
        hidden.add(str(api_key_header).strip().lower())
    return {
        str(key): ("***REDACTED***" if str(key).strip().lower() in hidden else value)
        for key, value in (headers or {}).items()
    }


def source_action(model_name, record_id, title):
    """Normal non-sudo drill-down; Integration visibility never grants source rights."""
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

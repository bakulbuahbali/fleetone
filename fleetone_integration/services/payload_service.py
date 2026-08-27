# -*- coding: utf-8 -*-
"""Payload transformation with fixed, reviewable transforms only."""

from datetime import datetime

from odoo import _
from odoo.exceptions import ValidationError

from .adapter_registry import INBOUND_TARGETS, OUTBOUND_ADAPTERS


def transform_value(value, transform):
    if transform in (False, None, "none"):
        return value
    if transform == "strip":
        return str(value or "").strip()
    if transform == "upper":
        return str(value or "").strip().upper()
    if transform == "lower":
        return str(value or "").strip().lower()
    if transform == "float":
        return float(value) if value not in (None, "") else 0.0
    if transform == "int":
        return int(float(value)) if value not in (None, "") else 0
    if transform == "bool":
        if isinstance(value, bool):
            return value
        return str(value or "").strip().lower() in {"1", "true", "yes", "y", "on"}
    if transform == "iso_datetime":
        if not value:
            return False
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return parsed.replace(tzinfo=None) if parsed.tzinfo else parsed
    raise ValidationError(_("Unsupported fixed Integration transform: %s") % transform)


def apply_inbound_mapping(mapping, payload):
    if not mapping:
        return dict(payload)
    allowed = INBOUND_TARGETS.get(mapping.adapter_type, set())
    result = {}
    for line in mapping.line_ids.sorted("sequence"):
        if line.target_key not in allowed:
            raise ValidationError(_("Mapping target '%s' is not allowed for this adapter.") % line.target_key)
        raw = payload.get(line.external_key)
        if raw in (None, "") and line.default_value not in (None, False, ""):
            raw = line.default_value
        if line.required and raw in (None, ""):
            raise ValidationError(_("Required external field '%s' is missing.") % line.external_key)
        result[line.target_key] = transform_value(raw, line.transform)
    return result


def apply_outbound_mapping(mapping, payload):
    if not mapping:
        return dict(payload)
    adapter = OUTBOUND_ADAPTERS.get(mapping.adapter_type)
    if not adapter:
        raise ValidationError(_("Unknown outbound Integration adapter."))
    allowed = set(adapter[1])
    result = {}
    for line in mapping.line_ids.sorted("sequence"):
        if line.target_key not in allowed:
            raise ValidationError(_("Outbound source key '%s' is not allowed for this adapter.") % line.target_key)
        raw = payload.get(line.target_key)
        if raw in (None, "") and line.default_value not in (None, False, ""):
            raw = line.default_value
        if line.required and raw in (None, ""):
            raise ValidationError(_("Required outbound source key '%s' is missing.") % line.target_key)
        result[line.external_key] = transform_value(raw, line.transform)
    return result

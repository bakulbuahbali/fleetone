# -*- coding: utf-8 -*-
"""Small security helpers for the supplemental Maintenance Recall layer."""

from odoo import _
from odoo.exceptions import AccessError

_MAINTENANCE_RECALL_INTERNAL_TOKEN = object()
_CTX_KEY = "_fleetone_maintenance_recall_internal_token"


def internal_context():
    """Return a non-serializable context marker for server-internal evidence creation."""
    return {_CTX_KEY: _MAINTENANCE_RECALL_INTERNAL_TOKEN}


def is_internal(env):
    return env.context.get(_CTX_KEY) is _MAINTENANCE_RECALL_INTERNAL_TOKEN


def require_recall_viewer(env):
    if env.is_superuser() or env.user.has_group("fleetone_recall.group_fleetone_recall_viewer"):
        return True
    raise AccessError(_("Recall Viewer access is required."))


def require_recall_user(env):
    if env.is_superuser() or env.user.has_group("fleetone_recall.group_fleetone_recall_user"):
        return True
    raise AccessError(_("Recall User access is required."))


def source_action(model, domain, title, view_mode="list,form"):
    return {
        "type": "ir.actions.act_window",
        "name": title,
        "res_model": model,
        "view_mode": view_mode,
        "domain": domain,
        "target": "current",
    }

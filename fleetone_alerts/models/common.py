# -*- coding: utf-8 -*-
"""Small, explicit authorization and internal-operation helpers for Alerts."""

from odoo import _
from odoo.exceptions import AccessError

_ALERTS_INTERNAL_TOKEN = object()
_INTERNAL_CONTEXT_KEY = "_fleetone_alerts_internal_token"


def internal_context():
    return {_INTERNAL_CONTEXT_KEY: _ALERTS_INTERNAL_TOKEN}


def is_internal_alert_operation(env):
    return env.context.get(_INTERNAL_CONTEXT_KEY) is _ALERTS_INTERNAL_TOKEN


def require_alert_viewer(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_alerts.group_fleetone_alerts_viewer"):
        raise AccessError(_("You need the Alerts Viewer role to access FleetOne Alerts."))
    return True


def require_alert_operator(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_alerts.group_fleetone_alerts_operator"):
        raise AccessError(_("You need the Alerts Operator role to perform this operation."))
    return True


def require_alert_manager(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_alerts.group_fleetone_alerts_manager"):
        raise AccessError(_("You need the Alerts Manager role to perform this operation."))
    return True


def source_action(model_name, record_id, title):
    """Return a normal, non-sudo source form action.

    Opening the source record is intentionally subject to the current user's
    source-model ACLs and record rules. Alert visibility never grants access to
    another business domain.
    """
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


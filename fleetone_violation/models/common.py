# -*- coding: utf-8 -*-
"""Small, explicit authorization and internal-evidence helpers for Violations."""

from odoo import _
from odoo.exceptions import AccessError


_VIOLATION_INTERNAL_TOKEN = object()
_INTERNAL_CONTEXT_KEY = "_fleetone_violation_internal_token"


def internal_context():
    """Return a non-serializable capability used only inside this addon."""
    return {_INTERNAL_CONTEXT_KEY: _VIOLATION_INTERNAL_TOKEN}


def is_internal_violation_operation(env):
    return env.context.get(_INTERNAL_CONTEXT_KEY) is _VIOLATION_INTERNAL_TOKEN


def _require_group(env, xmlid, message):
    if env.is_superuser():
        return True
    if not env.user.has_group(xmlid):
        raise AccessError(_(message))
    return True


def require_violation_viewer(env):
    return _require_group(
        env,
        "fleetone_violation.group_fleetone_violation_viewer",
        "You need the Violation Viewer role to access FleetOne Violations.",
    )


def require_violation_user(env):
    return _require_group(
        env,
        "fleetone_violation.group_fleetone_violation_user",
        "You need the Violation User role to perform this operation.",
    )


def require_violation_officer(env):
    return _require_group(
        env,
        "fleetone_violation.group_fleetone_violation_officer",
        "You need the Violation Officer role to perform this operation.",
    )


def require_violation_manager(env):
    return _require_group(
        env,
        "fleetone_violation.group_fleetone_violation_manager",
        "You need the Violation Manager role to perform this operation.",
    )

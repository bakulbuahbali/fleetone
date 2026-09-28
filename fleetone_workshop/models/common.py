# -*- coding: utf-8 -*-
"""Small shared Workshop security/ownership helpers.

UI visibility is never a security boundary.  Business methods call these helpers
before mutating workshop evidence or scheduling state.
"""

from odoo import _
from odoo.exceptions import AccessError

_WORKSHOP_INTERNAL_TOKEN = object()


def _has_group(env, xmlid):
    """Return True for the Odoo superuser or an explicit Workshop role.

    Odoo loads module XML data in a privileged/superuser environment.  A raw
    ``has_group`` check can still return False for that technical superuser,
    which would incorrectly block trusted module seed data such as the default
    Workshop QA checklist.  ``env.su`` cannot be forged through RPC context;
    it is a server-side environment property, so ordinary users must still
    hold the required Workshop group.
    """
    return bool(env.su or env.user.has_group(xmlid))


def require_workshop_viewer(env):
    if not _has_group(env, "fleetone_workshop.group_fleetone_workshop_viewer"):
        raise AccessError(_("FleetOne Workshop access is required."))


def require_workshop_technician(env):
    if not _has_group(env, "fleetone_workshop.group_fleetone_workshop_technician"):
        raise AccessError(_("FleetOne Workshop Technician access is required."))


def require_workshop_planner(env):
    if not _has_group(env, "fleetone_workshop.group_fleetone_workshop_planner"):
        raise AccessError(_("FleetOne Workshop Planner access is required."))


def require_workshop_supervisor(env):
    if not _has_group(env, "fleetone_workshop.group_fleetone_workshop_supervisor"):
        raise AccessError(_("FleetOne Workshop Supervisor access is required."))


def require_workshop_manager(env):
    if not _has_group(env, "fleetone_workshop.group_fleetone_workshop_manager"):
        raise AccessError(_("FleetOne Workshop Manager access is required."))


def current_mechanic(env):
    """Resolve the current internal user to the canonical FleetOne mechanic."""
    employee = getattr(env.user, "employee_id", False)
    if not employee:
        return env["fleetone.driver"]
    return env["fleetone.driver"].search([
        ("employee_id", "=", employee.id),
        ("company_id", "=", env.company.id),
        ("active", "=", True),
        ("is_mechanic", "=", True),
    ], limit=1)


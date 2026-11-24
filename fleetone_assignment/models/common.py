
# -*- coding: utf-8 -*-
"""Small authorization and internal-operation helpers for Assignment."""

from odoo import _
from odoo.exceptions import AccessError


_ASSIGNMENT_INTERNAL_TOKEN = object()
_INTERNAL_CONTEXT_KEY = "_fleetone_assignment_internal_token"


def is_internal_assignment_operation(env):
    return env.context.get(_INTERNAL_CONTEXT_KEY) is _ASSIGNMENT_INTERNAL_TOKEN


def internal_context():
    return {_INTERNAL_CONTEXT_KEY: _ASSIGNMENT_INTERNAL_TOKEN}


def require_assignment_viewer(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_assignment.group_fleetone_assignment_viewer"):
        raise AccessError(_("You need the Assignment Viewer role to access FleetOne Assignments."))
    return True


def require_assignment_user(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_assignment.group_fleetone_assignment_user"):
        raise AccessError(_("You need the Assignment User role to perform this operation."))
    return True


def require_assignment_manager(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_assignment.group_fleetone_assignment_manager"):
        raise AccessError(_("You need the Assignment Manager role to perform this operation."))
    return True


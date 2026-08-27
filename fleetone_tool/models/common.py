# -*- coding: utf-8 -*-
"""Small authorization and internal-operation helpers for FleetOne Tool.

The module intentionally keeps authorization explicit. UI visibility is never
accepted as permission and lifecycle mutations are routed through named methods.
"""
from odoo import _
from odoo.exceptions import AccessError

_TOOL_ASSIGNMENT_INTERNAL_TOKEN = object()
_INTERNAL_CONTEXT_KEY = "_fleetone_tool_assignment_internal_token"


def internal_context():
    return {_INTERNAL_CONTEXT_KEY: _TOOL_ASSIGNMENT_INTERNAL_TOKEN}


def is_internal_tool_assignment_operation(env):
    return env.context.get(_INTERNAL_CONTEXT_KEY) is _TOOL_ASSIGNMENT_INTERNAL_TOKEN


def require_tool_viewer(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_tool.group_fleetone_tool_viewer"):
        raise AccessError(_("FleetOne Tool Viewer access is required."))
    return True


def require_tool_user(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_tool.group_fleetone_tool_user"):
        raise AccessError(_("FleetOne Tool User access is required."))
    return True


def require_tool_manager(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_tool.group_fleetone_tool_manager"):
        raise AccessError(_("FleetOne Tool Manager access is required."))
    return True

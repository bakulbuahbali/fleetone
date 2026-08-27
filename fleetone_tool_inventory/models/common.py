# -*- coding: utf-8 -*-
"""Small, explicit authorization helpers for Tool Inventory."""
from odoo import _
from odoo.exceptions import AccessError

_TOOL_INTERNAL_TOKEN = object()
_TOOL_INTERNAL_CONTEXT = "_fleetone_tool_inventory_internal_token"


def internal_context():
    return {_TOOL_INTERNAL_CONTEXT: _TOOL_INTERNAL_TOKEN}


def is_internal_tool_operation(env):
    return env.context.get(_TOOL_INTERNAL_CONTEXT) is _TOOL_INTERNAL_TOKEN


def require_tool_viewer(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_tool_inventory.group_tool_inventory_viewer"):
        raise AccessError(_("Tool Inventory Viewer access is required."))
    return True


def require_tool_user(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_tool_inventory.group_tool_inventory_user"):
        raise AccessError(_("Tool Inventory User access is required."))
    return True


def require_tool_manager(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_tool_inventory.group_tool_inventory_manager"):
        raise AccessError(_("Tool Inventory Manager access is required."))
    return True

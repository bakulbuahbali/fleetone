# -*- coding: utf-8 -*-
"""Small shared security helpers for FleetOne Maintenance History."""

from odoo import _
from odoo.exceptions import AccessError


_MH_INTERNAL_TOKEN = "fleetone-maintenance-history-owner-v1"


def require_mh_manager(env):
    """Fail closed for rebuild/configuration operations."""
    if not env.user.has_group("fleetone_maintenance_history.group_fleetone_mh_manager"):
        raise AccessError(_("Maintenance History Manager access is required."))


def is_internal_write(env):
    return env.context.get("_fleetone_mh_internal_token") == _MH_INTERNAL_TOKEN


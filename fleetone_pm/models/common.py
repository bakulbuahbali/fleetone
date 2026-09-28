# -*- coding: utf-8 -*-
"""Small shared contracts for FleetOne PM.

The object tokens below deliberately cannot be reproduced through JSON/RPC
context values.  They protect internal lifecycle writes and future owner-to-PM
completion handoffs without using a user-spoofable boolean context flag.
"""

from odoo import _
from odoo.exceptions import AccessError


_PM_INTERNAL_TOKEN = object()
_PM_OWNER_TOKEN = object()


def require_pm_viewer(env):
    if not env.user.has_group("fleetone_pm.group_fleetone_pm_viewer"):
        raise AccessError(_("FleetOne PM Viewer access is required."))
    return True


def require_pm_user(env):
    if not env.user.has_group("fleetone_pm.group_fleetone_pm_user"):
        raise AccessError(_("FleetOne PM User access is required."))
    return True


def require_pm_manager(env):
    if not env.user.has_group("fleetone_pm.group_fleetone_pm_manager"):
        raise AccessError(_("FleetOne PM Manager access is required."))
    return True


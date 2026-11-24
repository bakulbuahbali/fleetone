
# -*- coding: utf-8 -*-
"""Small Tickler security helpers and private process capabilities."""

from odoo import SUPERUSER_ID, _
from odoo.exceptions import AccessError

_TICKLER_INTERNAL_TOKEN = object()
_TICKLER_OWNER_TOKEN = object()


def _has_group(env, xmlid):
    return bool(env.su or env.user.id == SUPERUSER_ID or env.user.has_group(xmlid))


def require_tickler_viewer(env):
    if not _has_group(env, "fleetone_tickler.group_fleetone_tickler_viewer"):
        raise AccessError(_("You need the FleetOne Tickler Viewer role for this operation."))


def require_tickler_user(env):
    if not _has_group(env, "fleetone_tickler.group_fleetone_tickler_user"):
        raise AccessError(_("You need the FleetOne Tickler User role for this operation."))


def require_tickler_manager(env):
    if not _has_group(env, "fleetone_tickler.group_fleetone_tickler_manager"):
        raise AccessError(_("You need the FleetOne Tickler Manager role for this operation."))




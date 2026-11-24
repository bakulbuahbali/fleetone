

# -*- coding: utf-8 -*-
from odoo import SUPERUSER_ID, _
from odoo.exceptions import AccessError

_REPAIR_INTERNAL_TOKEN = object()
_REPAIR_EVIDENCE_TOKEN = object()

def _has_group(env, xmlid):
    return bool(env.su or env.user.id == SUPERUSER_ID or env.user.has_group(xmlid))

def require_repair_viewer(env):
    if not _has_group(env, "fleetone_repair.group_fleetone_repair_viewer"):
        raise AccessError(_("FleetOne Repair Viewer access is required."))

def require_repair_user(env):
    if not _has_group(env, "fleetone_repair.group_fleetone_repair_user"):
        raise AccessError(_("FleetOne Repair User access is required."))

def require_repair_manager(env):
    if not _has_group(env, "fleetone_repair.group_fleetone_repair_manager"):
        raise AccessError(_("FleetOne Repair Manager access is required."))



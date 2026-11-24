# -*- coding: utf-8 -*-
"""Small security and internal-operation helpers for FleetOne Recall."""

from odoo import _
from odoo.exceptions import AccessError


_RECALL_INTERNAL_TOKEN = object()


def require_recall_viewer(env):
    if not env.su and not env.user.has_group("fleetone_recall.group_fleetone_recall_viewer"):
        raise AccessError(_("You need the Recall Viewer role to access Recall Management."))


def require_recall_user(env):
    if not env.su and not env.user.has_group("fleetone_recall.group_fleetone_recall_user"):
        raise AccessError(_("You need the Recall User role to perform recall operations."))


def require_recall_manager(env):
    if not env.su and not env.user.has_group("fleetone_recall.group_fleetone_recall_manager"):
        raise AccessError(_("You need the Recall Manager role for this operation."))


def is_internal_recall_operation(env):
    return env.context.get("_fleetone_recall_internal_token") is _RECALL_INTERNAL_TOKEN


# -*- coding: utf-8 -*-
"""Small, explicit authorization helpers for FleetOne Insurance.

The module-private object token is intentionally non-serializable.  It lets
workflow methods change protected lifecycle/evidence fields without turning
context flags sent by RPC/import into authorization.
"""

from odoo import _
from odoo.exceptions import AccessError


_INSURANCE_INTERNAL_TOKEN = object()
_INTERNAL_CONTEXT_KEY = "_fleetone_insurance_internal_token"


def internal_context():
    return {_INTERNAL_CONTEXT_KEY: _INSURANCE_INTERNAL_TOKEN}


def is_internal_insurance_operation(env):
    return env.context.get(_INTERNAL_CONTEXT_KEY) is _INSURANCE_INTERNAL_TOKEN


def require_insurance_viewer(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_insurance.group_fleetone_insurance_viewer"):
        raise AccessError(_("You need the Insurance Viewer role to access FleetOne Insurance."))
    return True


def require_insurance_user(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_insurance.group_fleetone_insurance_user"):
        raise AccessError(_("You need the Insurance User role to perform this operation."))
    return True


def require_insurance_adjuster(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_insurance.group_fleetone_insurance_adjuster"):
        raise AccessError(_("You need the Insurance Claims Adjuster role to perform this operation."))
    return True


def require_insurance_manager(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_insurance.group_fleetone_insurance_manager"):
        raise AccessError(_("You need the Insurance Manager role to perform this operation."))
    return True


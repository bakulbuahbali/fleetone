
# -*- coding: utf-8 -*-
"""Small authorization/internal-operation helpers for FleetOne Contract."""

from odoo import _
from odoo.exceptions import AccessError


_CONTRACT_INTERNAL_TOKEN = object()
_INTERNAL_CONTEXT_KEY = "_fleetone_contract_internal_token"


def internal_context():
    return {_INTERNAL_CONTEXT_KEY: _CONTRACT_INTERNAL_TOKEN}


def is_internal_contract_operation(env):
    return env.context.get(_INTERNAL_CONTEXT_KEY) is _CONTRACT_INTERNAL_TOKEN


def require_contract_viewer(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_contract.group_fleetone_contract_viewer"):
        raise AccessError(_("You need the Contract Viewer role to access FleetOne Contracts."))
    return True


def require_contract_user(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_contract.group_fleetone_contract_user"):
        raise AccessError(_("You need the Contract User role to perform this operation."))
    return True


def require_contract_manager(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_contract.group_fleetone_contract_manager"):
        raise AccessError(_("You need the Contract Manager role to perform this operation."))
    return True


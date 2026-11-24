# -*- coding: utf-8 -*-
"""Shared authorization and internal-mutation helpers for FleetOne Payroll Time."""
from odoo import _
from odoo.exceptions import AccessError

_PAYROLL_INTERNAL_TOKEN = object()


def is_payroll_user(env):
    return env.su or env.user.has_group("fleetone_payroll_time.group_fleetone_payroll_time_user")


def is_payroll_manager(env):
    return env.su or env.user.has_group("fleetone_payroll_time.group_fleetone_payroll_time_manager")


def require_payroll_user(env):
    if not is_payroll_user(env):
        raise AccessError(_("FleetOne Payroll Time User access is required for this operation."))


def require_payroll_manager(env):
    if not is_payroll_manager(env):
        raise AccessError(_("FleetOne Payroll Time Manager access is required for this operation."))


def has_internal_token(env):
    return env.context.get("_fleetone_payroll_internal_token") is _PAYROLL_INTERNAL_TOKEN


def internal(recordset):
    """Return the same recordset with the unforgeable process-local owner token."""
    return recordset.with_context(_fleetone_payroll_internal_token=_PAYROLL_INTERNAL_TOKEN)


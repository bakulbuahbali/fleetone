



# -*- coding: utf-8 -*-
"""Small, explicit authorization and internal-operation helpers for Trip."""

from odoo import _
from odoo.exceptions import AccessError


_TRIP_INTERNAL_TOKEN = object()
_GATE_OPERATION_TOKEN = object()
_INTERNAL_CONTEXT_KEY = "_fleetone_trip_internal_token"


def internal_context():
    return {_INTERNAL_CONTEXT_KEY: _TRIP_INTERNAL_TOKEN}


def is_internal_trip_operation(env):
    return env.context.get(_INTERNAL_CONTEXT_KEY) is _TRIP_INTERNAL_TOKEN


def require_trip_viewer(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_trip.group_fleetone_trip_viewer"):
        raise AccessError(_("You need the Trip Viewer role to access FleetOne Trips."))
    return True


def gate_operation_context():
    return {'_fleetone_gate_operation_token': _GATE_OPERATION_TOKEN}


def require_gate_officer(env):
    if env.is_superuser() or env.user.has_group('fleetone_trip.group_fleetone_trip_user') or env.user.has_group('fleetone_trip.group_fleetone_gate_officer'):
        return True
    raise AccessError(_('You need Trip User or Gate Officer access.'))


def require_trip_user(env):
    if env.context.get('_fleetone_gate_operation_token') is _GATE_OPERATION_TOKEN:
        return require_gate_officer(env)
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_trip.group_fleetone_trip_user"):
        raise AccessError(_("You need the Trip User role to perform this operation."))
    return True


def require_trip_manager(env):
    if env.is_superuser():
        return True
    if not env.user.has_group("fleetone_trip.group_fleetone_trip_manager"):
        raise AccessError(_("You need the Trip Manager role to perform this operation."))
    return True





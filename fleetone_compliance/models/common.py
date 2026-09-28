# -*- coding: utf-8 -*-
"""Small authorization and internal-evidence helpers for FleetOne Compliance.

Backend authorization is authoritative.  UI visibility is only usability.
"""

from odoo import _
from odoo.exceptions import AccessError

_COMPLIANCE_INTERNAL_TOKEN = object()
_INTERNAL_CONTEXT_KEY = "_fleetone_compliance_internal_token"


def internal_context():
    return {_INTERNAL_CONTEXT_KEY: _COMPLIANCE_INTERNAL_TOKEN}


def is_internal_operation(env):
    return env.context.get(_INTERNAL_CONTEXT_KEY) is _COMPLIANCE_INTERNAL_TOKEN


def require_compliance_viewer(env):
    if env.is_superuser() or env.user.has_group("fleetone_compliance.group_fleetone_compliance_viewer"):
        return True
    raise AccessError(_("You need the Compliance Viewer role to access FleetOne Compliance."))


def require_compliance_officer(env):
    if env.is_superuser() or env.user.has_group("fleetone_compliance.group_fleetone_compliance_officer"):
        return True
    raise AccessError(_("You need the Compliance Officer role to perform this operation."))


def require_compliance_auditor(env):
    if env.is_superuser() or env.user.has_group("fleetone_compliance.group_fleetone_compliance_auditor"):
        return True
    raise AccessError(_("You need the Compliance Auditor role to perform this operation."))


def require_compliance_manager(env):
    if env.is_superuser() or env.user.has_group("fleetone_compliance.group_fleetone_compliance_manager"):
        return True
    raise AccessError(_("You need the Compliance Manager role to perform this operation."))


"""Opaque server capability and narrow role checks, shared by bridge-owned models."""

from odoo import _
from odoo.exceptions import AccessError

_CAPABILITY = object()
TOKEN_KEY = "_fleetone_alertone_bridge_capability"


def internal_context(**extra):
    return {TOKEN_KEY: _CAPABILITY, **extra}


def is_internal(env):
    return env.context.get(TOKEN_KEY) is _CAPABILITY


def require_manager(env):
    if not env.su and not env.user.has_group(
        "fleetone_alertone_bridge.group_bridge_manager"
    ):
        raise AccessError(_("FleetOne AlertOne Bridge Manager is required."))


def require_company(record):
    record.check_access("read")
    if not record.env.su and record.company_id not in record.env.companies:
        raise AccessError(
            _("Select a company that is active and allowed for this login.")
        )

# -*- coding: utf-8 -*-
from odoo import _
from odoo.exceptions import AccessError, UserError

_DEMO_INTERNAL_TOKEN = object()
_CTX = "_fleetone_demo_internal"
_TRUE_VALUES = {"1", "true", "yes", "on"}


def internal_context():
    """Module-private sentinel used only for fleetone_demo-owned control evidence."""
    return {_CTX: _DEMO_INTERNAL_TOKEN}


def is_internal(env):
    return env.context.get(_CTX) is _DEMO_INTERNAL_TOKEN


def _parameter_enabled(env, key):
    value = env["ir.config_parameter"].sudo().get_param(key, "False")
    return str(value).strip().lower() in _TRUE_VALUES


def require_demo_viewer(env):
    if (
        env.is_superuser()
        or env.user.has_group("base.group_system")
        or env.user.has_group("fleetone_demo.group_demo_viewer")
        or env.user.has_group("fleetone_demo.group_demo_manager")
        or env.user.has_group("fleetone_demo.group_demo_auditor")
    ):
        return True
    raise AccessError(_("FleetOne Demo Viewer access is required."))


def require_demo_manager(env):
    # Phase22 destructive authority is explicit Demo Manager membership.
    if env.user.has_group("fleetone_demo.group_demo_manager"):
        return True
    raise AccessError(_("FleetOne Demo Manager access is required."))


def require_generation_latch(env):
    if not (
        env.is_superuser()
        or env.user.has_group("base.group_system")
        or env.user.has_group("fleetone_demo.group_demo_manager")
    ):
        raise AccessError(
            _("FleetOne Demo generation requires System Administrator or Demo Manager authority.")
        )
    if not _parameter_enabled(env, "fleetone_demo.allow_generation"):
        raise UserError(
            _("Demo generation is disabled. A System Administrator must explicitly enable Demo Generation.")
        )
    return True


def require_destructive_latch(env):
    require_demo_manager(env)
    if not _parameter_enabled(env, "fleetone_demo.allow_destructive_actions"):
        raise UserError(
            _("Demo Reset/Rebuild is disabled by the destructive-action safety latch.")
        )
    return True








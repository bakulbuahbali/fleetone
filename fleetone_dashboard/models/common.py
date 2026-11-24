# -*- coding: utf-8 -*-
"""Small explicit helpers shared by FleetOne Dashboard models."""

from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

from odoo import fields, _
from odoo.exceptions import AccessError, ValidationError

_INTERNAL_TOKEN = object()
_INTERNAL_KEY = "_fleetone_dashboard_internal_token"


def internal_context():
    return {_INTERNAL_KEY: _INTERNAL_TOKEN}


def is_internal(env):
    return env.context.get(_INTERNAL_KEY) is _INTERNAL_TOKEN


def require_viewer(env):
    if env.is_superuser() or env.user.has_group("fleetone_dashboard.group_fleetone_dashboard_viewer"):
        return True
    raise AccessError(_("FleetOne Dashboard Viewer access is required."))


def require_analyst(env):
    if env.is_superuser() or env.user.has_group("fleetone_dashboard.group_fleetone_dashboard_analyst"):
        return True
    raise AccessError(_("FleetOne Dashboard Analyst access is required."))


def require_manager(env):
    if env.is_superuser() or env.user.has_group("fleetone_dashboard.group_fleetone_dashboard_manager"):
        return True
    raise AccessError(_("FleetOne Dashboard Manager access is required."))


def ensure_company_access(env, company):
    if not company:
        company = env.company
    if not env.is_superuser() and company not in env.user.company_ids:
        raise AccessError(_("You are not allowed to access Dashboard data for company %s.") % company.display_name)
    return company


def period_bounds(env, period="mtd", date_from=False, date_to=False):
    """Return an explicit date range for the Dashboard client action."""
    today = fields.Date.context_today(env.user)
    if date_from or date_to:
        start = fields.Date.to_date(date_from or date_to)
        end = fields.Date.to_date(date_to or date_from)
        if start > end:
            raise ValidationError(_("Dashboard start date cannot be after end date."))
        return start, end

    if period == "today":
        return today, today
    if period == "wtd":
        return today - timedelta(days=today.weekday()), today
    if period == "qtd":
        quarter_month = ((today.month - 1) // 3) * 3 + 1
        return date(today.year, quarter_month, 1), today
    if period == "ytd":
        return date(today.year, 1, 1), today
    if period == "last_30":
        return today - timedelta(days=29), today
    if period == "last_90":
        return today - timedelta(days=89), today
    if period == "previous_month":
        first_this = date(today.year, today.month, 1)
        end = first_this - timedelta(days=1)
        return date(end.year, end.month, 1), end
    # MTD is the safe default.
    return date(today.year, today.month, 1), today


def iso(value):
    return value.isoformat() if value else False


def source_action(model_name, domain=None, title=None, view_mode="list,form"):
    """Return a normal non-sudo action; predecessor ACLs remain authoritative."""
    return {
        "type": "ir.actions.act_window",
        "name": title or _("Dashboard Drill-down"),
        "res_model": model_name,
        "view_mode": view_mode,
        "domain": domain or [],
        "target": "current",
    }


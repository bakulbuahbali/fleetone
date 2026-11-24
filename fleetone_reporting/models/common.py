
# -*- coding: utf-8 -*-
"""Small, explicit helpers shared by FleetOne Reporting models.

The object token below is intentionally process-local. It is only used by module-owned
server-side calls to create or replace immutable reporting evidence. It is not a secret,
and it is not an authorization substitute: public entry points still check groups and
company scope before using internal services.
"""

from datetime import date, datetime, time

from odoo import fields


_REPORTING_INTERNAL_TOKEN = object()
_INTERNAL_CONTEXT_KEY = "fleetone_reporting_internal_token"


REPORT_TYPE_SELECTION = [
    ("cost_analytics", "Cost Analytics"),
    ("unit_overview", "Unit Overview"),
    ("component", "Component Lifecycle"),
    ("driver_overview", "Driver Overview"),
    ("vehicle_license", "Vehicle License & Permit"),
    ("driver_credential", "Driver License & Certification"),
    ("documents", "Document Governance"),
    ("tracker_revenue", "Tracker Revenue & Utilization"),
    ("meter_history", "Meter History"),
    ("inventory", "Inventory Valuation & Low Stock"),
    ("fluid", "Fluid Consumption"),
    ("fuel", "Fuel Efficiency & Cost"),
    ("transfer", "Inventory Transfer"),
    ("supplies", "Supplies Issue"),
    ("purchase", "Purchasing"),
    ("tire", "Tire Lifecycle"),
    ("pm_due", "Preventive Maintenance Due"),
    ("tickler", "Tickler Due"),
    ("repair", "Repair Order Analysis"),
    ("workshop", "Workshop Performance"),
    ("maintenance", "Maintenance History"),
    ("recall", "Recall Campaign"),
    ("assignment", "Assignment Performance"),
    ("trip", "Trip Performance"),
    ("payroll_productivity", "Payroll Productivity"),
    ("violation", "Driver Violation"),
    ("tool", "Tool Inventory & Assignment"),
    ("vendor", "Vendor Performance"),
    ("contract", "Contract & SLA"),
    ("insurance_policy", "Insurance Policy"),
    ("insurance_claim", "Insurance Claim"),
    ("compliance", "Compliance"),
    ("alerts", "Alerts & Exceptions"),
]

REPORT_TYPE_CODES = {key for key, _label in REPORT_TYPE_SELECTION}

SEVERITY_SELECTION = [
    ("info", "Info"),
    ("warning", "Warning"),
    ("critical", "Critical"),
]


def internal_context():
    return {_INTERNAL_CONTEXT_KEY: _REPORTING_INTERNAL_TOKEN}


def is_internal(env):
    return env.context.get(_INTERNAL_CONTEXT_KEY) is _REPORTING_INTERNAL_TOKEN


def field_value(record, name, default=False):
    """Return a field without hiding programmer mistakes on real field access."""
    if not record or name not in record._fields:
        return default
    value = record[name]
    return value if value not in (None,) else default


def m2o_id(record, name):
    value = field_value(record, name, False)
    return value.id if value else False


def m2o_name(record, name):
    value = field_value(record, name, False)
    return value.display_name if value else False




def m2o_id_if_model(record, names, expected_model):
    for name in names:
        if not record or name not in record._fields:
            continue
        field = record._fields[name]
        if getattr(field, "comodel_name", None) != expected_model:
            continue
        value = record[name]
        if value:
            return value.id
    return False


def business_partner_id(record):
    direct = m2o_id_if_model(record, ["partner_id", "insurer_id", "adjuster_partner_id", "broker_id"], "res.partner")
    if direct:
        return direct
    if record and "vendor_id" in record._fields:
        field = record._fields["vendor_id"]
        vendor = record["vendor_id"]
        if vendor and getattr(field, "comodel_name", None) == "res.partner":
            return vendor.id
        if vendor and getattr(field, "comodel_name", None) == "fleetone.vendor" and "partner_id" in vendor._fields and vendor.partner_id:
            return vendor.partner_id.id
    return False

def first_m2o_id(record, names):
    """Legacy generic M2O helper.

    Do not use this helper for normalized Reporting foreign keys because an integer
    primary key is not portable across comodels.  Reporting relation projection must
    use the typed helpers below.
    """
    for name in names:
        value = m2o_id(record, name)
        if value:
            return value
    return False


def fleet_vehicle_id(record):
    """Resolve only relations whose actual comodel is ``fleet.vehicle``."""
    return m2o_id_if_model(
        record,
        ["vehicle_id", "unit_id", "fleetone_vehicle_id", "current_vehicle_id"],
        "fleet.vehicle",
    )


def fleetone_driver_id(record, company=False):
    """Resolve a source Driver into the canonical ``fleetone.driver`` identity.

    Several FleetOne owner models intentionally use ``hr.employee`` for their
    ``driver_id`` (Fuel is one of them), while normalized Reporting evidence owns a
    Many2one to ``fleetone.driver``.  Numeric IDs must therefore never be copied
    across those comodels.  We resolve a direct FleetOne Driver first, then bridge an
    HR Employee through the driver's canonical ``employee_id`` relation.
    """
    direct = m2o_id_if_model(record, ["driver_id", "fleetone_driver_id"], "fleetone.driver")
    if direct:
        return direct

    employee_id = m2o_id_if_model(record, ["driver_id", "employee_id"], "hr.employee")
    if not employee_id:
        return False

    Driver = record.env["fleetone.driver"].sudo()
    domain = [("employee_id", "=", employee_id)]
    source_company = company or field_value(record, "company_id", False)
    if source_company and "company_id" in Driver._fields:
        domain.append(("company_id", "=", source_company.id))
    drivers = Driver.search(domain, limit=2)
    if len(drivers) == 1:
        return drivers.id
    # Missing or ambiguous bridges are not guessed.  Leaving the normalized relation
    # empty preserves source lineage without inventing a cross-model identity.
    return False


def first_text(record, names, default=False):
    for name in names:
        value = field_value(record, name, False)
        if value:
            if hasattr(value, "display_name"):
                return value.display_name
            return str(value)
    return default


def as_float(value):
    try:
        return float(value or 0.0)
    except (TypeError, ValueError):
        return 0.0


def as_date(value):
    if not value:
        return False
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return fields.Date.to_date(value)
    except (TypeError, ValueError):
        try:
            return fields.Datetime.to_datetime(value).date()
        except (TypeError, ValueError):
            return False


def datetime_bounds(date_from, date_to):
    return (
        datetime.combine(date_from, time.min) if date_from else False,
        datetime.combine(date_to, time.max) if date_to else False,
    )


def normalize_severity(value):
    value = str(value or "").lower()
    if value in {"critical", "severe", "high", "urgent", "error", "danger"}:
        return "critical"
    if value in {"warning", "warn", "medium", "moderate", "attention", "overdue"}:
        return "warning"
    return "info"



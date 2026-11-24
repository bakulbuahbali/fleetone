# -*- coding: utf-8 -*-
"""Monthly FleetOne cost analytics from native Fleet service and contract logs."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date as pydate

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tools import date_utils


@dataclass(frozen=True)
class _AggKey:
    company_id: int
    source: str
    vehicle_id: int | bool
    cost_code_id: int | bool
    department_id: int | bool
    location_id: int | bool
    vendor_id: int | bool
    year: int
    month: int


class FleetOneCostAnalytics(models.Model):
    _name = "fleetone.cost.analytics"
    _description = "FleetOne Cost Analytics"
    _order = "year desc, month desc, source, vehicle_id, cost_code_id"
    _rec_name = "display_name"

    display_name = fields.Char(compute="_compute_display_name", store=True, index=True)
    year = fields.Integer(required=True, index=True)
    month = fields.Integer(required=True, index=True)
    period_start = fields.Date(required=True, index=True)
    period_end = fields.Date(required=True, index=True)
    company_id = fields.Many2one(
        "res.company", required=True, index=True, default=lambda self: self.env.company
    )
    currency_id = fields.Many2one(
        "res.currency", related="company_id.currency_id", store=True, readonly=True
    )
    source = fields.Selection(
        [("service", "Service"), ("contract", "Contract")],
        required=True, index=True, default="service"
    )
    vehicle_id = fields.Many2one("fleet.vehicle", index=True, ondelete="set null")
    cost_code_id = fields.Many2one("fleetone.cost.code", index=True, ondelete="set null")
    department_id = fields.Many2one(
        "fleetone.cost.dimension", string="Department", index=True, ondelete="set null",
        domain=[("dimension_type", "=", "department")]
    )
    location_id = fields.Many2one(
        "fleetone.cost.dimension", string="Location", index=True, ondelete="set null",
        domain=[("dimension_type", "=", "location")]
    )
    vendor_id = fields.Many2one("res.partner", index=True, ondelete="set null")
    total_amount_company = fields.Monetary(
        string="Total Amount (Company Currency)", currency_field="currency_id",
        required=True, default=0.0
    )
    total_count = fields.Integer(string="Lines", default=0)
    total_distance_km = fields.Float(string="Distance (km)", default=0.0)
    total_engine_hours = fields.Float(string="Engine Hours", default=0.0)
    cost_per_km = fields.Float(string="Cost / km", compute="_compute_ratios", store=True)
    cost_per_hour = fields.Float(string="Cost / hour", compute="_compute_ratios", store=True)
    is_locked = fields.Boolean(
        default=False, help="Locked rows are preserved during recompute."
    )
    source_record_count = fields.Integer(compute="_compute_source_record_count")

    _fleetone_cost_analytics_uniq = models.Constraint(
        "UNIQUE(company_id, year, month, source, vehicle_id, cost_code_id, department_id, location_id, vendor_id)",
        "An equivalent FleetOne Cost Analytics row already exists.",
    )

    @api.depends(
        "year", "month", "source", "vehicle_id", "cost_code_id",
        "department_id", "location_id"
    )
    def _compute_display_name(self):
        labels = dict(self._fields["source"].selection)
        for rec in self:
            parts = [f"{rec.year:04d}-{rec.month:02d}", labels.get(rec.source, rec.source)]
            for value in (rec.vehicle_id, rec.cost_code_id, rec.department_id, rec.location_id):
                if value:
                    parts.append(value.display_name)
            rec.display_name = " / ".join(filter(None, parts))

    @api.depends("total_amount_company", "total_distance_km", "total_engine_hours")
    def _compute_ratios(self):
        for rec in self:
            rec.cost_per_km = (
                rec.total_amount_company / rec.total_distance_km
                if rec.total_distance_km else 0.0
            )
            rec.cost_per_hour = (
                rec.total_amount_company / rec.total_engine_hours
                if rec.total_engine_hours else 0.0
            )

    @api.constrains("year", "month")
    def _check_period_values(self):
        for rec in self:
            if not 1 <= rec.month <= 12:
                raise ValidationError(_("Month must be between 1 and 12."))
            if rec.year < 1900 or rec.year > 9999:
                raise ValidationError(_("Year must be a four-digit calendar year."))

    @api.constrains(
        "company_id", "year", "month", "source", "vehicle_id", "cost_code_id",
        "department_id", "location_id", "vendor_id"
    )
    def _check_unique_nullable_dimensions(self):
        # Backstop for NULL dimensions, which a plain SQL UNIQUE treats specially.
        for rec in self:
            domain = [
                ("id", "!=", rec.id),
                ("company_id", "=", rec.company_id.id),
                ("year", "=", rec.year),
                ("month", "=", rec.month),
                ("source", "=", rec.source),
                ("vehicle_id", "=", rec.vehicle_id.id if rec.vehicle_id else False),
                ("cost_code_id", "=", rec.cost_code_id.id if rec.cost_code_id else False),
                ("department_id", "=", rec.department_id.id if rec.department_id else False),
                ("location_id", "=", rec.location_id.id if rec.location_id else False),
                ("vendor_id", "=", rec.vendor_id.id if rec.vendor_id else False),
            ]
            if self.search_count(domain):
                raise ValidationError(_("An equivalent FleetOne Cost Analytics row already exists."))

    def _require_recompute_manager(self):
        if self.env.su:
            return
        if not (
            self.env.user.has_group("fleetone_cost.group_fleetone_cost_manager")
            or self.env.user.has_group("fleetone_cost.group_fleetone_cost_admin")
        ):
            raise AccessError(_("FleetOne Cost Manager access is required for analytics recompute."))

    @api.model
    def _period_bounds(self, year: int, month: int):
        start = pydate(year, month, 1)
        return start, date_utils.end_of(start, "month")

    @api.model
    def _src_models(self):
        return {
            "service": self.env["fleet.vehicle.log.services"],
            "contract": self.env["fleet.vehicle.log.contract"],
        }

    @api.model
    def _amount_field(self, model):
        for candidate in ("amount", "cost", "cost_generated"):
            if candidate in model._fields:
                return candidate
        raise UserError(_("Cannot find a valid amount field on model %s.") % model._name)

    @api.model
    def _date_field(self, model):
        for candidate in ("date", "start_date", "cost_date", "create_date"):
            if candidate in model._fields:
                return candidate
        raise UserError(_("Cannot find a valid date field on model %s.") % model._name)

    @api.model
    def _vendor_field(self, model):
        # Native Odoo 19 contracts use insurer_id as vendor.
        for candidate in ("vendor_id", "insurer_id", "supplier_id", "partner_id"):
            if candidate in model._fields:
                return candidate
        return None

    @api.model
    def _distance_field(self, model):
        for candidate in ("distance_km", "odometer_km", "distance"):
            if candidate in model._fields:
                return candidate
        return None

    @api.model
    def _hours_field(self, model):
        for candidate in ("engine_hours", "hours"):
            if candidate in model._fields:
                return candidate
        return None

    @api.model
    def _domain_for_period(self, model, company_id: int, start: pydate, end: pydate):
        date_field = self._date_field(model)
        domain = [(date_field, ">=", start), (date_field, "<=", end)]
        if "company_id" in model._fields:
            domain.append(("company_id", "=", company_id))
        elif "vehicle_id" in model._fields:
            domain.append(("vehicle_id.company_id", "=", company_id))
        if "active" in model._fields:
            domain.append(("active", "=", True))
        return domain

    @api.model
    def recompute_month(self, year: int, month: int, company_id: int | None = None):
        self._require_recompute_manager()
        company = self.env["res.company"].browse(company_id) if company_id else self.env.company
        company = company.exists()
        if not company:
            raise UserError(_("Company does not exist."))

        if not self.env.su and company not in self.env.companies:
            raise AccessError(_("Cost recompute is restricted to your allowed companies."))
        if not 1900 <= int(year) <= 9999 or not 1 <= int(month) <= 12:
            raise ValidationError(_("Select a valid calendar year and month."))
        # Serialize same-period rebuilds; repeated or concurrent calls cannot
        # manufacture duplicate rows when dimensions are NULL.
        self.env.cr.execute("SELECT pg_advisory_xact_lock(%s, %s)",
                            (company.id, int(year) * 12 + int(month)))
        start, end = self._period_bounds(int(year), int(month))
        amount_map = defaultdict(float)
        count_map = defaultdict(int)
        distance_map = defaultdict(float)
        hours_map = defaultdict(float)

        for source_key, source_model in self._src_models().items():
            model = source_model.sudo()
            amount_field = self._amount_field(model)
            vendor_field = self._vendor_field(model)
            distance_field = self._distance_field(model)
            hours_field = self._hours_field(model)

            for line in model.search(self._domain_for_period(model, company.id, start, end)):
                key = _AggKey(
                    company_id=company.id,
                    source=source_key,
                    vehicle_id=line.vehicle_id.id if line.vehicle_id else False,
                    cost_code_id=line.cost_code_id.id if line.cost_code_id else False,
                    department_id=line.department_id.id if line.department_id else False,
                    location_id=line.location_id.id if line.location_id else False,
                    vendor_id=(
                        getattr(line, vendor_field).id
                        if vendor_field and getattr(line, vendor_field, False)
                        else False
                    ),
                    year=year,
                    month=month,
                )
                amount_map[key] += float(getattr(line, amount_field) or 0.0)
                count_map[key] += 1
                if distance_field:
                    distance_map[key] += float(getattr(line, distance_field) or 0.0)
                if hours_field:
                    hours_map[key] += float(getattr(line, hours_field) or 0.0)

        existing = self.sudo().search([
            ("company_id", "=", company.id), ("year", "=", year), ("month", "=", month)
        ])
        existing_map = {}
        for rec in existing:
            existing_map[_AggKey(
                company_id=rec.company_id.id,
                source=rec.source,
                vehicle_id=rec.vehicle_id.id if rec.vehicle_id else False,
                cost_code_id=rec.cost_code_id.id if rec.cost_code_id else False,
                department_id=rec.department_id.id if rec.department_id else False,
                location_id=rec.location_id.id if rec.location_id else False,
                vendor_id=rec.vendor_id.id if rec.vendor_id else False,
                year=rec.year,
                month=rec.month,
            )] = rec

        for key, amount in amount_map.items():
            vals = {
                "company_id": company.id,
                "source": key.source,
                "year": key.year,
                "month": key.month,
                "period_start": start,
                "period_end": end,
                "vehicle_id": key.vehicle_id or False,
                "cost_code_id": key.cost_code_id or False,
                "department_id": key.department_id or False,
                "location_id": key.location_id or False,
                "vendor_id": key.vendor_id or False,
                "total_amount_company": amount,
                "total_count": count_map[key],
                "total_distance_km": distance_map[key],
                "total_engine_hours": hours_map[key],
            }
            rec = existing_map.get(key)
            if rec:
                if not rec.is_locked:
                    rec.write(vals)
            else:
                self.sudo().create(vals)

        active_keys = set(amount_map)
        for key, rec in existing_map.items():
            if not rec.is_locked and key not in active_keys:
                rec.unlink()
        return True

    @api.model
    def recompute_range(self, date_from: pydate, date_to: pydate, company_id: int | None = None):
        self._require_recompute_manager()
        date_from = fields.Date.to_date(date_from)
        date_to = fields.Date.to_date(date_to)
        if not date_from or not date_to:
            raise UserError(_("Start date and End date are required."))
        if date_from > date_to:
            raise UserError(_("Start date must be on or before End date."))
        company = self.env["res.company"].browse(company_id) if company_id else self.env.company
        cursor = pydate(date_from.year, date_from.month, 1)
        last = pydate(date_to.year, date_to.month, 1)
        while cursor <= last:
            self.recompute_month(cursor.year, cursor.month, company_id=company.id)
            cursor = date_utils.add(cursor, months=1)
        return True

    @api.model
    def cron_recompute_cost_kpi(self, months_back: int = 6):
        # Public API retains its name, but cannot grant arbitrary callers sudo.
        self._require_recompute_manager()
        fallback = max(1, min(int(months_back or 6), 60))
        today = fields.Date.context_today(self)
        companies = self.env["res.company"].sudo().search([]) if self.env.su else self.env.companies
        for company in companies:
            window = max(
                1,
                min(int(company.fleetone_cost_analytics_months_back or fallback), 60),
            )
            start = date_utils.subtract(
                pydate(today.year, today.month, 1), months=window - 1
            )
            end = date_utils.end_of(pydate(today.year, today.month, 1), "month")
            self.sudo().recompute_range(start, end, company_id=company.id)
        return True

    def action_recompute_period(self):
        self._require_recompute_manager()
        for rec in self:
            self.recompute_month(rec.year, rec.month, company_id=rec.company_id.id)
        return {"type": "ir.actions.client", "tag": "soft_reload"}

    def action_lock(self):
        self._require_recompute_manager()
        self.write({"is_locked": True})
        return True

    def action_unlock(self):
        self._require_recompute_manager()
        self.write({"is_locked": False})
        return True

    def _source_domain(self):
        self.ensure_one()
        start, end = self._period_bounds(self.year, self.month)
        model = self._src_models()[self.source]
        domain = self._domain_for_period(model, self.company_id.id, start, end)
        for field_name in ("vehicle_id", "cost_code_id", "department_id", "location_id"):
            domain.append((field_name, "=", self[field_name].id or False))
        vendor_field = self._vendor_field(model)
        if vendor_field:
            domain.append((vendor_field, "=", self.vendor_id.id or False))
        return model, domain

    def _compute_source_record_count(self):
        for rec in self:
            model, domain = rec._source_domain()
            rec.source_record_count = model.search_count(domain)

    def action_open_source_records(self):
        self.ensure_one()
        _model, domain = self._source_domain()
        action_xml = (
            "fleetone_cost.action_fleet_vehicle_cost_fleetone"
            if self.source == "service"
            else "fleetone_cost.action_fleet_vehicle_contract_cost_fleetone"
        )
        action = self.env["ir.actions.actions"]._for_xml_id(action_xml)
        action["domain"] = domain
        return action


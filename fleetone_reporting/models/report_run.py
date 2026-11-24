
# -*- coding: utf-8 -*-
import base64
import csv
import io
import logging
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    REPORT_TYPE_SELECTION,
    field_value,
    first_text,
    fleet_vehicle_id,
    fleetone_driver_id,
    internal_context,
    is_internal,
    m2o_id,
    m2o_id_if_model,
    business_partner_id,
    normalize_severity,
    as_date,
    as_float,
    datetime_bounds,
)

_logger = logging.getLogger(__name__)


class FleetoneReportingRun(models.Model):
    _name = "fleetone.reporting.run"
    _description = "FleetOne Reporting Execution"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "requested_at desc, id desc"

    name = fields.Char(default="New", readonly=True, copy=False, index=True)
    report_id = fields.Many2one("fleetone.reporting.report", required=True, ondelete="restrict", index=True, tracking=True)
    report_type = fields.Selection(related="report_id.code", store=True, index=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    currency_id = fields.Many2one(related="company_id.currency_id", store=True)
    state = fields.Selection(
        [("draft", "Draft"), ("running", "Running"), ("done", "Done"), ("failed", "Failed"), ("cancelled", "Cancelled")],
        default="draft", required=True, tracking=True, index=True,
    )
    date_from = fields.Date(required=True, tracking=True)
    date_to = fields.Date(required=True, tracking=True)
    vehicle_ids = fields.Many2many("fleet.vehicle", "f1_rpt_run_vehicle_rel", "run_id", "vehicle_id", string="Units")
    driver_ids = fields.Many2many("fleetone.driver", "f1_rpt_run_driver_rel", "run_id", "driver_id", string="Drivers")
    expiry_scope = fields.Selection([("date_range", "Expiry in Date Range"), ("all_expired", "All Expired as of End Date"), ("expiring", "Expiring after End Date"), ("attention", "All Expired + Expiring")], default="date_range", required=True)
    expiry_warning_days = fields.Integer(default=30, required=True)
    repair_date_basis = fields.Selection([("open_date", "RO Opening"), ("scheduled_date", "Scheduled Start"), ("close_date", "Actual Completion")], default="close_date", required=True)
    repair_state_scope = fields.Selection([("closed", "Closed Service Only"), ("active", "All except Cancelled")], default="closed", required=True)
    repair_code_ids = fields.Many2many("fleetone.pm.repair.code", "f1_rpt_run_repair_rel", "scope_id", "code_id")
    assembly_code_ids = fields.Many2many("fleetone.assembly.code", "f1_rpt_run_assembly_rel", "scope_id", "code_id")
    cost_code_ids = fields.Many2many("fleetone.cost.code", "f1_rpt_run_cost_rel", "scope_id", "code_id")
    department_ids = fields.Many2many("fleetone.department", "f1_rpt_run_department_rel", "scope_id", "master_id")
    location_ids = fields.Many2many("fleetone.location", "f1_rpt_run_location_rel", "scope_id", "master_id")

    @api.constrains("expiry_warning_days", "company_id", "repair_code_ids", "assembly_code_ids", "cost_code_ids", "department_ids", "location_ids")
    def _check_batch_scope(self):
        for rec in self:
            if not 0 <= rec.expiry_warning_days <= 3650:
                raise ValidationError(_("Expiry warning days must be between 0 and 3650."))
            for links in (rec.repair_code_ids, rec.assembly_code_ids, rec.cost_code_ids, rec.department_ids, rec.location_ids):
                if any(x.company_id and x.company_id != rec.company_id for x in links):
                    raise ValidationError(_("Report filters must be shared or belong to the report company."))

    def _batch_filter_values(self):
        self.ensure_one()
        values = {name: self[name] for name in ("expiry_scope", "expiry_warning_days", "repair_date_basis", "repair_state_scope")}
        for name in ("repair_code_ids", "assembly_code_ids", "cost_code_ids", "department_ids", "location_ids"):
            values[name] = [(6, 0, self[name].ids)]
        return values

    only_exceptions = fields.Boolean()
    include_inactive = fields.Boolean()
    compare_previous = fields.Boolean()
    requested_by_id = fields.Many2one("res.users", default=lambda self: self.env.user, required=True, readonly=True, index=True)
    requested_at = fields.Datetime(default=fields.Datetime.now, required=True, readonly=True, index=True)
    started_at = fields.Datetime(readonly=True, copy=False)
    finished_at = fields.Datetime(readonly=True, copy=False)
    schedule_id = fields.Many2one("fleetone.reporting.schedule", readonly=True, copy=False, index=True)
    saved_filter_id = fields.Many2one("fleetone.reporting.saved.filter", readonly=True, copy=False, index=True)
    error_message = fields.Text(readonly=True, copy=False)
    line_ids = fields.One2many("fleetone.reporting.line", "run_id", string="Analytical Lines", readonly=True)
    line_count = fields.Integer(compute="_compute_line_totals", store=True)
    exception_count = fields.Integer(compute="_compute_line_totals", store=True)
    amount_total = fields.Monetary(compute="_compute_line_totals", store=True, currency_field="currency_id")
    variance_total = fields.Monetary(compute="_compute_line_totals", store=True, currency_field="currency_id")
    quantity_total = fields.Float(compute="_compute_line_totals", store=True, digits=(16, 4))
    hours_total = fields.Float(compute="_compute_line_totals", store=True, digits=(16, 4))
    distance_total = fields.Float(compute="_compute_line_totals", store=True, digits=(16, 4))
    export_attachment_id = fields.Many2one("ir.attachment", readonly=True, copy=False)
    notes = fields.Text()

    _ADAPTER_METHODS = {
        "cost_analytics": "_adapter_cost_analytics",
        "unit_overview": "_adapter_unit_overview",
        "component": "_adapter_component",
        "driver_overview": "_adapter_driver_overview",
        "vehicle_license": "_adapter_vehicle_license",
        "driver_credential": "_adapter_driver_credential",
        "documents": "_adapter_documents",
        "tracker_revenue": "_adapter_tracker_revenue",
        "meter_history": "_adapter_meter_history",
        "inventory": "_adapter_inventory",
        "fluid": "_adapter_fluid",
        "fuel": "_adapter_fuel",
        "transfer": "_adapter_transfer",
        "supplies": "_adapter_supplies",
        "purchase": "_adapter_purchase",
        "tire": "_adapter_tire",
        "pm_due": "_adapter_pm_due",
        "tickler": "_adapter_tickler",
        "repair": "_adapter_repair",
        "workshop": "_adapter_workshop",
        "maintenance": "_adapter_maintenance",
        "recall": "_adapter_recall",
        "assignment": "_adapter_assignment",
        "trip": "_adapter_trip",
        "payroll_productivity": "_adapter_payroll_productivity",
        "violation": "_adapter_violation",
        "tool": "_adapter_tool",
        "vendor": "_adapter_vendor",
        "contract": "_adapter_contract",
        "insurance_policy": "_adapter_insurance_policy",
        "insurance_claim": "_adapter_insurance_claim",
        "compliance": "_adapter_compliance",
        "alerts": "_adapter_alerts",
    }

    @api.model_create_multi
    def create(self, vals_list):
        internal = self.env.su or is_internal(self.env)
        protected = {
            "state", "started_at", "finished_at", "error_message", "export_attachment_id",
            "requested_by_id", "requested_at", "schedule_id", "saved_filter_id",
        }
        sequence = self.env["ir.sequence"]
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if not internal and protected.intersection(vals):
                raise AccessError(_("Reporting execution evidence cannot be supplied during ordinary record creation."))
            vals.setdefault("name", sequence.next_by_code("fleetone.reporting.run") or "New")
            vals.setdefault("state", "draft")
            vals.setdefault("requested_by_id", self.env.user.id)
            vals.setdefault("requested_at", fields.Datetime.now())
            report = self.env["fleetone.reporting.report"].browse(vals.get("report_id")).exists()
            if report and not vals.get("date_to"):
                vals["date_to"] = fields.Date.context_today(self)
            if report and not vals.get("date_from"):
                vals["date_from"] = fields.Date.context_today(self) - timedelta(days=max(report.default_range_days, 1) - 1)
            prepared.append(vals)
        return super().create(prepared)

    @api.depends(
        "line_ids", "line_ids.is_exception", "line_ids.amount", "line_ids.variance_amount",
        "line_ids.quantity", "line_ids.hours", "line_ids.distance",
    )
    def _compute_line_totals(self):
        for record in self:
            lines = record.line_ids.filtered(lambda line: line.period_key == "current")
            record.line_count = len(record.line_ids)
            record.exception_count = len(lines.filtered("is_exception"))
            record.amount_total = sum(lines.mapped("amount"))
            record.variance_total = sum(lines.mapped("variance_amount"))
            record.quantity_total = sum(lines.mapped("quantity"))
            record.hours_total = sum(lines.mapped("hours"))
            record.distance_total = sum(lines.mapped("distance"))

    @api.constrains("date_from", "date_to")
    def _check_date_range(self):
        for record in self:
            if record.date_from and record.date_to and record.date_from > record.date_to:
                raise ValidationError(_("Report start date cannot be after end date."))
            if record.date_from and record.date_to and (record.date_to - record.date_from).days > 3650:
                raise ValidationError(_("A reporting run cannot span more than 3651 calendar days."))

    @api.constrains("report_id", "company_id")
    def _check_report_company(self):
        for record in self:
            if record.report_id.company_id and record.report_id.company_id != record.company_id:
                raise ValidationError(_("The report catalog entry belongs to another company."))

    @api.constrains("company_id", "requested_by_id", "vehicle_ids", "driver_ids")
    def _check_related_company_scope(self):
        for record in self:
            if record.requested_by_id and record.company_id not in record.requested_by_id.company_ids:
                raise ValidationError(_("Requested By must have access to the Reporting Run company."))
            if any(vehicle.company_id and vehicle.company_id != record.company_id for vehicle in record.vehicle_ids):
                raise ValidationError(_("Every selected Unit must belong to the Reporting Run company."))
            if any(driver.company_id and driver.company_id != record.company_id for driver in record.driver_ids):
                raise ValidationError(_("Every selected Driver must belong to the Reporting Run company."))

    def write(self, vals):
        protected = {
            "state", "started_at", "finished_at", "error_message", "export_attachment_id",
            "requested_by_id", "requested_at", "schedule_id", "saved_filter_id",
        }
        if protected.intersection(vals) and not is_internal(self.env):
            raise AccessError(_("Reporting execution evidence can only be changed by Reporting workflow actions."))
        if not is_internal(self.env) and any(record.state not in ("draft", "failed") for record in self):
            mutable = {"notes"}
            if set(vals) - mutable:
                raise AccessError(_("Completed or running Reporting runs cannot be edited directly."))
        return super().write(vals)

    def unlink(self):
        if any(record.state not in ("draft", "cancelled") for record in self):
            raise AccessError(_("Only Draft or Cancelled reporting runs can be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.sudo().with_context(**internal_context()).write(vals)

    def _check_company_access(self):
        allowed = self.env.user.company_ids
        for record in self:
            if record.company_id not in allowed and not is_internal(self.env):
                raise AccessError(_("You are not allowed to execute reports for company %s.") % record.company_id.display_name)

    def _check_execute_permission(self):
        if is_internal(self.env):
            return
        if not self.env.user.has_group("fleetone_reporting.group_fleetone_reporting_analyst"):
            raise AccessError(_("FleetOne Reporting Analyst access is required to execute reports."))

    def _source_limit(self):
        parameter = self.env["ir.config_parameter"].sudo().get_param("fleetone_reporting.run_line_limit", "5000")
        try:
            value = int(parameter)
        except (TypeError, ValueError):
            value = 5000
        return min(max(value, 100), 20000)

    def _period_dates(self):
        self.ensure_one()
        date_from = self.env.context.get("fleetone_reporting_date_from") or self.date_from
        date_to = self.env.context.get("fleetone_reporting_date_to") or self.date_to
        return fields.Date.to_date(date_from), fields.Date.to_date(date_to)

    def _period_key(self):
        return self.env.context.get("fleetone_reporting_period_key", "current")

    def _company_domain(self, model):
        return [("company_id", "=", self.company_id.id)] if "company_id" in model._fields else []

    def _resolve_domain_field(self, model, field_path):
        """Resolve a fixed ORM domain/order field path against the live registry."""
        current = model
        field = False
        parts = str(field_path or "").split(".")
        for index, part in enumerate(parts):
            field = current._fields.get(part)
            if not field:
                raise ValidationError(_(
                    "Reporting source %(model)s has no domain/order field %(field)s.",
                    model=current._name, field=part,
                ))
            if index < len(parts) - 1:
                comodel = getattr(field, "comodel_name", None)
                if not comodel or not self.env.registry.get(comodel):
                    raise ValidationError(_(
                        "Reporting source field path %(path)s cannot be resolved through %(model)s.%(field)s.",
                        path=field_path, model=current._name, field=part,
                    ))
                current = self.env[comodel]
        return field

    def _assert_domain_sql_safe(self, model, domain):
        """Reject live-only computed fields before Odoo attempts SQL compilation."""
        for token in list(domain or []):
            if isinstance(token, str):
                continue
            if not isinstance(token, (tuple, list)) or len(token) < 3:
                raise ValidationError(_("Reporting source domain contains an unsupported token: %s") % (token,))
            field_path = str(token[0])
            field = self._resolve_domain_field(model, field_path)
            if not field.store and not getattr(field, "search", None):
                raise ValidationError(_(
                    "Reporting source %(model)s.%(field)s is live/non-stored and cannot be used in an SQL domain. "
                    "Use a bounded live evaluation in the fixed owner adapter.",
                    model=model._name, field=field_path,
                ))
        return True

    def _assert_order_sql_safe(self, model, order):
        """Validate fixed ORDER BY terms; computed live fields can never be SQL ordered."""
        if not order:
            return order
        allowed_words = {"asc", "desc", "nulls", "first", "last"}
        for raw_term in str(order).split(","):
            parts = raw_term.strip().lower().split()
            if not parts:
                continue
            if any(word not in allowed_words for word in parts[1:]):
                raise ValidationError(_("Unsupported Reporting source order term: %s") % raw_term.strip())
            field_path = raw_term.strip().split()[0]
            if field_path == "id":
                continue
            field = self._resolve_domain_field(model, field_path)
            if not field.store:
                raise ValidationError(_(
                    "Reporting source %(model)s.%(field)s is live/non-stored and cannot be used in SQL ORDER BY. "
                    "Choose stored deterministic owner fields and evaluate live values only after the bounded search.",
                    model=model._name, field=field_path,
                ))
        return order

    def _date_domain(self, model, field_name):
        if field_name not in model._fields:
            return []
        date_from, date_to = self._period_dates()
        if field_name == "expiry_date" and self.report_type in ("vehicle_license", "driver_credential"):
            end = date_to + timedelta(days=self.expiry_warning_days)
            if self.expiry_scope == "all_expired":
                return [(field_name, "<", date_to)]
            if self.expiry_scope == "expiring":
                return [(field_name, ">=", date_to), (field_name, "<=", end)]
            if self.expiry_scope == "attention":
                return [(field_name, "!=", False), (field_name, "<=", end)]
        field = model._fields[field_name]
        if field.type == "datetime":
            start_dt, end_dt = datetime_bounds(date_from, date_to)
            return [(field_name, ">=", start_dt), (field_name, "<=", end_dt)]
        return [(field_name, ">=", date_from), (field_name, "<=", date_to)]

    def _search_source(self, model_name, domain=None, date_field=None, order=None):
        self.ensure_one()
        if not self.env.registry.get(model_name):
            raise UserError(_("Reporting source model %s is not installed.") % model_name)
        model = self.env[model_name].sudo().with_company(self.company_id)
        search_domain = list(domain or []) + self._company_domain(model)
        if date_field:
            search_domain += self._date_domain(model, date_field)
        if self.vehicle_ids and "vehicle_id" in model._fields:
            vehicle_field = model._fields["vehicle_id"]
            if getattr(vehicle_field, "comodel_name", None) == "fleet.vehicle":
                search_domain.append(("vehicle_id", "in", self.vehicle_ids.ids))
        if self.driver_ids and "driver_id" in model._fields:
            driver_field = model._fields["driver_id"]
            driver_comodel = getattr(driver_field, "comodel_name", None)
            if driver_comodel == "fleetone.driver":
                search_domain.append(("driver_id", "in", self.driver_ids.ids))
            elif driver_comodel == "hr.employee":
                employee_ids = self.driver_ids.mapped("employee_id").ids
                search_domain.append(("driver_id", "in", employee_ids or [0]))
        if not self.include_inactive and "active" in model._fields:
            search_domain.append(("active", "=", True))
        self._assert_domain_sql_safe(model, search_domain)
        safe_order = self._assert_order_sql_safe(model, order)
        return model.search(search_domain, limit=self._source_limit(), order=safe_order)

    def _sort_live_date_records(self, records, field_name):
        """Deterministically sort bounded owner records by a live/delegated date in Python.

        `_inherits` child fields can be searchable through an owner-provided search adapter
        while still being non-stored on the child model and therefore illegal in SQL ORDER BY.
        Search/filter remains bounded and owner-scoped; only the final presentation order is
        evaluated from the already-fetched recordset.
        """
        if not records or field_name not in records._fields:
            return records
        high_date = fields.Date.to_date("9999-12-31")

        def _key(record):
            value = as_date(field_value(record, field_name, False))
            return (value is False, value or high_date, record.id)

        return records.sorted(key=_key)

    def _record_reference(self, record):
        return first_text(record, [
            "name", "code", "contract_code", "policy_number", "claim_number",
            "certificate_number", "license_number", "reference", "display_name",
        ], default=record.display_name)

    def _line_values(
        self, record, *, bucket_date=False, state=False, category=False, severity=False,
        quantity=0.0, quantity_secondary=0.0, hours=0.0, distance=0.0,
        amount=0.0, amount_secondary=0.0, variance_amount=0.0, percent_value=0.0,
        due_date=False, is_exception=False, text_value=False, note=False,
        vehicle_id=False, driver_id=False, partner_id=False, location_id=False,
        repair_code_id=False, assembly_code_id=False, cost_code_id=False, department_id=False,
    ):
        """Create one normalized fact dictionary from an owner record.

        Values are copied, not linked as writable business ownership. The source tuple is
        retained for secured drill-down and lineage.
        """
        self.ensure_one()
        model_name = record._name
        vehicle_id = vehicle_id or fleet_vehicle_id(record)
        driver_id = driver_id or fleetone_driver_id(record, self.company_id)
        partner_id = partner_id or business_partner_id(record)
        location_id = location_id or m2o_id_if_model(record, ["location_id", "source_location_id", "incident_location_id"], "fleetone.location")
        values = {
            "run_id": self.id,
            "period_key": self._period_key(),
            "bucket_date": as_date(bucket_date),
            "source_model": model_name,
            "source_res_id": record.id,
            "source_reference": self._record_reference(record),
            "vehicle_id": vehicle_id,
            "driver_id": driver_id,
            "partner_id": partner_id,
            "location_id": location_id,
            "repair_code_id": repair_code_id, "assembly_code_id": assembly_code_id,
            "cost_code_id": cost_code_id, "department_id": department_id,
            "state_key": str(state or "") or False,
            "category": str(category or "") or False,
            "severity": normalize_severity(severity),
            "quantity": as_float(quantity),
            "quantity_secondary": as_float(quantity_secondary),
            "hours": as_float(hours),
            "distance": as_float(distance),
            "amount": as_float(amount),
            "amount_secondary": as_float(amount_secondary),
            "variance_amount": as_float(variance_amount),
            "percent_value": as_float(percent_value),
            "due_date": as_date(due_date),
            "is_exception": bool(is_exception),
            "text_value": str(text_value)[:512] if text_value not in (False, None, "") else False,
            "note": str(note) if note not in (False, None, "") else False,
        }
        return values

    def _assert_line_relation_targets(self, rows):
        """Fail closed before INSERT if any normalized FK target is not real.

        This protects every adapter family from stale or incorrectly projected
        numeric identities and keeps a SQL FK violation from being the first place
        the contract is discovered.
        """
        relation_models = {
            "vehicle_id": "fleet.vehicle",
            "driver_id": "fleetone.driver",
            "partner_id": "res.partner",
            "location_id": "fleetone.location",
            "repair_code_id": "fleetone.pm.repair.code", "assembly_code_id": "fleetone.assembly.code",
            "cost_code_id": "fleetone.cost.code", "department_id": "fleetone.department",
        }
        for field_name, model_name in relation_models.items():
            ids = sorted({int(row.get(field_name) or 0) for row in rows if row.get(field_name)})
            if not ids:
                continue
            targets = self.env[model_name].sudo().browse(ids).exists()
            existing = set(targets.ids)
            missing = [record_id for record_id in ids if record_id not in existing]
            if missing:
                raise ValidationError(_(
                    "Reporting relation projection %(field)s -> %(model)s contains missing target ID(s): %(ids)s.",
                    field=field_name, model=model_name, ids=", ".join(map(str, missing[:20])),
                ))
            cross_company = targets.filtered(
                lambda target: "company_id" in target._fields
                and target.company_id
                and target.company_id != self.company_id
            )
            if cross_company:
                raise ValidationError(_(
                    "Reporting relation projection %(field)s -> %(model)s contains target(s) from another company: %(ids)s.",
                    field=field_name, model=model_name, ids=", ".join(map(str, cross_company.ids[:20])),
                ))
        return True

    def _filter_exception_rows(self, rows):
        if not self.only_exceptions:
            return rows
        return [row for row in rows if row.get("is_exception")]

    def _dispatch_adapter(self):
        self.ensure_one()
        method_name = self._ADAPTER_METHODS.get(self.report_type)
        if not method_name:
            raise UserError(_("No fixed reporting adapter is defined for report type %s.") % self.report_type)
        method = getattr(self, method_name, None)
        if not method:
            raise UserError(_("Reporting adapter %s is not available.") % method_name)
        return self._filter_exception_rows(method())

    def _collect_adapter_rows(self):
        self.ensure_one()
        rows = self.with_context(
            fleetone_reporting_period_key="current",
            fleetone_reporting_date_from=self.date_from,
            fleetone_reporting_date_to=self.date_to,
        )._dispatch_adapter()
        if self.compare_previous and self.report_id.allow_compare:
            days = (self.date_to - self.date_from).days + 1
            previous_to = self.date_from - timedelta(days=1)
            previous_from = previous_to - timedelta(days=days - 1)
            rows += self.with_context(
                fleetone_reporting_period_key="previous",
                fleetone_reporting_date_from=previous_from,
                fleetone_reporting_date_to=previous_to,
            )._dispatch_adapter()
        return rows

    def action_execute(self):
        self._check_execute_permission()
        self._check_company_access()
        line_model = self.env["fleetone.reporting.line"].sudo().with_context(**internal_context())
        for record in self:
            if record.report_id.state != "active":
                raise UserError(_("Only Active report definitions can be executed."))
            if record.state not in ("draft", "failed"):
                raise UserError(_("Only Draft or Failed runs can be executed."))
            record._internal_write({
                "state": "running", "started_at": fields.Datetime.now(),
                "finished_at": False, "error_message": False,
            })
            try:
                # SQL/constraint failures must be contained inside a savepoint.
                # Otherwise PostgreSQL marks the whole request transaction aborted
                # and the governed Failed evidence cannot be persisted afterwards.
                with self.env.cr.savepoint():
                    if record.line_ids:
                        record.line_ids.sudo().with_context(**internal_context()).unlink()
                    rows = record._collect_adapter_rows()
                    record._assert_line_relation_targets(rows)
                    if rows:
                        line_model.create(rows)
            except (UserError, ValidationError, AccessError) as exc:
                record._internal_write({
                    "state": "failed", "finished_at": fields.Datetime.now(),
                    "error_message": str(exc),
                })
                _logger.warning("FleetOne Reporting business execution failed for %s: %s", record.name, exc)
            except Exception as exc:
                record._internal_write({
                    "state": "failed", "finished_at": fields.Datetime.now(),
                    "error_message": str(exc),
                })
                _logger.exception("FleetOne Reporting execution failed unexpectedly for %s", record.name)
            else:
                record._internal_write({"state": "done", "finished_at": fields.Datetime.now()})
        return True

    def action_retry(self):
        self._check_execute_permission()
        for record in self:
            if record.state != "failed":
                raise UserError(_("Only Failed runs can be retried."))
            record._internal_write({"state": "draft", "error_message": False, "started_at": False, "finished_at": False})
        return self.action_execute()

    def action_cancel(self):
        self._check_execute_permission()
        for record in self:
            if record.state not in ("draft", "failed"):
                raise UserError(_("Only Draft or Failed runs can be cancelled."))
            record._internal_write({"state": "cancelled", "finished_at": fields.Datetime.now()})
        return True

    def action_view_lines(self):
        self.ensure_one()
        action = self.env.ref("fleetone_reporting.action_reporting_line").read()[0]
        action["domain"] = [("run_id", "=", self.id)]
        action["context"] = {"search_default_group_period": 1}
        return action

    def action_open_report(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": self.report_id.display_name,
            "res_model": "fleetone.reporting.report", "res_id": self.report_id.id,
            "view_mode": "form", "target": "current",
        }

    def action_print_summary(self):
        self.ensure_one()
        return self.env.ref("fleetone_reporting.action_report_reporting_run").report_action(self)

    def action_export_csv(self):
        self.ensure_one()
        self._check_execute_permission()
        self._check_company_access()
        if self.state != "done":
            raise UserError(_("CSV export is available after the report run is Done."))
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "Period", "Date", "Source Model", "Source ID", "Reference", "State",
            "Category", "Severity", "Quantity", "Secondary Quantity", "Hours", "Distance",
            "Amount", "Secondary Amount", "Variance", "Percent", "Due Date", "Exception", "Text",
        ])
        for line in self.line_ids.sorted(lambda x: (x.period_key or "", x.bucket_date or fields.Date.to_date("1900-01-01"), x.id)):
            writer.writerow([
                line.period_key, line.bucket_date or "", line.source_model, line.source_res_id,
                line.source_reference or "", line.state_key or "", line.category or "", line.severity,
                line.quantity, line.quantity_secondary, line.hours, line.distance, line.amount,
                line.amount_secondary, line.variance_amount, line.percent_value, line.due_date or "",
                "Y" if line.is_exception else "N", line.text_value or "",
            ])
        content = output.getvalue().encode("utf-8-sig")
        attachment = self.env["ir.attachment"].sudo().create({
            "name": f"{self.name}_{self.report_type}.csv",
            "type": "binary",
            "datas": base64.b64encode(content),
            "mimetype": "text/csv",
            "res_model": self._name,
            "res_id": self.id,
        })
        self._internal_write({"export_attachment_id": attachment.id})
        return {"type": "ir.actions.act_url", "url": f"/web/content/{attachment.id}?download=true", "target": "self"}

    def action_open_export_attachment(self):
        self.ensure_one()
        if not self.export_attachment_id:
            raise UserError(_("No export attachment exists for this run."))
        return {"type": "ir.actions.act_url", "url": f"/web/content/{self.export_attachment_id.id}?download=true", "target": "self"}



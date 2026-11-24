
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal, as_float


KPI_SOURCE_SELECTION = [
    ("unit_total", "Total Managed Units"),
    ("driver_operational", "Operational Drivers"),
    ("maintenance_cost", "Maintenance Cost"),
    ("open_repair", "Open Repair Orders"),
    ("pm_overdue", "Overdue PM"),
    ("fuel_anomaly", "Fuel Anomalies"),
    ("inventory_value", "Inventory Value"),
    ("tire_attention", "Tires Requiring Attention"),
    ("tracker_expected_revenue", "Tracker Expected Revenue"),
    ("active_trip", "Active Trips"),
    ("open_violation", "Open Violations"),
    ("contract_expiring", "Expiring Contracts"),
    ("insurance_expiring", "Expiring Insurance Policies"),
    ("compliance_issue", "Open Compliance Violations"),
    ("open_alert", "Open Alerts"),
]


class FleetoneReportingKpi(models.Model):
    _name = "fleetone.reporting.kpi"
    _description = "FleetOne Reporting KPI Definition"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, name, id"

    name = fields.Char(required=True, tracking=True, index=True)
    code = fields.Char(required=True, tracking=True, index=True)
    source_code = fields.Selection(KPI_SOURCE_SELECTION, required=True, tracking=True, index=True)
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company, index=True)
    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=10)
    unit_label = fields.Char(default="Count")
    direction = fields.Selection([("higher", "Higher is Better"), ("lower", "Lower is Better"), ("neutral", "Target Match")], default="neutral", required=True)
    target_enabled = fields.Boolean()
    target_value = fields.Float(digits=(16, 4))
    frequency = fields.Selection([("daily", "Daily"), ("weekly", "Weekly"), ("monthly", "Monthly")], default="daily", required=True)
    description = fields.Text()
    snapshot_ids = fields.One2many("fleetone.reporting.kpi.snapshot", "kpi_id", readonly=True)
    snapshot_count = fields.Integer(compute="_compute_snapshot_count")
    latest_snapshot_id = fields.Many2one("fleetone.reporting.kpi.snapshot", compute="_compute_latest_snapshot")
    latest_value = fields.Float(compute="_compute_latest_snapshot", digits=(16, 4))
    latest_snapshot_date = fields.Date(compute="_compute_latest_snapshot")

    _uniq_reporting_kpi_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "KPI code must be unique per company scope.",
    )

    @api.depends("snapshot_ids")
    def _compute_snapshot_count(self):
        for record in self:
            record.snapshot_count = len(record.snapshot_ids)

    def _compute_latest_snapshot(self):
        Snapshot = self.env["fleetone.reporting.kpi.snapshot"]
        for record in self:
            latest = Snapshot.search([("kpi_id", "=", record.id)], order="snapshot_date desc, generated_at desc, id desc", limit=1)
            record.latest_snapshot_id = latest
            record.latest_value = latest.value if latest else 0.0
            record.latest_snapshot_date = latest.snapshot_date if latest else False

    @api.constrains("code")
    def _check_code(self):
        for record in self:
            if not record.code or not record.code.replace("_", "").replace("-", "").isalnum():
                raise ValidationError(_("KPI code may contain letters, numbers, underscore, and hyphen only."))

    @api.constrains("code", "company_id")
    def _check_shared_code_uniqueness(self):
        for record in self:
            domain = [("code", "=", record.code), ("id", "!=", record.id), ("company_id", "=", record.company_id.id if record.company_id else False)]
            if self.search_count(domain):
                raise ValidationError(_("KPI code must be unique in its company scope."))

    def _require_manager(self):
        if is_internal(self.env):
            return
        if not self.env.user.has_group("fleetone_reporting.group_fleetone_reporting_manager"):
            raise AccessError(_("FleetOne Reporting Manager access is required to refresh KPI snapshots."))

    def _company(self, requested_company=None):
        self.ensure_one()
        return requested_company or self.company_id or self.env.company

    def _assert_kpi_domain_sql_safe(self, model, domain):
        """KPI SQL domains may use stored fields or fields with explicit search adapters."""
        for token in list(domain or []):
            if isinstance(token, str):
                continue
            if not isinstance(token, (tuple, list)) or len(token) < 3:
                raise ValidationError(_("KPI source domain contains an unsupported token: %s") % (token,))
            field_name = str(token[0]).split(".", 1)[0]
            field = model._fields.get(field_name)
            if not field:
                raise ValidationError(_(
                    "KPI source %(model)s has no field %(field)s.",
                    model=model._name, field=field_name,
                ))
            if not field.store and not getattr(field, "search", None):
                raise ValidationError(_(
                    "KPI source %(model)s.%(field)s is live/non-stored and cannot be used in an SQL domain. "
                    "Use bounded live KPI evaluation instead.",
                    model=model._name, field=field_name,
                ))
        return True

    def _count(self, model_name, company, domain=None):
        model = self.env[model_name].sudo().with_company(company)
        domain = list(domain or [])
        if "company_id" in model._fields:
            domain.append(("company_id", "=", company.id))
        self._assert_kpi_domain_sql_safe(model, domain)
        return model.search_count(domain)

    def _count_live(self, model_name, company, predicate, domain=None):
        """Count live/computed state only after a bounded company-scoped SQL search."""
        model = self.env[model_name].sudo().with_company(company)
        domain = list(domain or [])
        if "company_id" in model._fields:
            domain.append(("company_id", "=", company.id))
        self._assert_kpi_domain_sql_safe(model, domain)
        records = model.search(domain)
        return len(records.filtered(predicate))

    def _sum(self, model_name, company, field_name, domain=None):
        model = self.env[model_name].sudo().with_company(company)
        domain = list(domain or [])
        if "company_id" in model._fields:
            domain.append(("company_id", "=", company.id))
        self._assert_kpi_domain_sql_safe(model, domain)
        records = model.search(domain)
        return sum(as_float(record[field_name]) for record in records if field_name in record._fields), len(records)

    def _compute_source_value(self, company):
        self.ensure_one()
        code = self.source_code
        if code == "unit_total":
            count = self._count("fleet.vehicle", company, [("fleetone_unit_id", "!=", False)])
            return float(count), 0.0, count
        if code == "driver_operational":
            count = self._count("fleetone.driver", company, [("operational_eligible", "=", True)])
            return float(count), 0.0, count
        if code == "maintenance_cost":
            total, count = self._sum("fleetone.maintenance.history", company, "total_amount")
            return total, total, count
        if code == "open_repair":
            count = self._count("fleetone.repair.order", company, [("state", "not in", ["closed", "cancelled"])])
            return float(count), 0.0, count
        if code == "pm_overdue":
            count = self._count("fleetone.vehicle.pm.schedule", company, [("due_status", "=", "overdue")])
            return float(count), 0.0, count
        if code == "fuel_anomaly":
            count = self._count("fleetone.fuel.ticket", company, [("anomaly", "=", True)])
            return float(count), 0.0, count
        if code == "inventory_value":
            total, count = self._sum("fleetone.inventory.master", company, "stock_value", [("active", "=", True)])
            return total, total, count
        if code == "tire_attention":
            count = self._count_live(
                "fleetone.tire",
                company,
                lambda record: record.condition_state in {"warning", "replace", "critical", "unsafe"},
            )
            return float(count), 0.0, count
        if code == "tracker_expected_revenue":
            total, count = self._sum("fleetone.tracker.history", company, "should_have_earned", [("reporting_ready", "=", True)])
            return total, total, count
        if code == "active_trip":
            count = self._count("fleetone.trip", company, [("state", "not in", ["completed", "cancelled", "closed"])])
            return float(count), 0.0, count
        if code == "open_violation":
            count = self._count("fleetone.driver.violation", company, [("state", "not in", ["closed", "settled", "cancelled", "waived"])])
            return float(count), 0.0, count
        if code == "contract_expiring":
            count = self._count("fleetone.contract", company, [("is_expiring", "=", True)])
            return float(count), 0.0, count
        if code == "insurance_expiring":
            count = self._count("fleetone.insurance.policy", company, [("is_expiring", "=", True)])
            return float(count), 0.0, count
        if code == "compliance_issue":
            count = self._count("fleetone.compliance.violation", company, [("state", "not in", ["closed", "waived", "cancelled"])])
            return float(count), 0.0, count
        if code == "open_alert":
            count = self._count("fleetone.alert.event", company, [("state", "in", ["open", "acknowledged"])])
            return float(count), 0.0, count
        raise UserError(_("No fixed KPI adapter exists for %s.") % code)

    def refresh_snapshot(self, snapshot_date=None, company=None):
        self._require_manager()
        Snapshot = self.env["fleetone.reporting.kpi.snapshot"].sudo().with_context(**internal_context())
        snapshot_date = snapshot_date or fields.Date.context_today(self)
        created = self.env["fleetone.reporting.kpi.snapshot"]
        for record in self:
            target_company = record._company(company)
            if record.company_id and target_company != record.company_id:
                raise ValidationError(_("A company-specific KPI cannot be refreshed for another company."))
            existing = Snapshot.search([
                ("kpi_id", "=", record.id),
                ("company_id", "=", target_company.id),
                ("snapshot_date", "=", snapshot_date),
            ], limit=1)
            if existing:
                created |= existing
                continue
            value, monetary, count = record._compute_source_value(target_company)
            created |= Snapshot.create({
                "kpi_id": record.id,
                "company_id": target_company.id,
                "snapshot_date": snapshot_date,
                "generated_by_id": self.env.user.id,
                "value": value,
                "monetary_value": monetary,
                "count_value": count,
                "target_value": record.target_value,
                "target_enabled_snapshot": record.target_enabled,
                "direction_snapshot": record.direction,
                "source_record_count": count,
            })
        return created

    def action_refresh_snapshot(self):
        self.refresh_snapshot()
        return True

    def action_view_snapshots(self):
        self.ensure_one()
        action = self.env.ref("fleetone_reporting.action_reporting_kpi_snapshot").read()[0]
        action["domain"] = [("kpi_id", "=", self.id)]
        action["context"] = {"default_kpi_id": self.id}
        return action

    @api.model
    def _cron_refresh_kpi_snapshots(self):
        enabled = str(self.env["ir.config_parameter"].sudo().get_param("fleetone_reporting.auto_kpi_snapshot", "True")).strip().lower()
        if enabled not in {"1", "true", "yes", "on"}:
            return True
        today = fields.Date.context_today(self)
        kpis = self.sudo().search([("active", "=", True)])
        for kpi in kpis:
            if kpi.frequency == "daily" or (kpi.frequency == "weekly" and today.weekday() == 0) or (kpi.frequency == "monthly" and today.day == 1):
                kpi.with_context(**internal_context()).refresh_snapshot(today, kpi.company_id or self.env.company)
        return True



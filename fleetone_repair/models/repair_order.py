

# -*- coding: utf-8 -*-
"""FleetWise-style Repair Order header and lifecycle."""

from odoo import Command, api, fields, models, _
from odoo.tools.float_utils import float_compare
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import _REPAIR_INTERNAL_TOKEN, require_repair_manager, require_repair_user, require_repair_viewer

try:
    from odoo.addons.fleetone_pm.models.common import _PM_OWNER_TOKEN
except Exception:
    _PM_OWNER_TOKEN = None

try:
    from odoo.addons.fleetone_tickler.models.common import _TICKLER_OWNER_TOKEN
except Exception:
    _TICKLER_OWNER_TOKEN = None


class FleetOneRepairOrder(models.Model):
    _name = "fleetone.repair.order"
    _description = "FleetOne Repair Order"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "open_date desc, id desc"

    name = fields.Char(string="Repair Order", required=True, default="New", copy=False, readonly=True, index=True, tracking=True)
    _name_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Repair Order number must be unique per company.",
    )
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    vehicle_id = fields.Many2one(
        "fleet.vehicle", string="Unit", required=True, ondelete="restrict", index=True,
        tracking=True, check_company=True, domain="[('fleetone_unit_id','!=',False)]",
    )
    repair_type = fields.Selection(
        [("inside", "Inside Repair"), ("outside", "Outside Vendor Repair")],
        required=True, default=lambda self: self._default_repair_type(),
        index=True, tracking=True,
    )
    vendor_id = fields.Many2one(
        "fleetone.vendor", string="Outside Repair Vendor", ondelete="restrict", tracking=True,
        check_company=True, domain="[('active','=',True),('is_outside_repair_vendor','=',True)]",
    )
    department_id = fields.Many2one("fleetone.department", ondelete="restrict", tracking=True, domain="[('active','=',True)]")
    location_id = fields.Many2one("fleetone.location", string="Repair Location", ondelete="restrict", tracking=True, domain="[('active','=',True)]")
    tax_code_id = fields.Many2one("fleetone.tax.code", string="Tax Code", ondelete="restrict", tracking=True, domain="[('active','=',True)]")
    responsible_user_id = fields.Many2one("res.users", default=lambda self: self.env.user, tracking=True, ondelete="restrict", domain="[('share','=',False)]", string='Repair Order Owner')
    unit_employee_id = fields.Many2one(
        "fleetone.driver",
        string="Unit Employee / Driver",
        ondelete="restrict",
        tracking=True,
        check_company=True,
        domain="[('company_id','=',company_id),('active','=',True)]",
        help="Operational employee/driver assigned to the Unit; separate from Responsible User and Job mechanic.",
    )
    requestor_id = fields.Many2one(
        "fleetone.driver", string="Requestor", ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id','=',company_id),('active','=',True)]",
    )
    scheduled_date = fields.Datetime(string="Scheduled Start", tracking=True, index=True)
    estimated_completion_date = fields.Datetime(string="Estimated Completion", tracking=True, index=True)
    repair_reason = fields.Char(string="Repair Reason", tracking=True)
    alternate_ro_reference = fields.Char(string="Alternate RO Reference", tracking=True, index=True)
    external_reference = fields.Char(string="External Reference", tracking=True, index=True)
    unit_down = fields.Boolean(string="Unit Down", tracking=True)
    purchase_order_reference = fields.Char(string="PO Reference", tracking=True)
    purchase_order_amount = fields.Monetary(string="PO Amount", currency_field="currency_id", tracking=True)

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("open", "Open"),
            ("in_progress", "In Progress"),
            ("waiting_parts", "Waiting Parts"),
            ("waiting_vendor", "Waiting Vendor"),
            ("ready_to_close", "Ready to Close"),
            ("closed", "Closed"),
            ("cancelled", "Cancelled"),
        ],
        default="draft", required=True, copy=False, index=True, tracking=True,
    )
    open_date = fields.Datetime(default=fields.Datetime.now, required=True, tracking=True, index=True)
    close_date = fields.Datetime(readonly=True, copy=False, tracking=True, index=True)
    reopened_at = fields.Datetime(readonly=True, copy=False)
    reopened_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    reopen_reason = fields.Text(readonly=True, copy=False)
    cancelled_at = fields.Datetime(readonly=True, copy=False)
    cancelled_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    cancel_reason = fields.Text(readonly=True, copy=False)

    odometer_snapshot = fields.Float(string="Odometer / Distance", digits=(16, 2), tracking=True)
    hour_snapshot = fields.Float(string="Hour Meter", digits=(16, 2), tracking=True)
    other_meter_snapshot = fields.Float(string="Other Meter", digits=(16, 2), tracking=True)
    meter_reading_ids = fields.Many2many(
        "fleetone.vehicle.meter.line",
        "fleetone_repair_order_meter_reading_rel",
        "repair_order_id",
        "meter_reading_id",
        string="Posted Meter Readings",
        readonly=True,
        copy=False,
        help="Meter evidence posted through FleetOne Meter when this Repair Order is closed.",
    )
    warranty_note = fields.Text(help="Operator warranty note; the structured Unit coverage snapshot is stored separately below.")
    unit_warranty_state = fields.Selection(
        [("none", "No Warranty"), ("active", "Active"), ("review", "Review Evidence"), ("expired", "Expired")],
        string="Unit Warranty", readonly=True, copy=False, index=True,
    )
    unit_warranty_tier = fields.Selection(
        [("none", "None"), ("standard", "Standard"), ("extended", "Extended")],
        string="Warranty Tier", readonly=True, copy=False,
    )
    unit_warranty_message = fields.Text(string="Warranty Review", readonly=True, copy=False)
    unit_warranty_reference = fields.Char(string="Warranty Reference", readonly=True, copy=False)
    unit_warranty_terms = fields.Text(string="Warranty Terms Snapshot", readonly=True, copy=False)
    unit_warranty_reviewed_at = fields.Datetime(string="Warranty Reviewed At", readonly=True, copy=False)

    unit_highway_tax_code_id = fields.Many2one(
        "fleetone.highway.tax.code", related="vehicle_id.fleetone_highway_tax_code_id",
        string="Unit Highway Tax Code", readonly=True,
    )
    unit_highway_tax_type = fields.Selection(related="vehicle_id.fleetone_highway_tax_code_id.tax_type", string="Highway Tax Type", readonly=True)
    unit_highway_tax_jurisdiction = fields.Char(related="vehicle_id.fleetone_highway_tax_code_id.jurisdiction", string="Highway Tax Jurisdiction", readonly=True)
    unit_highway_tax_frequency = fields.Selection(related="vehicle_id.fleetone_highway_tax_code_id.frequency", string="Highway Tax Frequency", readonly=True)
    unit_highway_tax_currency_id = fields.Many2one("res.currency", related="vehicle_id.fleetone_highway_tax_code_id.currency_id", readonly=True, string='Highway Tax Currency')
    unit_highway_tax_amount = fields.Monetary(related="vehicle_id.fleetone_highway_tax_code_id.standard_amount", currency_field="unit_highway_tax_currency_id", string="Highway Tax Standard Amount", readonly=True)
    unit_highway_tax_weight_class = fields.Char(related="vehicle_id.fleetone_highway_tax_code_id.max_weight_class", string="Highway Tax Weight/Class", readonly=True)
    unit_highway_tax_usage_based = fields.Boolean(related="vehicle_id.fleetone_highway_tax_code_id.require_odometer", string="Highway Tax Uses Odometer", readonly=True)
    unit_highway_tax_logging = fields.Boolean(related="vehicle_id.fleetone_highway_tax_logging", string="Unit Used for Logging", readonly=True)

    inspection_note = fields.Text(string="Inspection / DOT Note")
    notes = fields.Html(sanitize=True)
    default_note_applied = fields.Boolean(copy=False, readonly=True)

    downtime_recorded = fields.Boolean(readonly=True, copy=False)
    part_charge_total = fields.Monetary(compute="_compute_amounts", store=True, currency_field="currency_id", string="Parts Charge before Tax")
    actual_downtime_hours = fields.Float(string="Actual Downtime (Hours)", default=0.0)
    first_service_completed_at = fields.Datetime(readonly=True, copy=False)

    job_ids = fields.One2many("fleetone.repair.job", "repair_order_id", string="Repair Codes / Jobs")
    labor_ids = fields.One2many("fleetone.repair.labor", "repair_order_id", string="Labor / Vendor")
    part_ids = fields.One2many("fleetone.repair.part", "repair_order_id", string="Parts")
    tickler_ids = fields.Many2many(
        "fleetone.vehicle.tickler", "fleetone_repair_order_tickler_rel", "repair_order_id", "tickler_id",
        string="Ticklers", domain="[('vehicle_id','=',vehicle_id),('state','=','open')]",
    )
    pm_schedule_ids = fields.Many2many(
        "fleetone.vehicle.pm.schedule", "fleetone_repair_order_pm_rel", "repair_order_id", "schedule_id",
        string="PM Schedules", domain="[('vehicle_id','=',vehicle_id),('state','=','active')]",
    )
    document_ids = fields.One2many("fleetone.document", "repair_order_id", string="Repair Documents")

    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    labor_total = fields.Monetary(compute="_compute_amounts", store=True, currency_field="currency_id")
    part_total = fields.Monetary(compute="_compute_amounts", store=True, currency_field="currency_id")
    subtotal = fields.Monetary(compute="_compute_amounts", store=True, currency_field="currency_id")
    taxable_amount = fields.Monetary(compute="_compute_amounts", store=True, currency_field="currency_id")
    tax_amount = fields.Monetary(compute="_compute_amounts", store=True, currency_field="currency_id")
    total_amount = fields.Monetary(compute="_compute_amounts", store=True, currency_field="currency_id")

    job_count = fields.Integer(compute="_compute_counts")
    labor_count = fields.Integer(compute="_compute_counts")
    part_count = fields.Integer(compute="_compute_counts")
    part_transaction_count = fields.Integer(compute="_compute_counts")
    update_log_count = fields.Integer(compute="_compute_counts")
    stock_picking_count = fields.Integer(compute="_compute_counts")
    meter_reading_count = fields.Integer(compute="_compute_counts")
    pm_schedule_count = fields.Integer(compute="_compute_counts")
    tickler_count = fields.Integer(compute="_compute_counts")
    document_count = fields.Integer(compute="_compute_counts")

    @api.model
    def _default_repair_type(self):
        """Reuse FleetOne Base System Control instead of owning a second default."""
        raw = self.env["ir.config_parameter"].sudo().get_param(
            "fleetone_base.ro_default_inside", "True"
        )
        inside = str(raw).strip().lower() in {"1", "true", "yes", "on"}
        return "inside" if inside else "outside"

    @api.model
    def _base_default_repair_location(self, company):
        """Resolve FleetOne Base's configured Repair Location Code fail-closed."""
        code = self.env["ir.config_parameter"].sudo().get_param(
            "fleetone_base.ro_default_location_code"
        )
        if not code:
            return self.env["fleetone.location"]
        return self.env["fleetone.location"].search([
            ("code", "=", str(code).strip().upper()),
            ("active", "=", True),
            "|", ("company_id", "=", False), ("company_id", "=", company.id),
        ], limit=1)

    @api.depends(
        "labor_ids.amount",
        "part_ids.subtotal", "part_ids.taxable", "part_ids.charge_amount",
        "tax_code_id.tax_rate",
        "tax_code_id.apply_to_labor",
        "tax_code_id.apply_to_parts",
        "tax_code_id.price_includes_tax",
    )
    def _compute_amounts(self):
        for rec in self:
            labor = sum(rec.labor_ids.mapped("amount"))
            parts = sum(rec.part_ids.mapped("subtotal"))
            subtotal = labor + parts
            tax = rec.tax_code_id
            rate = tax.tax_rate if tax else 0.0
            taxable = 0.0
            if tax and tax.apply_to_labor:
                taxable += labor
            if tax and tax.apply_to_parts:
                taxable += sum(rec.part_ids.filtered("taxable").mapped("subtotal"))

            if tax and tax.price_includes_tax and rate:
                tax_amount = taxable - (taxable / (1.0 + rate / 100.0))
                total = subtotal
            else:
                tax_amount = taxable * rate / 100.0
                total = subtotal + tax_amount

            rec.labor_total = labor
            rec.part_total = parts
            rec.part_charge_total = sum(rec.part_ids.mapped("charge_amount"))
            rec.subtotal = subtotal
            rec.taxable_amount = taxable
            rec.tax_amount = tax_amount
            rec.total_amount = total

    def _compute_counts(self):
        part_tx = self.env["fleetone.repair.part.transaction"]
        log = self.env["fleetone.repair.update.log"]
        picking = self.env["stock.picking"]
        for rec in self:
            rec.job_count = len(rec.job_ids)
            rec.labor_count = len(rec.labor_ids)
            rec.part_count = len(rec.part_ids)
            rec.part_transaction_count = part_tx.search_count([("repair_order_id", "=", rec.id)])
            rec.update_log_count = log.search_count([("repair_order_id", "=", rec.id)])
            rec.stock_picking_count = picking.search_count([("origin", "=", rec.name), ("company_id", "=", rec.company_id.id)])
            rec.meter_reading_count = len(rec.meter_reading_ids)
            rec.pm_schedule_count = len(rec.pm_schedule_ids)
            rec.tickler_count = len(rec.tickler_ids)
            rec.document_count = len(rec.document_ids)

    @api.model_create_multi
    def create(self, vals_list):
        require_repair_user(self.env)
        for vals in vals_list:
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Repair Orders must be created in Draft."))
            vehicle = self.env["fleet.vehicle"].browse(vals.get("vehicle_id")).exists()
            company = self.env["res.company"].browse(vals.get("company_id") or vehicle.company_id.id or self.env.company.id)
            vals.setdefault("company_id", company.id)
            vals.setdefault("repair_type", self._default_repair_type())
            if vehicle:
                vals.setdefault("location_id", (vehicle.fleetone_location_id or self._base_default_repair_location(company)).id or False)
                vals.setdefault("department_id", vehicle.fleetone_department_id.id or False)
            protected = {"close_date", "first_service_completed_at", "first_service_calendar_date", "actual_downtime_hours", "downtime_recorded", "meter_reading_ids", "reopened_at", "reopened_by_id"}
            if protected.intersection(vals):
                raise AccessError(_("Repair audit fields are workflow-controlled."))
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.repair.order") or "New"
        records = super().create(vals_list)
        records._apply_vehicle_defaults()
        records._refresh_unit_warranty_snapshot()
        records._validate_business_scope()
        for rec in records:
            rec._log_update("created", _("Repair Order created."))
        return records

    def write(self, vals):
        internal = self.env.context.get("_fleetone_repair_internal_token") is _REPAIR_INTERNAL_TOKEN
        values = dict(vals)
        if not internal:
            require_repair_user(self.env)
            if "state" in values:
                raise AccessError(_("Repair Order state is controlled by workflow actions."))

            draft_identity_fields = {"vehicle_id", "open_date"}
            if draft_identity_fields.intersection(values):
                for rec in self:
                    has_evidence = bool(
                        rec.job_ids or rec.labor_ids or rec.part_ids or rec.pm_schedule_ids
                        or rec.tickler_ids or rec.meter_reading_ids or rec.part_transaction_count
                        or rec.stock_picking_count
                    )
                    if rec.state != "draft" or has_evidence:
                        raise AccessError(_(
                            "Unit / Open Date may only be corrected while the Repair Order is Draft and has no Job, PM, Tickler, Stock, Meter, or Part evidence."
                        ))

            protected = {
                "name", "company_id", "close_date", "first_service_completed_at", "first_service_calendar_date", "actual_downtime_hours", "downtime_recorded",
                "reopened_at", "reopened_by_id", "reopen_reason",
                "cancelled_at", "cancelled_by_id", "cancel_reason",
                "meter_reading_ids",
                "unit_warranty_state", "unit_warranty_tier", "unit_warranty_message",
                "unit_warranty_reference", "unit_warranty_terms", "unit_warranty_reviewed_at",
            }
            if protected.intersection(values):
                raise AccessError(_("Repair Order identity, audit, and warranty-snapshot fields are workflow-controlled."))
            if any(rec.state in ("closed", "cancelled") for rec in self):
                if set(values) - {"notes"}:
                    raise AccessError(_("Closed/Cancelled Repair Orders are immutable except Notes."))

        vehicle_changed = not internal and "vehicle_id" in values
        result = super().write(values)

        if vehicle_changed:
            for rec in self:
                vehicle = rec.vehicle_id
                sync = {}
                if "department_id" not in values:
                    sync["department_id"] = vehicle.fleetone_department_id.id if vehicle.fleetone_department_id else False
                if "location_id" not in values:
                    location = vehicle.fleetone_location_id or rec._base_default_repair_location(rec.company_id)
                    sync["location_id"] = location.id if location else False
                if "tax_code_id" not in values:
                    sync["tax_code_id"] = vehicle.fleetone_tax_code_id.id if vehicle.fleetone_tax_code_id else False
                if "unit_employee_id" not in values:
                    sync["unit_employee_id"] = vehicle.fleetone_driver_id.id if vehicle.fleetone_driver_id else False
                if "odometer_snapshot" not in values:
                    sync["odometer_snapshot"] = vehicle.odometer or 0.0
                if "hour_snapshot" not in values:
                    sync["hour_snapshot"] = vehicle.fleetone_hour_meter or 0.0
                if "other_meter_snapshot" not in values:
                    sync["other_meter_snapshot"] = vehicle.fleetone_other_meter or 0.0
                if sync:
                    rec.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write(sync)

        if not internal and {"vehicle_id", "open_date", "odometer_snapshot", "hour_snapshot"}.intersection(values):
            self._refresh_unit_warranty_snapshot()
        self._validate_business_scope()
        if not internal and values:
            for rec in self:
                rec._log_update("edited", _("Repair Order fields updated: %s") % ", ".join(sorted(values)))
        return result

    def unlink(self):
        require_repair_manager(self.env)
        if any(rec.state not in ("draft", "cancelled") for rec in self):
            raise UserError(_("Only Draft or Cancelled Repair Orders may be deleted."))
        if any(rec.part_transaction_count or rec.update_log_count for rec in self):
            raise UserError(_(
                "Repair Orders with audit or Part Transaction evidence cannot be deleted. Cancel the RO instead."
            ))
        return super().unlink()

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id(self):
        for rec in self:
            vehicle = rec.vehicle_id
            if vehicle:
                rec.department_id = vehicle.fleetone_department_id
                rec.location_id = vehicle.fleetone_location_id or rec._base_default_repair_location(rec.company_id)
                rec.tax_code_id = vehicle.fleetone_tax_code_id
                rec.odometer_snapshot = vehicle.odometer or 0.0
                rec.hour_snapshot = vehicle.fleetone_hour_meter or 0.0
                rec.other_meter_snapshot = vehicle.fleetone_other_meter or 0.0
                rec.unit_employee_id = vehicle.fleetone_driver_id
                rec._apply_unit_warranty_snapshot_to_cache()

    @api.onchange("open_date", "odometer_snapshot", "hour_snapshot")
    def _onchange_unit_warranty_context(self):
        for rec in self:
            rec._apply_unit_warranty_snapshot_to_cache()

    def _unit_warranty_snapshot_values(self):
        self.ensure_one()
        if not self.vehicle_id:
            return {
                "unit_warranty_state": "none", "unit_warranty_tier": "none",
                "unit_warranty_message": False, "unit_warranty_reference": False,
                "unit_warranty_terms": False, "unit_warranty_reviewed_at": fields.Datetime.now(),
            }
        evaluation = self.vehicle_id.fleetone_evaluate_unit_warranty(
            as_of=self.open_date or fields.Datetime.now(),
            odometer=self.odometer_snapshot,
            hours=self.hour_snapshot,
        )
        return {
            "unit_warranty_state": evaluation.get("state") or "none",
            "unit_warranty_tier": evaluation.get("tier") or "none",
            "unit_warranty_message": evaluation.get("message") or False,
            "unit_warranty_reference": evaluation.get("reference") or False,
            "unit_warranty_terms": evaluation.get("terms") or False,
            "unit_warranty_reviewed_at": fields.Datetime.now(),
        }

    def _apply_unit_warranty_snapshot_to_cache(self):
        for rec in self:
            for field_name, value in rec._unit_warranty_snapshot_values().items():
                rec[field_name] = value

    def _refresh_unit_warranty_snapshot(self):
        for rec in self:
            rec.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write(
                rec._unit_warranty_snapshot_values()
            )
        return True

    def action_refresh_unit_warranty(self):
        require_repair_user(self.env)
        self._refresh_unit_warranty_snapshot()
        return True

    def _apply_vehicle_defaults(self):
        for rec in self:
            vehicle = rec.vehicle_id
            values = {}
            if vehicle:
                if not rec.department_id and vehicle.fleetone_department_id:
                    values["department_id"] = vehicle.fleetone_department_id.id
                if not rec.location_id:
                    location = vehicle.fleetone_location_id or rec._base_default_repair_location(rec.company_id)
                    if location:
                        values["location_id"] = location.id
                if not rec.tax_code_id and vehicle.fleetone_tax_code_id:
                    values["tax_code_id"] = vehicle.fleetone_tax_code_id.id
                if not rec.odometer_snapshot:
                    values["odometer_snapshot"] = vehicle.odometer or 0.0
                if not rec.hour_snapshot:
                    values["hour_snapshot"] = vehicle.fleetone_hour_meter or 0.0
                if not rec.other_meter_snapshot:
                    values["other_meter_snapshot"] = vehicle.fleetone_other_meter or 0.0
                if not rec.unit_employee_id and vehicle.fleetone_driver_id:
                    values["unit_employee_id"] = vehicle.fleetone_driver_id.id
            if not rec.default_note_applied:
                if rec.company_id.fleetone_default_ro_note and not rec.notes:
                    values["notes"] = rec.company_id.fleetone_default_ro_note
                values["default_note_applied"] = True
            if values:
                rec.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write(values)

    @api.constrains(
        "company_id", "vehicle_id", "vendor_id", "department_id", "location_id", "tax_code_id", "repair_type",
        "unit_employee_id", "requestor_id", "scheduled_date", "estimated_completion_date", "purchase_order_amount",
    )
    def _validate_business_scope(self):
        for rec in self:
            if rec.vehicle_id.company_id != rec.company_id:
                raise ValidationError(_("Unit and Repair Order must belong to the same company."))
            if rec.repair_type == "inside" and not rec.location_id:
                raise ValidationError(_("Inside Repair requires a Repair Location."))
            if rec.repair_type == "outside":
                if not rec.vendor_id:
                    raise ValidationError(_("Outside Repair requires an Outside Repair Vendor."))
                if rec.vendor_id.company_id != rec.company_id or not rec.vendor_id.active or not rec.vendor_id.is_outside_repair_vendor:
                    raise ValidationError(_("Outside Repair Vendor must be active, qualified, and company-compatible."))
            if rec.vendor_id and rec.repair_type != "outside":
                raise ValidationError(_("Vendor is only valid for Outside Repair Orders."))
            for master, label in ((rec.department_id, _("Department")), (rec.location_id, _("Location")), (rec.tax_code_id, _("Tax Code"))):
                if master and master.company_id and master.company_id != rec.company_id:
                    raise ValidationError(_("%s must be shared or belong to the Repair Order company.") % label)
            for employee, label in ((rec.unit_employee_id, _("Unit Employee / Driver")), (rec.requestor_id, _("Requestor"))):
                if employee and employee.company_id != rec.company_id:
                    raise ValidationError(_("%s must belong to the Repair Order company.") % label)
            if rec.scheduled_date and rec.estimated_completion_date and rec.estimated_completion_date < rec.scheduled_date:
                raise ValidationError(_("Estimated Completion cannot be earlier than Scheduled Start."))
            if rec.purchase_order_amount < 0:
                raise ValidationError(_("PO Amount cannot be negative."))

    def _set_state(self, state, **extra):
        return self.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write({"state": state, **extra})

    def _log_update(self, event_type, message):
        self.ensure_one()
        return self.env["fleetone.repair.update.log"]._create_from_order(self, event_type, message)

    def _lock_repair(self):
        self.check_access("write")
        self.flush_recordset()
        for rec in self.sorted("id"):
            self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)", ("fleetone.repair.order", rec.id))
        self.invalidate_recordset()
        return True

    def _check_has_jobs(self):
        for rec in self:
            if not rec.job_ids:
                raise UserError(_("Add at least one Repair Code / Job first."))

    def _check_all_jobs_completed(self):
        for rec in self:
            incomplete = rec.job_ids.filtered(lambda job: not job.completed)
            if incomplete:
                raise UserError(_(
                    "Complete every Repair Code / Job before Ready to Close or Close RO. "
                    "Incomplete Jobs: %s"
                ) % ", ".join(incomplete.mapped("repair_code_id.display_name")))

    def action_open(self):
        require_repair_user(self.env)
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft Repair Orders can be opened."))
            rec._check_has_jobs()
            rec.job_ids._validate_job_operation()
            rec._set_state("open")
            rec._log_update("opened", _("Repair Order opened."))
        if len(self) == 1 and not self.env.context.get("fleetone_skip_tickler_prompt"):
            findings = self.env["fleetone.vehicle.tickler"].search([
                ("vehicle_id", "=", self.vehicle_id.id), ("state", "=", "open"),
                ("status", "in", ["warning", "due", "overdue", "escalated"])])
            linked = self.env["fleetone.repair.job"].search([("tickler_id", "in", findings.ids),
                ("repair_order_id.state", "not in", ["closed", "cancelled"])]).mapped("tickler_id")
            findings -= linked
            if findings:
                return {"type": "ir.actions.act_window", "name": _("Open Unit Findings — Select Work to Include"),
                    "res_model": "fleetone.repair.due.tickler.wizard", "view_mode": "form", "target": "new",
                    "context": {"default_vehicle_id": self.vehicle_id.id, "default_repair_order_id": self.id,
                                "default_tickler_ids": [Command.set(findings.ids)]}}
        return True

    def action_start_work(self):
        require_repair_user(self.env)
        for rec in self:
            if rec.state not in ("open", "waiting_parts", "waiting_vendor"):
                raise UserError(_("Only an Open/Waiting Repair Order can start work."))
            rec._set_state("in_progress")
            rec._log_update("work_started", _("Repair work started."))
        return True

    def action_wait_parts(self):
        require_repair_user(self.env)
        for rec in self:
            if rec.state not in ("open", "in_progress"):
                raise UserError(_("Only an Open/In Progress Repair Order can wait for Parts."))
            rec._set_state("waiting_parts")
            rec._log_update("waiting_parts", _("Repair Order is waiting for Parts."))
        return True

    def action_wait_vendor(self):
        require_repair_user(self.env)
        for rec in self:
            if rec.repair_type != "outside" or rec.state not in ("open", "in_progress"):
                raise UserError(_("Waiting Vendor requires an active Outside Repair."))
            rec._set_state("waiting_vendor")
            rec._log_update("waiting_vendor", _("Repair Order is waiting for Vendor."))
        return True

    def action_ready_to_close(self):
        require_repair_user(self.env)
        for rec in self:
            if rec.state not in ("open", "in_progress", "waiting_parts", "waiting_vendor"):
                raise UserError(_("Repair Order cannot be marked Ready to Close from this state."))
            rec._check_has_jobs()
            rec._check_all_jobs_completed()
            rec._set_state("ready_to_close")
            rec._log_update("ready_to_close", _("Repair Order marked Ready to Close."))
        return True

    def action_open_close_wizard(self):
        self.ensure_one()
        require_repair_user(self.env)
        if self.state not in ("open", "in_progress", "waiting_parts", "waiting_vendor", "ready_to_close"):
            raise UserError(_("This Repair Order cannot be closed from its current state."))
        return {
            "type": "ir.actions.act_window", "name": _("Close Repair Order"),
            "res_model": "fleetone.repair.close.wizard", "view_mode": "form", "target": "new",
            "context": {"default_repair_order_id": self.id,
                        "default_odometer": self.odometer_snapshot,
                        "default_hours": self.hour_snapshot,
                        "default_other_meter": self.other_meter_snapshot},
        }

    def _close_from_wizard(self, wizard):
        self.ensure_one()
        require_repair_user(self.env)
        self._lock_repair()
        if self.state == "closed":
            return True
        if self.state not in ("open", "in_progress", "waiting_parts", "waiting_vendor", "ready_to_close"):
            raise UserError(_("Only an active Repair Order can be closed."))
        self.job_ids._validate_job_operation()
        self._check_has_jobs()
        self._check_all_jobs_completed()
        close_at = fields.Datetime.to_datetime(wizard.close_datetime)
        if close_at < self.open_date or close_at > fields.Datetime.now():
            raise ValidationError(_("Actual completion must be between RO opening and now."))
        pending = self.part_ids.filtered(lambda line: line.state not in ("issued", "returned", "cancelled"))
        if pending:
            raise UserError(_("All Part lines must be Issued, Returned, or Cancelled before closing."))

        if wizard.complete_pm:
            schedules = self.job_ids.filtered(
                lambda job: job.completed and job.pm_schedule_id and job.pm_schedule_id.state == "active"
            ).mapped("pm_schedule_id")
            for schedule in schedules:
                if _PM_OWNER_TOKEN is None:
                    raise UserError(_("PM owner capability is unavailable."))
                schedule.complete_from_owner({
                    "completion_date": self._service_calendar_date(close_at),
                    "actual_miles": schedule._unit_distance_to_pm_value(wizard.odometer),
                    "actual_hours": wizard.hours,
                    "actual_other": wizard.other_meter,
                    "source_model": self._name,
                    "source_res_id": self.id,
                    "source_reference": self.name,
                    "note": wizard.note or False,
                }, _PM_OWNER_TOKEN)

        if wizard.resolve_ticklers:
            ticklers = self.job_ids.filtered(
                lambda job: job.completed and job.tickler_id and job.tickler_id.state in ("draft", "open")
            ).mapped("tickler_id")
            for tickler in ticklers:
                if _TICKLER_OWNER_TOKEN is None:
                    raise UserError(_("Tickler owner capability is unavailable."))
                tickler.resolve_from_owner({
                    "note": wizard.note or _("Resolved through Repair Order %s") % self.name,
                    "source_model": self._name,
                    "source_res_id": self.id,
                }, _TICKLER_OWNER_TOKEN)

        if wizard.post_meter_reading:
            meters = self.env["fleetone.vehicle.meter"].search([
                ("vehicle_id", "=", self.vehicle_id.id), ("active", "=", True), ("state", "=", "active")])
            if not meters:
                raise UserError(_("The Unit has no active Meter."))
            readings = self.env["fleetone.vehicle.meter.line"]
            for kind, types in (("odometer", ("odometer",)), ("hours", ("hours",)), ("other", ("other", "cycles"))):
                choices = meters.filtered(lambda meter: meter.meter_type in types)
                if len(choices) > 1:
                    choices = choices.filtered("is_primary")
                if len(choices) > 1 or (not choices and meters.filtered(lambda meter: meter.meter_type in types)):
                    raise UserError(_("Ambiguous active meters for %s. Keep one active choice for that dimension or designate the Unit primary choice.") % kind)
                if not choices:
                    continue
                meter = choices
                lifetime = wizard.odometer if kind == "odometer" else wizard.hours if kind == "hours" else wizard.other_meter
                # Close inputs are Unit lifetime summaries; owner expects physical readings.
                if kind == "odometer" and meter.uom != self.vehicle_id.odometer_unit:
                    lifetime = lifetime / 1.609344 if meter.uom == "miles" else lifetime * 1.609344
                value = lifetime - meter.reading_offset
                previous = self.meter_reading_ids.filtered(lambda line: line.meter_id == meter and line.source == "repair" and line.state == "posted")
                if previous:
                    if float_compare(previous.value, value, precision_digits=4) != 0:
                        raise ValidationError(_("This service already posted a different meter value. Record a correction event."))
                    readings |= previous
                else:
                    readings |= self.env["fleetone.vehicle.meter"].create_reading_from_source(
                        self.vehicle_id, value, reading_date=close_at, source="repair", reference=self.name,
                        post=True, meter=meter, source_model=self._name, source_res_id=self.id)
            self.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write({
                "meter_reading_ids": [Command.link(line.id) for line in readings]})

        self._set_state(
            "closed",
            close_date=close_at,
            actual_downtime_hours=wizard.actual_downtime_hours,
            downtime_recorded=True,
            first_service_completed_at=self.first_service_completed_at or close_at,
            first_service_calendar_date=self._service_calendar_date(close_at),
            odometer_snapshot=wizard.odometer,
            hour_snapshot=wizard.hours,
            other_meter_snapshot=wizard.other_meter,
        )

        # Vendor History is vendor-owned. Repair contributes one idempotent
        # Service/Repair event through the stable vendor helper instead of
        # creating a second vendor-history engine.
        vendors = self.job_ids.mapped("vendor_id") | self.labor_ids.mapped("vendor_id") | self.part_ids.mapped("vendor_id")
        if self.repair_type == "outside" and self.vendor_id:
            vendors |= self.vendor_id
        History = self.env["fleetone.vendor.history"]
        for vendor in vendors:
            amount = sum(self.labor_ids.filtered(lambda line: line.vendor_id == vendor).mapped("amount"))
            amount += sum(self.part_ids.filtered(lambda line: line.vendor_id == vendor).mapped("subtotal"))
            evidence = History.search([("vendor_id", "=", vendor.id), ("event_type", "=", "service"),
                ("source_model", "=", self._name), ("source_res_id", "=", self.id)], limit=1)
            if evidence:
                evidence.write({"amount_total": amount, "summary": _("Repair %s — current cost projection after close/reclose") % self.name})
            else:
                History.log_event(vendor=vendor, event_type="service", reference=self.name,
                    source_model=self._name, source_res_id=self.id, amount_total=amount,
                    vehicle=self.vehicle_id, company=self.company_id,
                    summary=_("Vendor work in Repair Order %s") % self.name)

        self._log_update("closed", _("Repair Order closed."))
        return True

    def action_open_reopen_wizard(self):
        self.ensure_one()
        require_repair_manager(self.env)
        if self.state != "closed" and not (self.state == "in_progress" and self.reopened_at):
            raise UserError(_("Only Closed or already reopened Repair Orders can use this workflow."))
        return {
            "type": "ir.actions.act_window", "name": _("Reopen Repair Order"),
            "res_model": "fleetone.repair.reopen.wizard", "view_mode": "form", "target": "new",
            "context": {"default_repair_order_id": self.id},
        }

    def _reopen_from_wizard(self, wizard):
        self.ensure_one()
        require_repair_manager(self.env)
        self._lock_repair()
        if self.state == "closed":
            self._set_state("in_progress", reopened_at=fields.Datetime.now(), reopened_by_id=self.env.user.id,
                            reopen_reason=wizard.reason, close_date=False)
            self._log_update("reopened", _("RO reopened; stock returns must complete before reclose. PM service evidence is retained."))
        elif self.state != "in_progress" or not self.reopened_at:
            raise UserError(_("Only Closed or already reopened Repair Orders can use this workflow."))
        for line in self.part_ids.filtered(lambda item: item.state == "issued"):
            result = line.action_return()
            if isinstance(result, dict):
                return result
        pending = self.part_ids.filtered(lambda item: item.state == "pending_return")
        if pending:
            return {"type": "ir.actions.act_window", "name": _("Pending RO Stock Returns"),
                    "res_model": "stock.picking", "view_mode": "list,form",
                    "domain": [("id", "in", pending.mapped("picking_id").ids)]}
        return True

    def action_cancel(self):
        require_repair_manager(self.env)
        for rec in self:
            if rec.state == "closed":
                raise UserError(_("Closed Repair Orders must be reopened before cancellation."))
            blocked_parts = rec.part_ids.filtered(
                lambda line: line.state in ("issued", "pending_issue", "pending_return")
            )
            if blocked_parts:
                raise UserError(_(
                    "Resolve pending Stock Pickings and return issued Parts before cancelling the Repair Order."
                ))
            rec._set_state(
                "cancelled", cancelled_at=fields.Datetime.now(),
                cancelled_by_id=self.env.user.id, cancel_reason=_("Cancelled by %s") % self.env.user.display_name,
            )
            rec._log_update("cancelled", _("Repair Order cancelled."))
        return True

    def action_reset_to_draft(self):
        require_repair_manager(self.env)
        for rec in self:
            if rec.state != "cancelled":
                raise UserError(_("Only Cancelled Repair Orders can be reset to Draft."))
            if rec.part_transaction_count:
                raise UserError(_("A Repair Order with Part Transactions cannot be reset to Draft."))
            rec._set_state("draft", cancelled_at=False, cancelled_by_id=False, cancel_reason=False)
            rec._log_update("reset", _("Repair Order reset to Draft."))
        return True

    def action_load_due_pm(self):
        self.ensure_one()
        require_repair_user(self.env)
        self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)", ("fleetone.repair.generation.unit", self.vehicle_id.id))
        self._lock_repair()
        if self.state in ("closed", "cancelled"):
            raise UserError(_("Closed/Cancelled Repair Orders cannot load PM."))
        triggers = self.env["fleetone.vehicle.pm.schedule"].search([
            ("vehicle_id", "=", self.vehicle_id.id), ("state", "=", "active"),
            ("due_status", "in", ["due_soon", "due", "overdue"])])
        ids = set()
        for trigger in triggers:
            ids.update(trigger.get_service_package_payload().get("schedule_ids", []))
        schedules = triggers.browse(sorted(ids)).filtered(lambda item: item.state == "active")
        existing = self.env["fleetone.repair.job"].search([("pm_schedule_id", "in", schedules.ids),
            ("repair_order_id.state", "not in", ["closed", "cancelled"])])
        new = schedules - existing.mapped("pm_schedule_id")
        if new:
            self.write({"pm_schedule_ids": [Command.link(item.id) for item in new],
                "job_ids": [Command.create({"repair_code_id": item.repair_code_id.id, "pm_schedule_id": item.id}) for item in new]})
        self._log_update("pm_loaded", _("%s PM schedules loaded; existing active service identities retained.") % len(new))
        return True

    def action_load_due_ticklers(self):
        self.ensure_one()
        require_repair_user(self.env)
        if self.state in ("closed", "cancelled"):
            raise UserError(_("Closed/Cancelled Repair Orders cannot load Ticklers."))
        candidates = self.env["fleetone.vehicle.tickler"].search([
            ("vehicle_id", "=", self.vehicle_id.id), ("state", "=", "open"),
            ("status", "in", ["warning", "due", "overdue", "escalated"])])
        if not candidates:
            return True
        action = self.env["fleetone.repair.due.tickler.wizard"].create({
            "vehicle_id": self.vehicle_id.id, "repair_order_id": self.id,
            "tickler_ids": [Command.set(candidates.ids)]}).action_create_repair_order()
        self._log_update("ticklers_loaded", _("Selected findings loaded or reused from active Repair Orders."))
        return action

    def action_view_jobs(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Repair Jobs"),"res_model":"fleetone.repair.job","view_mode":"list,form,pivot,graph","domain":[("repair_order_id","=",self.id)]}

    def action_view_labor(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Labor / Vendor Costs"),"res_model":"fleetone.repair.labor","view_mode":"list,form","domain":[("repair_order_id","=",self.id)]}

    def action_view_parts(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Repair Parts"),"res_model":"fleetone.repair.part","view_mode":"list,form","domain":[("repair_order_id","=",self.id)]}

    def action_view_pm_schedules(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("PM Schedules"),"res_model":"fleetone.vehicle.pm.schedule","view_mode":"list,form","domain":[("id","in",self.pm_schedule_ids.ids)]}

    def action_view_ticklers(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Ticklers"),"res_model":"fleetone.vehicle.tickler","view_mode":"list,form","domain":[("id","in",self.tickler_ids.ids)]}

    def action_view_part_transactions(self):
        self.ensure_one()
        require_repair_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("RO Part Transactions"),
                "res_model": "fleetone.repair.part.transaction", "view_mode": "list,form",
                "domain": [("repair_order_id", "=", self.id)]}

    def action_view_update_logs(self):
        self.ensure_one()
        require_repair_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("RO Update Logging"),
                "res_model": "fleetone.repair.update.log", "view_mode": "list,form",
                "domain": [("repair_order_id", "=", self.id)]}

    def action_view_stock_pickings(self):
        self.ensure_one()
        require_repair_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Stock Transfers"),
                "res_model": "stock.picking", "view_mode": "list,form",
                "domain": [("origin", "=", self.name), ("company_id", "=", self.company_id.id)]}

    def action_view_meter_readings(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Repair Meter Readings"),"res_model":"fleetone.vehicle.meter.line","view_mode":"list,form","domain":[("id","in",self.meter_reading_ids.ids)]}

    def action_view_documents(self):
        self.ensure_one()
        require_repair_user(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Repair Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form",
            "domain": [("repair_order_id", "=", self.id)],
            "context": {
                "default_repair_order_id": self.id,
                "default_document_scope": "repair",
                "default_vehicle_id": self.vehicle_id.id,
                "default_company_id": self.company_id.id,
            },
        }

    def action_add_document(self):
        self.ensure_one()
        require_repair_user(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("New Repair Document"),
            "res_model": "fleetone.document",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_repair_order_id": self.id,
                "default_document_scope": "repair",
                "default_vehicle_id": self.vehicle_id.id,
                "default_company_id": self.company_id.id,
            },
        }

    def action_print_repair_order(self):
        self.ensure_one()
        require_repair_viewer(self.env)
        return self.env.ref("fleetone_repair.action_report_repair_order").report_action(self)

    @api.model
    def _cron_stale_open_orders(self):
        threshold = int(self.env["ir.config_parameter"].sudo().get_param("fleetone_repair.stale_days", "7") or 7)
        if threshold <= 0:
            return True
        cutoff = fields.Datetime.subtract(fields.Datetime.now(), days=threshold)
        activity_type = self.env.ref("mail.mail_activity_data_todo", raise_if_not_found=False)
        if not activity_type:
            return True
        model_id = self.env["ir.model"]._get_id(self._name)
        records = self.search([("state", "not in", ["closed", "cancelled"]), ("open_date", "<=", cutoff)])
        for rec in records:
            if not rec.responsible_user_id:
                continue
            duplicate = self.env["mail.activity"].search_count([
                ("res_model_id", "=", model_id), ("res_id", "=", rec.id),
                ("activity_type_id", "=", activity_type.id), ("user_id", "=", rec.responsible_user_id.id),
            ])
            if not duplicate:
                rec.activity_schedule(
                    "mail.mail_activity_data_todo",
                    user_id=rec.responsible_user_id.id,
                    summary=_("Review stale Repair Order %s") % rec.name,
                )
        return True



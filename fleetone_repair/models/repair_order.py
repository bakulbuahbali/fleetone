# -*- coding: utf-8 -*-
"""FleetWise-style Repair Order header and lifecycle."""

from odoo import Command, api, fields, models, _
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
    responsible_user_id = fields.Many2one("res.users", default=lambda self: self.env.user, tracking=True, ondelete="restrict", domain="[('share','=',False)]")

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
    warranty_note = fields.Text()
    inspection_note = fields.Text(string="Inspection / DOT Note")
    notes = fields.Html(sanitize=True)
    default_note_applied = fields.Boolean(copy=False, readonly=True)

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
        "part_ids.subtotal",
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
                taxable += parts

            if tax and tax.price_includes_tax and rate:
                tax_amount = taxable - (taxable / (1.0 + rate / 100.0))
                total = subtotal
            else:
                tax_amount = taxable * rate / 100.0
                total = subtotal + tax_amount

            rec.labor_total = labor
            rec.part_total = parts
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

    @api.model_create_multi
    def create(self, vals_list):
        require_repair_user(self.env)
        for vals in vals_list:
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Repair Orders must be created in Draft."))
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.repair.order") or "New"
        records = super().create(vals_list)
        records._apply_vehicle_defaults()
        records._validate_business_scope()
        for rec in records:
            rec._log_update("created", _("Repair Order created."))
        return records

    def write(self, vals):
        internal = self.env.context.get("_fleetone_repair_internal_token") is _REPAIR_INTERNAL_TOKEN
        if not internal:
            require_repair_user(self.env)
            if "state" in vals:
                raise AccessError(_("Repair Order state is controlled by workflow actions."))
            protected = {
                "name", "company_id", "vehicle_id", "open_date", "close_date",
                "reopened_at", "reopened_by_id", "reopen_reason",
                "cancelled_at", "cancelled_by_id", "cancel_reason",
                "meter_reading_ids",
            }
            if protected.intersection(vals):
                raise AccessError(_("Repair Order identity and audit fields are workflow-controlled."))
            if any(rec.state in ("closed", "cancelled") for rec in self):
                if set(vals) - {"notes"}:
                    raise AccessError(_("Closed/Cancelled Repair Orders are immutable except Notes."))
        result = super().write(vals)
        self._validate_business_scope()
        if not internal and vals:
            for rec in self:
                rec._log_update("edited", _("Repair Order fields updated: %s") % ", ".join(sorted(vals)))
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
            if not rec.default_note_applied:
                if rec.company_id.fleetone_default_ro_note and not rec.notes:
                    values["notes"] = rec.company_id.fleetone_default_ro_note
                values["default_note_applied"] = True
            if values:
                rec.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write(values)

    @api.constrains("company_id", "vehicle_id", "vendor_id", "department_id", "location_id", "tax_code_id", "repair_type")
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

    def _set_state(self, state, **extra):
        return self.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write({"state": state, **extra})

    def _log_update(self, event_type, message):
        self.ensure_one()
        return self.env["fleetone.repair.update.log"]._create_from_order(self, event_type, message)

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
            rec._set_state("open")
            rec._log_update("opened", _("Repair Order opened."))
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
        self._check_has_jobs()
        self._check_all_jobs_completed()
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
                    "completion_date": wizard.close_date,
                    "actual_miles": wizard.odometer,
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
            meter = self.env["fleetone.vehicle.meter"].search([
                ("vehicle_id", "=", self.vehicle_id.id),
                ("is_primary", "=", True),
                ("state", "=", "active"),
                ("active", "=", True),
            ], limit=1)
            if not meter:
                raise UserError(_("The Unit has no active primary Meter to post from Repair."))
            if meter.meter_type == "odometer":
                value = wizard.odometer
            elif meter.meter_type == "hours":
                value = wizard.hours
            else:
                value = wizard.other_meter
            reading = self.env["fleetone.vehicle.meter"].create_reading_from_source(
                self.vehicle_id,
                value,
                reading_date=fields.Datetime.now(),
                source="repair",
                reference=self.name,
                post=True,
            )
            self.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write({
                "meter_reading_ids": [Command.link(reading.id)],
            })

        self._set_state(
            "closed",
            close_date=fields.Datetime.now(),
            odometer_snapshot=wizard.odometer,
            hour_snapshot=wizard.hours,
            other_meter_snapshot=wizard.other_meter,
        )

        # Vendor History is vendor-owned. Repair contributes one idempotent
        # Service/Repair event through the stable vendor helper instead of
        # creating a second vendor-history engine.
        if self.repair_type == "outside" and self.vendor_id:
            History = self.env["fleetone.vendor.history"]
            exists = History.search_count([
                ("vendor_id", "=", self.vendor_id.id),
                ("event_type", "=", "service"),
                ("source_model", "=", self._name),
                ("source_res_id", "=", self.id),
            ])
            if not exists:
                History.log_event(
                    vendor=self.vendor_id,
                    event_type="service",
                    summary=_("Outside Repair Order %s") % self.name,
                    reference=self.name,
                    source_model=self._name,
                    source_res_id=self.id,
                    amount_total=self.total_amount,
                    vehicle=self.vehicle_id,
                    odometer=wizard.odometer,
                    notes=wizard.note or False,
                    responsible=self.responsible_user_id,
                    state="confirmed",
                    direction="out",
                    company=self.company_id,
                )

        self._log_update("closed", _("Repair Order closed."))
        return True

    def action_open_reopen_wizard(self):
        self.ensure_one()
        require_repair_manager(self.env)
        if self.state != "closed":
            raise UserError(_("Only Closed Repair Orders can be reopened."))
        return {
            "type": "ir.actions.act_window", "name": _("Reopen Repair Order"),
            "res_model": "fleetone.repair.reopen.wizard", "view_mode": "form", "target": "new",
            "context": {"default_repair_order_id": self.id},
        }

    def _reopen_from_wizard(self, wizard):
        self.ensure_one()
        require_repair_manager(self.env)
        self._set_state(
            "in_progress", reopened_at=fields.Datetime.now(), reopened_by_id=self.env.user.id,
            reopen_reason=wizard.reason, close_date=False,
        )
        self._log_update("reopened", _("Repair Order reopened; historical PM/Tickler/Stock evidence is retained. Reason: %s") % wizard.reason)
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
        triggers = self.env["fleetone.vehicle.pm.schedule"].search([
            ("vehicle_id", "=", self.vehicle_id.id),
            ("state", "=", "active"),
            ("due_status", "in", ["due", "overdue"]),
        ])
        schedule_ids = set()
        task_by_schedule = {}
        for trigger in triggers:
            payload = trigger.get_service_package_payload()
            schedule_ids.update(payload.get("schedule_ids", []))
            for task in payload.get("tasks", []):
                task_by_schedule[task["schedule_id"]] = task
        schedules = self.env["fleetone.vehicle.pm.schedule"].browse(sorted(schedule_ids)).exists()
        self.pm_schedule_ids = [(6, 0, schedules.ids)]
        existing_schedule_ids = set(self.job_ids.mapped("pm_schedule_id").ids)
        existing_codes = set(self.job_ids.mapped("repair_code_id").ids)
        commands = []
        for schedule in schedules:
            task = task_by_schedule.get(schedule.id, {})
            code_id = task.get("repair_code_id") or schedule.repair_code_id.id
            if schedule.id in existing_schedule_ids or not code_id:
                continue
            # A service-level companion with the same Repair Code must not duplicate work.
            if code_id in existing_codes:
                continue
            commands.append((0, 0, {
                "repair_code_id": code_id,
                "pm_schedule_id": schedule.id,
                "cost_code_id": task.get("cost_code_id") or False,
                "standard_hours": task.get("estimated_hours") or 0.0,
                "description": schedule.repair_code_id.instructions or False,
            }))
            existing_codes.add(code_id)
        if commands:
            self.write({"job_ids": commands})
        self._log_update(
            "pm_loaded",
            _("%s due PM trigger(s) expanded to %s service-package schedule(s).")
            % (len(triggers), len(schedules)),
        )
        return True

    def action_load_due_ticklers(self):
        self.ensure_one()
        require_repair_user(self.env)
        if self.state in ("closed", "cancelled"):
            raise UserError(_("Closed/Cancelled Repair Orders cannot load Ticklers."))
        candidates = self.env["fleetone.vehicle.tickler"].search([
            ("vehicle_id", "=", self.vehicle_id.id), ("state", "=", "open"),
            ("status", "in", ["warning", "due", "overdue", "escalated"]),
        ])
        self.tickler_ids = [(6, 0, candidates.ids)]
        existing_tickler_ids = set(self.job_ids.mapped("tickler_id").ids)
        commands = []
        for tickler in candidates:
            if tickler.id in existing_tickler_ids:
                continue
            commands.append((0, 0, {
                "repair_code_id": tickler.repair_code_id.id,
                "tickler_id": tickler.id,
                "description": tickler.description or tickler.name,
            }))
        if commands:
            self.write({"job_ids": commands})
        self._log_update("ticklers_loaded", _("%s Tickler(s) loaded.") % len(candidates))
        return True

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


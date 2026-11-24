# -*- coding: utf-8 -*-
"""FleetOne Meter Reading evidence."""

import math

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


_READING_INTERNAL_TOKEN = object()


class FleetOneVehicleMeterLine(models.Model):
    _name = "fleetone.vehicle.meter.line"
    _description = "FleetOne Vehicle Meter Reading"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc, id desc"

    _meter_line_non_negative = models.Constraint(
        "CHECK (value >= 0)",
        "Meter Reading value cannot be negative.",
    )
    _meter_tracker_history_uniq = models.Constraint(
        "UNIQUE (tracker_history_id)",
        "A Tracker History record can be linked to only one authoritative Meter Reading.",
    )

    meter_id = fields.Many2one(
        "fleetone.vehicle.meter",
        required=True,
        index=True,
        tracking=True,
        ondelete="restrict",
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        related="meter_id.vehicle_id",
        store=True,
        readonly=True,
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        related="meter_id.company_id",
        store=True,
        readonly=True,
        index=True,
    )
    date = fields.Datetime(
        required=True,
        default=fields.Datetime.now,
        tracking=True,
        index=True,
    )
    value = fields.Float(
        string="Physical Reading",
        required=True,
        digits=(16, 4),
        tracking=True,
    )
    effective_value = fields.Float(
        string="Lifetime Reading",
        digits=(16, 4),
        compute="_compute_effective_value",
        readonly=True,
    )
    delta = fields.Float(
        digits=(16, 4),
        compute="_compute_delta",
        readonly=True,
        help="Physical difference from the previous posted reading on this Meter.",
    )
    effective_delta = fields.Float(
        string="Lifetime Delta",
        digits=(16, 4),
        compute="_compute_delta",
        readonly=True,
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("posted", "Posted"),
            ("void", "Void"),
        ],
        default="draft",
        required=True,
        tracking=True,
        index=True,
        copy=False,
    )
    source = fields.Selection(
        [
            ("manual", "Manual"),
            ("opening", "Opening / Bootstrap"),
            ("replacement", "Meter Replacement"),
            ("replacement_copy", "Replacement Reference Copy"),
            ("tracker", "Tracker Transfer"),
            ("fluid", "Fluid Ticket"),
            ("fuel", "Fuel Ticket"),
            ("pm", "Preventive Maintenance"),
            ("repair", "Repair"),
            ("trip", "Trip"),
            ("import", "Import"),
            ("api", "API / Integration"),
            ("adjustment", "Controlled Adjustment"),
        ],
        default="manual",
        required=True,
        tracking=True,
        index=True,
    )
    reference = fields.Char(tracking=True, index=True)
    note = fields.Text()
    validation_state = fields.Selection(
        [
            ("pending", "Pending"),
            ("valid", "Valid"),
            ("warning", "Warning"),
            ("error", "Error"),
        ],
        default="pending",
        required=True,
        copy=False,
        tracking=True,
        index=True,
    )
    validation_note = fields.Text(copy=False)
    fleet_odometer_id = fields.Many2one(
        "fleet.vehicle.odometer",
        string="Odoo Odometer Entry",
        copy=False,
        readonly=True,
        ondelete="set null",
    )
    fleet_odometer_created_by_meter = fields.Boolean(
        string="Odoo Odometer Created by Meter",
        default=False,
        copy=False,
        readonly=True,
    )
    tracker_history_id = fields.Many2one(
        "fleetone.tracker.history",
        string="Tracker History",
        copy=False,
        index=True,
        ondelete="set null",
    )
    copied_from_reading_id = fields.Many2one(
        "fleetone.vehicle.meter.line",
        string="Copied From Reading",
        copy=False,
        readonly=True,
        ondelete="set null",
    )

    source_model = fields.Char(index=True, readonly=True, copy=False)
    source_res_id = fields.Integer(index=True, readonly=True, copy=False)
    _source_meter_uniq = models.Constraint(
        "UNIQUE(meter_id, source_model, source_res_id)",
        "One meter evidence row is allowed per source document and Meter.",
    )

    submitted_by_id = fields.Many2one(
        "res.users",
        string="Recorded By",
        default=lambda self: self.env.user,
        readonly=True,
    )
    posted_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    posted_at = fields.Datetime(readonly=True, copy=False)
    voided_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    voided_at = fields.Datetime(readonly=True, copy=False)
    void_reason = fields.Text(copy=False, readonly=True)
    document_count = fields.Integer(compute="_compute_document_count")

    # -------------------------------------------------------------------------
    # Security / internal control
    # -------------------------------------------------------------------------
    def _require_meter_user(self):
        if not self.env.su and not self.env.user.has_group("fleetone_meter.group_fleetone_meter_user"):
            raise AccessError(_("FleetOne Meter User access is required."))
        return True

    def _require_meter_manager(self):
        if not self.env.su and not self.env.user.has_group("fleetone_meter.group_fleetone_meter_manager"):
            raise AccessError(_("FleetOne Meter Manager access is required."))
        return True

    def _internal_write(self, values):
        return self.with_context(
            _fleetone_meter_reading_internal_token=_READING_INTERNAL_TOKEN
        ).write(values)

    def _is_internal_write(self):
        return (
            self.env.context.get("_fleetone_meter_reading_internal_token")
            is _READING_INTERNAL_TOKEN
        )

    # -------------------------------------------------------------------------
    # Computes
    # -------------------------------------------------------------------------
    @api.depends("value", "meter_id.reading_offset")
    def _compute_effective_value(self):
        for reading in self:
            reading.effective_value = (
                reading.value + reading.meter_id.reading_offset
                if reading.meter_id
                else reading.value
            )

    @api.depends("meter_id", "date", "value", "state", "meter_id.reading_offset")
    def _compute_delta(self):
        for reading in self:
            previous = reading._get_previous_posted_line()
            if previous:
                reading.delta = reading.value - previous.value
                reading.effective_delta = reading.effective_value - previous.effective_value
            else:
                reading.delta = 0.0
                reading.effective_delta = 0.0

    def _compute_document_count(self):
        document_model = self.env["fleetone.document"]
        for reading in self:
            reading.document_count = document_model.search_count([
                ("meter_reading_id", "=", reading.id)
            ])

    # -------------------------------------------------------------------------
    # ORM guards
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        internal = (
            self.env.context.get("_fleetone_meter_reading_internal_token")
            is _READING_INTERNAL_TOKEN
        )
        if not internal:
            self._require_meter_user()

        clean_vals = []
        for source_vals in vals_list:
            vals = dict(source_vals)
            meter = self.env["fleetone.vehicle.meter"].browse(vals.get("meter_id")).exists()
            if not meter:
                raise ValidationError(_("A valid Meter is required."))
            if not internal and (not meter.active or meter.state != "active"):
                raise ValidationError(_("Readings can only be recorded on an active Meter."))
            if vals.get("value", 0.0) < 0:
                raise ValidationError(_("Meter Reading value cannot be negative."))
            if not internal and vals.get("state", "draft") != "draft":
                raise UserError(_("Create the reading in Draft and use Post."))
            if not internal and any(key in vals for key in (
                "fleet_odometer_id", "fleet_odometer_created_by_meter", "posted_by_id", "posted_at",
                "voided_by_id", "voided_at", "void_reason", "validation_state", "validation_note")):
                raise AccessError(_("Meter posting audit fields are workflow-controlled."))
            if not math.isfinite(float(vals.get("value", 0.0))):
                raise ValidationError(_("Meter Reading must be finite."))
            vals.pop("vehicle_id", None)
            vals.pop("company_id", None)
            clean_vals.append(vals)

        records = super().create(clean_vals)
        records._check_company_scope()
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = self._is_internal_write()

        if not internal:
            self._require_meter_user()
            system_fields = {"fleet_odometer_id", "fleet_odometer_created_by_meter", "posted_by_id", "posted_at",
                             "voided_by_id", "voided_at", "void_reason", "validation_state", "validation_note"}
            if system_fields.intersection(vals):
                raise AccessError(_("Meter posting audit fields are workflow-controlled."))

            if "state" in vals and any(rec.state != vals["state"] for rec in self):
                raise UserError(_("Use Post, Void, or Reset to Draft actions; direct state editing is blocked."))

            protected = {
                "meter_id",
                "vehicle_id",
                "company_id",
                "date",
                "value",
                "source",
                "source_model", "source_res_id",
                "reference",
                "tracker_history_id",
                "fleet_odometer_id",
                "fleet_odometer_created_by_meter",
                "posted_by_id",
                "posted_at",
                "voided_by_id",
                "voided_at",
                "void_reason",
                "validation_state",
                "validation_note",
            }
            if any(rec.state in ("posted", "void") for rec in self) and set(vals) & protected:
                raise UserError(_("Posted/Void Meter evidence is immutable."))

        result = super().write(vals)
        self._check_company_scope()
        return result

    def unlink(self):
        self._require_meter_user()
        if any(reading.state in ("posted", "void") for reading in self):
            raise UserError(_("Posted/Void Meter evidence cannot be deleted."))
        return super().unlink()

    def _check_company_scope(self):
        allowed_company_ids = self.env.companies.ids
        for reading in self:
            if (
                reading.company_id.id not in allowed_company_ids
                and not self.env.is_superuser()
            ):
                raise AccessError(_("The Meter Reading belongs to a company outside your allowed companies."))
        return True

    # -------------------------------------------------------------------------
    # Reading chain / validation
    # -------------------------------------------------------------------------
    def _neighbor_domain(self, previous=True):
        self.ensure_one()
        domain = [("meter_id", "=", self.meter_id.id), ("state", "=", "posted")]
        origin_id = self._origin.id if self._origin else self.id
        saved_id = origin_id if isinstance(origin_id, int) and origin_id > 0 else False
        if saved_id:
            op = "<" if previous else ">"
            domain.extend(["|", ("date", op, self.date),
                           "&", ("date", "=", self.date), ("id", op, saved_id)])
        else:
            # New form rows sort after persisted rows at the same timestamp.
            domain.append(("date", "<=" if previous else ">", self.date))
        return domain

    def _get_previous_posted_line(self):
        self.ensure_one()
        if not self.meter_id or not self.date:
            return self.browse()
        return self.search(self._neighbor_domain(previous=True), order="date desc, id desc", limit=1)

    def _get_next_posted_line(self):
        self.ensure_one()
        if not self.meter_id or not self.date:
            return self.browse()
        return self.search(self._neighbor_domain(previous=False), order="date asc, id asc", limit=1)

    def _resolve_validation_policy(self):
        self.ensure_one()
        rule = self.env["fleetone.meter.rule"]._get_rule_for_meter(self.meter_id)
        if rule:
            return {
                "enforce_increase": rule.enforce_increase,
                "max_jump": rule.max_jump,
                "jump_is_warning": rule.jump_is_warning,
                "allow_backdated": rule.allow_backdated,
                "max_backdate_days": rule.max_backdate_days,
                "rule_id": rule.id,
            }

        params = self.env["ir.config_parameter"].sudo()
        enforce_raw = params.get_param("fleetone_base.enforce_meter_increase", "True")
        max_jump_raw = params.get_param("fleetone_base.max_meter_jump", "1500")
        try:
            max_jump = float(max_jump_raw or 0.0)
        except (TypeError, ValueError):
            max_jump = 1500.0
        return {
            "enforce_increase": str(enforce_raw).strip().lower() not in {"0", "false", "no", "off", ""},
            "max_jump": max_jump,
            "jump_is_warning": True,
            "allow_backdated": True,
            "max_backdate_days": self.company_id.fleetone_meter_default_max_backdate_days or 0,
            "rule_id": False,
        }

    def _evaluate_for_post(self):
        """Return `(validation_state, note)` without changing business values."""
        self.ensure_one()
        if not math.isfinite(self.value) or self.value < 0:
            return "error", _("Meter Reading must be a finite non-negative number.")
        if not self.date:
            return "error", _("Meter Reading Date is required.")

        meter = self.meter_id
        if not meter.active or meter.state != "active":
            return "error", _("Only an active Meter can receive a Posted reading.")

        policy = self._resolve_validation_policy()
        previous = self._get_previous_posted_line()
        next_line = self._get_next_posted_line()

        if previous and policy["enforce_increase"] and self.value < previous.value:
            return "error", _(
                "Meter Reading cannot be lower than the previous Posted reading (%s)."
            ) % previous.value

        if next_line and policy["enforce_increase"] and self.value > next_line.value:
            return "error", _(
                "A back-dated Meter Reading cannot exceed the next Posted reading (%s)."
            ) % next_line.value

        if next_line and not policy["allow_backdated"]:
            return "error", _("Back-dated Meter Readings are disabled by the active Meter Rule.")

        if policy["max_backdate_days"]:
            today = fields.Datetime.now()
            age_days = (today - self.date).days
            if age_days > policy["max_backdate_days"]:
                return "error", _(
                    "The Meter Reading is older than the allowed back-date window of %s days."
                ) % policy["max_backdate_days"]

        delta = self.value - previous.value if previous else 0.0
        if previous and policy["max_jump"] and delta > policy["max_jump"]:
            note = _(
                "Meter jump %.4f exceeds the configured threshold %.4f."
            ) % (delta, policy["max_jump"])
            if policy["jump_is_warning"]:
                return "warning", note
            return "error", note

        if next_line:
            return "valid", _(
                "Back-dated reading is chronologically valid. Recalculate later deltas after posting."
            )
        return "valid", _("Meter Reading validation completed successfully.")

    @api.constrains("source_model", "source_res_id")
    def _check_source_identity_pair(self):
        for reading in self:
            if bool(reading.source_model) != bool(reading.source_res_id):
                raise ValidationError(_("Meter source model and record identity must be provided together."))
            if reading.source_res_id and reading.source_res_id < 0:
                raise ValidationError(_("Meter source record identity must be positive."))

    @api.constrains("meter_id", "date", "value", "state")
    def _check_monotonic_when_posted(self):
        """Backend safety net preserving the predecessor Posted-reading contract."""
        for reading in self.filtered(lambda item: item.state == "posted"):
            validation_state, validation_note = reading._evaluate_for_post()
            if validation_state == "error":
                raise ValidationError(validation_note)

    # -------------------------------------------------------------------------
    # Workflow
    # -------------------------------------------------------------------------
    def action_post(self):
        self._require_meter_user()
        self.check_access("write")
        self.mapped("meter_id")._lock_for_operation()
        self.invalidate_recordset()
        for reading in self.sorted(lambda row: (row.date, row.id)):
            if reading.state == "posted":
                continue
            if reading.state == "void":
                raise UserError(_("A Void reading cannot be posted again; create a correction reading."))

            validation_state, validation_note = reading._evaluate_for_post()
            if validation_state == "error":
                reading._internal_write({
                    "validation_state": "error",
                    "validation_note": validation_note,
                })
                raise ValidationError(validation_note)

            reading._internal_write({
                "state": "posted",
                "validation_state": validation_state,
                "validation_note": validation_note,
                "posted_by_id": self.env.user.id,
                "posted_at": fields.Datetime.now(),
                "voided_by_id": False,
                "voided_at": False,
                "void_reason": False,
            })

            if (
                reading.meter_id.meter_type == "odometer"
                and reading.meter_id.sync_to_fleet_odometer
                and not reading.fleet_odometer_id
            ):
                odometer = self.env["fleet.vehicle.odometer"].create(
                    reading.meter_id._prepare_fleet_odometer_vals(reading)
                )
                reading._internal_write({
                    "fleet_odometer_id": odometer.id,
                    "fleet_odometer_created_by_meter": True,
                })

            reading.meter_id._sync_vehicle_summary()
            reading.meter_id.message_post(
                body=_("Meter Reading %.4f posted for %s.") % (
                    reading.value,
                    fields.Datetime.to_string(reading.date),
                )
            )
        return True

    def action_void(self):
        self._require_meter_user()
        self.check_access("write")
        self.mapped("meter_id")._lock_for_operation()
        self.invalidate_recordset()
        for reading in self:
            if reading.state == "void":
                continue
            if reading.state == "posted":
                reading._require_meter_manager()
                if reading.source == "replacement":
                    raise UserError(_("Replacement closing/opening evidence is immutable. Record a correction instead."))

            if reading.fleet_odometer_id and reading.fleet_odometer_created_by_meter:
                reading.fleet_odometer_id.fleetone_meter_unlink_linked()

            reading._internal_write({
                "state": "void",
                "voided_by_id": self.env.user.id,
                "voided_at": fields.Datetime.now(),
                "validation_note": _("Voided by %s.") % self.env.user.display_name,
                "fleet_odometer_id": False,
                "fleet_odometer_created_by_meter": False,
            })
            reading.meter_id._sync_vehicle_summary()
        return True

    def action_set_to_draft(self):
        """Preserved legacy method; restricted to the latest Posted reading and Manager."""
        self._require_meter_manager()
        self.check_access("write")
        self.mapped("meter_id")._lock_for_operation()
        self.invalidate_recordset()
        for reading in self:
            if reading.source not in ("manual", "adjustment", "api", "import"):
                raise UserError(_("Owner-linked/replacement meter evidence cannot return to Draft. Use a correction event."))
            if reading.state != "posted":
                raise UserError(_("Only a Posted reading can be reset to Draft."))

            latest = reading.meter_id._get_last_posted_line()
            if latest != reading:
                raise UserError(_(
                    "Only the latest Posted reading can be reset. "
                    "Void historical evidence and create a correction instead."
                ))

            if reading.fleet_odometer_id and reading.fleet_odometer_created_by_meter:
                reading.fleet_odometer_id.fleetone_meter_unlink_linked()

            reading._internal_write({
                "state": "draft",
                "validation_state": "pending",
                "validation_note": False,
                "posted_by_id": False,
                "posted_at": False,
                "fleet_odometer_id": False,
                "fleet_odometer_created_by_meter": False,
            })
            reading.meter_id._sync_vehicle_summary()
        return True

    @api.model
    def _create_bootstrap_posted(
        self,
        meter,
        value,
        reading_date,
        existing_fleet_odometer=None,
    ):
        """Create opening evidence during install/bootstrap without user-facing bypass."""
        existing_fleet_odometer = existing_fleet_odometer or self.env["fleet.vehicle.odometer"]
        reading = self.with_context(
            _fleetone_meter_reading_internal_token=_READING_INTERNAL_TOKEN
        ).create({
            "meter_id": meter.id,
            "date": reading_date,
            "value": value,
            "source": "opening",
            "reference": "FleetOne Meter bootstrap",
            "state": "posted",
            "validation_state": "valid",
            "validation_note": _("Opening reading migrated from the existing Unit summary."),
            "posted_by_id": self.env.user.id,
            "posted_at": fields.Datetime.now(),
            "fleet_odometer_id": existing_fleet_odometer.id or False,
            "fleet_odometer_created_by_meter": False,
        })
        meter._sync_vehicle_summary()
        return reading

    # -------------------------------------------------------------------------
    # Smart actions
    # -------------------------------------------------------------------------
    def action_open_meter(self):
        self.ensure_one()
        return self.meter_id.action_open_record()

    def action_open_tracker_history(self):
        self.ensure_one()
        if not self.tracker_history_id:
            return True
        return {
            "type": "ir.actions.act_window",
            "name": _("Tracker History"),
            "res_model": "fleetone.tracker.history",
            "view_mode": "form",
            "res_id": self.tracker_history_id.id,
            "target": "current",
        }

    def action_open_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Reading Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form",
            "domain": [("meter_reading_id", "=", self.id)],
            "context": {
                "default_document_scope": "meter",
                "default_vehicle_id": self.vehicle_id.id,
                "default_meter_id": self.meter_id.id,
                "default_meter_reading_id": self.id,
            },
        }

    def action_new_document(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("New Meter Evidence Document"),
            "res_model": "fleetone.document",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_document_scope": "meter",
                "default_vehicle_id": self.vehicle_id.id,
                "default_meter_id": self.meter_id.id,
                "default_meter_reading_id": self.id,
            },
        }

    def action_open_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Meter Reading"),
            "res_model": "fleetone.vehicle.meter.line",
            "view_mode": "form",
            "res_id": self.id,
            "target": "current",
        }


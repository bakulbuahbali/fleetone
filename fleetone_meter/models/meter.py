# -*- coding: utf-8 -*-
"""Authoritative FleetOne Unit Meter Master.

The canonical Unit remains ``fleet.vehicle``. This model represents a physical
or logical meter installed on that Unit and owns no vehicle identity of its own.
"""

import math

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


_METER_INTERNAL_TOKEN = object()


class FleetOneVehicleMeter(models.Model):
    _name = "fleetone.vehicle.meter"
    _description = "FleetOne Vehicle Meter"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "vehicle_id, sequence, id"

    _vehicle_meter_name_uniq = models.Constraint(
        "UNIQUE (vehicle_id, name)",
        "Meter Name must be unique per Unit.",
    )
    _vehicle_meter_serial_company_uniq = models.Constraint(
        "UNIQUE (company_id, device_serial)",
        "Meter Device Serial must be unique per company.",
    )

    active = fields.Boolean(default=True, tracking=True)
    sequence = fields.Integer(default=10, index=True)
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        required=True,
        index=True,
        tracking=True,
        ondelete="restrict",
    )
    company_id = fields.Many2one(
        "res.company",
        compute="_compute_company_id",
        store=True,
        readonly=True,
        index=True,
    )
    name = fields.Char(required=True, tracking=True, index=True)
    meter_type = fields.Selection(
        [
            ("odometer", "Odometer"),
            ("hours", "Hour Meter"),
            ("cycles", "Cycle Meter"),
            ("other", "Other Meter"),
        ],
        required=True,
        default="odometer",
        tracking=True,
        index=True,
    )
    uom = fields.Selection(
        [
            ("kilometers", "Kilometers"),
            ("miles", "Miles"),
            ("hours", "Hours"),
            ("cycles", "Cycles"),
            ("units", "Units"),
        ],
        string="Unit of Measure",
        required=True,
        default="kilometers",
        tracking=True,
    )
    is_primary = fields.Boolean(
        string="Primary Meter",
        default=False,
        tracking=True,
        index=True,
        help="Only one active Meter Master may be primary for a Unit.",
    )
    state = fields.Selection(
        [
            ("active", "Active"),
            ("replaced", "Replaced"),
            ("retired", "Retired"),
        ],
        default="active",
        required=True,
        tracking=True,
        copy=False,
        index=True,
    )

    device_serial = fields.Char(
        string="Device Serial",
        copy=False,
        tracking=True,
        index=True,
    )
    device_install_date = fields.Date(
        string="Installed On",
        tracking=True,
    )
    device_remove_date = fields.Date(
        string="Removed On",
        tracking=True,
        copy=False,
    )
    reading_offset = fields.Float(
        string="Continuity Offset",
        digits=(16, 4),
        default=0.0,
        tracking=True,
        copy=False,
        help=(
            "Added to physical readings to preserve Unit lifetime progression across "
            "meter replacement. It may be negative when a replacement meter is preloaded."
        ),
    )
    sync_to_fleet_odometer = fields.Boolean(
        string="Sync to Odoo Odometer",
        default=True,
        tracking=True,
        help="Distance Meter postings create traceable Odoo fleet.vehicle.odometer entries.",
    )
    note = fields.Text()

    line_ids = fields.One2many(
        "fleetone.vehicle.meter.line",
        "meter_id",
        string="Readings",
        readonly=True,
    )
    last_line_id = fields.Many2one(
        "fleetone.vehicle.meter.line",
        string="Latest Posted Reading",
        compute="_compute_current_value",
        readonly=True,
    )
    current_value = fields.Float(
        string="Current Physical Reading",
        digits=(16, 4),
        compute="_compute_current_value",
        readonly=True,
    )
    current_effective_value = fields.Float(
        string="Current Lifetime Reading",
        digits=(16, 4),
        compute="_compute_current_value",
        readonly=True,
    )
    current_date = fields.Datetime(
        string="Current Reading Date",
        compute="_compute_current_value",
        readonly=True,
    )
    reading_count = fields.Integer(compute="_compute_counts")
    replacement_count = fields.Integer(compute="_compute_counts")
    document_count = fields.Integer(compute="_compute_counts")
    anomaly_count = fields.Integer(
        compute="_compute_counts",
        search="_search_anomaly_count",
        help="Number of non-void Meter Readings currently marked Warning or Error.",
    )

    # -------------------------------------------------------------------------
    # Security helpers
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
        return self.with_context(_fleetone_meter_internal_token=_METER_INTERNAL_TOKEN).write(values)

    def _is_internal_write(self):
        return self.env.context.get("_fleetone_meter_internal_token") is _METER_INTERNAL_TOKEN

    # -------------------------------------------------------------------------
    # Compute / constraints
    # -------------------------------------------------------------------------
    @api.depends("vehicle_id.company_id")
    def _compute_company_id(self):
        """Preserve the predecessor compute contract; Unit company remains authoritative."""
        for meter in self:
            meter.company_id = meter.vehicle_id.company_id

    @api.depends(
        "reading_offset",
        "line_ids.state",
        "line_ids.date",
        "line_ids.value",
    )
    def _compute_current_value(self):
        line_model = self.env["fleetone.vehicle.meter.line"]
        for meter in self:
            latest = line_model.search(
                [("meter_id", "=", meter.id), ("state", "=", "posted")],
                order="date desc, id desc",
                limit=1,
            )
            meter.last_line_id = latest
            meter.current_value = latest.value if latest else 0.0
            meter.current_effective_value = (
                (latest.value + meter.reading_offset) if latest else meter.reading_offset
            )
            meter.current_date = latest.date if latest else False

    def _compute_counts(self):
        reading_model = self.env["fleetone.vehicle.meter.line"]
        replacement_model = self.env["fleetone.meter.replacement"]
        document_model = self.env["fleetone.document"]
        for meter in self:
            meter.reading_count = reading_model.search_count([("meter_id", "=", meter.id)])
            meter.replacement_count = replacement_model.search_count([
                "|",
                ("old_meter_id", "=", meter.id),
                ("new_meter_id", "=", meter.id),
            ])
            meter.document_count = document_model.search_count([
                "|", "|",
                ("meter_id", "=", meter.id),
                ("meter_reading_id.meter_id", "=", meter.id),
                ("meter_replacement_id.old_meter_id", "=", meter.id),
            ])
            meter.anomaly_count = reading_model.search_count([
                ("meter_id", "=", meter.id),
                ("validation_state", "in", ["warning", "error"]),
                ("state", "!=", "void"),
            ])

    @api.model
    def _search_anomaly_count(self, operator, value):
        """Make the non-stored anomaly counter safely searchable.

        The enterprise search view needs ``anomaly_count > 0``. Keep the counter
        dynamic instead of storing a derived aggregate; translate zero-boundary
        comparisons into the authoritative Reading evidence domain. Unsupported
        arbitrary thresholds are delegated back to the ORM via ``NotImplemented``.
        """
        if operator in ("in", "not in"):
            if not isinstance(value, (list, tuple)) or len(value) != 1:
                return NotImplemented
            value = value[0]
            operator = "=" if operator == "in" else "!="
        try:
            threshold = float(value)
        except (TypeError, ValueError):
            return NotImplemented

        anomalous_meter_ids = self.env["fleetone.vehicle.meter.line"].search([
            ("validation_state", "in", ["warning", "error"]),
            ("state", "!=", "void"),
        ]).mapped("meter_id").ids

        if operator == ">" and threshold == 0.0:
            return [("id", "in", anomalous_meter_ids)]
        if operator == "!=" and threshold == 0.0:
            return [("id", "in", anomalous_meter_ids)]
        if operator == "=" and threshold == 0.0:
            return [("id", "not in", anomalous_meter_ids)]
        if operator == "<=" and threshold == 0.0:
            return [("id", "not in", anomalous_meter_ids)]
        if operator == ">=" and threshold == 1.0:
            return [("id", "in", anomalous_meter_ids)]
        if operator == "<" and threshold == 1.0:
            return [("id", "not in", anomalous_meter_ids)]
        return NotImplemented

    @api.constrains("device_install_date", "device_remove_date")
    def _check_device_dates(self):
        for meter in self:
            if (
                meter.device_install_date
                and meter.device_remove_date
                and meter.device_remove_date < meter.device_install_date
            ):
                raise ValidationError(_("Meter removal date cannot precede installation date."))

    @api.constrains("is_primary", "active", "state", "vehicle_id")
    def _check_primary_meter(self):
        for meter in self.filtered(lambda rec: rec.is_primary and rec.active and rec.state == "active"):
            duplicate = self.search_count([
                ("id", "!=", meter.id),
                ("vehicle_id", "=", meter.vehicle_id.id),
                ("is_primary", "=", True),
                ("active", "=", True),
                ("state", "=", "active"),
            ])
            if duplicate:
                raise ValidationError(_("Only one active primary meter is allowed per Unit."))

    @api.onchange("meter_type", "vehicle_id")
    def _onchange_meter_type_uom(self):
        for meter in self:
            if meter.vehicle_id:
                meter.uom = self._default_uom_for_vehicle(meter.vehicle_id, meter.meter_type)
            meter.sync_to_fleet_odometer = meter.meter_type == "odometer"

    @api.constrains("meter_type", "uom")
    def _check_meter_uom(self):
        allowed = {"odometer": {"kilometers", "miles"}, "hours": {"hours"}, "cycles": {"cycles"}}
        for meter in self:
            if meter.meter_type in allowed and meter.uom not in allowed[meter.meter_type]:
                raise ValidationError(_("Meter Type and Unit of Measure are inconsistent."))

    @api.constrains("reading_offset")
    def _check_offset_finite(self):
        for meter in self:
            if not math.isfinite(meter.reading_offset):
                raise ValidationError(_("Continuity Offset must be a finite number."))

    @api.model_create_multi
    def create(self, vals_list):
        internal = self.env.context.get("_fleetone_meter_internal_token") is _METER_INTERNAL_TOKEN
        if not internal:
            self._require_meter_manager()

        normalized = []
        for source_vals in vals_list:
            vals = dict(source_vals)
            meter_type = vals.get("meter_type", "odometer")
            vehicle = self.env["fleet.vehicle"].browse(vals.get("vehicle_id"))
            if "uom" not in vals and vehicle:
                vals["uom"] = self._default_uom_for_vehicle(vehicle, meter_type)
            if "sync_to_fleet_odometer" not in vals:
                vals["sync_to_fleet_odometer"] = meter_type == "odometer"
            if vals.get("name"):
                vals["name"] = vals["name"].strip()
            if vals.get("device_serial"):
                vals["device_serial"] = vals["device_serial"].strip().upper()
            normalized.append(vals)

        for vehicle_id in sorted({v["vehicle_id"] for v in normalized if v.get("vehicle_id")}):
            self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)", ("fleetone.meter.unit", vehicle_id))
        records = super().create(normalized)
        records._check_vehicle_company_access()
        records._sync_vehicle_summary()
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = self._is_internal_write()

        if not internal:
            protected_state = {"state", "active", "device_remove_date", "is_primary", "reading_offset"}
            if set(vals) & protected_state:
                raise UserError(_(
                    "Use Meter lifecycle/replacement actions; direct lifecycle, primary, "
                    "or continuity changes are blocked."
                ))

            identity_fields = {"vehicle_id", "meter_type", "uom"}
            if set(vals) & identity_fields and any(
                rec.line_ids or rec.replacement_count for rec in self
            ):
                raise UserError(_(
                    "Unit, Meter Type, and UoM cannot be changed after meter evidence exists."
                ))
            self._require_meter_manager()

        if vals.get("device_serial"):
            vals["device_serial"] = vals["device_serial"].strip().upper()

        result = super().write(vals)
        self._check_vehicle_company_access()
        self._sync_vehicle_summary()
        return result

    def unlink(self):
        self._require_meter_manager()
        if any(meter.line_ids or meter.replacement_count for meter in self):
            raise UserError(_(
                "A Meter with readings or replacement evidence cannot be deleted. "
                "Retire it instead."
            ))
        return super().unlink()

    def _check_vehicle_company_access(self):
        allowed_company_ids = self.env.companies.ids
        for meter in self:
            if meter.company_id.id not in allowed_company_ids and not self.env.is_superuser():
                raise AccessError(_("The Meter Unit belongs to a company outside your allowed companies."))
        return True

    # -------------------------------------------------------------------------
    # Source-of-truth helpers
    # -------------------------------------------------------------------------
    def _lock_for_operation(self):
        self.check_access("read")
        self.flush_recordset()
        for vehicle_id in sorted(set(self.mapped("vehicle_id").ids)):
            self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)",
                                ("fleetone.meter.unit", vehicle_id))
        self.invalidate_recordset()
        return True

    def _get_last_posted_line(self):
        self.ensure_one()
        return self.env["fleetone.vehicle.meter.line"].search(
            [("meter_id", "=", self.id), ("state", "=", "posted")],
            order="date desc, id desc",
            limit=1,
        )

    def _prepare_fleet_odometer_vals(self, reading):
        """Prepare native Odoo odometer values using lifetime continuity.

        Odoo's native odometer is the Unit lifetime distance view. A physical
        replacement meter can restart at zero, so the continuity-adjusted value
        is synchronized instead of the raw device value.
        """
        self.ensure_one()
        value = reading.effective_value
        unit_uom = self.vehicle_id.odometer_unit or "kilometers"
        if self.uom != unit_uom:
            value = value * 1.609344 if self.uom == "miles" else value / 1.609344
        return {
            "value": value,
            "date": fields.Datetime.to_datetime(reading.date).date(),
            "vehicle_id": self.vehicle_id.id,
            "driver_id": self.vehicle_id.driver_id.id or False,
            "fleetone_meter_id": self.id,
            "fleetone_meter_reading_id": reading.id,
        }

    def _sync_vehicle_summary(self):
        """Publish active meter lifetime values, including non-primary hours.

        The primary designation remains one per Unit. A secondary hour/cycle
        meter still updates its own Unit dimension; physical values stay on the
        meter itself. Multiple meters of a dimension use primary first, then
        the latest posted evidence, then id as a deterministic tie-breaker.
        """
        for vehicle in self.mapped("vehicle_id"):
            meters = self.search([("vehicle_id", "=", vehicle.id),
                                  ("active", "=", True), ("state", "=", "active")])
            values = {}
            primary = meters.filtered("is_primary")[:1]
            if primary:
                values["fleetone_primary_meter_type"] = (
                    primary.meter_type if primary.meter_type in ("odometer", "hours") else "other")
            for types, field_name in ((("hours",), "fleetone_hour_meter"),
                                      (("cycles", "other"), "fleetone_other_meter")):
                choices = meters.filtered(lambda item: item.meter_type in types)
                with_readings = choices.filtered(lambda item: bool(item.last_line_id))
                if with_readings:
                    chosen = with_readings.sorted(
                        lambda item: (bool(item.is_primary), fields.Datetime.to_string(item.current_date) or "", item.id),
                        reverse=True)[:1]
                    values[field_name] = chosen.current_effective_value
            if values:
                vehicle._fleetone_vehicle_internal_write(values)
        return True

    @api.model
    def _default_uom_for_vehicle(self, vehicle, meter_type):
        if meter_type == "odometer":
            return vehicle.odometer_unit or "kilometers"
        if meter_type == "hours":
            return "hours"
        if meter_type == "cycles":
            return "cycles"
        return "units"

    @api.model
    def _provision_for_vehicle(self, vehicle):
        """Provision one primary Meter for a FleetOne-managed Unit if none exists."""
        vehicle = vehicle.sudo().exists()
        if not vehicle or not vehicle.fleetone_unit_id:
            return self.browse()
        existing = self.sudo().search([("vehicle_id", "=", vehicle.id)], limit=1)
        if existing:
            return existing

        base_type = vehicle.fleetone_primary_meter_type or "odometer"
        meter_type = base_type if base_type in ("odometer", "hours") else "other"
        meter = self.sudo().with_context(
            _fleetone_meter_internal_token=_METER_INTERNAL_TOKEN
        ).create({
            "vehicle_id": vehicle.id,
            "name": {
                "odometer": _("Primary Odometer"),
                "hours": _("Primary Hour Meter"),
                "other": _("Primary Other Meter"),
            }[meter_type],
            "meter_type": meter_type,
            "uom": self._default_uom_for_vehicle(vehicle, meter_type),
            "is_primary": True,
            "sync_to_fleet_odometer": meter_type == "odometer",
            "device_install_date": vehicle.fleetone_in_service_date or vehicle.acquisition_date,
        })

        value = 0.0
        existing_odometer = self.env["fleet.vehicle.odometer"].sudo().browse()
        if meter_type == "odometer":
            value = vehicle.odometer or 0.0
            existing_odometer = self.env["fleet.vehicle.odometer"].sudo().search(
                [("vehicle_id", "=", vehicle.id)], order="date desc, id desc", limit=1,
            )
        elif meter_type == "hours":
            value = vehicle.fleetone_hour_meter or 0.0
        else:
            value = vehicle.fleetone_other_meter or 0.0

        if value:
            self.env["fleetone.vehicle.meter.line"].sudo()._create_bootstrap_posted(
                meter=meter,
                value=value,
                reading_date=fields.Datetime.now(),
                existing_fleet_odometer=existing_odometer,
            )
        return meter

    @api.model
    def action_sync_missing_from_vehicle_master(self):
        """Create missing primary Meter Masters for existing FleetOne-managed Units."""
        self._require_meter_manager()
        domain = [("fleetone_unit_id", "!=", False)]
        if not self.env.su:
            domain.append(("company_id", "in", self.env.companies.ids))
        vehicles = self.env["fleet.vehicle"].search(domain)
        created = self.browse()
        for vehicle in vehicles:
            had_meter = bool(self.sudo().search_count([("vehicle_id", "=", vehicle.id)]))
            meter = self._provision_for_vehicle(vehicle)
            if meter and not had_meter:
                created |= meter
        return created

    # -------------------------------------------------------------------------
    # Lifecycle / UI actions
    # -------------------------------------------------------------------------
    def action_set_primary(self):
        self._require_meter_manager()
        self.check_access("write")
        self._lock_for_operation()
        for meter in self:
            if meter.state != "active" or not meter.active:
                raise UserError(_("Only an active Meter can become the primary Meter."))
            other = self.search([
                ("vehicle_id", "=", meter.vehicle_id.id),
                ("id", "!=", meter.id),
                ("is_primary", "=", True),
            ])
            if other:
                other._internal_write({"is_primary": False})
            meter._internal_write({"is_primary": True})
            meter._sync_vehicle_summary()
        return True

    def action_retire(self):
        self._require_meter_manager()
        self.check_access("write")
        self._lock_for_operation()
        for meter in self:
            if meter.state == "replaced":
                raise UserError(_("A replaced Meter is already closed by replacement evidence."))
            if meter.state == "retired":
                continue
            meter._internal_write({
                "state": "retired",
                "active": False,
                "is_primary": False,
                "device_remove_date": fields.Date.context_today(meter),
            })
        return True

    def action_reactivate(self):
        self._require_meter_manager()
        self.check_access("write")
        self._lock_for_operation()
        for meter in self:
            if meter.state == "replaced":
                raise UserError(_("A replaced Meter cannot be reactivated."))
            meter._internal_write({
                "state": "active",
                "active": True,
                "device_remove_date": False,
            })
        return True

    def action_record_reading(self):
        self.ensure_one()
        self._require_meter_user()
        return {
            "type": "ir.actions.act_window",
            "name": _("Record Meter Reading"),
            "res_model": "fleetone.vehicle.meter.line",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_meter_id": self.id,
                "default_vehicle_id": self.vehicle_id.id,
                "default_date": fields.Datetime.now(),
                "default_source": "manual",
            },
        }

    def action_replace_meter(self):
        self.ensure_one()
        self._require_meter_manager()
        if self.state != "active" or not self.active:
            raise UserError(_("Only an active Meter can be replaced."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Create New Meter"),
            "res_model": "fleetone.wiz.create.new.meter",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_meter_id": self.id,
                "default_vehicle_id": self.vehicle_id.id,
            },
        }

    def action_open_readings(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Meter Readings"),
            "res_model": "fleetone.vehicle.meter.line",
            "view_mode": "list,form",
            "domain": [("meter_id", "=", self.id)],
            "context": {"default_meter_id": self.id},
        }

    def action_open_replacements(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Meter Replacements"),
            "res_model": "fleetone.meter.replacement",
            "view_mode": "list,form",
            "domain": [
                "|",
                ("old_meter_id", "=", self.id),
                ("new_meter_id", "=", self.id),
            ],
        }

    def action_open_unit(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit"),
            "res_model": "fleet.vehicle",
            "view_mode": "form",
            "res_id": self.vehicle_id.id,
            "target": "current",
        }

    def action_open_odometer_entries(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Odoo Odometer Entries"),
            "res_model": "fleet.vehicle.odometer",
            "view_mode": "list,form",
            "domain": [("fleetone_meter_id", "=", self.id)],
        }

    def action_open_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Meter Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form",
            "domain": [
                "|", "|",
                ("meter_id", "=", self.id),
                ("meter_reading_id.meter_id", "=", self.id),
                ("meter_replacement_id.old_meter_id", "=", self.id),
            ],
            "context": {
                "default_document_scope": "meter",
                "default_vehicle_id": self.vehicle_id.id,
                "default_meter_id": self.id,
            },
        }

    def action_open_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Meter"),
            "res_model": "fleetone.vehicle.meter",
            "view_mode": "form",
            "res_id": self.id,
            "target": "current",
        }

    # -------------------------------------------------------------------------
    # Future downstream service contract
    # -------------------------------------------------------------------------
    @api.model
    def create_reading_from_source(
        self, vehicle, value, reading_date=None, source="api", reference=None,
        post=False, meter=None, source_model=None, source_res_id=None,
    ):
        """Record the explicit meter, or the primary meter for legacy callers.

        Supplying source_model + source_res_id gives one evidence row per
        source document / selected meter. Repeated calls reuse the same evidence;
        changed values require a new correction identity.
        """
        self._require_meter_user()
        vehicle.ensure_one()
        vehicle.check_access("read")
        if not self.env.su and vehicle.company_id not in self.env.companies:
            raise AccessError(_("Meter source Unit is outside your allowed companies."))
        if meter is None:
            meter = self.search([("vehicle_id", "=", vehicle.id), ("is_primary", "=", True),
                                 ("state", "=", "active"), ("active", "=", True)], limit=1)
        else:
            meter = self.browse(meter) if isinstance(meter, int) else meter
        if not meter:
            raise UserError(_("The Unit has no selected active Meter."))
        meter.ensure_one()
        meter.check_access("read")
        if meter.vehicle_id != vehicle or not meter.active or meter.state != "active":
            raise ValidationError(_("Selected Meter must be active and belong to the source Unit."))
        if bool(source_model) != bool(source_res_id):
            raise ValidationError(_("Provide both source model and source record identity."))
        meter._lock_for_operation()
        Line = self.env["fleetone.vehicle.meter.line"]
        if source_model:
            if source_model not in self.env.registry.models:
                raise ValidationError(_("Source model is not available."))
            document = self.env[source_model].browse(source_res_id).exists()
            if not document:
                raise ValidationError(_("Source record does not exist."))
            document.check_access("read")
            if "company_id" in document._fields and document.company_id and document.company_id != vehicle.company_id:
                raise ValidationError(_("Meter source document belongs to another company."))
            if "vehicle_id" in document._fields and document.vehicle_id and document.vehicle_id != vehicle:
                raise ValidationError(_("Meter source document belongs to another Unit."))
            existing = Line.search([("meter_id", "=", meter.id),
                                    ("source_model", "=", source_model), ("source_res_id", "=", source_res_id)], limit=1)
            if existing:
                if (existing.value != value or existing.source != source
                    or (reading_date and existing.date != fields.Datetime.to_datetime(reading_date))):
                    raise ValidationError(_("Source meter evidence already exists with different values. Create a correction event."))
                if existing.state == "void":
                    raise UserError(_("Voided source evidence cannot be reposted."))
                if post and existing.state == "draft":
                    existing.action_post()
                return existing
        reading = Line.create({"meter_id": meter.id, "date": reading_date or fields.Datetime.now(),
                               "value": value, "source": source, "reference": reference,
                               "source_model": source_model or False, "source_res_id": source_res_id or False})
        if post:
            reading.action_post()
        return reading

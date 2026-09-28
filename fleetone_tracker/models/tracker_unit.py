# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetoneTrackerUnit(models.Model):
    _name = "fleetone.tracker.unit"
    _description = "FleetOne Tracker Unit"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "name, id"

    _fleetone_tracker_unit_vehicle_uniq = models.Constraint(
        "unique(vehicle_id)",
        "Each vehicle can only have one tracker unit."
    )

    # Current-location snapshots are evidence of a Transfer Unit operation.
    # They are intentionally not writable through generic RPC/write calls.
    _TRANSFER_SNAPSHOT_FIELDS = {
        "current_location_id",
        "current_location_type",
        "current_location_code",
        "current_location_name",
        "current_partner_id",
        "current_start_datetime",
        "last_transfer_datetime",
        "last_transfer_note",
    }
    _WORKFLOW_FIELDS = {"status"}
    _TRANSFER_BILLING_FIELDS = {
        "billing_enabled",
        "billing_cycle",
        "billing_rate",
        "billing_minimum_amount",
    }

    # =========================================================
    # Core Identity
    # =========================================================

    name = fields.Char(
        string="Tracker Unit",
        compute="_compute_name",
        store=True,
        index=True,
    )
    active = fields.Boolean(
        string="Active",
        default=True,
        tracking=True,
    )
    vehicle_id = fields.Many2one(
        comodel_name="fleet.vehicle",
        string="Vehicle / Equipment",
        required=True,
        ondelete="cascade",
        index=True,
        tracking=True,
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        related="vehicle_id.company_id",
        store=True,
        readonly=True,
        index=True,
    )
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )

    # Snapshot helper fields to avoid hard assumptions on custom/inherited fields
    vehicle_name = fields.Char(
        string="Vehicle Name",
        related="vehicle_id.name",
        store=True,
        readonly=True,
    )
    vehicle_license_plate = fields.Char(
        string="License Plate",
        related="vehicle_id.license_plate",
        store=True,
        readonly=True,
    )

    # =========================================================
    # Status / Current Position
    # =========================================================

    tracker_enabled = fields.Boolean(
        string="Tracker Enabled",
        default=True,
        tracking=True,
        help="Enable or disable tracker operations for this unit.",
    )
    status = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("active", "Active"),
            ("hold", "On Hold"),
            ("retired", "Retired"),
        ],
        string="Status",
        default="active",
        required=True,
        tracking=True,
    )
    current_location_id = fields.Many2one(
        comodel_name="fleetone.tracker.location",
        string="Current Location",
        tracking=True,
        help="Current active location of the unit. This should normally be updated by the transfer process.",
    )
    current_location_type = fields.Selection(
        selection=[
            ("customer", "Customer"),
            ("vendor", "Vendor"),
            ("location", "Location"),
            ("shop", "Shop"),
            ("yard", "Yard"),
            ("other", "Other"),
        ],
        string="Current Location Type",
        tracking=True,
        help="Snapshot of the active location type for easier searching and reporting.",
    )
    current_location_code = fields.Char(
        string="Current Location Code",
        tracking=True,
        help="Optional snapshot code of the current location.",
    )
    current_location_name = fields.Char(
        string="Current Location Name",
        tracking=True,
        help="Optional snapshot name of the current location.",
    )
    current_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Related Partner",
        tracking=True,
        help="Optional partner related to the current location.",
    )
    current_start_datetime = fields.Datetime(
        string="Current Location Start",
        tracking=True,
        help="The start datetime for the unit at the current location.",
    )
    last_transfer_datetime = fields.Datetime(
        string="Last Transfer Datetime",
        tracking=True,
        readonly=True,
    )
    last_transfer_note = fields.Text(
        string="Last Transfer Note",
        tracking=True,
    )

    # =========================================================
    # Billing
    # =========================================================

    billing_enabled = fields.Boolean(
        string="Billing Enabled",
        default=False,
        tracking=True,
        help="Enable billing calculation for the current location stay.",
    )
    billing_cycle = fields.Selection(
        selection=[
            ("hour", "Per Hour"),
            ("day", "Per Day"),
            ("week", "Per Week"),
            ("month", "Per Month"),
            ("fixed", "Fixed"),
        ],
        string="Billing Cycle",
        default="day",
        required=True,
        tracking=True,
    )
    billing_rate = fields.Monetary(
        string="Billing Rate",
        currency_field="currency_id",
        tracking=True,
        help="Billing rate used to estimate how much this unit should have earned while at the current location.",
    )
    billing_minimum_amount = fields.Monetary(
        string="Minimum Billing Amount",
        currency_field="currency_id",
        help="Optional minimum charge floor for the current stay.",
    )
    billing_notes = fields.Text(
        string="Billing Notes",
        help="Internal notes about billing for this unit.",
    )
    current_duration_hours = fields.Float(
        string="Current Duration (Hours)",
        compute="_compute_current_duration_metrics",
        digits=(16, 2),
    )
    current_duration_days = fields.Float(
        string="Current Duration (Days)",
        compute="_compute_current_duration_metrics",
        digits=(16, 2),
    )
    current_earned_amount = fields.Monetary(
        string="Estimated Earned Amount",
        currency_field="currency_id",
        compute="_compute_current_earned_amount",
        help="Estimated earning amount based on current duration and billing rate.",
    )

    # =========================================================
    # Location History
    # =========================================================

    history_ids = fields.One2many(
        comodel_name="fleetone.tracker.history",
        inverse_name="tracker_unit_id",
        string="Tracker History",
    )
    history_count = fields.Integer(
        string="History Count",
        compute="_compute_history_count",
    )

    note = fields.Text(
        string="Internal Notes",
        help="General operational notes for this tracker unit.",
    )

    # =========================================================
    # Compute
    # =========================================================

    @api.depends("vehicle_id", "vehicle_id.name", "vehicle_id.license_plate")
    def _compute_name(self):
        for record in self:
            if not record.vehicle_id:
                record.name = False
                continue

            name_parts = []
            if record.vehicle_id.name:
                name_parts.append(record.vehicle_id.name)
            if record.vehicle_id.license_plate:
                name_parts.append("[%s]" % record.vehicle_id.license_plate)

            record.name = " ".join(name_parts) if name_parts else _("Tracker Unit")

    @api.depends("current_start_datetime")
    def _compute_current_duration_metrics(self):
        now = fields.Datetime.now()
        for record in self:
            duration_hours = 0.0
            duration_days = 0.0

            if record.current_start_datetime:
                delta = now - record.current_start_datetime
                total_seconds = max(delta.total_seconds(), 0.0)
                duration_hours = total_seconds / 3600.0
                duration_days = total_seconds / 86400.0

            record.current_duration_hours = duration_hours
            record.current_duration_days = duration_days

    @api.depends(
        "billing_enabled",
        "billing_cycle",
        "billing_rate",
        "billing_minimum_amount",
        "current_start_datetime",
    )
    def _compute_current_earned_amount(self):
        now = fields.Datetime.now()
        for record in self:
            amount = 0.0

            if record.billing_enabled and record.billing_rate and record.current_start_datetime:
                delta = now - record.current_start_datetime
                total_seconds = max(delta.total_seconds(), 0.0)
                hours = total_seconds / 3600.0
                days = total_seconds / 86400.0
                weeks = days / 7.0
                months = days / 30.0

                if record.billing_cycle == "hour":
                    amount = hours * record.billing_rate
                elif record.billing_cycle == "day":
                    amount = days * record.billing_rate
                elif record.billing_cycle == "week":
                    amount = weeks * record.billing_rate
                elif record.billing_cycle == "month":
                    amount = months * record.billing_rate
                elif record.billing_cycle == "fixed":
                    amount = record.billing_rate

                if record.billing_minimum_amount and amount < record.billing_minimum_amount:
                    amount = record.billing_minimum_amount

            record.current_earned_amount = amount

    def _compute_history_count(self):
        grouped = self.env["fleetone.tracker.history"].read_group(
            domain=[("tracker_unit_id", "in", self.ids)],
            fields=["tracker_unit_id"],
            groupby=["tracker_unit_id"],
        )
        mapped_counts = {
            group["tracker_unit_id"][0]: group["tracker_unit_id_count"]
            for group in grouped
            if group.get("tracker_unit_id")
        }
        for record in self:
            record.history_count = mapped_counts.get(record.id, 0)

    # =========================================================
    # Constraints
    # =========================================================

    @api.constrains("current_start_datetime", "last_transfer_datetime")
    def _check_transfer_dates(self):
        for record in self:
            if (
                record.current_start_datetime
                and record.last_transfer_datetime
                and record.current_start_datetime > record.last_transfer_datetime + timedelta(days=3650)
            ):
                raise ValidationError(
                    _("Current location start looks invalid compared to last transfer datetime.")
                )

    @api.constrains("vehicle_id")
    def _check_vehicle_is_fleetone_unit(self):
        for record in self:
            if (
                record.vehicle_id
                and "fleetone_unit_id" in record.vehicle_id._fields
                and not record.vehicle_id.fleetone_unit_id
            ):
                raise ValidationError(
                    _("Tracker Master can only be linked to a FleetOne-managed Unit.")
                )

    @api.constrains("billing_rate", "billing_minimum_amount")
    def _check_billing_values(self):
        for record in self:
            if record.billing_rate < 0:
                raise ValidationError(_("Billing Rate cannot be negative."))
            if record.billing_minimum_amount < 0:
                raise ValidationError(_("Minimum Billing Amount cannot be negative."))

    # =========================================================
    # ORM Overrides
    # =========================================================

    @api.model_create_multi
    def create(self, vals_list):
        # Context flags are client-controlled, so the create gate also requires
        # a superuser environment. Only private synchronization helpers elevate.
        if not (self.env.su and self.env.context.get("allow_tracker_unit_create")):
            raise UserError(
                _(
                    "You cannot create Tracker Unit records manually. "
                    "Tracker Unit records must be synchronized from Vehicle Master."
                )
            )

        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        if "vehicle_id" in vals and not self.env.context.get("allow_tracker_unit_relink"):
            raise UserError(
                _("You cannot change Vehicle / Equipment directly on a Tracker Unit.")
            )

        protected = self._TRANSFER_SNAPSHOT_FIELDS.intersection(vals)
        if protected and not (
            self.env.su and self.env.context.get("fleetone_tracker_transfer_write")
        ):
            raise UserError(
                _("Current tracker location can only be changed through Transfer Unit.")
            )

        if self._WORKFLOW_FIELDS.intersection(vals) and not (
            self.env.su and self.env.context.get("fleetone_tracker_workflow_write")
        ):
            raise UserError(
                _("Tracker Unit status can only be changed through its workflow actions.")
            )
        return super().write(vals)

    def unlink(self):
        if not (self.env.su and self.env.context.get("allow_tracker_unit_unlink")):
            raise UserError(
                _(
                    "You cannot delete Tracker Unit records manually. "
                    "Archive them instead, or remove them through controlled synchronization."
                )
            )
        return super().unlink()

    # =========================================================
    # Name Search / Display
    # =========================================================

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])

        if name:
            domain = [
                "|",
                "|",
                ("name", operator, name),
                ("vehicle_name", operator, name),
                ("vehicle_license_plate", operator, name),
            ] + domain

        return super().name_search(
            name=name,
            domain=domain,
            operator=operator,
            limit=limit,
        )

    # =========================================================
    # Synchronization Helpers
    # =========================================================

    @api.model
    def _prepare_tracker_unit_vals_from_vehicle(self, vehicle):
        return {
            "vehicle_id": vehicle.id,
            "active": getattr(vehicle, "active", True),
        }

    @api.model
    def _sync_tracker_unit_from_vehicle(self, vehicle):
        # Private synchronization is intentionally narrow and elevated so a
        # normal Fleet operation is not broken by Tracker Unit ACLs.
        tracker_unit_sudo = self.sudo().search([("vehicle_id", "=", vehicle.id)], limit=1)
        vals = self._prepare_tracker_unit_vals_from_vehicle(vehicle)

        if tracker_unit_sudo:
            tracker_unit_sudo.with_context(allow_tracker_unit_relink=True).write(vals)
            return self.browse(tracker_unit_sudo.id)

        created = self.sudo().with_context(allow_tracker_unit_create=True).create([vals])
        return self.browse(created.id)

    @api.model
    def action_sync_all_from_vehicle_master(self):
        self._check_tracker_manager()
        vehicles = self.env["fleet.vehicle"].search([
            ("fleetone_unit_id", "!=", False),
            ("active", "=", True),
        ])
        tracker_units = self.browse()

        for vehicle in vehicles:
            tracker_units |= self._sync_tracker_unit_from_vehicle(vehicle)

        action = self.env.ref(
            "fleetone_tracker.action_fleetone_tracker_unit",
            raise_if_not_found=False,
        )
        if action:
            result = action.read()[0]
            if tracker_units:
                result["domain"] = [("id", "in", tracker_units.ids)]
            return result

        return True

    @api.model
    def action_sync_missing_from_vehicle_master(self):
        self._check_tracker_manager()
        existing_vehicle_ids = self.search([]).mapped("vehicle_id").ids
        vehicles = self.env["fleet.vehicle"].search([
            ("id", "not in", existing_vehicle_ids),
            ("fleetone_unit_id", "!=", False),
            ("active", "=", True),
        ])

        created_units = self.browse()
        for vehicle in vehicles:
            created_units |= self._sync_tracker_unit_from_vehicle(vehicle)

        action = self.env.ref(
            "fleetone_tracker.action_fleetone_tracker_unit",
            raise_if_not_found=False,
        )
        if action:
            result = action.read()[0]
            if created_units:
                result["domain"] = [("id", "in", created_units.ids)]
            return result

        return True

    def action_sync_from_vehicle(self):
        self._check_tracker_manager()
        for record in self:
            record._sync_tracker_unit_from_vehicle(record.vehicle_id)
        return True

    # =========================================================
    # Business Helpers
    # =========================================================

    def _check_tracker_manager(self):
        if self.env.su:
            return True
        if not (
            self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_manager")
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_admin")
        ):
            raise UserError(_("Only a FleetOne Tracker Manager may perform this action."))

    def action_hold(self):
        self._check_tracker_manager()
        self.sudo().with_context(fleetone_tracker_workflow_write=True).write({"status": "hold"})
        return True

    def action_activate(self):
        self._check_tracker_manager()
        self.sudo().with_context(fleetone_tracker_workflow_write=True).write({"status": "active"})
        return True

    def action_retire(self):
        self._check_tracker_manager()
        self.sudo().with_context(fleetone_tracker_workflow_write=True).write(
            {"status": "retired", "tracker_enabled": False}
        )
        return True

    def action_reset_to_draft(self):
        self._check_tracker_manager()
        self.sudo().with_context(fleetone_tracker_workflow_write=True).write({"status": "draft"})
        return True

    def _apply_transfer_snapshot(self, vals):
        """Private transfer primitive; public UI/RPC cannot call underscore methods."""
        allowed_fields = self._TRANSFER_SNAPSHOT_FIELDS
        safe_vals = {key: value for key, value in vals.items() if key in allowed_fields}
        if safe_vals:
            self.sudo().with_context(fleetone_tracker_transfer_write=True).write(safe_vals)
        return True

    def _apply_transfer_billing_snapshot(self, vals):
        """Apply only billing defaults selected by a trusted transfer workflow."""
        safe_vals = {
            key: value
            for key, value in vals.items()
            if key in self._TRANSFER_BILLING_FIELDS
        }
        if safe_vals:
            self.sudo().write(safe_vals)
        return True

    def action_update_current_location_snapshot(self, vals):
        """Compatibility API retained, but not a manual location-change shortcut."""
        if not self.env.su:
            raise UserError(
                _("Current tracker location must be changed through Transfer Unit.")
            )
        return self._apply_transfer_snapshot(vals)

    # =========================================================
    # Smart Buttons / Navigation
    # =========================================================

    def action_open_vehicle(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Vehicle / Equipment"),
            "res_model": "fleet.vehicle",
            "view_mode": "form",
            "res_id": self.vehicle_id.id,
            "target": "current",
        }

    def action_open_history(self):
        self.ensure_one()
        action = self.env.ref(
            "fleetone_tracker.action_fleetone_tracker_history",
            raise_if_not_found=False,
        )
        if not action:
            return True

        result = action.read()[0]
        result["domain"] = [("tracker_unit_id", "=", self.id)]
        result["context"] = {
            "default_tracker_unit_id": self.id,
            "search_default_tracker_unit_id": self.id,
        }
        return result

    def action_open_transfer_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Transfer Unit"),
            "res_model": "fleetone.transfer.unit.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_tracker_unit_id": self.id,
                "default_vehicle_id": self.vehicle_id.id,
                "default_company_id": self.company_id.id,
                "default_current_location_id": self.current_location_id.id,
                "default_current_location_type": self.current_location_type,
                "default_current_location_code": self.current_location_code,
                "default_current_location_name": self.current_location_name,
            },
        }

    # =========================================================
    # Utility
    # =========================================================

    @api.model
    def _ensure_tracker_unit_for_vehicle(self, vehicle):
        """
        Safe helper for other modules / inherits.
        Accepts a fleet.vehicle record and returns the matching tracker unit,
        creating it through controlled context if missing.
        """
        if not vehicle:
            return self.browse()

        tracker_unit = self.search([("vehicle_id", "=", vehicle.id)], limit=1)
        if tracker_unit:
            return tracker_unit

        return self._sync_tracker_unit_from_vehicle(vehicle)


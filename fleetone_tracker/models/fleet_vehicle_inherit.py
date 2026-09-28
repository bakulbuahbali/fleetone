# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    # =========================================================
    # Level 1 — Safe Core Tracker Fields
    # =========================================================

    _TRACKER_OWNED_INPUT_FIELDS = {
        "tracker_enabled",
        "prepared_for_transfer_wizard",
        "prepared_for_tool_tracker",
        "prepared_for_tracker_reporting",
    }

    def _check_tracker_owned_vehicle_input(self, vals):
        if self.env.su or not (self._TRACKER_OWNED_INPUT_FIELDS & set(vals)):
            return True
        if not (
            self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_manager")
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_admin")
        ):
            raise UserError(
                _("Only a Tracker Manager may change FleetOne Tracker controls on a vehicle.")
            )
        return True


    tracker_enabled = fields.Boolean(
        string="Tracker Enabled",
        default=True,
        tracking=True,
        help="Enable FleetOne tracker integration for this vehicle.",
    )
    tracker_unit_id = fields.Many2one(
        comodel_name="fleetone.tracker.unit",
        string="Tracker Unit",
        compute="_compute_tracker_fields",
        search="_search_tracker_unit_id",
        help="Related FleetOne tracker unit for this vehicle.",
    )
    current_tracker_location_id = fields.Many2one(
        comodel_name="fleetone.tracker.location",
        string="Current Tracker Location",
        compute="_compute_tracker_fields",
        search="_search_current_tracker_location_id",
        help="Current operational tracker location derived from FleetOne tracker data.",
    )
    current_tracker_location_code = fields.Char(
        string="Current Tracker Location Code",
        compute="_compute_tracker_fields",
        help="Technical code of the current tracker location.",
    )
    current_tracker_location_name = fields.Char(
        string="Current Tracker Location Name",
        compute="_compute_tracker_fields",
        help="Display name snapshot of the current tracker location.",
    )
    tracker_history_count = fields.Integer(
        string="Tracker History Count",
        compute="_compute_tracker_counts",
        help="Number of FleetOne tracker history records linked to this vehicle.",
    )
    tracker_open_history_count = fields.Integer(
        string="Open Tracker History Count",
        compute="_compute_tracker_counts",
        help="Number of open FleetOne tracker history records linked to this vehicle.",
    )
    tracker_last_start_datetime = fields.Datetime(
        string="Last Tracker Start Datetime",
        compute="_compute_tracker_last_activity",
        help="Start datetime of the latest tracker history entry.",
    )
    tracker_last_end_datetime = fields.Datetime(
        string="Last Tracker End Datetime",
        compute="_compute_tracker_last_activity",
        help="End datetime of the latest tracker history entry.",
    )
    tracker_should_have_earned = fields.Monetary(
        string="Tracker Should Have Earned",
        currency_field="currency_id",
        compute="_compute_tracker_last_activity",
        help="Latest should-have-earned amount from FleetOne tracker history.",
    )
    tracker_status = fields.Selection(
        selection=[
            ("not_linked", "Not Linked"),
            ("idle", "Idle"),
            ("in_location", "In Location"),
            ("closed", "Closed"),
        ],
        string="Tracker Status",
        compute="_compute_tracker_status",
        help="Operational tracker status derived from tracker unit/history linkage.",
    )

    # =========================================================
    # Level 2 — Safe Integration Placeholders / Preparation
    # =========================================================

    prepared_for_transfer_wizard = fields.Boolean(
        string="Prepared for Transfer Wizard",
        default=True,
        help=(
            "Safe placeholder indicating this vehicle exposes the minimum tracker "
            "hooks needed by transfer wizard flow."
        ),
    )
    prepared_for_tool_tracker = fields.Boolean(
        string="Prepared for Tool Tracker",
        default=True,
        help=(
            "Safe placeholder indicating this vehicle is ready for future tool-kit "
            "and tool-assignment integration."
        ),
    )
    prepared_for_tracker_reporting = fields.Boolean(
        string="Prepared for Tracker Reporting",
        default=True,
        help=(
            "Safe placeholder indicating this vehicle exposes tracker summary values "
            "for future reporting and dashboard layers."
        ),
    )

    # =========================================================
    # Runtime Model/Field Safety Helpers
    # =========================================================

    @api.model
    def _tracker_unit_model_exists(self):
        return "fleetone.tracker.unit" in self.env

    @api.model
    def _tracker_history_model_exists(self):
        return "fleetone.tracker.history" in self.env

    @api.model
    def _get_tracker_unit_model(self):
        if self._tracker_unit_model_exists():
            return self.env["fleetone.tracker.unit"]
        return False

    @api.model
    def _get_tracker_history_model(self):
        if self._tracker_history_model_exists():
            return self.env["fleetone.tracker.history"]
        return False

    @api.model
    def _tracker_unit_supports_vehicle_link(self):
        tracker_unit_model = self._get_tracker_unit_model()
        return bool(tracker_unit_model and "vehicle_id" in tracker_unit_model._fields)

    @api.model
    def _tracker_unit_supports_current_location(self):
        tracker_unit_model = self._get_tracker_unit_model()
        return bool(tracker_unit_model and "current_location_id" in tracker_unit_model._fields)

    @api.model
    def _tracker_unit_supports_company(self):
        tracker_unit_model = self._get_tracker_unit_model()
        return bool(tracker_unit_model and "company_id" in tracker_unit_model._fields)

    @api.model
    def _tracker_unit_supports_code(self):
        tracker_unit_model = self._get_tracker_unit_model()
        return bool(tracker_unit_model and "code" in tracker_unit_model._fields)

    @api.model
    def _tracker_unit_supports_name(self):
        tracker_unit_model = self._get_tracker_unit_model()
        return bool(tracker_unit_model and "name" in tracker_unit_model._fields)

    @api.model
    def _tracker_unit_supports_active(self):
        tracker_unit_model = self._get_tracker_unit_model()
        return bool(tracker_unit_model and "active" in tracker_unit_model._fields)

    @api.model
    def _tracker_history_supports_tracker_unit(self):
        tracker_history_model = self._get_tracker_history_model()
        return bool(tracker_history_model and "tracker_unit_id" in tracker_history_model._fields)

    @api.model
    def _tracker_history_supports_state(self):
        tracker_history_model = self._get_tracker_history_model()
        return bool(tracker_history_model and "state" in tracker_history_model._fields)

    @api.model
    def _tracker_history_supports_should_have_earned(self):
        tracker_history_model = self._get_tracker_history_model()
        return bool(tracker_history_model and "should_have_earned" in tracker_history_model._fields)

    @api.model
    def _tracker_history_supports_start_datetime(self):
        tracker_history_model = self._get_tracker_history_model()
        return bool(tracker_history_model and "start_datetime" in tracker_history_model._fields)

    @api.model
    def _tracker_history_supports_end_datetime(self):
        tracker_history_model = self._get_tracker_history_model()
        return bool(tracker_history_model and "end_datetime" in tracker_history_model._fields)

    # =========================================================
    # Core Lookup Helpers
    # =========================================================

    def _find_tracker_unit(self):
        self.ensure_one()

        tracker_unit_model = self._get_tracker_unit_model()
        if not tracker_unit_model or not self._tracker_unit_supports_vehicle_link():
            return tracker_unit_model

        domain = [("vehicle_id", "=", self.id)]
        if self._tracker_unit_supports_active():
            domain = [("active", "=", True)] + domain

        return tracker_unit_model.search(domain, limit=1)

    def _get_tracker_history_domain(self):
        self.ensure_one()

        tracker_unit = self._find_tracker_unit()
        if not tracker_unit or not self._tracker_history_supports_tracker_unit():
            return [("id", "=", 0)]

        return [("tracker_unit_id", "=", tracker_unit.id)]

    def _get_open_tracker_history_domain(self):
        self.ensure_one()

        domain = self._get_tracker_history_domain()
        if domain == [("id", "=", 0)]:
            return domain

        if self._tracker_history_supports_state():
            domain = domain + [("state", "=", "open")]
        return domain

    def _get_latest_tracker_history(self):
        self.ensure_one()

        tracker_history_model = self._get_tracker_history_model()
        if not tracker_history_model or not self._tracker_history_supports_tracker_unit():
            return tracker_history_model

        domain = self._get_tracker_history_domain()
        if domain == [("id", "=", 0)]:
            return tracker_history_model

        order = "create_date desc"
        if self._tracker_history_supports_start_datetime():
            order = "start_datetime desc, create_date desc"

        return tracker_history_model.search(domain, limit=1, order=order)

    def _get_open_tracker_history(self):
        self.ensure_one()

        tracker_history_model = self._get_tracker_history_model()
        if not tracker_history_model or not self._tracker_history_supports_tracker_unit():
            return tracker_history_model

        domain = self._get_open_tracker_history_domain()
        if domain == [("id", "=", 0)]:
            return tracker_history_model

        order = "create_date desc"
        if self._tracker_history_supports_start_datetime():
            order = "start_datetime desc, create_date desc"

        return tracker_history_model.search(domain, limit=1, order=order)

    # =========================================================
    # Compute
    # =========================================================

    def _compute_tracker_fields(self):
        for vehicle in self:
            tracker_unit = vehicle._find_tracker_unit()

            vehicle.tracker_unit_id = tracker_unit or False

            current_location = False
            if tracker_unit and self._tracker_unit_supports_current_location():
                current_location = tracker_unit.current_location_id

            vehicle.current_tracker_location_id = current_location or False
            vehicle.current_tracker_location_code = current_location.code if current_location else False
            vehicle.current_tracker_location_name = (
                current_location.display_name or current_location.name
                if current_location else False
            )

    def _compute_tracker_counts(self):
        tracker_history_model = self._get_tracker_history_model()

        for vehicle in self:
            vehicle.tracker_history_count = 0
            vehicle.tracker_open_history_count = 0

            if not tracker_history_model or not self._tracker_history_supports_tracker_unit():
                continue

            domain_all = vehicle._get_tracker_history_domain()
            domain_open = vehicle._get_open_tracker_history_domain()

            if domain_all != [("id", "=", 0)]:
                vehicle.tracker_history_count = tracker_history_model.search_count(domain_all)
            if domain_open != [("id", "=", 0)]:
                vehicle.tracker_open_history_count = tracker_history_model.search_count(domain_open)

    def _compute_tracker_last_activity(self):
        for vehicle in self:
            latest_history = vehicle._get_latest_tracker_history()

            vehicle.tracker_last_start_datetime = False
            vehicle.tracker_last_end_datetime = False
            vehicle.tracker_should_have_earned = 0.0

            if not latest_history:
                continue

            if self._tracker_history_supports_start_datetime():
                vehicle.tracker_last_start_datetime = latest_history.start_datetime
            if self._tracker_history_supports_end_datetime():
                vehicle.tracker_last_end_datetime = latest_history.end_datetime
            if self._tracker_history_supports_should_have_earned():
                vehicle.tracker_should_have_earned = latest_history.should_have_earned

    def _compute_tracker_status(self):
        for vehicle in self:
            tracker_unit = vehicle._find_tracker_unit()
            open_history = vehicle._get_open_tracker_history()
            latest_history = vehicle._get_latest_tracker_history()

            if not tracker_unit:
                vehicle.tracker_status = "not_linked"
            elif open_history and vehicle.current_tracker_location_id:
                vehicle.tracker_status = "in_location"
            elif latest_history:
                vehicle.tracker_status = "closed"
            else:
                vehicle.tracker_status = "idle"

    # =========================================================
    # Search Helpers
    # =========================================================

    @api.model
    def _search_tracker_unit_id(self, operator, value):
        tracker_unit_model = self._get_tracker_unit_model()
        if not tracker_unit_model or not self._tracker_unit_supports_vehicle_link():
            return [("id", "=", 0)]

        units = tracker_unit_model.search([("id", operator, value)])
        return [("id", "in", units.mapped("vehicle_id").ids)]

    @api.model
    def _search_current_tracker_location_id(self, operator, value):
        tracker_unit_model = self._get_tracker_unit_model()
        if (
            not tracker_unit_model
            or not self._tracker_unit_supports_vehicle_link()
            or not self._tracker_unit_supports_current_location()
        ):
            return [("id", "=", 0)]

        units = tracker_unit_model.search([("current_location_id", operator, value)])
        return [("id", "in", units.mapped("vehicle_id").ids)]

    # =========================================================
    # Tracker Unit Provisioning Helpers
    # =========================================================

    def _prepare_tracker_unit_vals(self):
        self.ensure_one()
        return {
            "vehicle_id": self.id,
            "active": self.active and self.tracker_enabled,
            "tracker_enabled": self.tracker_enabled,
        }

    def _ensure_tracker_unit_exists(self):
        tracker_unit_model = self._get_tracker_unit_model()
        if not tracker_unit_model or not self._tracker_unit_supports_vehicle_link():
            return tracker_unit_model

        for vehicle in self.filtered(
            lambda v: v.tracker_enabled
            and v.active
            and bool(getattr(v, "fleetone_unit_id", False))
        ):
            existing = vehicle._find_tracker_unit()
            if existing:
                continue

            vals = vehicle._prepare_tracker_unit_vals()
            if vals and vals.get("vehicle_id"):
                tracker_unit_model.sudo().with_context(allow_tracker_unit_create=True).create(vals)
        return True

    def _sync_tracker_unit_vehicle_metadata(self):
        # Tracker identity/company/name are related to fleet.vehicle and therefore
        # must not be written redundantly. Only tracker-owned writable flags sync.
        for vehicle in self:
            tracker_unit = vehicle._find_tracker_unit()
            if tracker_unit:
                tracker_unit.sudo().write({
                    "active": vehicle.active and vehicle.tracker_enabled,
                    "tracker_enabled": vehicle.tracker_enabled,
                })
        return True

    # =========================================================
    # ORM Overrides
    # =========================================================

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._check_tracker_owned_vehicle_input(vals)
        vehicles = super().create(vals_list)
        vehicles._ensure_tracker_unit_exists()
        vehicles._sync_tracker_unit_vehicle_metadata()
        return vehicles

    def write(self, vals):
        self._check_tracker_owned_vehicle_input(vals)
        result = super().write(vals)

        tracked_fields = {
            "license_plate",
            "company_id",
            "active",
            "tracker_enabled",
            "model_id",
            "driver_id",
        }
        if set(vals.keys()) & tracked_fields:
            self._ensure_tracker_unit_exists()
            self._sync_tracker_unit_vehicle_metadata()

        return result

    # =========================================================
    # Smart Actions
    # =========================================================

    def action_open_tracker_unit(self):
        self.ensure_one()

        tracker_unit = self._find_tracker_unit()
        if not tracker_unit:
            return True

        return {
            "type": "ir.actions.act_window",
            "name": _("Tracker Unit"),
            "res_model": "fleetone.tracker.unit",
            "view_mode": "form",
            "res_id": tracker_unit.id,
            "target": "current",
        }

    def action_open_tracker_history(self):
        self.ensure_one()

        tracker_history_model = self._get_tracker_history_model()
        if not tracker_history_model or not self._tracker_history_supports_tracker_unit():
            return True

        action = self.env.ref(
            "fleetone_tracker.action_fleetone_tracker_history",
            raise_if_not_found=False,
        )
        if not action:
            return {
                "type": "ir.actions.act_window",
                "name": _("Tracker History"),
                "res_model": "fleetone.tracker.history",
                "view_mode": "list,form",
                "domain": self._get_tracker_history_domain(),
                "context": {
                    "default_tracker_unit_id": self.tracker_unit_id.id if self.tracker_unit_id else False,
                    "search_default_tracker_unit_id": self.tracker_unit_id.id if self.tracker_unit_id else False,
                },
            }

        result = action.read()[0]
        result["domain"] = self._get_tracker_history_domain()
        result["context"] = {
            "default_tracker_unit_id": self.tracker_unit_id.id if self.tracker_unit_id else False,
            "search_default_tracker_unit_id": self.tracker_unit_id.id if self.tracker_unit_id else False,
        }
        return result

    def action_open_current_tracker_location(self):
        self.ensure_one()

        if not self.current_tracker_location_id:
            return True

        return {
            "type": "ir.actions.act_window",
            "name": _("Current Tracker Location"),
            "res_model": "fleetone.tracker.location",
            "view_mode": "form",
            "res_id": self.current_tracker_location_id.id,
            "target": "current",
        }

    def action_create_tracker_unit(self):
        if not (
            self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_manager")
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_admin")
        ):
            raise UserError(_("Only a Tracker Manager may rebuild a missing Tracker Unit."))
        tracker_unit_model = self._get_tracker_unit_model()
        if not tracker_unit_model:
            return True

        for vehicle in self:
            if not vehicle.tracker_enabled:
                raise UserError(
                    _("Tracker is disabled for vehicle %s.") % (vehicle.display_name or vehicle.name)
                )

        self._ensure_tracker_unit_exists()

        if len(self) == 1:
            return self.action_open_tracker_unit()
        return True

    # =========================================================
    # Payload / Summary Helpers
    # =========================================================

    def _prepare_vehicle_tracker_payload(self):
        self.ensure_one()

        return {
            "vehicle_id": self.id,
            "vehicle_name": self.display_name or self.name,
            "company_id": self.company_id.id,
            "license_plate": self.license_plate,
            "tracker_enabled": self.tracker_enabled,
            "tracker_unit_id": self.tracker_unit_id.id if self.tracker_unit_id else False,
            "current_tracker_location_id": self.current_tracker_location_id.id if self.current_tracker_location_id else False,
            "current_tracker_location_code": self.current_tracker_location_code,
            "current_tracker_location_name": self.current_tracker_location_name,
            "tracker_history_count": self.tracker_history_count,
            "tracker_open_history_count": self.tracker_open_history_count,
            "tracker_last_start_datetime": (
                self.tracker_last_start_datetime.isoformat()
                if self.tracker_last_start_datetime else False
            ),
            "tracker_last_end_datetime": (
                self.tracker_last_end_datetime.isoformat()
                if self.tracker_last_end_datetime else False
            ),
            "tracker_should_have_earned": self.tracker_should_have_earned,
            "tracker_status": self.tracker_status,
        }

    # =========================================================
    # Level 3 — Future Integration Hook Remarks
    # =========================================================

    # =========================================================
    # FUTURE INTEGRATION HOOKS
    # =========================================================
    # TODO[FleetOne]:
    # Target addon: fleetone_assignment
    # Suggested future file: fleetone_assignment/models/fleet_vehicle_inherit_tracker.py
    # Candidate logic:
    # - derive operational assignment/base logic from current_tracker_location_id
    # - sync vehicle assignment closeout with tracker transfer workflow
    # Warning:
    # - assignment-owned business bridge must live in fleetone_assignment.
    #
    # TODO[FleetOne]:
    # Target addon: fleetone_tool
    # Suggested future file: fleetone_tool/models/fleet_vehicle_inherit_tracker.py
    # Candidate logic:
    # - smart button for toolkit and tool assignment by vehicle
    # - summarize assigned tools alongside tracker status
    # Warning:
    # - tool-owned bridge must live in fleetone_tool, not here.
    #
    # TODO[FleetOne]:
    # Target addon: fleetone_reporting
    # Suggested future file: fleetone_reporting/models/fleet_vehicle_inherit_tracker.py
    # Candidate logic:
    # - aggregate tracker history KPI by vehicle
    # - compare utilization and should-have-earned across vehicle groups
    # Warning:
    # - reporting-owned aggregate logic must live in fleetone_reporting.
    #
    # TODO[FleetOne]:
    # Target addon: fleetone_mobile
    # Suggested future file: fleetone_mobile/models/fleet_vehicle_inherit_tracker.py
    # Candidate logic:
    # - mobile check-in / check-out by vehicle
    # - quick tracker location update from mobile UI
    # Warning:
    # - mobile-owned bridge must live in fleetone_mobile.


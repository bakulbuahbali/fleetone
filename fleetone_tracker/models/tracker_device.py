# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneVehicleTrackerDevice(models.Model):
    _name = "fleetone.vehicle.tracker.device"
    _description = "FleetOne Vehicle Tracker Device"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "code, name, id"

    # Odoo 19 replacement for the two legacy _sql_constraints handed off by
    # fleetone_vehicle. Null identifiers remain allowed; populated values are unique.
    _fleetone_tracker_device_imei_uniq = models.Constraint(
        "unique(imei)",
        "Tracker IMEI must be unique.",
    )
    _fleetone_tracker_device_serial_uniq = models.Constraint(
        "unique(serial_number)",
        "Tracker Serial Number must be unique.",
    )

    _WORKFLOW_FIELDS = {"active", "state", "status", "remove_date", "uninstall_date"}

    active = fields.Boolean(default=True, tracking=True)
    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, index=True, tracking=True, copy=False)
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company,
        index=True, tracking=True,
    )
    serial_number = fields.Char(index=True, tracking=True, copy=False)
    imei = fields.Char(index=True, tracking=True, copy=False)
    sim_number = fields.Char(index=True, tracking=True)
    provider_id = fields.Many2one(
        "res.partner", string="Service Provider", tracking=True,
        domain="[('company_id', 'in', [False, company_id])]",
    )
    vendor_id = fields.Many2one(
        "res.partner", string="Purchase Vendor", tracking=True,
        domain="[('company_id', 'in', [False, company_id])]",
    )
    model_name = fields.Char(tracking=True)
    purchase_date = fields.Date(tracking=True)
    warranty_end_date = fields.Date(tracking=True)
    description = fields.Text()
    notes = fields.Text()
    responsible_id = fields.Many2one(
        "res.users", string="Responsible", default=lambda self: self.env.user,
        tracking=True,
    )

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("available", "Available"),
            ("installed", "Installed"),
            ("maintenance", "Maintenance"),
            ("retired", "Retired"),
        ],
        default="draft", required=True, index=True, tracking=True,
    )
    status = fields.Selection(
        [("active", "Active"), ("inactive", "Inactive"), ("retired", "Retired")],
        default="active", required=True, index=True, tracking=True,
    )

    install_date = fields.Date(compute="_compute_current_assignment", store=True)
    remove_date = fields.Date(tracking=True, string='Device Removal Date')
    uninstall_date = fields.Date(related="remove_date", readonly=False, store=True, string="Device Removal Date (Compatibility)")

    assignment_ids = fields.One2many(
        "fleetone.vehicle.tracker.assignment", "device_id",
        string="Assignment History", readonly=True,
    )
    history_ids = fields.One2many(
        "fleetone.vehicle.tracker.history", "device_id",
        string="Device Event History", readonly=True,
    )
    current_assignment_id = fields.Many2one(
        "fleetone.vehicle.tracker.assignment",
        compute="_compute_current_assignment", store=True,
    )
    current_vehicle_id = fields.Many2one(
        "fleet.vehicle", compute="_compute_current_assignment", store=True,
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle", string="Vehicle (Compatibility)",
        compute="_compute_vehicle_alias", inverse="_inverse_vehicle_id",
    )
    current_vehicle_display = fields.Char(
        compute="_compute_current_vehicle_display",
    )
    is_active_installation = fields.Boolean(
        compute="_compute_is_active_installation",
    )

    last_ping_datetime = fields.Datetime(index=True, tracking=True)
    last_latitude = fields.Float(digits=(10, 7), tracking=True)
    last_longitude = fields.Float(digits=(10, 7), tracking=True)
    last_heading = fields.Float(digits=(10, 2))
    last_speed_kph = fields.Float(digits=(10, 2))
    last_odometer = fields.Float(digits=(16, 2))
    last_location_text = fields.Char(tracking=True)

    @api.depends(
        "assignment_ids.active",
        "assignment_ids.date_start",
        "assignment_ids.date_end",
        "assignment_ids.vehicle_id",
    )
    def _compute_current_assignment(self):
        for record in self:
            current = record.assignment_ids.filtered(
                lambda line: line.active and not line.date_end
            ).sorted(key=lambda line: (line.date_start or fields.Date.today(), line.id), reverse=True)[:1]
            record.current_assignment_id = current.id if current else False
            record.current_vehicle_id = current.vehicle_id.id if current else False
            record.install_date = current.date_start if current else False

    @api.depends("current_vehicle_id")
    def _compute_vehicle_alias(self):
        for record in self:
            record.vehicle_id = record.current_vehicle_id

    @api.depends("current_vehicle_id", "current_vehicle_id.name", "current_vehicle_id.license_plate")
    def _compute_current_vehicle_display(self):
        for record in self:
            vehicle = record.current_vehicle_id
            if not vehicle:
                record.current_vehicle_display = False
            else:
                label = vehicle.display_name or vehicle.name or _("Vehicle")
                if vehicle.license_plate:
                    label = "%s [%s]" % (label, vehicle.license_plate)
                record.current_vehicle_display = label

    @api.depends("active", "status", "state", "current_assignment_id")
    def _compute_is_active_installation(self):
        for record in self:
            record.is_active_installation = bool(
                record.active
                and record.status == "active"
                and record.state == "installed"
                and record.current_assignment_id
            )

    def _inverse_vehicle_id(self):
        self._check_tracker_manager()
        assignment_model = self.env["fleetone.vehicle.tracker.assignment"]
        today = fields.Date.context_today(self)
        for record in self:
            current = record.current_assignment_id
            target = record.vehicle_id
            if current and (not target or current.vehicle_id != target):
                current.action_remove()
            if target and (not current or current.vehicle_id != target):
                assignment_model.create({
                    "device_id": record.id,
                    "vehicle_id": target.id,
                    "date_start": today,
                    "reason": "transfer" if current else "new_install",
                    "installed_by_id": self.env.user.id,
                })

    @api.onchange("remove_date")
    def _onchange_remove_date(self):
        for record in self:
            if record.remove_date and record.state == "installed":
                record.state = "available"

    @api.constrains("purchase_date", "warranty_end_date")
    def _check_dates(self):
        for record in self:
            if (
                record.purchase_date
                and record.warranty_end_date
                and record.warranty_end_date < record.purchase_date
            ):
                raise ValidationError(_("Warranty End Date cannot precede Purchase Date."))

    @api.constrains("last_latitude", "last_longitude", "last_speed_kph", "last_odometer")
    def _check_telemetry_values(self):
        for record in self:
            if record.last_latitude < -90 or record.last_latitude > 90:
                raise ValidationError(_("Latitude must be between -90 and 90."))
            if record.last_longitude < -180 or record.last_longitude > 180:
                raise ValidationError(_("Longitude must be between -180 and 180."))
            if record.last_speed_kph < 0:
                raise ValidationError(_("Tracker speed cannot be negative."))
            if record.last_odometer < 0:
                raise ValidationError(_("Tracker odometer cannot be negative."))

    @api.constrains("provider_id", "vendor_id", "company_id")
    def _check_partner_company(self):
        for record in self:
            for partner in record.provider_id | record.vendor_id:
                if partner.company_id and partner.company_id != record.company_id:
                    raise ValidationError(
                        _("Tracker provider/vendor must belong to the same company.")
                    )

    @api.model_create_multi
    def create(self, vals_list):
        self._check_tracker_manager()
        for vals in vals_list:
            if vals.get("code"):
                vals["code"] = vals["code"].strip().upper()
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        if self._WORKFLOW_FIELDS.intersection(vals) and not (
            self.env.su and self.env.context.get("fleetone_tracker_device_workflow")
        ):
            raise UserError(_("Device lifecycle fields can only be changed through tracker workflow actions."))
        return super().write(vals)

    def _check_tracker_manager(self):
        if self.env.su:
            return True
        if not (
            self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_manager")
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_admin")
        ):
            raise UserError(_("Only a FleetOne Tracker Manager may manage tracker devices."))

    def _apply_device_workflow(self, vals):
        """Private lifecycle primitive; only exact trusted workflows elevate."""
        return self.sudo().with_context(fleetone_tracker_device_workflow=True).write(vals)

    def action_set_active(self):
        self._check_tracker_manager()
        for record in self:
            state = "installed" if record.current_assignment_id else "available"
            record._apply_device_workflow({
                "active": True,
                "status": "active",
                "state": state,
            })
            record._create_device_event("activated")
        return True

    def action_set_inactive(self):
        self._check_tracker_manager()
        for record in self:
            if record.current_assignment_id:
                raise UserError(_("Remove the tracker from its vehicle before making it inactive."))
            record._apply_device_workflow({
                "status": "inactive",
                "state": "available",
            })
            record._create_device_event("deactivated")
        return True

    def action_retire(self):
        self._check_tracker_manager()
        for record in self:
            if record.current_assignment_id:
                raise UserError(_("Remove the tracker from its vehicle before retiring it."))
            record._apply_device_workflow({
                "active": False,
                "status": "retired",
                "state": "retired",
            })
            record._create_device_event("retired")
        return True

    def _create_device_event(self, event_type, vehicle=False, description=False):
        history_model = self.env["fleetone.vehicle.tracker.history"].sudo()
        for record in self:
            history_model.with_context(fleetone_tracker_device_event=True).create({
                "device_id": record.id,
                "vehicle_id": (vehicle or record.current_vehicle_id).id or False,
                "event_type": event_type,
                "event_date": fields.Datetime.now(),
                "responsible_id": self.env.user.id,
                "company_id": record.company_id.id,
                "description": description or False,
            })
        return True

    def action_open_current_vehicle(self):
        self.ensure_one()
        if not self.current_vehicle_id:
            return True
        return {
            "type": "ir.actions.act_window",
            "name": _("Current Vehicle"),
            "res_model": "fleet.vehicle",
            "view_mode": "form",
            "res_id": self.current_vehicle_id.id,
            "target": "current",
        }

    def action_open_assignments(self):
        self.ensure_one()
        action = self.env.ref("fleetone_tracker.action_vehicle_tracker_assignment").read()[0]
        action["domain"] = [("device_id", "=", self.id)]
        action["context"] = {"default_device_id": self.id, "search_default_device_id": self.id}
        return action

    def action_open_device_history(self):
        self.ensure_one()
        action = self.env.ref("fleetone_tracker.action_vehicle_tracker_device_history").read()[0]
        action["domain"] = [("device_id", "=", self.id)]
        action["context"] = {"default_device_id": self.id, "search_default_device_id": self.id}
        return action




# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

import re

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class FleetOneDriver(models.Model):
    """
    FleetOne Employee / Driver Master.

    Ownership is intentionally narrow. The record owns employee/driver identity,
    employment status, mechanic defaults, emergency information, notes, and
    current Unit navigation. License/certification, assignment, payroll time,
    traffic-violation, and document transaction engines belong to later addons.
    """

    _name = "fleetone.driver"
    _description = "FleetOne Driver"
    _inherit = ["mail.thread", "mail.activity.mixin", "fleetone.audit.mixin"]
    _order = "name, code, id"

    # -------------------------------------------------------------------------
    # Identity
    # -------------------------------------------------------------------------
    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
        index=True,
        tracking=True,
    )
    name = fields.Char(
        string="Driver Name",
        required=True,
        tracking=True,
        index=True,
        help="Employee / driver display name used throughout FleetOne.",
    )
    code = fields.Char(
        string="Driver Code",
        required=True,
        tracking=True,
        index=True,
        copy=False,
        default="New",
        help="Stable FleetOne employee/driver identity. It is locked after Draft.",
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Contact",
        tracking=True,
        index=True,
        ondelete="restrict",
        help="Contact used by Odoo Fleet's native driver_id integration.",
    )
    employee_id = fields.Many2one(
        "hr.employee",
        string="HR Employee",
        tracking=True,
        index=True,
        ondelete="set null",
        help="Optional canonical Odoo HR employee linked to this FleetOne profile.",
    )

    # -------------------------------------------------------------------------
    # Operational lifecycle
    # -------------------------------------------------------------------------
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("on_leave", "On Leave"),
            ("suspended", "Suspended"),
            ("terminated", "Terminated"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
        index=True,
        copy=False,
    )
    driver_type = fields.Selection(
        [
            ("employee", "Employee"),
            ("contractor", "Contract Driver"),
            ("temporary", "Temporary"),
            ("other", "Other"),
        ],
        string="Driver Type",
        default="employee",
        required=True,
        tracking=True,
    )
    operational_eligible = fields.Boolean(
        string="Operationally Eligible",
        compute="_compute_operational_eligible",
        store=True,
        index=True,
        help="True when the profile is active, not terminated, and usable as a driver.",
    )
    last_status_change_date = fields.Datetime(
        string="Last Status Change",
        readonly=True,
        copy=False,
    )
    last_status_reason = fields.Char(
        string="Last Status Reason",
        readonly=True,
        copy=False,
    )

    # -------------------------------------------------------------------------
    # Role / mechanic
    # -------------------------------------------------------------------------
    is_driver = fields.Boolean(
        string="Berperan sebagai Driver",
        default=True,
        tracking=True,
        help="The employee may be assigned to a FleetOne Unit when operationally eligible.",
    )
    is_mechanic = fields.Boolean(
        string="Berperan sebagai Mekanik",
        default=False,
        tracking=True,
        help="The employee may be selected as a mechanic by downstream Repair workflows.",
    )
    ro_billing_rate = fields.Float(
        string="RO Billing Rate",
        tracking=True,
        digits="Product Price",
        help="Default mechanic billing rate used by downstream Repair Order integration.",
    )

    # -------------------------------------------------------------------------
    # Organization and employment
    # -------------------------------------------------------------------------
    department_id = fields.Many2one(
        "fleetone.department",
        string="FleetOne Department",
        tracking=True,
        index=True,
        help="FleetOne department responsible for this employee/driver.",
    )
    home_location_id = fields.Many2one(
        "fleetone.location",
        string="Home Location",
        tracking=True,
        index=True,
        help="Normal operational base for this employee/driver.",
    )
    employee_number = fields.Char(string="Employee No.", tracking=True, index=True)
    date_hired = fields.Date(string="Hired Date", tracking=True)
    date_terminated = fields.Date(string="Terminated Date", tracking=True)

    # -------------------------------------------------------------------------
    # Emergency contact / notes
    # -------------------------------------------------------------------------
    emergency_contact_name = fields.Char(string="Emergency Contact Name", tracking=True)
    emergency_contact_phone = fields.Char(string="Emergency Contact Phone", tracking=True)
    emergency_contact_relation = fields.Char(string="Emergency Contact Relation", tracking=True)
    note = fields.Text(
        string="Legacy Internal Notes",
        help="Compatibility free-text notes. Use Structured Notes for ongoing dated notes.",
    )
    note_ids = fields.One2many(
        "fleetone.driver.note",
        "driver_id",
        string="Structured Notes",
        copy=False,
    )
    note_count = fields.Integer(compute="_compute_note_count", string="Notes")
    status_history_ids = fields.One2many(
        "fleetone.driver.status.history",
        "driver_id",
        string="Lifecycle History",
        copy=False,
        readonly=True,
    )
    status_history_count = fields.Integer(
        compute="_compute_status_history_count",
        string="Lifecycle Events",
    )

    # -------------------------------------------------------------------------
    # Fleet integration
    # -------------------------------------------------------------------------
    vehicle_count = fields.Integer(
        string="Vehicles",
        compute="_compute_vehicle_stats",
        store=False,
    )
    vehicle_ids = fields.Many2many(
        "fleet.vehicle",
        string="Assigned Vehicles",
        compute="_compute_vehicle_stats",
        store=False,
        help="Units currently pointing to this driver's Contact through Odoo Fleet driver_id.",
    )

    # -------------------------------------------------------------------------
    # Odoo 19 database constraints
    # -------------------------------------------------------------------------
    _fleetone_driver_code_company_uniq = models.Constraint(
        "UNIQUE(company_id, code)",
        "Driver Code must be unique per company.",
    )
    _fleetone_driver_partner_company_uniq = models.Constraint(
        "UNIQUE(company_id, partner_id)",
        "A Contact can only be linked to one FleetOne Driver per company.",
    )
    _fleetone_driver_employee_company_uniq = models.Constraint(
        "UNIQUE(company_id, employee_id)",
        "An HR Employee can only be linked to one FleetOne Driver per company.",
    )

    # -------------------------------------------------------------------------
    # Security helpers
    # -------------------------------------------------------------------------
    def _is_driver_manager(self):
        return (
            self.env.su
            or self.env.user.has_group("fleetone_driver.group_driver_manager")
            or self.env.user.has_group("base.group_system")
        )

    def _require_driver_manager(self):
        if not self._is_driver_manager():
            raise AccessError(_("Only a FleetOne Driver Manager may perform this operation."))

    # -------------------------------------------------------------------------
    # Original public helper contracts, hardened
    # -------------------------------------------------------------------------
    @api.model
    def _sanitize_code(self, value: str) -> str:
        """Normalize a manually-entered code without destroying sequence separators."""
        value = (value or "").strip().upper()
        value = re.sub(r"\s+", "_", value)
        value = re.sub(r"[^A-Z0-9_/-]+", "", value)
        value = re.sub(r"_+", "_", value).strip("_")
        return value

    @api.model
    def _make_unique_code(self, base_code: str, company_id: int) -> str:
        """Return a deterministic unique code inside one company."""
        base_code = self._sanitize_code(base_code) or "DRIVER"
        code = base_code
        suffix = 2
        while self.with_context(active_test=False).search_count(
            [("company_id", "=", company_id), ("code", "=", code)]
        ):
            code = f"{base_code}_{suffix}"
            suffix += 1
        return code

    # -------------------------------------------------------------------------
    # Computes
    # -------------------------------------------------------------------------
    @api.depends("active", "state", "is_driver", "date_terminated")
    def _compute_operational_eligible(self):
        for record in self:
            record.operational_eligible = bool(
                record.active
                and record.is_driver
                and record.state == "active"
                and not record.date_terminated
            )

    def _compute_note_count(self):
        grouped = self.env["fleetone.driver.note"].read_group(
            [("driver_id", "in", self.ids)],
            ["driver_id"],
            ["driver_id"],
        ) if self.ids else []
        mapping = {item["driver_id"][0]: item["driver_id_count"] for item in grouped}
        for record in self:
            record.note_count = mapping.get(record.id, 0)

    def _compute_status_history_count(self):
        grouped = self.env["fleetone.driver.status.history"].read_group(
            [("driver_id", "in", self.ids)],
            ["driver_id"],
            ["driver_id"],
        ) if self.ids else []
        mapping = {item["driver_id"][0]: item["driver_id_count"] for item in grouped}
        for record in self:
            record.status_history_count = mapping.get(record.id, 0)

    def _compute_vehicle_stats(self):
        FleetVehicle = self.env["fleet.vehicle"]
        for record in self:
            partner = record.partner_id or record._resolve_employee_partner()
            if not partner:
                record.vehicle_ids = False
                record.vehicle_count = 0
                continue
            vehicles = FleetVehicle.search(
                [
                    ("driver_id", "=", partner.id),
                    ("company_id", "=", record.company_id.id),
                ]
            )
            record.vehicle_ids = vehicles
            record.vehicle_count = len(vehicles)

    # -------------------------------------------------------------------------
    # Constraints
    # -------------------------------------------------------------------------
    @api.constrains("ro_billing_rate")
    def _check_ro_billing_rate(self):
        for record in self:
            if record.ro_billing_rate < 0:
                raise ValidationError(_("RO Billing Rate cannot be negative."))

    @api.constrains("date_hired", "date_terminated")
    def _check_employment_dates(self):
        for record in self:
            if (
                record.date_hired
                and record.date_terminated
                and record.date_terminated < record.date_hired
            ):
                raise ValidationError(_("Terminated Date cannot be earlier than Hired Date."))

    @api.constrains("employee_id", "partner_id", "company_id")
    def _check_company_consistency(self):
        for record in self:
            if (
                record.employee_id
                and record.employee_id.company_id
                and record.employee_id.company_id != record.company_id
            ):
                raise ValidationError(
                    _("The linked HR Employee must belong to the same company as the Driver.")
                )
            if (
                record.partner_id
                and record.partner_id.company_id
                and record.partner_id.company_id != record.company_id
            ):
                raise ValidationError(
                    _("The linked Contact must be shared or belong to the same company as the Driver.")
                )

    # -------------------------------------------------------------------------
    # CRUD and identity protection
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for source_vals in vals_list:
            vals = dict(source_vals)
            if vals.get("state") not in (None, False, "draft"):
                raise UserError(
                    _("New Driver profiles must start in Draft. Use the lifecycle actions afterwards.")
                )
            vals["state"] = "draft"
            company_id = vals.get("company_id") or self.env.company.id
            code = vals.get("code")
            if not code or code == "New":
                code = self.env["ir.sequence"].with_company(
                    self.env["res.company"].browse(company_id)
                ).next_by_code("fleetone.driver.code")
                code = code or vals.get("name") or "DRIVER"
            vals["code"] = self._make_unique_code(code, company_id)
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        vals = dict(vals)

        if "state" in vals:
            self._require_driver_manager()
            if not self.env.context.get("fleetone_driver_state_transition"):
                raise UserError(
                    _("Driver Status cannot be changed directly. Use the lifecycle action buttons.")
                )

        if "code" in vals:
            for record in self:
                if record.state != "draft" and not self.env.context.get("fleetone_driver_identity_change"):
                    raise UserError(
                        _("Driver Code is locked after Draft. Correct identity only through an approved manager process.")
                    )
            self._require_driver_manager()
            if len(self) != 1:
                raise UserError(_("Change Driver Code one profile at a time."))
            record = self
            company_id = vals.get("company_id") or record.company_id.id
            new_code = self._sanitize_code(vals.get("code"))
            if not new_code:
                raise ValidationError(_("Driver Code cannot be empty."))
            duplicate = self.with_context(active_test=False).search(
                [
                    ("id", "!=", record.id),
                    ("company_id", "=", company_id),
                    ("code", "=", new_code),
                ],
                limit=1,
            )
            if duplicate:
                raise ValidationError(_("Driver Code already exists in this company."))
            vals["code"] = new_code

        protected = {"company_id", "employee_id", "partner_id", "active", "date_terminated"}
        if protected.intersection(vals):
            internal_sync = self.env.context.get("fleetone_driver_internal_sync")
            if internal_sync:
                allowed_internal = (
                    self._is_driver_manager()
                    or self.env.user.has_group("hr.group_hr_manager")
                )
                if not allowed_internal:
                    raise AccessError(
                        _("Protected Driver identity fields require Driver Manager or HR Manager authority.")
                    )
            else:
                self._require_driver_manager()

        if "company_id" in vals:
            for record in self:
                if record.state != "draft" or record.vehicle_count:
                    raise UserError(
                        _("Company can only be changed while the Driver is an unused Draft profile.")
                    )

        return super().write(vals)

    def unlink(self):
        self._require_driver_manager()
        for record in self:
            if record.state != "draft":
                raise UserError(_("Operational Driver profiles must be archived, not deleted."))
            if record.vehicle_count or record.status_history_count or record.note_count:
                raise UserError(
                    _("This Driver already has linked operational evidence and cannot be deleted.")
                )
        return super().unlink()

    # -------------------------------------------------------------------------
    # Partner / employee resolution and explicit synchronization
    # -------------------------------------------------------------------------
    def _resolve_employee_partner(self):
        self.ensure_one()
        employee = self.employee_id
        if not employee:
            return self.env["res.partner"]
        for field_name in ("work_contact_id", "address_home_id", "private_address_id"):
            if field_name in employee._fields and employee[field_name]:
                return employee[field_name]
        return self.env["res.partner"]

    def action_sync_profile_links(self):
        """Manager-only repair of the explicit Driver ⇄ HR / Contact links."""
        self.ensure_one()
        self._require_driver_manager()

        driver = self
        employee = driver.employee_id
        partner = driver.partner_id or driver._resolve_employee_partner()

        if not driver.partner_id and partner:
            driver.with_context(fleetone_driver_internal_sync=True).write({"partner_id": partner.id})

        if employee and "fleetone_driver_id" in employee._fields and employee.fleetone_driver_id != driver:
            employee.with_context(fleetone_driver_internal_sync=True).write(
                {"fleetone_driver_id": driver.id, "fleetone_is_driver": driver.is_driver}
            )

        if partner and "is_fleetone_driver" in partner._fields:
            # `fleetone_driver_id` on Contact is a computed bridge. Persist only the
            # business flag; the relation resolves from Driver.partner_id on read.
            partner.with_context(fleetone_driver_internal_sync=True).write(
                {"is_fleetone_driver": driver.is_driver}
            )
        return True

    # -------------------------------------------------------------------------
    # Lifecycle
    # -------------------------------------------------------------------------
    @api.model
    def _allowed_state_transitions(self):
        return {
            "draft": {"active", "terminated"},
            "active": {"on_leave", "suspended", "terminated"},
            "on_leave": {"active", "suspended", "terminated"},
            "suspended": {"active", "terminated"},
            "terminated": set(),
        }

    def _create_status_history(self, old_state, new_state, effective_date, reason):
        self.ensure_one()
        return self.env["fleetone.driver.status.history"].sudo().create(
            {
                "driver_id": self.id,
                "previous_state": old_state,
                "to_state": new_state,
                "effective_date": effective_date or fields.Date.context_today(self),
                "reason": reason or False,
                "changed_by_id": self.env.user.id,
            }
        )

    def _transition_state(self, target_state, reason=False, effective_date=False):
        self._require_driver_manager()
        allowed_map = self._allowed_state_transitions()
        for record in self:
            if target_state == record.state:
                continue
            if target_state not in allowed_map.get(record.state, set()):
                raise UserError(
                    _("Invalid Driver status transition: %(old)s → %(new)s")
                    % {"old": record.state, "new": target_state}
                )

            old_state = record.state
            values = {
                "state": target_state,
                "last_status_change_date": fields.Datetime.now(),
                "last_status_reason": reason or False,
            }
            if target_state == "terminated":
                values["date_terminated"] = effective_date or fields.Date.context_today(record)

            record.with_context(
                fleetone_driver_state_transition=True,
                fleetone_driver_internal_sync=True,
            ).write(values)
            record._create_status_history(old_state, target_state, effective_date, reason)
            record.message_post(
                body=_("Driver status changed from %(old)s to %(new)s. %(reason)s")
                % {
                    "old": old_state,
                    "new": target_state,
                    "reason": reason or "",
                }
            )
        return True

    def action_activate(self):
        return self._transition_state("active", reason=_("Profile activated."))

    def action_reinstate(self):
        return self._transition_state("active", reason=_("Profile reinstated."))

    def _status_wizard_action(self, target_state, title):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": title,
            "res_model": "fleetone.driver.status.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_driver_id": self.id,
                "default_target_state": target_state,
            },
        }

    def action_open_leave_wizard(self):
        return self._status_wizard_action("on_leave", _("Set Driver On Leave"))

    def action_open_suspend_wizard(self):
        return self._status_wizard_action("suspended", _("Suspend Driver"))

    def action_open_terminate_wizard(self):
        return self._status_wizard_action("terminated", _("Terminate Driver"))

    # -------------------------------------------------------------------------
    # Smart-button / body actions
    # -------------------------------------------------------------------------
    def action_open_vehicles(self):
        self.ensure_one()
        partner = self.partner_id or self._resolve_employee_partner()
        domain = [("id", "=", 0)]
        if partner:
            domain = [
                ("driver_id", "=", partner.id),
                ("company_id", "=", self.company_id.id),
            ]
        return {
            "type": "ir.actions.act_window",
            "name": _("Assigned Vehicles"),
            "res_model": "fleet.vehicle",
            "view_mode": "kanban,list,form",
            "domain": domain,
            "context": {"search_default_driver_id": partner.id if partner else False},
        }

    def action_open_employee(self):
        self.ensure_one()
        if not self.employee_id:
            return self._notify(_("No HR Employee is linked to this Driver."))
        return {
            "type": "ir.actions.act_window",
            "name": _("HR Employee"),
            "res_model": "hr.employee",
            "res_id": self.employee_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_contact(self):
        self.ensure_one()
        partner = self.partner_id or self._resolve_employee_partner()
        if not partner:
            return self._notify(_("No Contact is linked to this Driver."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Contact"),
            "res_model": "res.partner",
            "res_id": partner.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_notes(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Notes"),
            "res_model": "fleetone.driver.note",
            "view_mode": "list,form",
            "domain": [("driver_id", "=", self.id)],
            "context": {"default_driver_id": self.id},
        }

    def action_open_status_history(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Lifecycle History"),
            "res_model": "fleetone.driver.status.history",
            "view_mode": "list,form",
            "domain": [("driver_id", "=", self.id)],
        }

    def _notify(self, message, notification_type="warning"):
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("FleetOne Driver"),
                "message": message,
                "type": notification_type,
                "sticky": False,
            },
        }




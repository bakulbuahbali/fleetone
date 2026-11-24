

# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError


class FleetVehicle(models.Model):
    """Keep FleetOne Driver Master synchronized with Odoo Fleet's native driver_id."""

    _inherit = "fleet.vehicle"

    fleetone_driver_id = fields.Many2one(
        "fleetone.driver",
        string="FleetOne Driver",
        compute="_compute_fleetone_driver_id",
        inverse="_inverse_fleetone_driver_id",
        store=True,
        readonly=False,
        tracking=True,
    )
    fleetone_driver_code = fields.Char(
        related="fleetone_driver_id.code",
        string="Driver Code",
        readonly=True,
    )
    fleetone_driver_active = fields.Boolean(
        related="fleetone_driver_id.active",
        string="Driver Active",
        readonly=True,
    )
    fleetone_driver_partner_id = fields.Many2one(
        "res.partner",
        string="Driver Contact",
        compute="_compute_fleetone_driver_partner_id",
        readonly=True,
    )
    fleetone_assignment_count = fields.Integer(
        string="Driver Assignments",
        compute="_compute_fleetone_assignment_stats",
        help="Optional downstream assignment-history count when fleetone_assignment is installed.",
    )

    @api.depends("driver_id", "company_id")
    def _compute_fleetone_driver_id(self):
        Driver = self.env["fleetone.driver"]
        for vehicle in self:
            if not vehicle.driver_id:
                vehicle.fleetone_driver_id = False
                continue
            domain = [
                ("partner_id", "=", vehicle.driver_id.id),
                ("company_id", "=", vehicle.company_id.id),
            ]
            vehicle.fleetone_driver_id = Driver.with_context(active_test=False).search(
                domain, limit=1
            )

    def _inverse_fleetone_driver_id(self):
        allowed = (
            self.env.su
            or self.env.user.has_group("fleetone_driver.group_driver_manager")
            or self.env.user.has_group("fleetone_base.group_fleetone_manager")
            or self.env.user.has_group("base.group_system")
        )
        if not allowed:
            raise AccessError(_("Only FleetOne management may change a Unit's FleetOne Driver."))

        for vehicle in self:
            driver = vehicle.fleetone_driver_id
            if not driver:
                vehicle.driver_id = False
                continue
            if driver.company_id != vehicle.company_id:
                raise ValidationError(_("Driver and Unit must belong to the same company."))
            if not driver.operational_eligible:
                raise ValidationError(
                    _("Only an active, operationally eligible Driver can be assigned to a Unit.")
                )
            partner = vehicle._fleetone_resolve_partner_from_driver(driver)
            if not partner:
                raise ValidationError(
                    _("The Driver needs a Contact before it can be assigned to a Unit.")
                )
            vehicle.driver_id = partner
            vehicle._fleetone_create_assignment_history(driver)

    @api.depends("fleetone_driver_id", "fleetone_driver_id.partner_id", "fleetone_driver_id.employee_id")
    def _compute_fleetone_driver_partner_id(self):
        for vehicle in self:
            vehicle.fleetone_driver_partner_id = (
                vehicle._fleetone_resolve_partner_from_driver(vehicle.fleetone_driver_id)
                if vehicle.fleetone_driver_id
                else False
            )

    def _assignment_model_available(self):
        return bool(self.env.registry.get("fleetone.driver.assignment"))

    def _compute_fleetone_assignment_stats(self):
        for vehicle in self:
            if not vehicle._assignment_model_available():
                vehicle.fleetone_assignment_count = 0
                continue
            vehicle.fleetone_assignment_count = self.env["fleetone.driver.assignment"].search_count(
                [("vehicle_id", "=", vehicle.id)]
            )

    def _fleetone_resolve_partner_from_driver(self, driver):
        """Preserved helper resolving the Contact consumed by Odoo Fleet."""
        if not driver:
            return self.env["res.partner"]
        if driver.partner_id:
            return driver.partner_id
        if driver.employee_id:
            for field_name in ("work_contact_id", "address_home_id", "private_address_id"):
                if field_name in driver.employee_id._fields and driver.employee_id[field_name]:
                    return driver.employee_id[field_name]
        return self.env["res.partner"]

    def _fleetone_create_assignment_history(self, driver):
        """
        Preserved downstream hook.

        The actual assignment engine is owned by `fleetone_assignment`. Until that
        addon is installed this method is deliberately a no-op.
        """
        self.ensure_one()
        if not self._assignment_model_available():
            return False
        Assignment = self.env["fleetone.driver.assignment"]
        existing = Assignment.search(
            [
                ("vehicle_id", "=", self.id),
                ("driver_id", "=", driver.id),
                ("stop_datetime", "=", False),
            ],
            limit=1,
        )
        if existing:
            return existing
        values = {
            "driver_id": driver.id,
            "vehicle_id": self.id,
            "employee_id": driver.employee_id.id if driver.employee_id else False,
            "company_id": self.company_id.id,
        }
        return Assignment.create(values)

    @api.onchange("driver_id")
    def _onchange_driver_id_sync_fleetone_driver(self):
        for vehicle in self:
            if not vehicle.driver_id:
                vehicle.fleetone_driver_id = False
                continue
            vehicle.fleetone_driver_id = self.env["fleetone.driver"].search(
                [
                    ("partner_id", "=", vehicle.driver_id.id),
                    ("company_id", "=", vehicle.company_id.id),
                    ("operational_eligible", "=", True),
                ],
                limit=1,
            )

    def action_open_fleetone_driver(self):
        self.ensure_one()
        if not self.fleetone_driver_id:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("FleetOne Driver"),
                    "message": _("No FleetOne Driver is linked to this Unit."),
                    "type": "warning",
                    "sticky": False,
                },
            }
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Driver"),
            "res_model": "fleetone.driver",
            "res_id": self.fleetone_driver_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_driver_assignments(self):
        self.ensure_one()
        if not self._assignment_model_available():
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("FleetOne Driver"),
                    "message": _("Driver Assignment history becomes available with fleetone_assignment."),
                    "type": "info",
                    "sticky": False,
                },
            }
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Assignments"),
            "res_model": "fleetone.driver.assignment",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {
                "default_vehicle_id": self.id,
                "default_driver_id": self.fleetone_driver_id.id if self.fleetone_driver_id else False,
            },
        }






# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class HREmployee(models.Model):
    """Odoo HR bridge for the FleetOne Employee / Driver Master."""

    _inherit = "hr.employee"

    # Original FleetOne Driver contracts
    fleetone_is_driver = fields.Boolean(
        string="Is Driver",
        default=False,
        tracking=True,
        help="Mark this employee as an operational FleetOne driver.",
    )
    fleetone_is_mechanic = fields.Boolean(
        string="Is Mechanic",
        default=False,
        tracking=True,
        help="Allow downstream Repair workflows to use this employee as a mechanic.",
    )
    fleetone_ro_billing_rate = fields.Float(
        string="RO Billing Rate",
        digits="Product Price",
        tracking=True,
    )
    fleetone_driver_id = fields.Many2one(
        "fleetone.driver",
        string="Driver Profile",
        index=True,
        ondelete="set null",
        tracking=True,
    )
    fleetone_employee_no = fields.Char(string="Employee Number", index=True, tracking=True)
    fleetone_date_hired = fields.Date(string="Date Hired", tracking=True)
    fleetone_date_terminated = fields.Date(string="Date Terminated", tracking=True)
    fleetone_emergency_contact_name = fields.Char(string="Emergency Contact Name", tracking=True)
    fleetone_emergency_contact_phone = fields.Char(string="Emergency Contact Phone", tracking=True)
    fleetone_emergency_contact_relation = fields.Char(string="Emergency Contact Relation", tracking=True)
    fleetone_notes = fields.Text(string="FleetOne Notes")

    def _fleetone_get_best_partner(self):
        """Resolve the most appropriate Odoo Contact without assuming one HR schema."""
        self.ensure_one()
        for field_name in ("work_contact_id", "address_home_id", "private_address_id"):
            if field_name in self._fields and self[field_name]:
                return self[field_name]
        return self.env["res.partner"]

    def _fleetone_prepare_driver_vals(self):
        """Preserved public helper: prepare FleetOne Driver values from HR Employee."""
        self.ensure_one()
        partner = self._fleetone_get_best_partner()
        return {
            "name": self.name or _("Unnamed Driver"),
            "company_id": self.company_id.id,
            "partner_id": partner.id if partner else False,
            "employee_id": self.id,
            "is_driver": self.fleetone_is_driver,
            "is_mechanic": self.fleetone_is_mechanic,
            "ro_billing_rate": self.fleetone_ro_billing_rate,
            "employee_number": self.fleetone_employee_no,
            "date_hired": self.fleetone_date_hired,
            "date_terminated": self.fleetone_date_terminated,
            "emergency_contact_name": self.fleetone_emergency_contact_name,
            "emergency_contact_phone": self.fleetone_emergency_contact_phone,
            "emergency_contact_relation": self.fleetone_emergency_contact_relation,
            "note": self.fleetone_notes,
        }

    def _fleetone_ensure_driver_profile(self):
        """
        Preserved public helper.

        Auto-create is bounded to users who can create Driver Masters. A normal HR
        edit must never use sudo to silently manufacture a new FleetOne identity.
        """
        Driver = self.env["fleetone.driver"]
        can_create_identity = (
            self.env.su
            or self.env.user.has_group("fleetone_driver.group_driver_manager")
            or self.env.user.has_group("base.group_system")
        )
        for employee in self:
            if not (employee.fleetone_is_driver or employee.fleetone_is_mechanic) or employee.fleetone_driver_id:
                continue
            # HR users may maintain HR flags without implicitly acquiring Driver
            # Master creation authority. A user holding both roles can create the
            # linked identity automatically or via the explicit form action.
            if not can_create_identity:
                continue
            values = employee._fleetone_prepare_driver_vals()
            driver = Driver.create(values)
            employee.with_context(fleetone_driver_internal_sync=True).write(
                {"fleetone_driver_id": driver.id}
            )
        return True

    def _fleetone_sync_driver_profile(self):
        """Synchronize HR-owned profile values to an already-linked Driver record."""
        for employee in self:
            driver = employee.fleetone_driver_id
            if not driver:
                continue
            values = employee._fleetone_prepare_driver_vals()
            values.pop("company_id", None)
            values.pop("employee_id", None)
            # Driver identity is stable; HR does not rewrite Driver Code.
            driver.with_context(fleetone_driver_internal_sync=True).write(values)
        return True

    @api.model_create_multi
    def create(self, vals_list):
        employees = super().create(vals_list)
        if not self.env.context.get("fleetone_driver_internal_sync"):
            candidates = employees.filtered(lambda emp: emp.fleetone_is_driver or emp.fleetone_is_mechanic)
            if candidates:
                candidates._fleetone_ensure_driver_profile()
        return employees

    def write(self, vals):
        result = super().write(vals)
        if self.env.context.get("fleetone_driver_internal_sync"):
            return result

        watched = {
            "name",
            "company_id",
            "fleetone_is_driver",
            "fleetone_is_mechanic",
            "fleetone_ro_billing_rate",
            "fleetone_employee_no",
            "fleetone_date_hired",
            "fleetone_date_terminated",
            "fleetone_emergency_contact_name",
            "fleetone_emergency_contact_phone",
            "fleetone_emergency_contact_relation",
            "fleetone_notes",
            "work_contact_id",
        }
        if watched.intersection(vals):
            for employee in self:
                if (employee.fleetone_is_driver or employee.fleetone_is_mechanic) and not employee.fleetone_driver_id:
                    employee._fleetone_ensure_driver_profile()
                elif employee.fleetone_driver_id:
                    employee._fleetone_sync_driver_profile()
        return result

    @api.constrains("fleetone_is_mechanic", "fleetone_ro_billing_rate")
    def _check_mechanic_rate(self):
        for employee in self:
            if employee.fleetone_ro_billing_rate < 0:
                raise ValidationError(_("FleetOne RO Billing Rate cannot be negative."))

    @api.constrains("fleetone_driver_id")
    def _check_driver_profile_link(self):
        for employee in self:
            driver = employee.fleetone_driver_id
            if driver and driver.employee_id and driver.employee_id != employee:
                raise ValidationError(
                    _("The selected Driver Profile is already linked to another HR Employee.")
                )
            if driver and driver.company_id != employee.company_id:
                raise ValidationError(
                    _("The Driver Profile and HR Employee must belong to the same company.")
                )

    def action_open_fleetone_driver(self):
        self.ensure_one()
        if not self.fleetone_driver_id:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("FleetOne Driver"),
                    "message": _("No Driver Profile is linked to this employee."),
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

    def action_create_fleetone_driver(self):
        self.ensure_one()
        self._fleetone_ensure_driver_profile()
        return self.action_open_fleetone_driver()

    def action_sync_fleetone_driver(self):
        self.ensure_one()
        if not self.fleetone_driver_id:
            self._fleetone_ensure_driver_profile()
        else:
            self._fleetone_sync_driver_profile()
        return self.action_open_fleetone_driver()




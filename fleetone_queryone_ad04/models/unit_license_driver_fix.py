"""Resolve optional Unit License employee links without mixing model IDs."""
from odoo import api, models


class UnitLicenseDriverFix(models.Model):
    _inherit = "fleetone.unit.license"

    @api.model
    def _guess_driver_from_vehicle(self, vehicle):
        vehicle = vehicle.exists()
        if len(vehicle) != 1 or not vehicle.company_id:
            return False
        company = vehicle.company_id
        profile = vehicle.fleetone_driver_id if "fleetone_driver_id" in vehicle._fields else False
        def valid(employee):
            return bool(employee and employee._name == "hr.employee" and
                        employee.exists() and employee.company_id == company and employee.active)
        if profile:
            # Canonical assigned profile is authoritative. Never fall through to
            # another employee when its explicit mapping is absent or invalid.
            if profile.company_id != company:
                return False
            employee = profile.employee_id
            return employee.id if valid(employee) else False
        # Only actual Employee recordsets are acceptable; native driver_id is a Contact.
        for key in ("employee_id", "current_driver_id", "assigned_driver_id", "driver_id"):
            field = vehicle._fields.get(key)
            if field and field.type == "many2one" and field.comodel_name == "hr.employee":
                employee = vehicle[key]
                if valid(employee):
                    return employee.id
        # With no verified employee mapping the optional link stays empty.
        return False

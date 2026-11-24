


"""Consistent Draft resource defaults; assignment contracts remain authoritative."""
from odoo import api, fields, models
from .common import is_internal_trip_operation

UNIT_DOMAIN = "[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False), ('fleetone_vehicle_lifecycle_state', '=', 'active')]"


def default_driver(vehicle, company):
    driver = vehicle.fleetone_driver_id if vehicle else False
    if driver and driver.company_id == company and driver.operational_eligible:
        return driver
    return False


class FleetOneTripResourceDefaults(models.Model):
    _inherit = 'fleetone.trip'

    vehicle_id = fields.Many2one(domain=UNIT_DOMAIN)

    @api.onchange('vehicle_id')
    def _onchange_vehicle_default_driver(self):
        for trip in self:
            if trip.state != 'draft':
                continue
            if trip.assignment_line_id:
                # Never silently replace an assignment driver with the master driver.
                if trip.assignment_line_id.vehicle_id == trip.vehicle_id:
                    trip.driver_id = trip.assignment_line_id.driver_id
                continue
            trip.driver_id = default_driver(trip.vehicle_id, trip.company_id)

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for source in vals_list:
            vals = dict(source)
            line_id = vals.get('assignment_line_id') or self.env.context.get('default_assignment_line_id')
            explicit_driver = 'driver_id' in vals or 'default_driver_id' in self.env.context
            if not explicit_driver:
                if line_id:
                    line = self.env['fleetone.assignment.line'].browse(line_id)
                    line.check_access('read')
                    vals['driver_id'] = line.driver_id.id
                else:
                    vehicle_id = vals.get('vehicle_id') or self.env.context.get('default_vehicle_id')
                    vehicle = self.env['fleet.vehicle'].browse(vehicle_id).exists() if vehicle_id else False
                    if vehicle:
                        vehicle.check_access('read')
                        company = self.env['res.company'].browse(vals.get('company_id') or self.env.context.get('default_company_id') or self.env.company.id)
                        driver = default_driver(vehicle, company)
                        if driver:
                            vals['driver_id'] = driver.id
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if not is_internal_trip_operation(self.env) and 'vehicle_id' in vals and 'driver_id' not in vals:
            # Per-record processing preserves multi-write semantics across different companies.
            for trip in self:
                changes = dict(vals)
                line_id = changes.get('assignment_line_id', trip.assignment_line_id.id)
                if not line_id and trip.state == 'draft' and changes['vehicle_id'] != trip.vehicle_id.id:
                    vehicle = self.env['fleet.vehicle'].browse(changes['vehicle_id']).exists() if changes['vehicle_id'] else False
                    if vehicle:
                        vehicle.check_access('read')
                    company = self.env['res.company'].browse(changes.get('company_id') or trip.company_id.id)
                    driver = default_driver(vehicle, company)
                    changes['driver_id'] = driver.id if driver else False
                super(FleetOneTripResourceDefaults, trip).write(changes)
            return True
        return super().write(vals)




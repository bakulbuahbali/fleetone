from odoo import api, models


class AssignmentLine(models.Model):
    _inherit = 'fleetone.assignment.line'

    @api.model_create_multi
    def create(self, vals_list):
        default = self.default_get(['vehicle_id']).get('vehicle_id')
        self.env['fleet.vehicle'].browse([v.get('vehicle_id') or default for v in vals_list if v.get('vehicle_id') or default])._fleetone_require_not_sold()
        return super().create(vals_list)

    def write(self, vals):
        if set(vals) & {'vehicle_id', 'state'}:
            (self.vehicle_id | self.env['fleet.vehicle'].browse(vals.get('vehicle_id')))._fleetone_require_not_sold()
        return super().write(vals)


class DriverAssignment(models.Model):
    _inherit = 'fleetone.driver.assignment'

    @api.model_create_multi
    def create(self, vals_list):
        default = self.default_get(['vehicle_id']).get('vehicle_id')
        self.env['fleet.vehicle'].browse([v.get('vehicle_id') or default for v in vals_list if v.get('vehicle_id') or default])._fleetone_require_not_sold()
        return super().create(vals_list)

    def write(self, vals):
        if 'vehicle_id' in vals:
            (self.vehicle_id | self.env['fleet.vehicle'].browse(vals.get('vehicle_id')))._fleetone_require_not_sold()
        return super().write(vals)

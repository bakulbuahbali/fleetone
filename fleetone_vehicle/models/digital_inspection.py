from odoo import fields, models

class Vehicle(models.Model):
    _inherit = 'fleet.vehicle'
    fleetone_inspection_hold = fields.Boolean(compute='_compute_fleetone_inspection_hold', string='Inspection Safety Hold')

    def _fleetone_has_inspection_hold(self):
        """Owner extension point; Tickler provides safety facts when installed."""
        self.ensure_one()
        return False

    def _compute_fleetone_inspection_hold(self):
        for vehicle in self:
            vehicle.fleetone_inspection_hold = vehicle._fleetone_has_inspection_hold()






from odoo import models, _
from .common import require_trip_viewer


class FleetVehicleFleetCard(models.Model):
    _inherit = 'fleet.vehicle'

    def action_open_fleetcard(self):
        self.ensure_one(); require_trip_viewer(self.env); self.check_access('read')
        action = self.env.ref('fleetone_trip.action_trip_fleetcard').read()[0]
        action['domain'] = [('vehicle_id', '=', self.id)]
        action['context'] = {'default_vehicle_id': self.id, 'default_company_id': self.company_id.id,
                             'default_gate_control_enabled': True}
        action['name'] = _('FleetCard - %s') % self.display_name
        return action





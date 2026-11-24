



from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .common import is_internal_trip_operation, require_trip_viewer


class FleetOneTripCheckpoint(models.Model):
    _name = 'fleetone.trip.checkpoint'
    _description = 'Immutable Trip Gate Checkpoint'
    _order = 'checkpoint_datetime desc, id desc'
    _rec_name = 'reference'

    trip_id = fields.Many2one('fleetone.trip', required=True, readonly=True, ondelete='restrict', index=True)
    company_id = fields.Many2one(related='trip_id.company_id', store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related='trip_id.vehicle_id', store=True, readonly=True)
    checkpoint_type = fields.Selection([('out', 'Check Out'), ('in', 'Check In')], required=True, readonly=True)
    checkpoint_datetime = fields.Datetime(required=True, readonly=True, index=True)
    location_id = fields.Many2one('fleetone.location', required=True, readonly=True, ondelete='restrict')
    odometer = fields.Float(string='Unit Lifetime Odometer', required=True, readonly=True, digits=(16, 3))
    distance_uom = fields.Char(string='Unit Distance UoM Snapshot', required=True, readonly=True)
    capture_hours = fields.Boolean(readonly=True)
    hour_meter = fields.Float(readonly=True, digits=(16, 3))
    user_id = fields.Many2one('res.users', required=True, readonly=True, ondelete='restrict')
    reference = fields.Char(required=True, readonly=True)
    note = fields.Text(readonly=True)
    meter_reading_ids = fields.Many2many('fleetone.vehicle.meter.line',
        'fleetone_trip_checkpoint_meter_rel', 'checkpoint_id', 'reading_id', readonly=True)
    _unique_trip_type = models.Constraint('UNIQUE(trip_id, checkpoint_type)', 'One gate checkpoint per type and Trip is allowed.')

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_trip_operation(self.env):
            raise AccessError(_('Gate checkpoints are created only by Trip workflows.'))
        return super().create(vals_list)

    def write(self, vals):
        # Only evidence links can be attached while the trusted operation is running.
        if not is_internal_trip_operation(self.env) or set(vals) - {'meter_reading_ids'}:
            raise AccessError(_('Gate checkpoint evidence is immutable.'))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_('Gate checkpoint evidence cannot be deleted.'))

    def action_open_trip(self):
        self.ensure_one(); require_trip_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'res_model': 'fleetone.trip',
                'res_id': self.trip_id.id, 'view_mode': 'form', 'target': 'current', 'name': _('Trip')}





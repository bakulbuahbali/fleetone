from datetime import datetime
from odoo.tests import tagged
from .common import FleetOneTrackerCase


@tagged('post_install','-at_install')
class TestBatch03Tracker(FleetOneTrackerCase):
    def test_same_wizard_retry_does_not_duplicate_history(self):
        vehicle=self._new_vehicle('B03-TRK')
        unit=vehicle.tracker_unit_id
        wizard=self.env['fleetone.transfer.unit.wizard'].create({'tracker_unit_id':unit.id,
            'target_location_id':self.location_a.id,'transfer_datetime':datetime(2026,8,18,8),
            'note':'Batch03 retry test'})
        wizard.action_confirm_transfer()
        first=wizard.result_history_id
        wizard.action_confirm_transfer()
        self.assertEqual(wizard.result_history_id,first)
        self.assertEqual(self.env['fleetone.tracker.history'].search_count([('tracker_unit_id','=',unit.id)]),1)

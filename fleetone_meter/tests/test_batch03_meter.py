from datetime import timedelta
from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests import tagged
from .common import FleetOneMeterCase


@tagged('post_install', '-at_install')
class TestBatch03Meter(FleetOneMeterCase):
    def test_equal_timestamp_chain_has_correct_neighbors(self):
        vehicle = self._new_vehicle('B03-EQUAL')
        meter = self._primary_meter(vehicle)
        first = self._posted_reading(meter, 100)
        second = self._posted_reading(meter, 110)
        self.assertEqual(second._get_previous_posted_line(), first)
        self.assertEqual(first._get_next_posted_line(), second)
        self.assertFalse(first._get_previous_posted_line())

    def test_backdate_rule_blocks_insertion_before_next_reading(self):
        vehicle = self._new_vehicle('B03-DATE')
        meter = self._primary_meter(vehicle)
        self.env['fleetone.meter.rule'].create({'code':'B03-DATE', 'name':'No Backdate',
            'company_id':self.env.company.id, 'scope':'vehicle', 'vehicle_id':vehicle.id,
            'allow_backdated':False, 'max_jump':0})
        self._posted_reading(meter,100,when=self.base_datetime+timedelta(days=2))
        earlier = self._draft_reading(meter,90,when=self.base_datetime)
        with self.assertRaises(ValidationError):earlier.action_post()

    def test_secondary_hours_publish_lifetime_summary(self):
        vehicle = self._new_vehicle('B03-HOURS')
        meter = self._new_secondary_meter(vehicle, reading_offset=1000)
        self._posted_reading(meter, 20)
        self.assertEqual(vehicle.fleetone_hour_meter,1020)

    def test_source_identity_retry_reuses_exact_selected_meter(self):
        vehicle = self._new_vehicle('B03-RETRY')
        meter = self._new_secondary_meter(vehicle)
        service = self.env['fleetone.vehicle.meter'].with_user(self.meter_user)
        first = service.create_reading_from_source(vehicle, 25, meter=meter, source='api',
            source_model='fleet.vehicle',source_res_id=vehicle.id,post=True)
        second = service.create_reading_from_source(vehicle,25,meter=meter,source='api',
            source_model='fleet.vehicle',source_res_id=vehicle.id,post=True)
        self.assertEqual(first,second)
        self.assertEqual(first.meter_id,meter)
        with self.assertRaises(ValidationError):
            service.create_reading_from_source(vehicle,26,meter=meter,source='api',
                source_model='fleet.vehicle',source_res_id=vehicle.id,post=True)

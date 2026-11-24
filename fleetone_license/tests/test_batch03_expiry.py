from datetime import timedelta
from odoo import fields
from odoo.tests import tagged
from .common import FleetOneLicenseCommon


@tagged('post_install','-at_install')
class TestBatch03UnitExpiry(FleetOneLicenseCommon):
    def test_combined_register_includes_old_permit_once(self):
        today=fields.Date.context_today(self.vehicle)
        self.vehicle_license.write({'expiry_date':today+timedelta(days=7)})
        self.permit.write({'issue_date':today-timedelta(days=1000),'expiry_date':today-timedelta(days=700)})
        wizard=self.env['fleetone.unit.expiry.report'].create({'vehicle_id':self.vehicle.id,
            'as_of_date':today,'warning_days':30})
        records=wizard._records_for_report()
        self.assertEqual(len(records),2)
        self.assertEqual(set(records.ids),{self.vehicle_license.unit_license_id.id,self.permit.unit_license_id.id})
        wizard.expiry_scope='expired'
        self.assertEqual(wizard._records_for_report(),self.permit.unit_license_id)
        self.assertEqual(wizard._days_remaining(self.permit.unit_license_id),-700)

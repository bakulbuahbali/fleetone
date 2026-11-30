"""Odoo integration checks. Run on a disposable development DB, not production."""
from lxml import etree
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestOperationalSnapshot(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.vehicle = cls.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({
            'fleetone_unit_id': 'OPS-TEST-UNIT',
            'company_id': cls.env.company.id,
        })

    def test_combined_form_keeps_settings_and_exact_9_plus_9(self):
        result = self.vehicle.get_view(view_type='form')
        root = etree.fromstring(result['arch'].encode())
        for side in ('driver', 'vehicle'):
            nodes = root.xpath(f'//group[@name="fleetone_ops_{side}_information"]/field')
            self.assertEqual(len(nodes), 9)
        self.assertEqual(len(root.xpath('//page[@name="fleetone_ops_original_settings"]')), 1)
        self.assertFalse(root.xpath('//field[@name="fleetone_ops_driver_id"]'))
        visible = [node for node in root.xpath('//field[@name="fleetone_driver_id" and not(ancestor::field)]') if node.get('invisible') not in ('1', 'True')]
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0].getparent().get('name'), 'fleetone_ops_driver_information')
        self.assertTrue(all(node.get('invisible') in ('1', 'True') for node in root.xpath('//field[@name="driver_id" and not(ancestor::field)]')))

        for field in ('vin_sn', 'category_id', 'odometer', 'manager_id', 'next_assignation_date'):
            self.assertTrue(root.xpath(f'//page[@name="fleetone_ops_original_settings"]//field[@name="{field}"]'))

    def test_readonly_snapshot_read_does_not_change_vehicle(self):
        before = self.vehicle.read(['write_date', 'driver_id', 'fleetone_vehicle_lifecycle_state'])[0]
        fields_to_read = [name for name, field in self.vehicle._fields.items()
                          if name.startswith('fleetone_ops_') and field.compute == '_compute_ops_snapshot']
        facts = self.vehicle.read(fields_to_read)[0]
        self.assertNotIn('fleetone_ops_driver_id', self.vehicle._fields)
        self.assertFalse(self.vehicle.fleetone_driver_id)
        self.assertEqual(facts['fleetone_ops_vehicle_status'], 'Draft')
        self.assertIn('Not Assigned', facts['fleetone_ops_driver_status'])
        self.assertEqual(before, self.vehicle.read(['write_date', 'driver_id', 'fleetone_vehicle_lifecycle_state'])[0])
        for name in fields_to_read:
            self.assertFalse(self.vehicle._fields[name].store)
            self.assertFalse(self.vehicle._fields[name].compute_sudo)

    def test_reload_recomputes_readonly_summaries(self):
        self.vehicle.read(['fleetone_ops_trip_summary'])
        self.vehicle.invalidate_recordset(['fleetone_ops_trip_summary'])
        value = self.vehicle.read(['fleetone_ops_trip_summary'])[0]['fleetone_ops_trip_summary']
        self.assertTrue(value)

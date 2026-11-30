from odoo import fields
from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.exceptions import AccessError, UserError, ValidationError


@tagged('post_install', '-at_install', 'fleetone_backlog_001_004')
class TestVehicleGovernance(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.model = cls.env.ref('fleetone_vehicle.fleetone_vehicle_model_unspecified')
        cls.buyer = cls.env['res.partner'].create({'name': 'Governance Buyer'})
        cls.register = cls.env.ref('fleet.fleet_vehicle_state_registered')

    def vehicle(self, **vals):
        return self.env['fleet.vehicle'].create(dict({'model_id': self.model.id}, **vals))

    def stage(self, vehicle):
        self.env['fleetone.vehicle.governance.wizard'].create({
            'vehicle_id': vehicle.id, 'operation': 'stage', 'target_state_id': self.register.id,
            'reason': 'Initial existing-unit registration', 'correction': True, 'reference': 'ONBOARD-001',
        }).action_confirm()

    def lifecycle(self, vehicle, target, **extra):
        vals = {'vehicle_id': vehicle.id, 'operation': 'lifecycle', 'target_lifecycle': target,
                'reason': 'Governance lifecycle test', 'confirmed': True}
        vals.update(extra)
        return self.env['fleetone.vehicle.governance.wizard'].create(vals).action_confirm()

    def test_plate_case_spacing_and_archive_do_not_bypass(self):
        vehicle = self.vehicle(license_plate='B 9182 QRS')
        vehicle.write({'active': False})
        with self.assertRaises(ValidationError):
            self.vehicle(license_plate='b9182qrs')

    def test_empty_plate_allowed_and_companyless_scope(self):
        self.vehicle(license_plate=False)
        self.vehicle(license_plate=False)
        self.vehicle(license_plate='B 9981 NULL', company_id=False)
        with self.assertRaises(ValidationError):
            self.vehicle(license_plate='b9981null', company_id=False)

    def test_duplicate_in_multi_create_rolls_back(self):
        with self.assertRaises(ValidationError):
            self.env['fleet.vehicle'].create([
                {'model_id': self.model.id, 'license_plate': 'DK 9341 ZZ'},
                {'model_id': self.model.id, 'license_plate': 'dk9341zz'},
            ])
        self.assertFalse(self.env['fleet.vehicle'].search([('license_plate', '=', 'DK 9341 ZZ')]))

    def test_plate_unique_per_company(self):
        other = self.env['res.company'].create({'name': 'Governance Company B'})
        self.vehicle(license_plate='DK 9932 ZZ')
        self.vehicle(license_plate='dk9932zz', company_id=other.id)

    def test_stage_direct_write_and_forged_context_rejected(self):
        vehicle = self.vehicle()
        with self.assertRaises(AccessError):
            vehicle.with_context(_fleetone_governance_token=True).write({'state_id': self.register.id})

    def test_stage_skip_requires_explicit_correction(self):
        vehicle = self.vehicle()
        wizard = self.env['fleetone.vehicle.governance.wizard'].create({
            'vehicle_id': vehicle.id, 'operation': 'stage', 'target_state_id': self.register.id,
            'reason': 'Skip attempt', 'reference': 'ONBOARD-001',
        })
        with self.assertRaises(ValidationError):
            wizard.action_confirm()
        wizard.write({'correction': True})
        wizard.action_confirm()
        self.assertEqual(vehicle.state_id, self.register)

    def test_cancel_wizard_does_not_change_vehicle(self):
        vehicle = self.vehicle(fleetone_unit_id='GOV-001')
        action = vehicle.action_fleetone_put_in_service()
        self.assertEqual(action['res_model'], 'fleetone.vehicle.governance.wizard')
        self.assertEqual(vehicle.fleetone_vehicle_lifecycle_state, 'draft')

    def test_sold_is_final_and_locks_data(self):
        vehicle = self.vehicle(fleetone_unit_id='GOV-002')
        self.stage(vehicle)
        self.lifecycle(vehicle, 'active')
        self.lifecycle(vehicle, 'out_of_service')
        self.lifecycle(vehicle, 'sold', buyer_id=self.buyer.id, reference='SALE-001', sale_date=fields.Date.today())
        self.assertEqual(vehicle.fleetone_disposal_date, vehicle.fleetone_sale_date)
        self.assertTrue(vehicle.fleetone_sold)
        # Native contract indicators are computed on list/form reads of SOLD units.
        display_fields = ['contract_renewal_due_soon', 'contract_renewal_overdue', 'contract_state']
        vehicle.invalidate_recordset(display_fields)
        result = vehicle.read(['fleetone_unit_id', 'fleetone_vehicle_lifecycle_state'] + display_fields)
        self.assertEqual(result[0]['fleetone_vehicle_lifecycle_state'], 'sold')
        mixed = vehicle | self.vehicle(fleetone_unit_id='GOV-READ')
        mixed.invalidate_recordset(display_fields)
        self.assertEqual(len(mixed.read(display_fields)), 2)
        with self.assertRaises(UserError):
            vehicle.write({'contract_renewal_due_soon': False, 'color': 'red'})
        with self.assertRaises(UserError):
            vehicle.write({'color': 'red'})
        with self.assertRaises(UserError):
            vehicle.action_fleetone_reactivate()
        with self.assertRaises(UserError):
            vehicle.unlink()

    def test_sold_without_evidence_rejected(self):
        vehicle = self.vehicle(fleetone_unit_id='GOV-003')
        self.stage(vehicle)
        self.lifecycle(vehicle, 'active')
        self.lifecycle(vehicle, 'out_of_service')
        with self.assertRaises(ValidationError):
            self.lifecycle(vehicle, 'sold')
        self.assertEqual(vehicle.fleetone_vehicle_lifecycle_state, 'out_of_service')

    def test_same_lifecycle_does_not_change_date(self):
        vehicle = self.vehicle(fleetone_unit_id='GOV-004')
        self.stage(vehicle)
        self.lifecycle(vehicle, 'active')
        self.lifecycle(vehicle, 'out_of_service')
        old_date = vehicle.fleetone_out_of_service_date
        with self.assertRaises(ValidationError):
            self.lifecycle(vehicle, 'out_of_service')
        self.assertEqual(vehicle.fleetone_out_of_service_date, old_date)

    def test_history_direct_create_rejected(self):
        vehicle = self.vehicle()
        with self.assertRaises(AccessError):
            self.env['fleet.vehicle.assignation.log'].with_context(_fleetone_native_history_token=True).create({
                'vehicle_id': vehicle.id, 'driver_id': self.buyer.id, 'date_start': '2025-01-01'})

    def test_legacy_history_does_not_change_current_driver(self):
        vehicle = self.vehicle()
        self.env['fleetone.vehicle.history.wizard'].create({
            'vehicle_id': vehicle.id, 'driver_id': self.buyer.id, 'date_start': '2025-01-01',
            'date_end': '2025-02-01', 'reason': 'Migration from signed handover sheet',
        }).action_confirm()
        self.assertFalse(vehicle.driver_id)
        logs = self.env['fleet.vehicle.assignation.log'].search([('vehicle_id', '=', vehicle.id)])
        self.assertEqual(len(logs), 1)
        with self.assertRaises(AccessError):
            logs.write({'date_end': '2025-03-01'})

    def test_legacy_history_invalid_dates_and_overlap_rejected(self):
        vehicle = self.vehicle()
        Wizard = self.env['fleetone.vehicle.history.wizard']
        vals = {'vehicle_id': vehicle.id, 'driver_id': self.buyer.id, 'date_start': '2025-01-01',
                'date_end': '2025-02-01', 'reason': 'Historical transfer'}
        Wizard.create(vals).action_confirm()
        with self.assertRaises(ValidationError):
            Wizard.create(dict(vals, date_start='2025-01-15')).action_confirm()
        with self.assertRaises(ValidationError):
            Wizard.create(dict(vals, date_start='2025-03-01')).action_confirm()

    def test_related_new_operations_reject_sold(self):
        vehicle = self.vehicle(fleetone_unit_id='GOV-005')
        self.stage(vehicle)
        self.lifecycle(vehicle, 'active')
        self.lifecycle(vehicle, 'out_of_service')
        self.lifecycle(vehicle, 'sold', buyer_id=self.buyer.id, reference='SALE-005', sale_date=fields.Date.today())
        for model in ('fleetone.trip', 'fleetone.assignment.line', 'fleetone.driver.assignment',
                      'fleetone.repair.order', 'fleetone.contract.vehicle', 'fleet.vehicle.log.contract',
                      'fleet.vehicle.log.services', 'fleetone.vehicle.picture'):
            if self.env.registry.get(model):
                with self.assertRaisesRegex(UserError, 'SOLD'):
                    self.env[model].create({'vehicle_id': vehicle.id})

    def test_native_history_automatic_closes_period_and_clear(self):
        vehicle = self.vehicle()
        other = self.env['res.partner'].create({'name': 'Second Historical Driver'})
        vehicle.write({'driver_id': self.buyer.id})
        vehicle.write({'driver_id': other.id})
        logs = self.env['fleet.vehicle.assignation.log'].search([('vehicle_id', '=', vehicle.id)])
        self.assertEqual(len(logs), 2)
        self.assertEqual(len(logs.filtered(lambda row: not row.date_end)), 1)
        vehicle.write({'driver_id': False})
        self.assertFalse(logs.filtered(lambda row: not row.date_end))

    def test_retired_reactivation_clears_current_disposal_date(self):
        vehicle = self.vehicle(fleetone_unit_id='GOV-006')
        self.stage(vehicle)
        self.lifecycle(vehicle, 'active')
        self.lifecycle(vehicle, 'retired')
        self.assertTrue(vehicle.fleetone_disposal_date)
        self.lifecycle(vehicle, 'active', correction=True)
        self.assertFalse(vehicle.fleetone_disposal_date)

    def test_non_manager_cannot_open_governance_action(self):
        user = self.env['res.users'].create({
            'name':'Governance Reader', 'login':'governance.reader.test',
            'company_id':self.env.company.id, 'company_ids':[(6,0,self.env.company.ids)],
            'group_ids':[(6,0,[self.env.ref('fleetone_base.group_fleetone_user').id])],
        })
        vehicle = self.vehicle(fleetone_unit_id='GOV-007')
        with self.assertRaises(AccessError):
            vehicle.with_user(user).action_fleetone_retire()



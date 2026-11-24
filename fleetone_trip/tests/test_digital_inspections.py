"""Integration tests to run on an Odoo 19 test database, never production."""
import base64
import io
from datetime import timedelta
from PIL import Image
from odoo import fields
from odoo.tests import TransactionCase, tagged
from odoo.exceptions import AccessError, ValidationError
from odoo.addons.fleetone_tickler.models.digital_inspection import di_context

@tagged('post_install','-at_install','fleetone_digital_inspections')
class DigitalInspectionTests(TransactionCase):
    def setUp(self):
        super().setUp()
        self.env = self.env(su=True)
        self.location = self.env['fleetone.location'].create({'name':'Inspection Workshop','code':'DI-SHOP','company_id':self.env.company.id})
        self.unit = self.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({
            'fleetone_unit_id':'DI-TEST','company_id':self.env.company.id,'fleetone_location_id':self.location.id})
        self.code = self.env['fleetone.pm.repair.code'].create({'name':'Inspection Brake Repair','code':'DI-BRAKE','company_id':self.env.company.id})
        self.template = self.env['fleetone.trip.inspection.template'].create({
            'name':'Inspection Integration','code':'DI-TEST','company_id':self.env.company.id,
            'inspection_type':'both','di_vehicle_ids':[(6,0,self.unit.ids)],
            'line_ids':[(0,0,{'name':'Brake Condition','category':'brakes','required':True,
                'repair_code_id':self.code.id,'di_critical':True,'di_allow_na':False,
                'di_photo_on_fail':True,'di_route':'tickler'})]})
        data=io.BytesIO();Image.new('RGB',(4,4),'red').save(data,format='PNG');self.photo=base64.b64encode(data.getvalue())

    def inspection(self):
        return self.env['fleetone.trip.inspection'].create({'vehicle_id':self.unit.id,'template_id':self.template.id,'di_confirmed':True})

    def failed(self, route='tickler'):
        self.template.line_ids.di_route=route
        record=self.inspection();record.line_ids.write({'result':'fail','comment':'Brake pressure loss'})
        self.env['fleetone.inspection.photo'].create({'line_id':record.line_ids.id,'image':self.photo})
        record.action_post();return record

    def test_template_selection_and_snapshot(self):
        record=self.env['fleetone.trip.inspection'].create({'vehicle_id':self.unit.id})
        self.assertEqual(record.template_id,self.template)
        self.assertTrue(record.line_ids.di_critical)
        self.template.line_ids.di_critical=False
        self.assertTrue(record.line_ids.di_critical)

    def test_no_confirmation_cannot_post(self):
        record=self.inspection();record.di_confirmed=False;record.line_ids.result='pass'
        with self.assertRaises(ValidationError),self.cr.savepoint():record.action_post()

    def test_unchecked_required_cannot_post(self):
        with self.assertRaises(ValidationError),self.cr.savepoint():self.inspection().action_post()

    def test_critical_na_cannot_post(self):
        record=self.inspection();record.line_ids.result='na'
        with self.assertRaises(ValidationError),self.cr.savepoint():record.action_post()

    def test_missing_photo_cannot_post(self):
        record=self.inspection();record.line_ids.write({'result':'fail','comment':'Damaged'})
        with self.assertRaises(ValidationError),self.cr.savepoint():record.action_post()

    def test_failed_creates_one_finding_and_hold(self):
        record=self.failed();finding=record.line_ids.tickler_id
        self.assertTrue(finding.di_finding);self.assertTrue(self.unit._fleetone_has_inspection_hold())
        record.action_post();record.line_ids.action_create_tickler()
        self.assertEqual(record.line_ids.tickler_id,finding)

    def test_posted_answers_immutable(self):
        record=self.failed()
        with self.assertRaises(AccessError):record.line_ids.comment='Changed'
        with self.assertRaises(AccessError):record.write({'comment':'Changed'})

    def test_posted_photo_immutable(self):
        photo=self.failed().line_ids.di_photo_ids
        with self.assertRaises(AccessError):photo.note='Changed'
        with self.assertRaises(AccessError):photo.unlink()

    def test_policy_cannot_be_forged(self):
        record=self.inspection()
        with self.assertRaises(AccessError):record.line_ids.di_critical=False
        with self.assertRaises(AccessError):record.write({'di_enabled':False})

    def test_finding_cannot_be_cancelled_or_archived(self):
        finding=self.failed().line_ids.tickler_id.with_context(_fleetone_di_token=None)
        with self.assertRaises(ValidationError):finding.action_cancel()
        with self.assertRaises(AccessError):finding.write({'active':False})

    def test_false_positive_requires_manager_reason_and_releases_hold(self):
        finding=self.failed().line_ids.tickler_id
        wizard=self.env['fleetone.inspection.finding.review'].create({'finding_id':finding.id,'decision':'not_required','reason':'Supervisor confirmed sensor reading was incorrect.'})
        wizard.action_apply();self.assertEqual(finding.state,'done');self.assertFalse(self.unit._fleetone_has_inspection_hold())

    def test_critical_deferral_keeps_hold(self):
        finding=self.failed().line_ids.tickler_id
        self.env['fleetone.inspection.finding.review'].create({'finding_id':finding.id,'decision':'deferred','reason':'Awaiting spare part.', 'defer_until':fields.Date.context_today(self)+timedelta(days=2)}).action_apply()
        self.assertTrue(self.unit._fleetone_has_inspection_hold())

    def test_verified_requires_closed_job(self):
        finding=self.failed().line_ids.tickler_id
        wizard=self.env['fleetone.inspection.finding.review'].create({'finding_id':finding.id,'decision':'verified','reason':'Checked'})
        with self.assertRaises(ValidationError),self.cr.savepoint():wizard.action_apply()

    def test_automatic_ro_generation_is_idempotent(self):
        record=self.failed('repair');finding=record.line_ids.tickler_id
        jobs=self.env['fleetone.repair.job'].search([('tickler_id','=',finding.id)])
        self.assertEqual(len(jobs),1);self.assertEqual(jobs.repair_order_id.state,'draft')
        record.action_post();finding._di_create_repair()
        self.assertEqual(self.env['fleetone.repair.job'].search_count([('tickler_id','=',finding.id)]),1)

    def test_reinspection_preserves_original(self):
        original=self.failed();action=original.action_di_reinspect()
        new=self.env['fleetone.trip.inspection'].browse(action['res_id'])
        self.assertEqual(new.di_reinspection_of,original);self.assertEqual(new.state,'draft');self.assertFalse(original.passed)

    def test_plan_generation_is_idempotent(self):
        plan=self.env['fleetone.inspection.plan'].create({'name':'Daily Brake Check','vehicle_id':self.unit.id,
            'template_id':self.template.id,'responsible_id':self.env.user.id,
            'next_due':fields.Datetime.now(),'lead_hours':0})
        plan.action_generate();plan.action_generate()
        self.assertEqual(self.env['fleetone.inspection.task'].search_count([('plan_id','=',plan.id)]),1)

    def test_obligation_reuses_draft_and_is_completed_by_posting(self):
        plan=self.env['fleetone.inspection.plan'].create({'name':'Daily Check','vehicle_id':self.unit.id,
            'template_id':self.template.id,'responsible_id':self.env.user.id,'next_due':fields.Datetime.now(),'lead_hours':0})
        plan.action_generate();task=self.env['fleetone.inspection.task'].search([('plan_id','=',plan.id)])
        first=task.action_inspect();self.assertEqual(task.action_inspect()['res_id'],first['res_id'])
        record=self.env['fleetone.trip.inspection'].browse(first['res_id']);record.di_confirmed=True;record.line_ids.result='pass';record.action_post()
        self.assertEqual(task.state,'done');self.assertEqual(task.inspection_id,record)

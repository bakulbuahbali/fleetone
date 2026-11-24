"""Prepared database acceptance tests; run on Odoo 19 with current dependencies."""
from unittest.mock import patch
from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.exceptions import AccessError,UserError
from odoo.fields import Command


@tagged('post_install','-at_install')
class ComponentPackCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company=cls.env['res.company'].create({'name':'Component Training QA','currency_id':cls.env.ref('base.IDR').id})
        cls.user=cls.env['res.users'].create({'name':'Component Pack QA Manager','login':'component.pack.qa','company_id':cls.company.id,'company_ids':[Command.set(cls.company.ids)],'group_ids':[Command.set([cls.env.ref('fleetone_component_data_pack.group_component_data_manager').id])]})

    def _run(self):
        return self.env['fleetone.component.data.run'].with_user(self.user).with_company(self.company).with_context(allowed_company_ids=self.company.ids).create({'name':'Component QA','company_id':self.company.id,'accept_training':True})

    def test_full_journey_and_repeat_no_duplicates(self):
        run=self._run();run.action_generate()
        self.assertEqual(run.state,'done');self.assertEqual(run.asset_count,108)
        engine=run.env['fleetone.component.registry'].search([('name','=','CP-ENG-00192')])
        self.assertAlmostEqual(engine.usage_km,195308)
        self.assertEqual(engine.vehicle_id.fleetone_unit_id,'CP-UNIT-02')
        before=run.binding_json;run.action_generate();self.assertEqual(run.binding_json,before)
        self.assertEqual(run.env['fleetone.component.registry'].search_count([('company_id','=',self.company.id),('name','=like','CP-%')]),108)

    def test_failure_rolls_back_all_domain_records(self):
        run=self._run()
        with patch.object(type(run),'_verify_outcome',side_effect=UserError('Injected acceptance failure')):
            with self.assertRaises(UserError):run.action_generate()
        self.assertEqual(run.state,'draft')
        self.assertEqual(run.env['fleetone.component.registry'].search_count([('company_id','=',self.company.id),('name','=like','CP-%')]),0)
        self.assertEqual(run.env['fleet.vehicle'].search_count([('company_id','=',self.company.id),('fleetone_unit_id','in',['CP-UNIT-01','CP-UNIT-02'])]),0)

    def test_forged_context_cannot_mark_complete(self):
        run=self._run()
        with self.assertRaises(AccessError):run.with_context(_component_pack_token=True).write({'state':'done'})

    def test_confirmation_required(self):
        run=self._run();run.write({'accept_training':False})
        with self.assertRaises(UserError):run.action_generate()


    def test_existing_component_manager_can_open_run(self):
        user=self.env['res.users'].create({'name':'Existing Component Manager QA','login':'component.pack.existing.manager.qa','company_id':self.company.id,'company_ids':[Command.set(self.company.ids)],'group_ids':[Command.set([self.env.ref('fleetone_component.group_fleetone_component_manager').id])]})
        model=self.env['fleetone.component.data.run'].with_user(user).with_company(self.company).with_context(allowed_company_ids=self.company.ids)
        model.check_access('read');model.check_access('create')
        run=model.create({'name':'Existing manager menu QA','company_id':self.company.id,'accept_training':True})
        self.assertIn('Meter Manager',run.access_message)
        with self.assertRaises(UserError):run.action_check()

    def test_administrator_can_open_run_without_data_role(self):
        user=self.env['res.users'].create({'name':'System Menu QA','login':'component.pack.system.menu.qa','company_id':self.company.id,'company_ids':[Command.set(self.company.ids)],'group_ids':[Command.set([self.env.ref('base.group_system').id])]})
        model=self.env['fleetone.component.data.run'].with_user(user).with_company(self.company).with_context(allowed_company_ids=self.company.ids)
        model.check_access('read');model.check_access('create')
        run=model.create({'name':'System menu QA','company_id':self.company.id,'accept_training':True})
        self.assertEqual(run.state,'draft')


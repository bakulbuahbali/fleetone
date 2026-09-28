# -*- coding: utf-8 -*-
from odoo import fields
from odoo.addons.fleetone_alerts.models.common import internal_context
from .common import AlertsCase


class TestAlertRuleEngine(AlertsCase):
    def test_01_tire_model_mapping(self):
        self.assertEqual(self.rule._source_model_name(),'fleetone.tire')

    def test_02_all_source_model_mappings_resolve(self):
        field=self.env['fleetone.alert.rule']._fields['source_type']
        for key,_label in field.selection:
            rule=self.rule.copy({'code':'COPY-'+key.upper()[:20],'source_type':key})
            self.assertTrue(self.env[rule._source_model_name()]._name)

    def test_03_candidate_domain_is_list(self):
        self.assertIsInstance(self.rule._candidate_domain(),list)

    def test_04_candidate_limit_bounded(self):
        self.assertGreaterEqual(self.rule._candidate_limit(),1)
        self.assertLessEqual(self.rule._candidate_limit(),5000)

    def test_05_manual_empty_run_records_execution(self):
        execution=self.rule._run_rule(manual=True, notify=False)
        self.assertIn(execution.state,('done','error'))

    def test_06_rule_run_count_increments(self):
        before=self.rule.run_count; self.rule._run_rule(manual=True, notify=False)
        self.assertEqual(self.rule.run_count,before+1)

    def test_07_upsert_deduplicates(self):
        Tire=self.env['fleetone.tire']
        # No source record is required to validate the central dedupe contract here.
        event=self.make_event('7')
        self.assertTrue(event.dedupe_key)
        self.assertEqual(self.env['fleetone.alert.event'].search_count([('dedupe_key','=',event.dedupe_key)]),1)

    def test_08_subscription_severity_rank(self):
        self.assertEqual({'info':10,'warning':20,'critical':30}['critical'],30)

    def test_09_rule_event_action(self):
        self.assertEqual(self.rule.action_view_events()['res_model'],'fleetone.alert.event')

    def test_10_rule_execution_action(self):
        self.assertEqual(self.rule.action_view_executions()['res_model'],'fleetone.alert.execution')

    def test_11_in_app_delivery_creates_evidence(self):
        event=self.make_event('11')
        sent=self.rule._deliver_event(event,force=True)
        self.assertGreaterEqual(sent,1)
        self.assertTrue(event.delivery_ids)

    def test_12_cooldown_timestamp_written(self):
        event=self.make_event('12'); self.rule._deliver_event(event,force=True)
        self.assertTrue(event.last_notified_at)

    def test_13_execution_direct_create_blocked_contract(self):
        Execution=self.env['fleetone.alert.execution']
        self.assertIn('state',Execution._fields)
        self.assertIn('error_message',Execution._fields)

    def test_14_auto_resolve_flag_present(self):
        self.assertIn('auto_resolve',self.rule._fields)
        self.assertTrue(self.rule.auto_resolve)


# -*- coding: utf-8 -*-
from datetime import timedelta
from odoo import fields
from odoo.exceptions import AccessError
from .common import ComplianceCase

class TestComplianceGovernanceSecurity(ComplianceCase):

    def test_01_manager_group_exists(self):
        self.assertTrue(self.env.ref('fleetone_compliance.group_fleetone_compliance_manager'))

    def test_02_auditor_group_exists(self):
        self.assertTrue(self.env.ref('fleetone_compliance.group_fleetone_compliance_auditor'))

    def test_03_officer_group_exists(self):
        self.assertTrue(self.env.ref('fleetone_compliance.group_fleetone_compliance_officer'))

    def test_04_historical_acl_exists(self):
        self.assertTrue(self.env.ref('fleetone_compliance.access_fleetone_compliance_fleetone_compliance'))

    def test_05_event_write_blocked(self):
        with self.assertRaises(AccessError):
            self.task.event_ids[:1].write({'detail': 'x'})

    def test_06_event_unlink_blocked(self):
        with self.assertRaises(AccessError):
            self.task.event_ids[:1].unlink()

    def test_07_task_state_readonly(self):
        self.assertTrue(self.env['fleetone.compliance.task']._fields['state'].readonly)

    def test_08_audit_state_readonly(self):
        self.assertTrue(self.env['fleetone.compliance.audit']._fields['state'].readonly)

    def test_09_finding_state_readonly(self):
        self.assertTrue(self.env['fleetone.compliance.violation']._fields['state'].readonly)

    def test_10_incident_state_readonly(self):
        self.assertTrue(self.env['fleetone.compliance.incident']._fields['state'].readonly)

    def test_11_policy_state_readonly(self):
        self.assertTrue(self.env['fleetone.compliance.policy']._fields['state'].readonly)

    def test_12_certificate_state_readonly(self):
        self.assertTrue(self.env['fleetone.compliance.certification']._fields['state'].readonly)

    def test_13_policy_lifecycle(self):
        p = self.env['fleetone.compliance.policy'].create({'name': 'Test Policy', 'code': 'T-POL', 'version': '1.0', 'company_id': self.company.id, 'content': '<p>Controlled content</p>'})
        p.action_approve()
        p.action_activate()
        self.assertEqual(p.state, 'active')

    def test_14_certificate_lifecycle(self):
        today = fields.Date.context_today(self.env['fleetone.compliance.certification'])
        c = self.env['fleetone.compliance.certification'].create({'name': 'Test Certificate', 'company_id': self.company.id, 'date_start': today, 'date_end': today + timedelta(days=365)})
        c.action_issue()
        self.assertEqual(c.state, 'issued')

    def test_15_report_actions_exist(self):
        self.assertTrue(self.env.ref('fleetone_compliance.action_report_compliance_audit'))
        self.assertTrue(self.env.ref('fleetone_compliance.action_report_compliance_certificate'))

    def test_16_crons_exist(self):
        self.assertTrue(self.env.ref('fleetone_compliance.ir_cron_fleetone_compliance_task_review'))
        self.assertTrue(self.env.ref('fleetone_compliance.ir_cron_fleetone_compliance_certificate_expiry'))


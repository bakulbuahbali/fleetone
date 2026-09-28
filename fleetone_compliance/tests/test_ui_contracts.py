# -*- coding: utf-8 -*-
from .common import ComplianceCase

class TestComplianceUIContracts(ComplianceCase):

    def test_01_task_action(self):
        self.assertTrue(self.env.ref('fleetone_compliance.action_compliance_task'))

    def test_02_audit_action(self):
        self.assertTrue(self.env.ref('fleetone_compliance.action_compliance_audit'))

    def test_03_finding_action(self):
        self.assertTrue(self.env.ref('fleetone_compliance.action_compliance_violation'))

    def test_04_incident_action(self):
        self.assertTrue(self.env.ref('fleetone_compliance.action_compliance_incident'))

    def test_05_policy_action(self):
        self.assertTrue(self.env.ref('fleetone_compliance.action_compliance_policy'))

    def test_06_certificate_action(self):
        self.assertTrue(self.env.ref('fleetone_compliance.action_compliance_certification'))

    def test_07_event_action(self):
        self.assertTrue(self.env.ref('fleetone_compliance.action_compliance_event'))

    def test_08_task_search_view(self):
        self.assertTrue(self.env.ref('fleetone_compliance.view_compliance_task_search'))

    def test_09_audit_search_view(self):
        self.assertTrue(self.env.ref('fleetone_compliance.view_compliance_audit_search'))

    def test_10_finding_search_view(self):
        self.assertTrue(self.env.ref('fleetone_compliance.view_compliance_violation_search'))

    def test_11_all_core_models_exist(self):
        for name in ('fleetone.compliance.category', 'fleetone.compliance.requirement', 'fleetone.compliance.checklist', 'fleetone.compliance.task', 'fleetone.compliance.audit', 'fleetone.compliance.audit.line', 'fleetone.compliance.violation', 'fleetone.compliance.incident', 'fleetone.compliance.policy', 'fleetone.compliance.certification', 'fleetone.compliance.event'):
            self.assertIn(name, self.env)

    def test_12_tracker_bridge_method(self):
        self.assertTrue(hasattr(self.env['fleetone.tracker.unit'], '_prepare_compliance_bridge_payload'))


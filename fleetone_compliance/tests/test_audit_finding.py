# -*- coding: utf-8 -*-
from odoo import fields
from odoo.exceptions import UserError, ValidationError
from .common import ComplianceCase

class TestComplianceAuditFinding(ComplianceCase):

    def _audit(self):
        return self.env['fleetone.compliance.audit'].create({'company_id': self.company.id, 'title': 'Test Compliance Audit', 'audit_type': 'internal', 'scope': 'company', 'lead_auditor_id': self.env.user.id, 'planned_date': fields.Date.context_today(self.env['fleetone.compliance.audit'])})

    def test_01_audit_number_generated(self):
        self.assertNotEqual(self._audit().name, 'New')

    def test_02_audit_plan(self):
        a = self._audit()
        a.action_plan()
        self.assertEqual(a.state, 'planned')

    def test_03_prepare_lines(self):
        a = self._audit()
        a.action_prepare_lines()
        self.assertTrue(a.line_ids)

    def test_04_start_requires_lines(self):
        a = self._audit()
        a.action_plan()
        with self.assertRaises(UserError):
            a.action_start()

    def test_05_start_with_lines(self):
        a = self._audit()
        a.action_prepare_lines()
        a.action_plan()
        a.action_start()
        self.assertEqual(a.state, 'in_progress')

    def test_06_pass_line(self):
        a = self._audit()
        a.action_prepare_lines()
        a.action_plan()
        a.action_start()
        a.line_ids[:1].action_pass()
        self.assertEqual(a.line_ids[:1].result, 'pass')

    def test_07_fail_creates_finding(self):
        a = self._audit()
        a.action_prepare_lines()
        a.action_plan()
        a.action_start()
        line = a.line_ids[:1]
        line.action_fail()
        self.assertTrue(line.violation_id)

    def test_08_complete_pending_rejected(self):
        a = self._audit()
        a.action_prepare_lines()
        a.action_plan()
        a.action_start()
        self.env['fleetone.compliance.audit.line'].create({'audit_id': a.id, 'requirement_id': self.requirement.id})
        with self.assertRaises(UserError):
            a.action_complete()

    def test_09_complete_after_pass(self):
        a = self._audit()
        a.action_prepare_lines()
        a.action_plan()
        a.action_start()
        a.line_ids.action_pass()
        a.action_complete()
        self.assertEqual(a.state, 'completed')

    def test_10_finding_corrective_flow(self):
        f = self.env['fleetone.compliance.violation'].create({'company_id': self.company.id, 'title': 'Test Finding', 'requirement_id': self.requirement.id, 'description': 'Non-conformity', 'corrective_action': 'Correct it'})
        f.action_investigate()
        f.action_action_plan()
        f.action_verify()
        f.with_context(compliance_resolution_note='Verified complete').action_close()
        self.assertEqual(f.state, 'closed')

    def test_11_finding_close_requires_note(self):
        f = self.env['fleetone.compliance.violation'].create({'company_id': self.company.id, 'title': 'Test Finding Note', 'description': 'Non-conformity', 'corrective_action': 'Correct it'})
        f.action_action_plan()
        f.action_verify()
        with self.assertRaises(ValidationError):
            f.action_close()

    def test_12_incident_lifecycle(self):
        inc = self.env['fleetone.compliance.incident'].create({'company_id': self.company.id, 'title': 'Test Incident', 'description': 'Incident', 'immediate_action': 'Contained', 'root_cause': 'Cause'})
        inc.action_investigate()
        inc.action_contain()
        inc.with_context(compliance_close_note='Closed after evidence review').action_close()
        self.assertEqual(inc.state, 'closed')

    def test_13_requirement_checklist_expands_into_audit_lines(self):
        checklist_model = self.env["fleetone.compliance.checklist"]
        first = checklist_model.create(
            {
                "requirement_id": self.requirement.id,
                "sequence": 10,
                "name": "Verify primary evidence",
            }
        )
        second = checklist_model.create(
            {
                "requirement_id": self.requirement.id,
                "sequence": 20,
                "name": "Verify supporting evidence",
            }
        )

        audit = self._audit()
        audit.action_prepare_lines()

        lines = audit.line_ids.filtered(lambda line: line.task_id == self.task)
        self.assertEqual(len(lines), 2)
        self.assertEqual(set(lines.mapped("checklist_id").ids), {first.id, second.id})



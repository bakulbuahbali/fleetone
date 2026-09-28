# -*- coding: utf-8 -*-
from odoo import fields
from .common import ComplianceCase

class TestComplianceEmployeeIntegration(ComplianceCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.employee = cls.env['hr.employee'].create({'name': 'Compliance Test Employee', 'company_id': cls.company.id})
        cls.employee_requirement = cls.env['fleetone.compliance.requirement'].create({'name': 'Employee Governance Requirement', 'code': 'TEST-EMP', 'company_id': cls.company.id, 'category_id': cls.category.id, 'target_scope': 'employee', 'evidence_source': 'manual', 'review_frequency_days': 30, 'lead_days': 7})
        cls.employee_task = cls.env['fleetone.compliance.task'].create({'company_id': cls.company.id, 'requirement_id': cls.employee_requirement.id, 'title': 'Employee Compliance Test', 'employee_id': cls.employee.id, 'due_date': fields.Date.context_today(cls.env['fleetone.compliance.task']), 'assigned_user_id': cls.env.user.id})

    def test_01_employee_summary_fields_exist(self):
        for field_name in ('fleetone_compliance_task_count', 'fleetone_compliance_open_task_count', 'fleetone_compliance_issue_count', 'fleetone_compliance_score', 'fleetone_compliance_state'):
            self.assertIn(field_name, self.env['hr.employee']._fields)

    def test_02_employee_task_navigation(self):
        action = self.employee.action_open_fleetone_compliance_tasks()
        self.assertEqual(action['res_model'], 'fleetone.compliance.task')
        self.assertIn(('employee_id', '=', self.employee.id), action['domain'])

    def test_03_employee_assign_requirement_wizard(self):
        action = self.employee.action_assign_fleetone_compliance_requirements()
        self.assertEqual(action['res_model'], 'fleetone.compliance.assign.requirements.wizard')
        self.assertEqual(action['context']['default_target_scope'], 'employee')

    def test_04_employee_finding_inherits_task_target(self):
        finding = self.env['fleetone.compliance.violation'].create({'company_id': self.company.id, 'title': 'Employee Finding', 'task_id': self.employee_task.id, 'description': 'Employee compliance evidence requires correction.'})
        finding._onchange_task()
        self.assertEqual(finding.employee_id, self.employee)


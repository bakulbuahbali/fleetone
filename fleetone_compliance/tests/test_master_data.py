# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.exceptions import ValidationError
from .common import ComplianceCase

class TestComplianceMasterData(ComplianceCase):

    def test_01_category_code_normalized(self):
        self.assertEqual(self.category.code, 'TEST-CMP')

    def test_02_requirement_code_normalized(self):
        self.assertEqual(self.requirement.code, 'TEST-ORG')

    def test_03_requirement_category_link(self):
        self.assertEqual(self.requirement.category_id, self.category)

    def test_04_requirement_count(self):
        self.assertGreaterEqual(self.category.requirement_count, 1)

    def test_05_task_count(self):
        self.assertGreaterEqual(self.requirement.task_count, 1)

    def test_06_checklist_create(self):
        line = self.env['fleetone.compliance.checklist'].create({'requirement_id': self.requirement.id, 'name': 'Check evidence'})
        self.assertEqual(line.company_id, self.company)

    def test_07_checklist_open_requirement_action(self):
        line = self.env['fleetone.compliance.checklist'].create({'requirement_id': self.requirement.id, 'name': 'Navigate evidence'})
        self.assertEqual(line.action_open_requirement()['res_model'], 'fleetone.compliance.requirement')

    def test_08_negative_review_days_rejected(self):
        with self.assertRaises(ValidationError):
            self.requirement.write({'review_frequency_days': -1})

    def test_09_category_action_model(self):
        self.assertEqual(self.category.action_open_requirements()['res_model'], 'fleetone.compliance.requirement')

    def test_10_requirement_action_model(self):
        self.assertEqual(self.requirement.action_open_tasks()['res_model'], 'fleetone.compliance.task')

    def test_11_shared_seed_categories_exist(self):
        self.assertTrue(self.env.ref('fleetone_compliance.compliance_category_regulatory'))

    def test_12_seed_vehicle_license_requirement_exists(self):
        self.assertTrue(self.env.ref('fleetone_compliance.requirement_vehicle_license'))

    def test_13_assign_wizard_uses_configured_due_days(self):
        parameters = self.env["ir.config_parameter"].sudo()
        parameters.set_param("fleetone_compliance.default_due_days", "9")
        defaults = self.env[
            "fleetone.compliance.assign.requirements.wizard"
        ].default_get(["due_date"])
        today = fields.Date.context_today(
            self.env["fleetone.compliance.assign.requirements.wizard"]
        )
        self.assertEqual(defaults["due_date"], today + timedelta(days=9))

    def test_14_audit_wizard_uses_configured_planning_days(self):
        parameters = self.env["ir.config_parameter"].sudo()
        parameters.set_param("fleetone_compliance.default_audit_days", "6")
        defaults = self.env[
            "fleetone.compliance.schedule.audit.wizard"
        ].default_get(["planned_date"])
        today = fields.Date.context_today(
            self.env["fleetone.compliance.schedule.audit.wizard"]
        )
        self.assertEqual(defaults["planned_date"], today + timedelta(days=6))

    def test_15_negative_compliance_setting_days_rejected(self):
        with self.assertRaises(ValidationError):
            self.env["res.config.settings"].create(
                {
                    "fleetone_compliance_default_due_days": -1,
                    "fleetone_compliance_default_audit_days": 14,
                }
            )



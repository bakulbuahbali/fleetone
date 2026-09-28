# -*- coding: utf-8 -*-
from datetime import timedelta
from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import ComplianceCase

class TestComplianceTaskWorkflow(ComplianceCase):

    def test_01_task_number_generated(self):
        self.assertNotEqual(self.task.name, 'New')

    def test_02_task_initial_state(self):
        self.assertEqual(self.task.state, 'draft')

    def test_03_submit(self):
        self.task.action_submit()
        self.assertEqual(self.task.state, 'pending')

    def test_04_manual_evaluate_unknown(self):
        self.task.action_submit()
        self.task.action_evaluate()
        self.assertEqual(self.task.evaluation_result, 'unknown')

    def test_05_start_review(self):
        self.task.action_submit()
        self.task.action_start_review()
        self.assertEqual(self.task.state, 'in_review')

    def test_06_mark_compliant(self):
        self.task.action_submit()
        self.task.action_mark_compliant()
        self.assertEqual(self.task.state, 'compliant')

    def test_07_mark_non_compliant(self):
        self.task.action_submit()
        self.task.action_mark_non_compliant()
        self.assertEqual(self.task.state, 'non_compliant')

    def test_08_close_compliant(self):
        self.task.action_submit()
        self.task.action_mark_compliant()
        self.task.action_close()
        self.assertEqual(self.task.state, 'closed')

    def test_09_reopen_closed(self):
        self.task.action_submit()
        self.task.action_mark_compliant()
        self.task.action_close()
        self.task.action_reopen()
        self.assertEqual(self.task.state, 'pending')

    def test_10_direct_state_write_blocked(self):
        with self.assertRaises(AccessError):
            self.task.write({'state': 'closed'})

    def test_11_wrong_target_rejected(self):
        with self.assertRaises(ValidationError):
            self.task.write({'vehicle_id': 1})

    def test_12_semantic_duplicate_rejected(self):
        with self.assertRaises(ValidationError):
            self.env['fleetone.compliance.task'].create({'company_id': self.company.id, 'requirement_id': self.requirement.id, 'title': 'Duplicate', 'due_date': fields.Date.context_today(self.env['fleetone.compliance.task']), 'assigned_user_id': self.env.user.id})

    def test_13_event_created(self):
        self.assertTrue(self.task.event_ids)

    def test_14_event_immutable(self):
        with self.assertRaises(AccessError):
            self.task.event_ids[:1].write({'message': 'tamper'})

    def test_15_task_requirement_action(self):
        self.assertEqual(self.task.action_open_requirement()['res_id'], self.requirement.id)

    def test_16_task_events_action(self):
        self.assertEqual(self.task.action_open_events()['res_model'], 'fleetone.compliance.event')


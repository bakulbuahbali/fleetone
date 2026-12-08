from odoo.exceptions import UserError
from .common import QueryOneTestCommon


class TestV2Workspace(QueryOneTestCommon):
    def test_prepare_and_direct_preview(self):
        query = self._create_query()
        query.action_prepare()
        self.assertEqual(query.state, 'approved')
        action = query.action_preview()
        execution = self.env['queryone.query.execution'].with_user(self.admin_user).browse(action['res_id'])
        self.assertEqual(execution.state, 'success')
        self.assertTrue(execution.is_preview)
        self.assertTrue(execution.can_continue_preview)
        self.assertIn('value', str(execution.preview_table))
        actual = execution.action_execute_preview()
        self.assertFalse(self.env['queryone.query.execution'].browse(actual['res_id']).is_preview)

    def test_stale_preview_cannot_continue(self):
        query = self._approve(self._create_query())
        action = query.action_preview()
        execution = self.env['queryone.query.execution'].with_user(self.admin_user).browse(action['res_id'])
        query.write({'sql_text': 'SELECT 2 AS value'})
        with self.assertRaises(UserError):
            execution.action_execute_preview()

    def test_legacy_decision_contract(self):
        registry = self.env['queryone.handler.registry']
        columns = [{'name': 'decision'}, {'name': 'blockers'}]
        self.assertEqual(registry._legacy_readiness(columns, [['READY', 'None']]), 'ready')
        self.assertEqual(registry._legacy_readiness(columns, [['BLOCKED', 'QA_WINDOW']]), 'blocked')
        self.assertEqual(registry._legacy_readiness(columns, [['READY', 'None']], True), 'unknown')
        self.assertEqual(registry._legacy_readiness([{'name': 'message'}], [['READY']]), 'unknown')

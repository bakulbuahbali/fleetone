"""Approval keeps server authorization and refreshes dependent form visibility."""
from odoo.exceptions import UserError
from .common import QueryOneTestCommon


class TestQueryOneApprovalRefresh(QueryOneTestCommon):
    def assert_form_reload(self, action):
        self.assertEqual(action['tag'], 'display_notification')
        self.assertEqual(action['params']['next'], {
            'type': 'ir.actions.client', 'tag': 'reload',
        })

    def test_validate_refreshes_and_retains_validated_state(self):
        query = self._create_query().with_user(self.admin_user)
        self.assert_form_reload(query.action_validate())
        self.assertEqual(query.state, 'validated')

    def test_approve_refreshes_and_preview_opens(self):
        query = self._create_query().with_user(self.admin_user)
        query.action_validate()
        self.assert_form_reload(query.action_approve())
        self.assertEqual(query.state, 'approved')
        preview = query.action_preview()
        self.assertEqual(preview['res_model'], 'queryone.query.execution')
        self.assertTrue(self.env['queryone.query.execution'].browse(preview['res_id']).is_preview)

    def test_refresh_does_not_approve_draft(self):
        query = self._create_query().with_user(self.admin_user)
        with self.assertRaises(UserError):
            query.action_approve()
        self.assertEqual(query.state, 'draft')

    def test_material_edit_still_invalidates_approval(self):
        query = self._approve(self._create_query())
        query.write({'sql_text': 'SELECT 2 AS value'})
        self.assertEqual(query.state, 'draft')
        with self.assertRaises(UserError):
            query.action_preview()

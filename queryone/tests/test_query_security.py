from odoo.exceptions import AccessError

from .common import QueryOneTestCommon


class TestQueryOneSecurity(QueryOneTestCommon):

    def test_query_user_cannot_approve(self):
        query = self._create_query()
        query.with_user(self.admin_user).action_validate()
        with self.assertRaises(AccessError):
            query.with_user(self.query_user).action_approve()

    def test_execution_audit_is_immutable(self):
        query = self._approve(self._create_query())
        execution = self.env["queryone.execution.service"].with_user(self.admin_user)._run_query(
            query.with_user(self.admin_user)
        )
        self.assertEqual(execution.state, "success")
        with self.assertRaises(AccessError):
            execution.with_user(self.admin_user).write({"message": "tamper"})
        with self.assertRaises(AccessError):
            execution.with_user(self.admin_user).unlink()

    def test_production_write_requires_explicit_query_opt_in(self):
        self.env["ir.config_parameter"].sudo().set_param("queryone.environment", "production")
        query = self._create_query(
            execution_mode="sql",
            operation_type="update",
            sql_text="UPDATE res_partner SET active = TRUE WHERE id = -1",
        )
        query = self._approve(query)
        execution = self.env["queryone.execution.service"].with_user(self.admin_user)._run_query(
            query.with_user(self.admin_user)
        )
        self.assertEqual(execution.state, "blocked")
        self.assertEqual(execution.environment_type, "production")
        self.assertTrue(execution.error_message)

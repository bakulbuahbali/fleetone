from odoo.exceptions import ValidationError

from .common import QueryOneTestCommon


class TestQueryOneScenario(QueryOneTestCommon):

    def test_skip_rerun_rejects_generic_orm_create(self):
        query = self._create_query(
            execution_mode="orm",
            operation_type="create",
            sql_text=False,
            orm_model="res.partner",
            orm_values_json='{"name": "Idempotency Test"}',
            domain_json="[]",
            is_demo_query=True,
        )
        query = self._approve(query)
        scenario = self.env["queryone.scenario"].with_user(self.admin_user).create(
            {
                "name": "Skip Requires Handler",
                "rerun_policy": "skip",
                "step_ids": [(0, 0, {"name": "Create", "query_id": query.id})],
            }
        )
        with self.assertRaises(ValidationError):
            scenario.action_validate()


    def test_resettable_demo_rejects_raw_sql_write(self):
        query = self._approve(
            self._create_query(
                execution_mode="sql",
                operation_type="update",
                sql_text="UPDATE res_partner SET active = TRUE WHERE id = -1",
            )
        )
        scenario = self.env["queryone.scenario"].with_user(self.admin_user).create(
            {
                "name": "Unsafe Resettable Demo",
                "scenario_type": "demo",
                "allow_reset": True,
                "rerun_policy": "block",
                "step_ids": [(0, 0, {"name": "Raw Write", "query_id": query.id})],
            }
        )
        with self.assertRaises(ValidationError):
            scenario.action_validate()

    def test_step_atomic_scenario_runs_once(self):
        query = self._approve(self._create_query())
        scenario = self._create_active_scenario([query], rerun_policy="block")
        run = self.env["queryone.scenario.runner"].with_user(self.admin_user)._run_scenario(
            scenario.with_user(self.admin_user)
        )
        self.assertEqual(run.state, "success")
        self.assertEqual(len(run.execution_ids), 1)
        self.assertEqual(run.execution_ids.state, "success")

    def test_whole_scenario_rolls_back_prior_business_step(self):
        create_query = self._approve(
            self._create_query(
                name="Create Atomic Partner",
                execution_mode="orm",
                operation_type="create",
                sql_text=False,
                orm_model="res.partner",
                orm_values_json='{"name": "QueryOne Atomic Rollback Partner"}',
                domain_json="[]",
                is_demo_query=True,
            )
        )
        failure_query = self._approve(
            self._create_query(
                name="Runtime Failure",
                sql_text="SELECT 1 / 0 AS failure",
            )
        )
        scenario = self._create_active_scenario(
            [create_query, failure_query],
            name="Atomic Rollback Scenario",
            atomicity="scenario",
            rerun_policy="block",
        )
        run = self.env["queryone.scenario.runner"].with_user(self.admin_user)._run_scenario(
            scenario.with_user(self.admin_user)
        )
        self.assertEqual(run.state, "failed")
        self.assertFalse(
            self.env["res.partner"].search([("name", "=", "QueryOne Atomic Rollback Partner")], limit=1)
        )
        self.assertIn("rolled_back", run.execution_ids.mapped("state"))

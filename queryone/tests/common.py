from odoo.tests.common import TransactionCase, new_test_user


class QueryOneTestCommon(TransactionCase):
    """Small deterministic fixture shared by QueryOne native Odoo tests."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.admin_user = new_test_user(
            cls.env,
            login="queryone_test_admin",
            groups="base.group_user,queryone.group_queryone_admin",
            name="QueryOne Test Administrator",
            company_id=cls.env.company.id,
        )
        cls.query_user = new_test_user(
            cls.env,
            login="queryone_test_reader",
            groups="base.group_user,queryone.group_queryone_user",
            name="QueryOne Test Query User",
            company_id=cls.env.company.id,
        )
        cls.operator_user = new_test_user(
            cls.env,
            login="queryone_test_operator",
            groups="base.group_user,queryone.group_queryone_operator",
            name="QueryOne Test Operator",
            company_id=cls.env.company.id,
        )
        cls.env["ir.config_parameter"].sudo().set_param("queryone.environment", "test")
        cls.env["ir.config_parameter"].sudo().set_param("queryone.allow_sql_write", "True")
        cls.env["ir.config_parameter"].sudo().set_param("queryone.allow_orm_unlink", "True")
        cls.env["ir.config_parameter"].sudo().set_param("queryone.allow_scenario_reset", "True")

    def _query_values(self, **overrides):
        values = {
            "name": "QueryOne Test Definition",
            "execution_mode": "sql",
            "operation_type": "select",
            "sql_text": "SELECT 1 AS value",
            "owner_id": self.admin_user.id,
            "visibility": "shared",
            "company_id": self.env.company.id,
        }
        values.update(overrides)
        return values

    def _create_query(self, **overrides):
        return self.env["queryone.query"].with_user(self.admin_user).create(
            self._query_values(**overrides)
        )

    def _approve(self, query):
        query = query.with_user(self.admin_user)
        query.action_validate()
        query.action_approve()
        return query

    def _create_active_scenario(
        self,
        queries,
        *,
        name="QueryOne Test Scenario",
        atomicity="step",
        rerun_policy="block",
    ):
        scenario = self.env["queryone.scenario"].with_user(self.admin_user).create(
            {
                "name": name,
                "scenario_type": "demo",
                "company_id": self.env.company.id,
                "atomicity": atomicity,
                "rerun_policy": rerun_policy,
                "allow_reset": True,
                "step_ids": [
                    (
                        0,
                        0,
                        {
                            "sequence": index * 10,
                            "name": f"Step {index}: {query.name}",
                            "query_id": query.id,
                            "required": True,
                            "stop_on_error": True,
                        },
                    )
                    for index, query in enumerate(queries, start=1)
                ],
            }
        )
        scenario.action_validate()
        scenario.action_activate()
        return scenario

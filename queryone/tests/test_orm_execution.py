from .common import QueryOneTestCommon


class TestQueryOneOrmExecution(QueryOneTestCommon):

    def test_orm_create_uses_business_orm(self):
        query = self._create_query(
            execution_mode="orm",
            operation_type="create",
            sql_text=False,
            orm_model="res.partner",
            orm_values_json='{"name": "QueryOne ORM Demo Partner"}',
            domain_json="[]",
            is_demo_query=True,
        )
        query = self._approve(query)
        before = self.env["res.partner"].search_count([("name", "=", "QueryOne ORM Demo Partner")])
        execution = self.env["queryone.execution.service"].with_user(self.admin_user)._run_query(
            query.with_user(self.admin_user)
        )
        after = self.env["res.partner"].search_count([("name", "=", "QueryOne ORM Demo Partner")])
        self.assertEqual(execution.state, "success")
        self.assertEqual(after, before + 1)

    def test_orm_write_preview_does_not_change_data(self):
        partner = self.env["res.partner"].create({"name": "QueryOne Before"})
        query = self._create_query(
            execution_mode="orm",
            operation_type="write",
            sql_text=False,
            orm_model="res.partner",
            orm_values_json='{"name": "QueryOne After"}',
            domain_json=f'[["id", "=", {partner.id}]]',
        )
        query = self._approve(query)
        execution = self.env["queryone.execution.service"].with_user(self.admin_user)._run_query(
            query.with_user(self.admin_user), preview=True
        )
        self.assertEqual(execution.state, "success")
        self.assertEqual(partner.name, "QueryOne Before")
        self.assertEqual(execution.result_row_count, 1)

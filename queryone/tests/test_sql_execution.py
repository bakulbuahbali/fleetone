from .common import QueryOneTestCommon


class TestQueryOneSqlExecution(QueryOneTestCommon):

    def test_parameterized_select_returns_bounded_result(self):
        partner = self.env["res.partner"].create({"name": "QueryOne SQL Test Partner"})
        query = self._create_query(
            sql_text="SELECT id, name FROM res_partner WHERE id = %(partner_id)s",
            parameter_ids=[
                (0, 0, {"name": "partner_id", "label": "Partner", "data_type": "integer", "required": True})
            ],
        )
        query = self._approve(query)
        execution = self.env["queryone.execution.service"].with_user(self.query_user)._run_query(
            query.with_user(self.query_user),
            {"partner_id": partner.id},
        )
        self.assertEqual(execution.state, "success")
        self.assertEqual(execution.result_row_count, 1)
        self.assertTrue(execution.result_id)
        self.assertEqual(execution.result_id.preview_json[0][0], partner.id)

    def test_select_result_limit_marks_truncated(self):
        self.env["res.partner"].create([
            {"name": "QueryOne Limit Test A"},
            {"name": "QueryOne Limit Test B"},
        ])
        query = self._create_query(
            sql_text="SELECT id FROM res_partner ORDER BY id",
            max_rows=1,
        )
        query = self._approve(query)
        execution = self.env["queryone.execution.service"].with_user(self.query_user)._run_query(
            query.with_user(self.query_user)
        )
        self.assertEqual(execution.state, "success")
        self.assertEqual(execution.result_row_count, 1)
        self.assertTrue(execution.result_id)
        self.assertTrue(execution.result_id.truncated)

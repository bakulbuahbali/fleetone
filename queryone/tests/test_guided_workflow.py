from .common import QueryOneTestCommon


class TestGuidedWorkflow(QueryOneTestCommon):
    def test_preview_table_and_related_scenario(self):
        query = self._approve(self._create_query(sql_text="SELECT '<b>safe</b>' AS value"))
        scenario = self._create_active_scenario([query])
        execution = self.env['queryone.execution.service'].with_user(self.admin_user)._run_query(query, preview=True)
        self.assertEqual(execution.state, 'success')
        result = execution.result_id.with_user(self.admin_user)
        self.assertTrue(result.guided_is_preview)
        self.assertIn('&lt;b&gt;safe&lt;/b&gt;', str(result.guided_table))
        self.assertEqual(result.action_guided_scenarios()['res_id'], scenario.id)
        self.assertEqual(result.action_guided_execute()['res_model'], 'queryone.query.execution')

    def test_run_failure_shows_visible_error(self):
        query = self._approve(self._create_query(sql_text='SELECT 1 / 0 AS failure'))
        scenario = self._create_active_scenario([query], atomicity='scenario')
        run = self.env['queryone.scenario.runner'].with_user(self.admin_user)._run_scenario(scenario)
        self.assertEqual(run.state, 'failed')
        self.assertIn(run.execution_ids.name, run.with_user(self.admin_user).guided_error)

    def test_success_run_results_navigation(self):
        query = self._approve(self._create_query())
        scenario = self._create_active_scenario([query])
        run = self.env['queryone.scenario.runner'].with_user(self.admin_user)._run_scenario(scenario)
        self.assertEqual(run.state, 'success')
        action = run.with_user(self.admin_user).action_guided_results()
        self.assertEqual(action['res_model'], 'queryone.query.result')
        self.assertEqual(action['res_id'], run.execution_ids.result_id.id)

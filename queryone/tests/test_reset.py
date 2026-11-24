from odoo import fields
from .common import QueryOneTestCommon


class TestQueryOneReset(QueryOneTestCommon):

    def test_reset_deletes_only_provenance_owned_record(self):
        real_partner = self.env["res.partner"].create({"name": "Keep Me"})
        query = self._approve(
            self._create_query(
                execution_mode="orm",
                operation_type="create",
                sql_text=False,
                orm_model="res.partner",
                orm_values_json='{"name": "QueryOne Owned Demo"}',
                domain_json="[]",
                is_demo_query=True,
            )
        )
        scenario = self._create_active_scenario([query], rerun_policy="block")
        run = self.env["queryone.scenario.runner"].with_user(self.admin_user)._run_scenario(
            scenario.with_user(self.admin_user)
        )
        self.assertEqual(run.state, "success")
        provenance = run.demo_record_ids.filtered(lambda rec: rec.ownership_type == "created")
        self.assertEqual(len(provenance), 1)
        demo_partner = self.env["res.partner"].browse(provenance.res_id).exists()
        self.assertTrue(demo_partner)

        result = self.env["queryone.demo.registry"].with_user(self.admin_user)._reset_scenario(
            scenario.with_user(self.admin_user)
        )
        self.assertEqual(result["deleted"], 1)
        self.assertFalse(demo_partner.exists())
        self.assertTrue(real_partner.exists())
        self.assertEqual(provenance.reset_state, "deleted")

    def test_resettable_demo_rejects_updated_provenance(self):
        from odoo.exceptions import ValidationError

        scenario = self.env["queryone.scenario"].with_user(self.admin_user).create({
            "name": "Reset Safety Test",
            "scenario_type": "demo",
            "allow_reset": True,
            "rerun_policy": "block",
        })
        # Minimal runtime evidence objects are created through internal boundaries.
        run = self.env["queryone.scenario.run"].with_user(self.admin_user)._create_internal({
            "scenario_id": scenario.id,
            "user_id": self.admin_user.id,
            "company_id": self.env.company.id,
            "database_name": self.env.cr.dbname,
            "environment_type": "test",
            "state": "running",
            "atomicity": "step",
            "rerun_policy": "block",
            "started_at": fields.Datetime.now(),
            "running_lock_key": f"reset-safety:{scenario.id}",
        })
        query = self._approve(self._create_query())
        step = self.env["queryone.scenario.step"].with_user(self.admin_user).create({
            "scenario_id": scenario.id,
            "sequence": 10,
            "name": "Evidence",
            "query_id": query.id,
        })
        partner = self.env["res.partner"].create({"name": "Existing Business Record"})
        with self.assertRaises(ValidationError):
            self.env["queryone.demo.registry"].with_user(self.admin_user)._register_provenance(
                [{
                    "model_name": "res.partner",
                    "res_id": partner.id,
                    "external_key": "EXISTING-001",
                    "ownership_type": "updated",
                }],
                run,
                step,
            )

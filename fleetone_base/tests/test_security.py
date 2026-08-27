from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, tagged, new_test_user


@tagged("post_install", "-at_install")
class TestFleetOneBaseSecurity(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = new_test_user(
            cls.env,
            login="fleetone-base-user",
            groups="fleetone_base.group_fleetone_user",
            company_id=cls.env.company.id,
        )
        cls.manager = new_test_user(
            cls.env,
            login="fleetone-base-manager",
            groups="fleetone_base.group_fleetone_manager",
            company_id=cls.env.company.id,
        )

    def test_user_is_read_only_on_master_configuration(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.department"].with_user(self.user).create({
                "code": "USR-DENY", "name": "Must Be Denied",
            })

    def test_manager_can_create_but_not_directly_delete(self):
        record = self.env["fleetone.department"].with_user(self.manager).create({
            "code": "MGR-OK", "name": "Manager Created",
        })
        with self.assertRaises(AccessError):
            record.with_user(self.manager).unlink()

    def test_manager_replacement_delete_moves_reference(self):
        Department = self.env["fleetone.department"]
        source = Department.create({"code": "OLD-D", "name": "Old Department"})
        replacement = Department.create({"code": "NEW-D", "name": "New Department"})
        self.env.company.fleetone_default_department_id = source

        source.with_user(self.manager).action_merge_master_code(
            replacement.with_user(self.manager)
        )
        self.assertFalse(Department.browse(source.id).exists())
        self.assertEqual(self.env.company.fleetone_default_department_id, replacement)

    def test_global_wizard_rejects_unapproved_arbitrary_method(self):
        wizard = self.env["fleetone.global.wizard"].with_user(self.manager).create({
            "operation": "call_model_method",
            "model_id": self.env["ir.model"].search([("model", "=", "fleetone.department")], limit=1).id,
            "method_name": "unlink",
            "dry_run": False,
        })
        with self.assertRaises(AccessError):
            wizard.action_run()

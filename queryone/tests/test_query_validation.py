from odoo.exceptions import ValidationError

from .common import QueryOneTestCommon


class TestQueryOneValidation(QueryOneTestCommon):

    def test_select_definition_validates(self):
        query = self._create_query(sql_text="SELECT id, name FROM res_partner WHERE active = TRUE")
        query.with_user(self.admin_user).action_validate()
        self.assertEqual(query.state, "validated")
        self.assertEqual(query.risk_level, "low")

    def test_multi_statement_is_rejected(self):
        query = self._create_query(sql_text="SELECT 1; SELECT 2")
        with self.assertRaises(ValidationError):
            query.with_user(self.admin_user).action_validate()

    def test_ddl_is_rejected(self):
        query = self._create_query(
            operation_type="select",
            sql_text="DROP TABLE res_partner",
        )
        with self.assertRaises(ValidationError):
            query.with_user(self.admin_user).action_validate()

    def test_operation_mismatch_is_rejected(self):
        query = self._create_query(
            operation_type="select",
            sql_text="UPDATE res_partner SET active = TRUE WHERE id = 1",
        )
        with self.assertRaises(ValidationError):
            query.with_user(self.admin_user).action_validate()

    def test_full_table_update_requires_explicit_admin_flag(self):
        query = self._create_query(
            operation_type="update",
            sql_text="UPDATE res_partner SET active = TRUE",
        )
        with self.assertRaises(ValidationError):
            query.with_user(self.admin_user).action_validate()

    def test_named_parameter_contract(self):
        query = self._create_query(
            sql_text="SELECT id, name FROM res_partner WHERE id = %(partner_id)s",
            parameter_ids=[
                (0, 0, {"name": "partner_id", "label": "Partner", "data_type": "integer", "required": True})
            ],
        )
        query.with_user(self.admin_user).action_validate()
        self.assertEqual(query.state, "validated")

    def test_select_into_is_rejected(self):
        query = self._create_query(sql_text="SELECT id INTO queryone_forbidden_table FROM res_partner")
        with self.assertRaises(ValidationError):
            query.with_user(self.admin_user).action_validate()

    def test_select_for_update_is_rejected(self):
        query = self._create_query(sql_text="SELECT id FROM res_partner WHERE id = 1 FOR UPDATE")
        with self.assertRaises(ValidationError):
            query.with_user(self.admin_user).action_validate()

    def test_select_side_effect_function_is_rejected(self):
        query = self._create_query(sql_text="SELECT nextval('res_partner_id_seq')")
        with self.assertRaises(ValidationError):
            query.with_user(self.admin_user).action_validate()

    def test_explain_analyze_is_rejected(self):
        query = self._create_query(sql_text="EXPLAIN ANALYZE SELECT id FROM res_partner")
        with self.assertRaises(ValidationError):
            query.with_user(self.admin_user).action_validate()

    def test_generic_orm_rejects_x2many_values(self):
        query = self._create_query(
            execution_mode="orm",
            operation_type="create",
            sql_text=False,
            orm_model="res.partner",
            orm_values_json='{"name": "Unsafe Generic Relation", "category_id": [[6, 0, []]]}',
            domain_json="[]",
        )
        with self.assertRaises(ValidationError):
            query.with_user(self.admin_user).action_validate()

# -*- coding: utf-8 -*-

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneCostCode(TransactionCase):

    def test_01_cost_code_extends_base_contract(self):
        fields_map = self.env["fleetone.cost.code"]._fields
        for field_name in (
            "cost_category",
            "cost_type",
            "severity",
            "requires_approval",
            "approval_amount_threshold",
            "expense_account_id",
        ):
            self.assertIn(field_name, fields_map)

    def test_02_cost_code_normalizes_on_create(self):
        record = self.env["fleetone.cost.code"].create({
            "code": " test cost ",
            "name": "Test Cost",
            "cost_category": "misc",
        })
        self.assertEqual(record.code, "TEST_COST")

    def test_03_negative_approval_threshold_rejected(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.cost.code"].create({
                "code": "NEGATIVE_TEST",
                "name": "Negative Test",
                "cost_category": "misc",
                "approval_amount_threshold": -1,
            })

    def test_04_expense_alias_maps_base_account(self):
        field = self.env["fleetone.cost.code"]._fields["expense_account_id"]
        self.assertTrue(field.related)



# -*- coding: utf-8 -*-

from datetime import timedelta

from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import ContractCase


class TestContractCore(ContractCase):
    def test_01_contract_code_is_generated(self):
        contract = self._create_contract()
        self.assertTrue(contract.contract_code)
        self.assertNotEqual(contract.contract_code, "New")

    def test_02_contract_starts_draft(self):
        self.assertEqual(self._create_contract().state, "draft")

    def test_03_activate_contract(self):
        contract = self._create_contract()
        contract.action_activate()
        self.assertEqual(contract.state, "active")
        self.assertTrue(contract.activated_at)

    def test_04_hold_and_resume(self):
        contract = self._create_contract(); contract.action_activate(); contract.action_hold()
        self.assertEqual(contract.state, "on_hold")
        contract.action_resume(); self.assertEqual(contract.state, "active")

    def test_05_invalid_date_range_rejected(self):
        today = fields.Date.context_today(self.env.user)
        with self.assertRaises(ValidationError):
            self._create_contract(date_start=today, date_end=today - timedelta(days=1))

    def test_06_negative_rate_rejected(self):
        with self.assertRaises(ValidationError):
            self._create_contract(base_rate=-1)

    def test_07_discount_above_100_rejected(self):
        with self.assertRaises(ValidationError):
            self._create_contract(discount_pct=101)

    def test_08_line_subtotal(self):
        contract = self._create_contract()
        line = self.env["fleetone.contract.line"].create({"contract_id": contract.id, "name": "Labor", "quantity": 2, "unit_rate": 50})
        self.assertEqual(line.subtotal, 100)

    def test_09_line_negative_value_rejected(self):
        contract = self._create_contract()
        with self.assertRaises(ValidationError):
            self.env["fleetone.contract.line"].create({"contract_id": contract.id, "name": "Bad", "quantity": -1})

    def test_10_event_created_on_contract_create(self):
        contract = self._create_contract()
        self.assertTrue(contract.event_ids.filtered(lambda e: e.event_type == "created"))

    def test_11_event_is_immutable(self):
        contract = self._create_contract()
        with self.assertRaises(AccessError):
            contract.event_ids[:1].write({"message": "forged"})

    def test_12_terminal_contract_locked(self):
        contract = self._create_contract(); contract.action_activate()
        contract._close_contract(fields.Date.context_today(self.env.user), "Done")
        self.assertEqual(contract.state, "closed")
        with self.assertRaises(AccessError):
            contract.write({"name": "Changed"})

    def test_13_renewal_creates_draft(self):
        contract = self._create_contract(); contract.action_activate()
        today = fields.Date.context_today(self.env.user)
        wizard = self.env["fleetone.contract.renew.wizard"].create({"contract_id": contract.id, "new_start": today + timedelta(days=91), "new_end": today + timedelta(days=181), "copy_scope_lines": False, "copy_unit_coverage": False})
        action = wizard.action_confirm()
        renewed = self.env["fleetone.contract"].browse(action["res_id"])
        self.assertEqual(renewed.state, "draft")
        self.assertEqual(renewed.renewal_of_id, contract)

    def test_14_required_coverage_blocks_activation(self):
        required = self.env["fleetone.contract.type"].create({"name": "Coverage Required", "code": "COVERREQ", "contract_scope": "rental", "require_unit_coverage": True})
        contract = self._create_contract(contract_type_id=required.id)
        with self.assertRaises(ValidationError):
            contract.action_activate()


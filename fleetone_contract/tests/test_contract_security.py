
# -*- coding: utf-8 -*-

from odoo.exceptions import AccessError, UserError

from .common import ContractCase


class TestContractSecurity(ContractCase):
    def test_01_direct_state_write_is_blocked(self):
        contract = self._create_contract()
        with self.assertRaises(AccessError):
            contract.write({"state": "active"})

    def test_02_direct_contract_code_write_is_blocked(self):
        contract = self._create_contract()
        with self.assertRaises(AccessError):
            contract.write({"contract_code": "FORGED"})

    def test_03_non_draft_delete_rejected(self):
        contract = self._create_contract(); contract.action_activate()
        with self.assertRaises(UserError):
            contract.unlink()

    def test_04_event_delete_rejected(self):
        contract = self._create_contract()
        with self.assertRaises(AccessError):
            contract.event_ids[:1].unlink()

    def test_05_close_requires_reason(self):
        contract = self._create_contract(); contract.action_activate()
        with self.assertRaises(Exception):
            contract._close_contract(contract.date_start, "")

    def test_06_stage_is_synchronized(self):
        contract = self._create_contract(); self.assertEqual(contract.stage_id.state_key, "draft")
        contract.action_activate(); self.assertEqual(contract.stage_id.state_key, "active")


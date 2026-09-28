# -*- coding: utf-8 -*-
from pathlib import Path

from odoo.exceptions import AccessError

from .common import InsuranceCase


class TestInsuranceSecurityContracts(InsuranceCase):
    def test_01_event_unlink_blocked(self):
        with self.assertRaises(AccessError):
            self.policy.event_ids[:1].unlink()

    def test_02_policy_state_readonly_contract(self):
        self.assertTrue(self.env["fleetone.insurance.policy"]._fields["state"].readonly)

    def test_03_claim_state_readonly_contract(self):
        self.assertTrue(self.env["fleetone.insurance.claim"]._fields["state"].readonly)

    def test_04_policy_number_readonly_contract(self):
        self.assertTrue(self.env["fleetone.insurance.policy"]._fields["policy_number"].readonly)

    def test_05_claim_number_readonly_contract(self):
        self.assertTrue(self.env["fleetone.insurance.claim"]._fields["claim_number"].readonly)

    def test_06_policy_manager_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_insurance.group_fleetone_insurance_manager"))

    def test_07_adjuster_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_insurance.group_fleetone_insurance_adjuster"))

    def test_08_auditor_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_insurance.group_fleetone_insurance_auditor"))

    def test_09_historical_acl_xmlid_exists(self):
        self.assertTrue(self.env.ref("fleetone_insurance.access_fleetone_insurance_fleetone_insurance"))

    def test_10_report_actions_exist(self):
        self.assertTrue(self.env.ref("fleetone_insurance.action_report_insurance_policy"))
        self.assertTrue(self.env.ref("fleetone_insurance.action_report_insurance_claim"))

    def test_11_cron_exists(self):
        self.assertTrue(self.env.ref("fleetone_insurance.ir_cron_fleetone_insurance_policy_expiry"))

    def test_12_sequences_exist(self):
        self.assertTrue(self.env.ref("fleetone_insurance.seq_fleetone_insurance_policy"))
        self.assertTrue(self.env.ref("fleetone_insurance.seq_fleetone_insurance_claim"))
        self.assertTrue(self.env.ref("fleetone_insurance.seq_fleetone_insurance_endorsement"))


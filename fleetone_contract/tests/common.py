
# -*- coding: utf-8 -*-

from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase


class ContractCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Contract Test Counterparty"})
        cls.contract_type = cls.env["fleetone.contract.type"].create({
            "name": "Runtime Test Type",
            "code": "RUNTIME",
            "contract_scope": "operational",
            "default_notice_days": 14,
        })

    def _contract_vals(self, **extra):
        today = fields.Date.context_today(self.env.user)
        vals = {
            "name": "Runtime Test Contract",
            "company_id": self.env.company.id,
            "contract_type_id": self.contract_type.id,
            "partner_id": self.partner.id,
            "date_start": today,
            "date_end": today + timedelta(days=90),
        }
        vals.update(extra)
        return vals

    def _create_contract(self, **extra):
        return self.env["fleetone.contract"].create(self._contract_vals(**extra))


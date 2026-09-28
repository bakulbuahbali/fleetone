# -*- coding: utf-8 -*-

from odoo.exceptions import AccessError, ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install", "fleetone_maintenance_history")
class TestMaintenanceHistorySecurity(TransactionCase):
    def test_history_manual_create_is_denied_in_backend(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.maintenance.history"].create({})

    def test_history_detail_manual_create_is_denied_in_backend(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.maintenance.history.part"].create({})

    def test_quick_review_requires_selected_code_for_filter_type(self):
        wizard = self.env["fleetone.maintenance.history.filter.wizard"].new({
            "company_id": self.env.company.id,
            "filter_type": "repair_code",
            "state_scope": "all",
        })
        with self.assertRaises(ValidationError):
            wizard._check_filter()


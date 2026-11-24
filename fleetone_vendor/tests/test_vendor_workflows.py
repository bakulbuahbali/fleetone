# -*- coding: utf-8 -*-
from odoo import fields
from odoo.exceptions import AccessError, ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneVendorWorkflows(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.partner = cls.env["res.partner"].create(
            {"name": "Vendor Workflow Test", "is_company": True, "zip": "40115"}
        )
        cls.vendor = cls.env["fleetone.vendor"].create(
            {"partner_id": cls.partner.id, "company_id": cls.company.id, "code": "WFLOW"}
        )

    def test_01_compliance_workflow(self):
        self.vendor.action_submit_compliance()
        self.assertEqual(self.vendor.compliance_status, "pending")
        self.vendor.action_approve_compliance()
        self.assertEqual(self.vendor.compliance_status, "approved")

    def test_02_contract_activation_and_snapshot(self):
        contract = self.env["fleetone.vendor.contract"].create(
            {
                "name": "Annual Service",
                "vendor_id": self.vendor.id,
                "company_id": self.company.id,
                "date_start": fields.Date.context_today(self.env.user),
            }
        )
        self.assertTrue(contract.contract_code)
        contract.action_activate()
        self.assertEqual(contract.state, "active")
        self.assertTrue(contract.pricing_snapshot_json)

    def test_03_blocked_vendor_cannot_activate_contract(self):
        self.vendor.action_block_compliance()
        contract = self.env["fleetone.vendor.contract"].create(
            {
                "name": "Blocked Contract",
                "vendor_id": self.vendor.id,
                "company_id": self.company.id,
                "date_start": fields.Date.context_today(self.env.user),
            }
        )
        with self.assertRaises(ValidationError):
            contract.action_activate()

    def test_04_contract_line_duplicate_button(self):
        contract = self.env["fleetone.vendor.contract"].create(
            {
                "name": "Line Test",
                "vendor_id": self.vendor.id,
                "company_id": self.company.id,
                "date_start": fields.Date.context_today(self.env.user),
            }
        )
        line = self.env["fleetone.vendor.contract.line"].create(
            {"contract_id": contract.id, "name": "Inspection", "qty": 1, "price_unit": 50}
        )
        line.action_duplicate_line()
        self.assertEqual(len(contract.line_ids), 2)

    def test_05_service_rating_approval_creates_summary_rating(self):
        rating = self.env["fleetone.vendor.service.rating"].create(
            {
                "vendor_id": self.vendor.id,
                "company_id": self.company.id,
                "date": fields.Date.context_today(self.env.user),
                "service_category": "repair",
            }
        )
        for line in rating.line_ids:
            line.score = 4
        rating.action_submit()
        rating.action_approve()
        self.assertEqual(rating.state, "approved")
        self.assertTrue(rating.vendor_rating_id)

    def test_06_history_helper_creates_confirmed_event(self):
        history = self.env["fleetone.vendor.history"].log_event(
            self.vendor,
            event_type="service",
            summary="Outside repair completed",
            reference="RO-TEST",
        )
        self.assertEqual(history.state, "confirmed")
        self.assertEqual(history.vendor_id, self.vendor)

    def test_07_zip_locator_wizard(self):
        wizard = self.env["fleetone.vendor.lookup.wizard"].create(
            {"company_id": self.company.id, "zip_query": "401", "require_outside_repair": True}
        )
        wizard.action_search()
        self.assertIn(self.vendor, wizard.result_line_ids.mapped("vendor_id"))


    def test_09_zip_filters_before_limit(self):
        self.vendor.write({"is_outside_repair_vendor": True})
        vendors = self.env["fleetone.vendor"].find_vendors_by_zip("401", limit=1, domain=[
            ("id", "=", self.vendor.id), ("is_outside_repair_vendor", "=", True)])
        self.assertEqual(vendors, self.vendor)

    def test_10_locator_counts_only_confirmed_service_evidence(self):
        self.vendor.write({"is_outside_repair_vendor": True})
        History = self.env["fleetone.vendor.history"]
        History.log_event(self.vendor, event_type="service", summary="Confirmed repair")
        History.log_event(self.vendor, event_type="service", state="cancelled")
        wizard = self.env["fleetone.vendor.lookup.wizard"].create({"zip_query": "401"})
        wizard.action_search()
        line = wizard.result_line_ids.filtered(lambda rec: rec.vendor_id == self.vendor)
        self.assertEqual(line.maintenance_count, 1)
        self.assertTrue(line.last_service_date)

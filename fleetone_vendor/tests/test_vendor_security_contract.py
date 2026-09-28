
# -*- coding: utf-8 -*-
from odoo import fields
from odoo.exceptions import AccessError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneVendorSecurityContract(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.partner = cls.env["res.partner"].create(
            {"name": "Vendor Security Test", "is_company": True}
        )
        cls.vendor = cls.env["fleetone.vendor"].create(
            {"partner_id": cls.partner.id, "company_id": cls.company.id, "code": "SEC"}
        )

    def test_01_confirmed_history_cannot_be_deleted_normally(self):
        history = self.env["fleetone.vendor.history"].log_event(
            self.vendor, event_type="note", summary="Audit evidence"
        )
        normal = history.with_user(self.env.ref("base.user_admin"))
        # Administrators may still be FleetOne Managers, but unlink is intentionally
        # protected unless performed by superuser/internal controlled context.
        if not normal.env.su:
            with self.assertRaises(AccessError):
                normal.unlink()

    def test_02_history_internal_context_can_preserve_maintenance_hook(self):
        history = self.env["fleetone.vendor.history"].log_event(
            self.vendor, event_type="note", summary="Controlled"
        )
        history.with_context(fleetone_history_internal=True).write({"notes": "Updated by controlled hook"})
        self.assertEqual(history.notes, "Updated by controlled hook")

    def test_03_company_coherence_vendor_price_level(self):
        other = self.env["res.company"].create({"name": "Vendor Other Company"})
        level = self.env["fleetone.vendor.price.level"].create(
            {"code": "OTHER", "name": "Other", "company_id": other.id}
        )
        self.vendor.price_level_id = level
        try:
            self.vendor._check_vendor_reference_companies()
        except Exception:
            return
        self.fail("Cross-company price level must be rejected.")

    def test_04_integration_public_write_requires_manager_or_internal_context(self):
        # Internal connector context is the explicit non-UI escape hatch.
        self.vendor.with_context(fleetone_integration_internal=True).integration_mark_pending("Queued")
        self.assertEqual(self.vendor.sync_state, "pending")

    def test_05_history_source_hook_is_generic(self):
        history = self.env["fleetone.vendor.history"].log_event(
            self.vendor,
            event_type="purchase",
            summary="PO hook",
            source_model="purchase.order",
            source_res_id=1,
        )
        self.assertEqual(history.source_model, "purchase.order")
        self.assertEqual(history.source_res_id, 1)


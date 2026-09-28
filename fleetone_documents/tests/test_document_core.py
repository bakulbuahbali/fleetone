# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo.exceptions import AccessError, ValidationError
from odoo.tests.common import tagged

from .common import FleetOneDocumentsCommon


@tagged("post_install", "-at_install")
class TestFleetOneDocumentCore(FleetOneDocumentsCommon):

    def test_01_document_number_is_generated(self):
        self.assertTrue(self.document.doc_no)
        self.assertNotEqual(self.document.doc_no, "New")

    def test_02_document_number_unique_constraint_contract(self):
        self.assertTrue(
            hasattr(
                type(self.env["fleetone.document"]),
                "_fleetone_document_name_company_uniq",
            )
            or hasattr(
                self.env["fleetone.document"],
                "_fleetone_document_name_company_uniq",
            )
        )

    def test_03_expiry_fields_are_computed(self):
        self.assertFalse(self.document.is_expired)
        self.assertIn(self.document.expiry_status, ("valid", "expiring"))

    def test_04_invalid_validity_range_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.document.write(
                {
                    "valid_from": self.today + timedelta(days=20),
                    "valid_to": self.today,
                }
            )

    def test_05_direct_state_write_is_blocked(self):
        with self.assertRaises(AccessError):
            self.document.write({"state": "active"})

    def test_06_officer_action_controls_state(self):
        self.document.action_confirm_document()
        self.assertEqual(self.document.state, "active")
        self.document.action_mark_expired()
        self.assertEqual(self.document.state, "expired")
        self.document.action_reactivate_document()
        self.assertEqual(self.document.state, "draft")

    def test_07_required_attachment_is_enforced_on_activation(self):
        required_type = self.doc_type.copy(
            {
                "name": "Attachment Required",
                "code": "ATTREQ",
                "requires_attachment": True,
            }
        )
        doc = self.env["fleetone.document"].create(
            {
                "name": "Attachment Required Document",
                "doc_type_id": required_type.id,
                "valid_to": self.today + timedelta(days=30),
            }
        )
        with self.assertRaises(ValidationError):
            doc.action_confirm_document()
        self.create_attachment_line(doc)
        doc.action_confirm_document()
        self.assertEqual(doc.state, "active")

    def test_08_document_line_current_version_is_unique(self):
        line1 = self.create_attachment_line(name="v1.txt")
        line2 = self.create_attachment_line(name="v2.txt")
        self.assertTrue(line2.is_current)
        self.assertFalse(line1.is_current)

    def test_09_document_line_open_action_exists(self):
        line = self.create_attachment_line()
        action = line.action_open_attachment()
        self.assertEqual(action["type"], "ir.actions.act_url")

    def test_10_document_summary_contains_business_state(self):
        summary = self.document._get_related_summary()
        self.assertEqual(summary["document_id"], self.document.id)
        self.assertEqual(summary["state"], self.document.state)


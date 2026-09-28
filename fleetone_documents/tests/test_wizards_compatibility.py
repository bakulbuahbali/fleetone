# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError
from odoo.tests.common import tagged

from .common import FleetOneDocumentsCommon


@tagged("post_install", "-at_install")
class TestFleetOneDocumentsWizardsCompatibility(FleetOneDocumentsCommon):

    def test_31_upload_wizard_creates_version_line(self):
        attachment = self.env["ir.attachment"].create(
            {
                "name": "wizard-upload.txt",
                "type": "binary",
                "datas": "V2l6YXJkIFVwbG9hZA==",
            }
        )
        wizard = self.env["fleetone.document.upload.wizard"].create(
            {
                "document_id": self.document.id,
                "attachment_ids": [(6, 0, [attachment.id])],
            }
        )
        wizard.action_upload()
        self.assertEqual(self.document.line_count, 1)
        self.assertEqual(self.document.latest_attachment_id.name, "wizard-upload.txt")

    def test_32_link_wizard_preserves_attachment_identity(self):
        attachment = self.env["ir.attachment"].create(
            {
                "name": "existing-link.txt",
                "type": "binary",
                "datas": "RXhpc3RpbmcgTGluaw==",
            }
        )
        wizard = self.env["fleetone.document.link.wizard"].create(
            {
                "document_id": self.document.id,
                "attachment_ids": [(6, 0, [attachment.id])],
            }
        )
        wizard.action_link()
        self.assertEqual(self.document.latest_attachment_id, attachment)

    def test_33_manager_reassign_wizard_moves_target(self):
        wizard = self.env["fleetone.document.reassign.wizard"].create(
            {
                "document_id": self.document.id,
                "target_kind": "vehicle",
                "vehicle_id": self.vehicle.id,
                "reason": "Operational reassignment test",
            }
        )
        wizard.action_reassign()
        self.assertEqual(self.document.vehicle_id, self.vehicle)
        self.assertEqual(self.document.document_scope, "vehicle")

    def test_34_driver_document_type_compatibility_exists(self):
        compat = self.env["fleetone.driver.document.type"].search(
            [("canonical_type_id", "=", self.driver_doc_type.id)],
            limit=1,
        )
        self.assertTrue(compat)
        self.assertEqual(compat.code, self.driver_doc_type.code)
        self.assertEqual(compat.company_id, self.env.company)

    def test_35_driver_document_compatibility_projects_canonical_data(self):
        document = self.env["fleetone.document"].create(
            {
                "name": "Compatibility Driver Document",
                "doc_type_id": self.driver_doc_type.id,
                "driver_profile_id": self.driver.id,
                "reference": "COMPAT-35",
                "valid_to": self.today,
            }
        )
        compat = self.env["fleetone.driver.document"].search(
            [("canonical_document_id", "=", document.id)],
            limit=1,
        )
        self.assertTrue(compat)
        self.assertEqual(compat.driver_id, self.driver)
        self.assertEqual(compat.document_number, document.doc_no)

    def test_36_compatibility_register_is_read_only(self):
        compat = self.env["fleetone.driver.document.type"].search(
            [("canonical_type_id", "=", self.driver_doc_type.id)],
            limit=1,
        )
        with self.assertRaises(AccessError):
            compat.write({"name": "Forbidden"})

    def test_37_handoff_action_delegates_to_canonical_document(self):
        document = self.env["fleetone.document"].create(
            {
                "name": "Compatibility Workflow",
                "doc_type_id": self.driver_doc_type.id,
                "driver_profile_id": self.driver.id,
                "reference": "COMPAT-37",
                "valid_to": self.today,
            }
        )
        compat = self.env["fleetone.driver.document"].search(
            [("canonical_document_id", "=", document.id)],
            limit=1,
        )
        compat.action_set_valid()
        self.assertEqual(document.state, "active")

    def test_38_company_settings_bridge_is_registered(self):
        for field_name in (
            "fleetone_document_default_reminder_days",
            "fleetone_document_restrict_confidential_download",
            "fleetone_document_retention_days",
        ):
            self.assertIn(field_name, self.env["res.config.settings"]._fields)

    def test_39_expiry_cron_method_is_callable(self):
        self.assertTrue(hasattr(self.env["fleetone.document"], "_cron_refresh_document_status"))

    def test_40_no_parallel_unit_picture_model_is_defined_by_documents(self):
        picture_model = self.env.ref("fleetone_vehicle.model_fleetone_vehicle_picture")
        self.assertEqual(picture_model.model, "fleetone.vehicle.picture")
        self.assertFalse(
            self.env["ir.model.data"].search(
                [
                    ("module", "=", "fleetone_documents"),
                    ("name", "=", "model_fleetone_vehicle_picture"),
                ],
                limit=1,
            )
        )


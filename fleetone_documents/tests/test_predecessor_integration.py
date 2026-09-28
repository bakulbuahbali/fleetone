# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo.tests.common import tagged

from .common import FleetOneDocumentsCommon


@tagged("post_install", "-at_install")
class TestFleetOneDocumentsPredecessors(FleetOneDocumentsCommon):

    def test_11_canonical_driver_syncs_employee_and_partner(self):
        doc = self.env["fleetone.document"].create(
            {
                "name": "Driver Evidence",
                "doc_type_id": self.driver_doc_type.id,
                "driver_profile_id": self.driver.id,
                "reference": "DRV-REF-11",
                "valid_to": self.today + timedelta(days=60),
            }
        )
        self.assertEqual(doc.driver_id, self.employee)
        self.assertEqual(doc.partner_id, self.partner)
        self.assertEqual(doc.document_scope, "driver")

    def test_12_employee_link_resolves_canonical_driver(self):
        doc = self.env["fleetone.document"].create(
            {
                "name": "Employee Evidence",
                "doc_type_id": self.driver_doc_type.id,
                "driver_id": self.employee.id,
                "reference": "DRV-REF-12",
                "valid_to": self.today + timedelta(days=60),
            }
        )
        self.assertEqual(doc.driver_profile_id, self.driver)

    def test_13_vehicle_action_context_uses_canonical_unit(self):
        action = self.vehicle.action_view_fleetone_documents()
        self.assertEqual(action["res_model"], "fleetone.document")
        self.assertIn(("vehicle_id", "=", self.vehicle.id), action["domain"])

    def test_14_driver_action_context_uses_canonical_driver(self):
        action = self.driver.action_view_documents()
        self.assertIn(("driver_profile_id", "=", self.driver.id), action["domain"])

    def test_15_license_cert_document_relation(self):
        license_type = self.env["fleetone.license.type"].create(
            {
                "name": "Documents Driver License Type",
                "code": "DOCDLT",
                "scope": "external",
                "category": "driver",
                "company_id": self.env.company.id,
            }
        )
        license_record = self.env["fleetone.driver.license"].create(
            {
                "driver_id": self.driver.id,
                "license_type_id": license_type.id,
                "name": "Documents Driver License",
                "reference": "DL-DOC-15",
                "issue_date": self.today,
                "expiry_date": self.today + timedelta(days=365),
            }
        )
        doc = self.env["fleetone.document"].create(
            {
                "name": "Driver License Scan",
                "driver_license_id": license_record.id,
                "valid_to": license_record.expiry_date,
            }
        )
        self.assertEqual(doc.driver_profile_id, self.driver)
        self.assertEqual(doc.document_scope, "license")
        self.assertIn(doc, license_record.fleetone_document_ids)

    def test_16_medical_integer_handoff_receives_document_id(self):
        medical = self.env["fleetone.driver.medical"].create(
            {
                "driver_id": self.driver.id,
                "medical_kind": "dot_physical",
                "title": "Documents DOT Physical",
            }
        )
        doc = self.env["fleetone.document"].create(
            {
                "name": "Medical Evidence",
                "driver_medical_id": medical.id,
            }
        )
        self.assertEqual(medical.documents_document_id, doc.id)
        self.assertEqual(medical.documents_document_ref_id, doc)

    def test_17_unit_license_digital_evidence_link(self):
        license_type = self.env["fleetone.license.type"].create(
            {
                "name": "Documents Vehicle Registration",
                "code": "DOCVREG",
                "category": "vehicle",
                "scope": "vehicle",
                "company_id": self.env.company.id,
                "requires_expiry_date": True,
                "requires_license_number": True,
            }
        )
        vehicle_license = self.env["fleetone.vehicle.license"].create(
            {
                "vehicle_id": self.vehicle.id,
                "license_type_id": license_type.id,
                "license_number": "DOC-REG-17",
                "registration_number": "DOC-REG-17",
                "issue_date": self.today,
                "expiry_date": self.today + timedelta(days=365),
                "name": "Documents Registration",
            }
        )
        doc = self.env["fleetone.document"].create(
            {
                "name": "Registration PDF",
                "vehicle_license_id": vehicle_license.id,
                "valid_to": vehicle_license.expiry_date,
            }
        )
        self.assertEqual(doc.vehicle_id, self.vehicle)
        self.assertEqual(doc.document_scope, "license")
        self.assertIn(doc, vehicle_license.fleetone_document_ids)

    def test_18_partner_documents_are_navigable(self):
        doc = self.document.copy({"name": "Partner Evidence", "partner_id": self.partner.id})
        action = self.partner.action_view_fleetone_documents()
        self.assertEqual(action["res_model"], "fleetone.document")
        self.assertIn(doc, self.partner.fleetone_document_ids)

    def test_19_component_extension_contract_is_registered(self):
        self.assertIn("document_ids", self.env["fleetone.component.registry"]._fields)
        self.assertTrue(hasattr(self.env["fleetone.component.registry"], "action_view_documents"))

    def test_20_vehicle_picture_remains_external_owner(self):
        self.assertIn("fleetone.vehicle.picture", self.env.registry)
        model_ref = self.env.ref("fleetone_vehicle.model_fleetone_vehicle_picture")
        self.assertEqual(model_ref.model, "fleetone.vehicle.picture")


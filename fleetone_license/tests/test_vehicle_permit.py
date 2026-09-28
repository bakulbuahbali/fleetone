# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests.common import tagged

from .common import FleetOneLicenseCommon


@tagged("post_install", "-at_install")
class TestFleetOneVehiclePermit(FleetOneLicenseCommon):

    def test_11_vehicle_license_handoff_fields_exist(self):
        for field_name in (
            "registration_number", "card_number", "policy_number", "jurisdiction",
            "document_received", "renewal_cost", "penalty_amount", "compliance_status",
        ):
            self.assertIn(field_name, self.env["fleetone.vehicle.license"]._fields)

    def test_12_permit_handoff_fields_exist(self):
        for field_name in (
            "permit_number", "permit_category", "permit_scope", "route_description",
            "permitted_goods", "permit_fee", "security_deposit", "compliance_status",
        ):
            self.assertIn(field_name, self.env["fleetone.permit"]._fields)

    def test_13_negative_vehicle_license_amount_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.vehicle_license.write({"renewal_cost": -1})

    def test_14_negative_permit_fee_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.permit.write({"permit_fee": -1})

    def test_15_route_permit_requires_origin_destination(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.permit"].create({
                "vehicle_id": self.vehicle.id,
                "permit_type_id": self.permit_type.id,
                "license_number": "ROUTE-BAD",
                "permit_number": "ROUTE-BAD",
                "permit_scope": "route",
                "issue_date": fields.Date.context_today(self.env["fleetone.permit"]),
                "name": "Invalid Route Permit",
            })

    def test_16_vehicle_license_receive_document(self):
        self.vehicle_license.action_receive_document()
        self.assertTrue(self.vehicle_license.document_received)
        self.assertTrue(self.vehicle_license.document_received_date)

    def test_17_permit_receive_document(self):
        self.permit.action_receive_document()
        self.assertTrue(self.permit.document_received)

    def test_18_expiring_status_can_be_refreshed(self):
        today = fields.Date.context_today(self.env["fleetone.unit.license"])
        self.vehicle_license.unit_license_id.write({"expiry_date": today + timedelta(days=5)})
        self.vehicle_license.unit_license_id._compute_expiry_metrics()
        self.assertEqual(self.vehicle_license.expiry_status, "expiring")

    def test_19_vehicle_license_code_is_stable(self):
        code = self.vehicle_license.code
        self.vehicle_license.write({"jurisdiction": "Updated"})
        self.assertEqual(self.vehicle_license.code, code)

    def test_20_permit_type_is_canonical(self):
        self.assertEqual(self.permit.permit_type_id, self.permit_type)


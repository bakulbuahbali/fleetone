# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import Command, fields
from odoo.tests.common import TransactionCase


class FleetOneDocumentsCommon(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        manager_group = cls.env.ref("fleetone_documents.group_document_manager")
        cls.env.user.write({"groups_id": [Command.link(manager_group.id)]})

        cls.today = fields.Date.context_today(cls.env["fleetone.document"])

        cls.partner = cls.env["res.partner"].create({"name": "FleetOne Documents Test Partner"})
        cls.employee = cls.env["hr.employee"].create(
            {"name": "FleetOne Documents Test Driver", "company_id": cls.env.company.id}
        )
        cls.driver = cls.env["fleetone.driver"].create(
            {
                "name": "FleetOne Documents Test Driver",
                "partner_id": cls.partner.id,
                "employee_id": cls.employee.id,
                "is_driver": True,
            }
        )

        cls.vehicle_model = cls.env.ref("fleetone_vehicle.fleetone_vehicle_model_unspecified")
        cls.vehicle = cls.env["fleet.vehicle"].create(
            {
                "model_id": cls.vehicle_model.id,
                "license_plate": "DOC-TEST-900",
                "fleetone_unit_id": "DOCUNIT900",
            }
        )

        cls.doc_type = cls.env["fleetone.document.type"].create(
            {
                "name": "FleetOne Test Document",
                "code": "DOCTEST",
                "category": "general",
                "applies_to": "global",
                "company_id": cls.env.company.id,
                "requires_expiry": True,
                "default_reminder_days": 30,
            }
        )
        cls.driver_doc_type = cls.env["fleetone.document.type"].create(
            {
                "name": "FleetOne Driver Evidence",
                "code": "DRVDOCTEST",
                "category": "driver",
                "applies_to": "driver",
                "company_id": cls.env.company.id,
                "requires_expiry": True,
                "requires_reference": True,
                "default_reminder_days": 30,
            }
        )

        cls.document = cls.env["fleetone.document"].create(
            {
                "name": "Core Test Document",
                "doc_type_id": cls.doc_type.id,
                "company_id": cls.env.company.id,
                "valid_from": cls.today,
                "valid_to": cls.today + timedelta(days=90),
            }
        )

    def create_attachment_line(self, document=None, name="evidence.txt", current=True):
        document = document or self.document
        attachment = self.env["ir.attachment"].create(
            {
                "name": name,
                "type": "binary",
                "datas": "VGVzdCBGbGVldE9uZSBEb2N1bWVudHM=",
                "mimetype": "text/plain",
            }
        )
        line = self.env["fleetone.document.line"].create(
            {
                "document_id": document.id,
                "name": name,
                "attachment_id": attachment.id,
                "effective_date": self.today,
                "is_current": current,
            }
        )
        return line


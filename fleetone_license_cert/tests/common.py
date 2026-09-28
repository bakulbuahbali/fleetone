# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase


class FleetOneLicenseCertCommon(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "FleetOne License Test Driver"})
        cls.employee = cls.env["hr.employee"].create({"name": "FleetOne License Test Driver", "company_id": cls.env.company.id})
        cls.driver = cls.env["fleetone.driver"].create(
            {
                "name": "FleetOne License Test Driver",
                "partner_id": cls.partner.id,
                "employee_id": cls.employee.id,
                "is_driver": True,
            }
        )
        cls.license_type = cls.env["fleetone.license.type"].create(
            {
                "name": "Commercial Driver License",
                "code": "CDL",
                "scope": "external",
                "category": "driver",
                "company_id": cls.env.company.id,
                "default_reminder_days": 30,
            }
        )
        cls.cert_type = cls.env["fleetone.certification.type"].create(
            {
                "name": "DOT Physical",
                "code": "DOT-PHY",
                "category": "medical",
                "scope": "person",
                "company_id": cls.env.company.id,
                "default_reminder_days": 30,
            }
        )
        cls.today = fields.Date.today()
        cls.license = cls.env["fleetone.driver.license"].create(
            {
                "driver_id": cls.driver.id,
                "license_type_id": cls.license_type.id,
                "name": "Primary Driver License",
                "reference": "DL-TEST-001",
                "issue_date": cls.today,
                "expiry_date": cls.today + timedelta(days=90),
            }
        )
        cls.certification = cls.env["fleetone.driver.certification"].create(
            {
                "driver_id": cls.driver.id,
                "certification_type_id": cls.cert_type.id,
                "name": "DOT Physical 2026",
                "reference": "DOT-TEST-001",
                "issue_date": cls.today,
                "expiry_date": cls.today + timedelta(days=180),
                "result_status": "pass",
                "medical_status": "fit",
            }
        )


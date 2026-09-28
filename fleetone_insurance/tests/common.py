# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase


class InsuranceCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.insurer = cls.env["res.partner"].create({"name": "Insurance Test Co", "is_company": True})
        cls.broker = cls.env["res.partner"].create({"name": "Insurance Broker Test", "is_company": True})
        cls.brand = cls.env["fleet.vehicle.model.brand"].create({"name": "FleetOne Insurance Test Brand"})
        cls.vehicle_model = cls.env["fleet.vehicle.model"].create({"name": "Insurance Test Model", "brand_id": cls.brand.id})
        cls.vehicle = cls.env["fleet.vehicle"].create({
            "model_id": cls.vehicle_model.id,
            "license_plate": "INS-TEST-01",
            "company_id": cls.company.id,
            "fleetone_unit_id": "INSTEST01",
        })
        cls.coverage = cls.env["fleetone.insurance.coverage"].create({
            "name": "Test Comprehensive",
            "code": "TEST-COMP",
            "coverage_type": "comprehensive",
            "company_id": cls.company.id,
        })
        today = fields.Date.context_today(cls.env["fleetone.insurance.policy"])
        cls.policy = cls.env["fleetone.insurance.policy"].create({
            "name": "Fleet Insurance Test Policy",
            "company_id": cls.company.id,
            "insurer_id": cls.insurer.id,
            "broker_id": cls.broker.id,
            "date_start": today,
            "date_end": today + timedelta(days=365),
            "insured_value": 100000000,
            "coverage_ids": [(0, 0, {
                "coverage_id": cls.coverage.id,
                "coverage_limit": 100000000,
                "deductible": 500000,
                "effective_date": today,
                "expiry_date": today + timedelta(days=365),
            })],
            "vehicle_ids": [(0, 0, {
                "vehicle_id": cls.vehicle.id,
                "insured_value": 100000000,
                "date_start": today,
                "date_end": today + timedelta(days=365),
                "is_primary": True,
            })],
        })


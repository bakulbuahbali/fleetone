# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import Command, fields
from odoo.tests.common import TransactionCase


class FleetOneLicenseCommon(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        manager_group = cls.env.ref("fleetone_license.group_vehicle_license_manager")
        cls.env.user.write({"group_ids": [Command.link(manager_group.id)]})

        cls.license_type = cls.env["fleetone.license.type"].create({
            "name": "Vehicle Registration Test",
            "code": "VREGTEST",
            "category": "vehicle",
            "scope": "vehicle",
            "mandatory_for_vehicle": True,
            "requires_issue_date": True,
            "requires_expiry_date": True,
            "requires_license_number": True,
            "renewal_rule": "manual",
            "remind_before_days": 30,
            "company_id": cls.env.company.id,
        })
        cls.permit_type = cls.env["fleetone.permit.type"].create({
            "name": "Route Permit Test",
            "code": "RPTTEST",
            "permit_scope": "unit",
            "permit_category": "route",
            "requires_vehicle_link": True,
            "requires_issue_date": True,
            "requires_expiry_date": True,
            "requires_permit_number": True,
            "renewal_rule": "manual",
            "company_id": cls.env.company.id,
        })

        model = cls.env.ref("fleetone_vehicle.fleetone_vehicle_model_unspecified")
        cls.vehicle = cls.env["fleet.vehicle"].create({
            "model_id": model.id,
            "license_plate": "TEST-LIC-900",
            "fleetone_unit_id": "UNIT-LIC-900",
        })

        today = fields.Date.context_today(cls.env["fleetone.unit.license"])
        cls.vehicle_license = cls.env["fleetone.vehicle.license"].create({
            "vehicle_id": cls.vehicle.id,
            "license_type_id": cls.license_type.id,
            "license_number": "REG-900",
            "registration_number": "REG-900",
            "issue_date": today,
            "expiry_date": today + timedelta(days=365),
            "name": "Registration UNIT-LIC-900",
        })
        cls.permit = cls.env["fleetone.permit"].create({
            "vehicle_id": cls.vehicle.id,
            "permit_type_id": cls.permit_type.id,
            "license_number": "PERMIT-900",
            "permit_number": "PERMIT-900",
            "permit_scope": "route",
            "origin_location": "A",
            "destination_location": "B",
            "issue_date": today,
            "expiry_date": today + timedelta(days=90),
            "name": "Route Permit UNIT-LIC-900",
        })


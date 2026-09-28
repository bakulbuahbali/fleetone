# -*- coding: utf-8 -*-
"""Shared deterministic fixtures for FleetOne Meter tests."""

from datetime import datetime, timedelta

from odoo import Command
from odoo.tests.common import TransactionCase


class FleetOneMeterCase(TransactionCase):
    """Small fixture that uses the real canonical ``fleet.vehicle`` Unit master."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        Brand = cls.env["fleet.vehicle.model.brand"]
        cls.brand = Brand.search([], limit=1) or Brand.create({"name": "Meter Test Brand"})
        VehicleModel = cls.env["fleet.vehicle.model"]
        cls.vehicle_model = VehicleModel.search([], limit=1) or VehicleModel.create({
            "name": "Meter Test Model",
            "brand_id": cls.brand.id,
        })

        cls.base_datetime = datetime(2026, 8, 18, 8, 0, 0)
        cls.meter_user = cls._new_user(
            "user",
            [
                "fleetone_meter.group_fleetone_meter_user",
                "fleetone_tracker.group_fleetone_tracker_user",
            ],
        )
        cls.meter_manager = cls._new_user(
            "manager",
            [
                "fleetone_meter.group_fleetone_meter_manager",
                "fleetone_tracker.group_fleetone_tracker_manager",
            ],
        )
        cls.meter_viewer = cls._new_user(
            "viewer",
            ["fleetone_meter.group_fleetone_meter_viewer"],
        )

    @classmethod
    def _new_user(cls, suffix, xmlids):
        groups = [cls.env.ref(xmlid).id for xmlid in xmlids]
        return cls.env["res.users"].create({
            "name": "Meter %s" % suffix.title(),
            "login": "meter.%s@example.invalid" % suffix,
            "company_id": cls.env.company.id,
            "company_ids": [Command.set(cls.env.company.ids)],
            "group_ids": [Command.set(groups)],
        })

    def _new_vehicle(self, suffix, **extra):
        vals = {
            "model_id": self.vehicle_model.id,
            "fleetone_unit_id": "MTR-%s" % suffix,
        }
        vals.update(extra)
        return self.env["fleet.vehicle"].with_context(
            fleetone_vehicle_master_action=True
        ).create(vals)

    def _primary_meter(self, vehicle):
        vehicle.invalidate_recordset()
        return vehicle.fleetone_primary_meter_id

    def _new_secondary_meter(self, vehicle, name="Auxiliary Hour Meter", **extra):
        vals = {
            "vehicle_id": vehicle.id,
            "name": name,
            "meter_type": "hours",
            "uom": "hours",
            "is_primary": False,
            "sync_to_fleet_odometer": False,
        }
        vals.update(extra)
        return self.env["fleetone.vehicle.meter"].with_user(self.meter_manager).create(vals)

    def _draft_reading(self, meter, value, when=None, user=None, **extra):
        vals = {
            "meter_id": meter.id,
            "value": value,
            "date": when or self.base_datetime,
            "source": "manual",
        }
        vals.update(extra)
        return self.env["fleetone.vehicle.meter.line"].with_user(
            user or self.meter_user
        ).create(vals)

    def _posted_reading(self, meter, value, when=None, user=None, **extra):
        actor = user or self.meter_user
        reading = self._draft_reading(meter, value, when=when, user=actor, **extra)
        reading.with_user(actor).action_post()
        return reading

    def _next_day(self, days=1):
        return self.base_datetime + timedelta(days=days)


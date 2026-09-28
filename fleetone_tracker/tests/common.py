# -*- coding: utf-8 -*-

from datetime import datetime

from odoo import Command
from odoo.tests.common import TransactionCase


class FleetOneTrackerCase(TransactionCase):
    """Small deterministic fixture shared by Tracker tests."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Brand = cls.env["fleet.vehicle.model.brand"]
        cls.brand = Brand.search([], limit=1) or Brand.create({"name": "Tracker Test Brand"})
        VehicleModel = cls.env["fleet.vehicle.model"]
        cls.vehicle_model = VehicleModel.search([], limit=1) or VehicleModel.create({
            "name": "Tracker Test Model",
            "brand_id": cls.brand.id,
        })

        cls.location_a = cls.env["fleetone.tracker.location"].create({
            "code": "TRK-A",
            "name": "Tracker Yard A",
            "location_type": "yard",
            "company_id": cls.env.company.id,
            "is_billing_location": True,
            "default_billing_enabled": True,
            "default_billing_cycle": "hour",
            "default_billing_rate": 10.0,
        })
        cls.location_b = cls.env["fleetone.tracker.location"].create({
            "code": "TRK-B",
            "name": "Tracker Customer B",
            "location_type": "customer",
            "company_id": cls.env.company.id,
            "is_billing_location": True,
            "default_billing_enabled": True,
            "default_billing_cycle": "hour",
            "default_billing_rate": 20.0,
        })
        cls.rate = cls.env["fleetone.tracker.rate"].create({
            "code": "TRK-HOUR",
            "name": "Tracker Hourly Rate",
            "company_id": cls.env.company.id,
            "rate_scope": "global",
            "billing_uom": "hour",
            "rate_amount": 20.0,
            "rounding_method": "exact",
            "rounding_interval": 1.0,
            "billing_enabled": True,
        })

    def _new_vehicle(self, unit_id):
        return self.env["fleet.vehicle"].with_context(
            fleetone_vehicle_master_action=True
        ).create({
            "model_id": self.vehicle_model.id,
            "fleetone_unit_id": unit_id,
        })

    def _new_tracker_user(self, suffix, group_xmlid):
        group = self.env.ref(group_xmlid)
        return self.env["res.users"].create({
            "name": "Tracker %s" % suffix,
            "login": "tracker.%s@example.invalid" % suffix.lower().replace(" ", "."),
            "company_id": self.env.company.id,
            "company_ids": [Command.set(self.env.company.ids)],
            "group_ids": [Command.set([group.id])],
        })

    def _transfer(self, unit, target, when=None, meter=0.0, note="Tracker test transfer", user=None):
        env = self.env if user is None else self.env(user=user)
        wizard = env["fleetone.transfer.unit.wizard"].create({
            "tracker_unit_id": unit.id,
            "target_location_id": target.id,
            "transfer_datetime": when or datetime(2026, 8, 18, 8, 0, 0),
            "meter_value": meter,
            "note": note,
        })
        return wizard.action_confirm_transfer()


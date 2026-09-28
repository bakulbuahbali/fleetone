# -*- coding: utf-8 -*-
"""Deterministic FleetOne PM fixtures built on the real predecessor models."""

from odoo import Command
from odoo.tests.common import TransactionCase


class FleetOnePMCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.pm_viewer = cls._new_user("viewer", ["fleetone_pm.group_fleetone_pm_viewer"])
        cls.pm_user = cls._new_user("user", ["fleetone_pm.group_fleetone_pm_user"])
        cls.pm_manager = cls._new_user(
            "manager",
            ["fleetone_pm.group_fleetone_pm_manager", "fleetone_meter.group_fleetone_meter_manager"],
        )
        cls.no_role = cls._new_user("norole", ["base.group_user"])

        brand_model = cls.env["fleet.vehicle.model.brand"]
        cls.brand = brand_model.search([], limit=1) or brand_model.create({"name": "PM Test Brand"})
        vehicle_model = cls.env["fleet.vehicle.model"]
        cls.vehicle_model = vehicle_model.search([], limit=1) or vehicle_model.create({
            "name": "PM Test Model",
            "brand_id": cls.brand.id,
        })

        cls.pm_group = cls.env["fleetone.pm.group"].with_user(cls.pm_manager).create({
            "code": "PM-TST",
            "name": "PM Test Group",
            "pm_group_type": "vehicle",
            "meter_basis": "days",
            "auto_generate_on_unit_create": True,
        })
        cls.repair_code = cls._new_repair_code("OIL", "Oil Change")
        cls.template_line = cls.env["fleetone.pm.group.line"].with_user(cls.pm_manager).create({
            "pm_group_id": cls.pm_group.id,
            "repair_code_id": cls.repair_code.id,
            "frequency": "each",
            "schedule_type": "floating",
            "service_level": 2,
            "interval_days": 30,
        })
        cls.vehicle = cls._new_vehicle("A", pm_group=cls.pm_group)
        cls.schedule = cls.env["fleetone.vehicle.pm.schedule"].search([
            ("vehicle_id", "=", cls.vehicle.id),
            ("repair_code", "=", cls.repair_code.code),
        ], limit=1)
        if not cls.schedule:
            cls.pm_group._sync_vehicle_schedule(cls.vehicle)
            cls.schedule = cls.env["fleetone.vehicle.pm.schedule"].search([
                ("vehicle_id", "=", cls.vehicle.id),
                ("repair_code", "=", cls.repair_code.code),
            ], limit=1)

    @classmethod
    def _new_user(cls, suffix, xmlids):
        groups = [cls.env.ref(xmlid).id for xmlid in xmlids]
        return cls.env["res.users"].create({
            "name": "PM %s" % suffix.title(),
            "login": "pm.%s@example.invalid" % suffix,
            "company_id": cls.env.company.id,
            "company_ids": [Command.set(cls.env.company.ids)],
            "group_ids": [Command.set(groups)],
        })

    @classmethod
    def _new_repair_code(cls, code, name=None, **extra):
        values = {
            "code": "PM-%s" % code,
            "name": name or code,
            "company_id": cls.env.company.id,
            "criticality": "routine",
        }
        values.update(extra)
        return cls.env["fleetone.pm.repair.code"].with_user(cls.pm_manager).create(values)

    @classmethod
    def _new_vehicle(cls, suffix, pm_group=None):
        values = {
            "model_id": cls.vehicle_model.id,
            "fleetone_unit_id": "PM-%s" % suffix,
        }
        if pm_group:
            values["fleetone_pm_group_id"] = pm_group.id
        return cls.env["fleet.vehicle"].with_context(fleetone_vehicle_master_action=True).create(values)

    def _new_manual_schedule(self, suffix="MAN", **extra):
        repair = self._new_repair_code(suffix, "Manual %s" % suffix)
        values = {
            "vehicle_id": self.vehicle.id,
            "pm_group_id": self.pm_group.id,
            "repair_code_id": repair.id,
            "repair_code": repair.code,
            "frequency": "each",
            "schedule_type": "floating",
            "service_level": 3,
            "interval_days": 20,
        }
        values.update(extra)
        return self.env["fleetone.vehicle.pm.schedule"].with_user(self.pm_user).create(values)



# -*- coding: utf-8 -*-
from odoo import Command, fields
from odoo.tests.common import TransactionCase


class FleetOneTicklerCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.viewer = cls._new_user("viewer", ["fleetone_tickler.group_fleetone_tickler_viewer"])
        cls.user = cls._new_user("user", ["fleetone_tickler.group_fleetone_tickler_user"])
        cls.manager = cls._new_user(
            "manager",
            ["fleetone_tickler.group_fleetone_tickler_manager", "fleetone_pm.group_fleetone_pm_manager"],
        )
        cls.no_role = cls._new_user("norole", ["base.group_user"])

        brand_model = cls.env["fleet.vehicle.model.brand"]
        cls.brand = brand_model.search([], limit=1) or brand_model.create({"name": "Tickler Test Brand"})
        model_model = cls.env["fleet.vehicle.model"]
        cls.vehicle_model = model_model.search([], limit=1) or model_model.create(
            {"name": "Tickler Test Model", "brand_id": cls.brand.id}
        )
        cls.vehicle = cls.env["fleet.vehicle"].with_context(fleetone_vehicle_master_action=True).create(
            {"model_id": cls.vehicle_model.id, "fleetone_unit_id": "TK-UNIT-A"}
        )
        cls.vehicle_b = cls.env["fleet.vehicle"].with_context(fleetone_vehicle_master_action=True).create(
            {"model_id": cls.vehicle_model.id, "fleetone_unit_id": "TK-UNIT-B"}
        )
        cls.repair_code = cls.env["fleetone.pm.repair.code"].with_user(cls.manager).create(
            {"code": "TK-LAMP", "name": "Lamp / Visibility", "company_id": cls.env.company.id}
        )
        cls.category = cls.env["fleetone.vehicle.tickler.category"].with_user(cls.manager).create(
            {"code": "TK-CAT", "name": "Test Finding", "company_id": cls.env.company.id}
        )
        cls.template = cls.env["fleetone.vehicle.tickler.template"].with_user(cls.manager).create(
            {
                "code": "TK-TPL",
                "name": "Cracked Lens",
                "company_id": cls.env.company.id,
                "category_id": cls.category.id,
                "repair_code_id": cls.repair_code.id,
                "lead_days": 3,
                "escalation_days": 2,
                "severity": "medium",
                "description": "Inspect and replace damaged lens at next service.",
            }
        )

    @classmethod
    def _new_user(cls, suffix, xmlids):
        return cls.env["res.users"].create(
            {
                "name": "Tickler %s" % suffix.title(),
                "login": "tickler.%s@example.invalid" % suffix,
                "company_id": cls.env.company.id,
                "company_ids": [Command.set(cls.env.company.ids)],
                "group_ids": [Command.set([cls.env.ref(xmlid).id for xmlid in xmlids])],
            }
        )

    def _new_tickler(self, **extra):
        values = {
            "name": "Cracked headlight lens",
            "company_id": self.env.company.id,
            "vehicle_id": self.vehicle.id,
            "repair_code_id": self.repair_code.id,
            "category_id": self.category.id,
            "responsible_id": self.user.id,
            "due_date": fields.Date.today(),
            "lead_days": 3,
            "escalation_days": 2,
        }
        values.update(extra)
        return self.env["fleetone.vehicle.tickler"].with_user(self.user).create(values)




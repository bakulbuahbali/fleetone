# -*- coding: utf-8 -*-

from odoo.fields import Command
from odoo.tests.common import TransactionCase


class ComponentCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.manager_user = cls.env["res.users"].create({
            "name": "FleetOne Component Test Manager",
            "login": "fleetone.component.test.manager",
            "company_id": cls.env.company.id,
            "company_ids": [Command.set(cls.env.company.ids)],
            "group_ids": [Command.set([cls.env.ref("fleetone_component.group_fleetone_component_manager").id])],
        })
        cls.read_user = cls.env["res.users"].create({
            "name": "FleetOne Component Test Reader",
            "login": "fleetone.component.test.reader",
            "company_id": cls.env.company.id,
            "company_ids": [Command.set(cls.env.company.ids)],
            "group_ids": [Command.set([cls.env.ref("fleetone_component.group_fleetone_component_user").id])],
        })
        cls.category = cls.env["fleetone.component.category"].create({
            "name": "Test Engine",
            "code": "TENG",
            "company_id": cls.env.company.id,
        })
        cls.template = cls.env["fleetone.component.template"].create({
            "name": "Test Engine Assembly",
            "code": "T-ENGINE",
            "category_id": cls.category.id,
            "company_id": cls.env.company.id,
            "serial_required": False,
            "pm_enabled": False,
        })

    def _registry(self, serial=None):
        values = {
            "template_id": self.template.id,
            "company_id": self.env.company.id,
        }
        if serial:
            values["serial_no"] = serial
        return self.env["fleetone.component.registry"].create(values)

    def _managed_vehicle(self, unit_id):
        return self.env["fleet.vehicle"].with_context(fleetone_vehicle_master_action=True).create({
            "fleetone_unit_id": unit_id,
        })





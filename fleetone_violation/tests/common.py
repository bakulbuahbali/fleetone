# -*- coding: utf-8 -*-
from datetime import date
from odoo.tests.common import TransactionCase


class ViolationCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company=cls.env.company
        cls.driver=cls.env["fleetone.driver"].create({"name":"Violation Test Driver","company_id":cls.company.id})
        cls.category=cls.env["fleetone.violation.category"].create({"name":"Test Moving","code":"TEST-MOVING","company_id":cls.company.id})
        cls.code=cls.env["fleetone.violation.code"].create({
            "name":"Test Speeding","code":"TEST-SPEEDING","company_id":cls.company.id,"category_id":cls.category.id,
            "severity":"moderate","default_points":3.0,"default_fine":100.0,"default_due_days":30,"appeal_days":14,"payroll_deduction_allowed":True,
        })
        cls.violation=cls.env["fleetone.driver.violation"].create({
            "company_id":cls.company.id,"driver_id":cls.driver.id,"violation_date":date(2026,8,21),"citation_number":"TEST-001",
        })
        cls.line=cls.env["fleetone.driver.violation.line"].create({"violation_id":cls.violation.id,"violation_code_id":cls.code.id})

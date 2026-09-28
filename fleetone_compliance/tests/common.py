# -*- coding: utf-8 -*-
from datetime import timedelta
from odoo import fields
from odoo.tests.common import TransactionCase

class ComplianceCase(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.category = cls.env['fleetone.compliance.category'].create({'name': 'Compliance Test Category', 'code': 'TEST-CMP', 'company_id': cls.company.id, 'category_type': 'regulatory', 'criticality': 'high'})
        cls.requirement = cls.env['fleetone.compliance.requirement'].create({'name': 'Manual Organization Requirement', 'code': 'TEST-ORG', 'company_id': cls.company.id, 'category_id': cls.category.id, 'target_scope': 'organization', 'evidence_source': 'manual', 'review_frequency_days': 30, 'lead_days': 7})
        today = fields.Date.context_today(cls.env['fleetone.compliance.task'])
        cls.task = cls.env['fleetone.compliance.task'].create({'company_id': cls.company.id, 'requirement_id': cls.requirement.id, 'title': 'Organization Compliance Test', 'due_date': today + timedelta(days=7), 'assigned_user_id': cls.env.user.id})



# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase

from ..models.common import internal_context


class ReportingCase(TransactionCase):
    """Small deterministic fixture using only Reporting-owned records."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.Report = cls.env["fleetone.reporting.report"]
        cls.Run = cls.env["fleetone.reporting.run"]
        cls.Line = cls.env["fleetone.reporting.line"]
        cls.Kpi = cls.env["fleetone.reporting.kpi"]
        cls.Snapshot = cls.env["fleetone.reporting.kpi.snapshot"]
        cls.Bridge = cls.env["fleetone.tracker.rate.report.bridge"]
        cls.today = fields.Date.context_today(cls.env.user)

    def catalog(self, code="unit_overview"):
        return self.Report.search([("code", "=", code), ("company_id", "=", False)], limit=1)

    def make_run(self, code="unit_overview", **extra):
        vals = {
            "report_id": self.catalog(code).id,
            "company_id": self.company.id,
            "date_from": self.today - timedelta(days=6),
            "date_to": self.today,
        }
        vals.update(extra)
        return self.Run.create(vals)

    def make_internal_line(self, run, **extra):
        vals = {
            "run_id": run.id,
            "period_key": "current",
            "bucket_date": self.today,
            "source_model": "res.company",
            "source_res_id": self.company.id,
            "source_reference": self.company.display_name,
        }
        vals.update(extra)
        return self.Line.sudo().with_context(**internal_context()).create(vals)



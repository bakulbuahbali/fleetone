# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase


class DashboardCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Workspace = cls.env["fleetone.dashboard.workspace"].sudo()
        cls.Tile = cls.env["fleetone.dashboard.tile"].sudo()
        cls.Snapshot = cls.env["fleetone.dashboard.metric.snapshot"].sudo()
        cls.Run = cls.env["fleetone.dashboard.refresh.run"].sudo()
        cls.Bridge = cls.env["fleetone.tracker.rate.dashboard.bridge"].sudo()
        cls.executive = cls.env.ref("fleetone_dashboard.workspace_executive")
        cls.operations = cls.env.ref("fleetone_dashboard.workspace_operations")


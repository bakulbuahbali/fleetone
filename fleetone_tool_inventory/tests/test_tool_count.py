# -*- coding: utf-8 -*-
from odoo.tests.common import tagged
from .common import ToolInventoryCase


@tagged("post_install", "-at_install")
class TestToolPhysicalCount(ToolInventoryCase):
    def _count(self):
        if not self.stock_location: self.skipTest("No internal stock location")
        return self.env["fleetone.tool.physical.count"].sudo().create({"company_id":self.company.id,"stock_location_id":self.stock_location.id})
    def test_01_count_starts_draft(self): self.assertEqual(self._count().state,"draft")
    def test_02_start_loads_tools(self):
        rec=self._count(); rec.action_start_count(); self.assertTrue(rec.line_ids.filtered(lambda l:l.tool_id==self.tool))
    def test_03_start_changes_state(self): rec=self._count(); rec.action_start_count(); self.assertEqual(rec.state,"in_progress")
    def test_04_confirm_count(self): rec=self._count(); rec.action_start_count(); rec.line_ids.write({"result":"present"}); rec.action_confirm(); self.assertEqual(rec.state,"confirmed")
    def test_05_confirm_records_events(self):
        rec=self._count(); rec.action_start_count(); rec.line_ids.write({"result":"present"}); rec.action_confirm(); self.assertTrue(self.tool.event_ids.filtered(lambda e:e.event_type=="count"))
    def test_06_count_metrics(self):
        rec=self._count(); rec.action_start_count(); self.assertEqual(rec.expected_count,len(rec.line_ids))

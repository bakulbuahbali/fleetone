# -*- coding: utf-8 -*-
from odoo.tests.common import tagged
from .common import ToolInventoryCase


@tagged("post_install", "-at_install")
class TestToolInspectionCalibration(ToolInventoryCase):
    def _inspection(self, suffix="A"):
        rec=self.env["fleetone.tool.inspection"].sudo().create({"tool_id":self.tool.id,"inspection_type":"routine"})
        rec.action_load_standard_checklist(); return rec
    def test_01_load_checklist(self): self.assertTrue(self._inspection().line_ids)
    def test_02_pass_inspection(self):
        rec=self._inspection(); rec.line_ids.write({"result":"ok"}); rec.action_complete(); self.assertEqual(rec.result,"pass")
    def test_03_fail_inspection_moves_maintenance(self):
        self.tool.action_set_available(); rec=self._inspection(); rec.line_ids.write({"result":"ok"}); rec.line_ids[:1].write({"result":"fail"}); rec.action_complete(); self.assertEqual(self.tool.state,"maintenance")
    def test_04_inspection_updates_date(self):
        rec=self._inspection(); rec.line_ids.write({"result":"ok"}); rec.action_complete(); self.assertTrue(self.tool.last_inspection_date)
    def test_05_calibration_pass(self):
        rec=self.env["fleetone.tool.calibration"].sudo().create({"tool_id":self.tool.id,"result":"pass"}); rec.action_complete(); self.assertEqual(rec.state,"completed")
    def test_06_calibration_sets_due(self):
        rec=self.env["fleetone.tool.calibration"].sudo().create({"tool_id":self.tool.id,"result":"pass"}); rec.action_complete(); self.assertTrue(self.tool.calibration_due_date)
    def test_07_calibration_fail_moves_maintenance(self):
        self.tool.action_set_available(); rec=self.env["fleetone.tool.calibration"].sudo().create({"tool_id":self.tool.id,"result":"fail"}); rec.action_complete(); self.assertEqual(self.tool.condition_state,"unserviceable")

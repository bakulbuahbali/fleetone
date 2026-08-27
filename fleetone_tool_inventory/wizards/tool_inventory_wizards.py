# -*- coding: utf-8 -*-
"""Focused operator wizards for Tool Inventory evidence workflows."""
from datetime import timedelta

from odoo import fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import require_tool_user


class FleetOneToolMoveWizard(models.TransientModel):
    _name = "fleetone.tool.move.wizard"
    _description = "Move Tool Storage"

    tool_id = fields.Many2one("fleetone.tool.inventory", required=True, readonly=True)
    company_id = fields.Many2one("res.company", related="tool_id.company_id", readonly=True)
    movement_datetime = fields.Datetime(required=True, default=fields.Datetime.now)
    movement_type = fields.Selection(
        [("receive", "Receive"), ("transfer", "Transfer"), ("return", "Return to Storage"), ("other", "Other")],
        default="transfer", required=True,
    )
    to_stock_location_id = fields.Many2one(
        "stock.location", string="Destination Storage", required=True,
        domain="[('usage','=','internal'), '|', ('company_id','=',False), ('company_id','=',company_id)]",
    )
    to_fleetone_location_id = fields.Many2one(
        "fleetone.location", string="Operational Location",
        domain="['|', ('company_id','=',False), ('company_id','=',company_id)]",
    )
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one(); require_tool_user(self.env)
        self.tool_id._move_storage(
            self.to_stock_location_id,
            self.to_fleetone_location_id,
            self.reason,
            movement_type=self.movement_type,
            movement_datetime=self.movement_datetime,
        )
        return {"type": "ir.actions.act_window_close"}


class FleetOneToolInspectionWizard(models.TransientModel):
    _name = "fleetone.tool.inspection.wizard"
    _description = "Record Tool Inspection"

    tool_id = fields.Many2one("fleetone.tool.inventory", required=True, readonly=True)
    inspection_date = fields.Datetime(required=True, default=fields.Datetime.now)
    inspection_type = fields.Selection(
        [("routine", "Routine"), ("pre_use", "Pre-Use"), ("post_use", "Post-Use"), ("incident", "Incident / Damage")],
        default="routine", required=True,
    )
    overall_result = fields.Selection([("pass", "Pass"), ("conditional", "Conditional"), ("fail", "Fail")], required=True, default="pass")
    notes = fields.Text()

    def action_confirm(self):
        self.ensure_one(); require_tool_user(self.env)
        inspection = self.env["fleetone.tool.inspection"].create({
            "tool_id": self.tool_id.id,
            "inspection_date": self.inspection_date,
            "inspection_type": self.inspection_type,
            "notes": self.notes,
        })
        inspection.action_load_standard_checklist()
        if inspection.line_ids:
            inspection.line_ids.write({"result": "ok" if self.overall_result == "pass" else ("attention" if self.overall_result == "conditional" else "fail")})
        inspection.action_complete()
        return {"type": "ir.actions.act_window", "name": _("Tool Inspection"), "res_model": "fleetone.tool.inspection", "res_id": inspection.id, "view_mode": "form", "target": "current"}


class FleetOneToolCalibrationWizard(models.TransientModel):
    _name = "fleetone.tool.calibration.wizard"
    _description = "Record Tool Calibration"

    tool_id = fields.Many2one("fleetone.tool.inventory", required=True, readonly=True)
    calibration_date = fields.Date(required=True, default=fields.Date.context_today)
    provider_id = fields.Many2one("res.partner", string="Calibration Provider")
    certificate_reference = fields.Char()
    result = fields.Selection([("pass", "Pass"), ("limited", "Limited Use"), ("fail", "Fail")], required=True, default="pass")
    next_due_date = fields.Date()
    notes = fields.Text()

    def action_confirm(self):
        self.ensure_one(); require_tool_user(self.env)
        due = self.next_due_date
        if not due and self.tool_id.category_id and self.tool_id.category_id.calibration_interval_days:
            due = self.calibration_date + timedelta(days=self.tool_id.category_id.calibration_interval_days)
        calibration = self.env["fleetone.tool.calibration"].create({
            "tool_id": self.tool_id.id,
            "calibration_date": self.calibration_date,
            "provider_id": self.provider_id.id if self.provider_id else False,
            "certificate_reference": self.certificate_reference,
            "result": self.result,
            "next_due_date": due,
            "notes": self.notes,
        })
        calibration.action_complete()
        return {"type": "ir.actions.act_window", "name": _("Tool Calibration"), "res_model": "fleetone.tool.calibration", "res_id": calibration.id, "view_mode": "form", "target": "current"}

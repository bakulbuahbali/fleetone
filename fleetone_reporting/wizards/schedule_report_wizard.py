
# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import AccessError


class FleetoneReportingScheduleWizard(models.TransientModel):
    _name = "fleetone.reporting.schedule.wizard"
    _description = "FleetOne Reporting Schedule Wizard"

    report_id = fields.Many2one("fleetone.reporting.report", required=True, domain="[('state','=','active')]")
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    name = fields.Char(required=True)
    frequency = fields.Selection([("daily", "Daily"), ("weekly", "Weekly"), ("monthly", "Monthly")], default="monthly", required=True)
    range_days = fields.Integer(default=30, required=True)
    next_run_date = fields.Date(required=True, default=fields.Date.context_today)
    only_exceptions = fields.Boolean()
    compare_previous = fields.Boolean()

    def action_create_schedule(self):
        self.ensure_one()
        if not self.env.user.has_group("fleetone_reporting.group_fleetone_reporting_manager"):
            raise AccessError(_("FleetOne Reporting Manager access is required to create schedules."))
        schedule = self.env["fleetone.reporting.schedule"].create({
            "name": self.name,
            "report_id": self.report_id.id,
            "company_id": self.company_id.id,
            "frequency": self.frequency,
            "range_days": self.range_days,
            "next_run_date": self.next_run_date,
            "only_exceptions": self.only_exceptions,
            "compare_previous": self.compare_previous,
        })
        return {
            "type": "ir.actions.act_window", "name": schedule.display_name,
            "res_model": "fleetone.reporting.schedule", "res_id": schedule.id,
            "view_mode": "form", "target": "current",
        }



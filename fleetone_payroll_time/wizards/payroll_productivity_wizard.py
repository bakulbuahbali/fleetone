# -*- coding: utf-8 -*-
from odoo import fields, models, _
from ..models.common import require_payroll_user

class FleetOnePayrollProductivityWizard(models.TransientModel):
    _name = "fleetone.payroll.productivity.wizard"
    _description = "FleetOne Mechanic Productivity Report Wizard"

    period_id = fields.Many2one("fleetone.payroll.period", required=True, ondelete="cascade")
    driver_ids = fields.Many2many(
        "fleetone.driver",
        "fleetone_payroll_prod_wiz_driver_rel",
        "wizard_id",
        "driver_id",
        string="Drivers / Mechanics",
        domain="[('company_id','=',company_id)]",
    )
    company_id = fields.Many2one(related="period_id.company_id", readonly=True)
    refresh_before_report = fields.Boolean(default=True)

    def action_open_productivity(self):
        self.ensure_one(); require_payroll_user(self.env)
        if self.refresh_before_report and self.period_id.state != "closed":
            self.period_id.action_refresh_productivity()
        domain=[("period_id","=",self.period_id.id)]
        if self.driver_ids: domain.append(("driver_id","in",self.driver_ids.ids))
        return {"type":"ir.actions.act_window","name":_("Mechanic Productivity"),"res_model":"fleetone.payroll.productivity","view_mode":"list,form,pivot,graph","domain":domain}

    def action_print_productivity(self):
        self.ensure_one(); require_payroll_user(self.env)
        if self.refresh_before_report and self.period_id.state != "closed":
            self.period_id.action_refresh_productivity()
        return self.env.ref("fleetone_payroll_time.action_report_payroll_productivity").report_action(self.period_id, data={"driver_ids": self.driver_ids.ids})


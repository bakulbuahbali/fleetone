# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from ..models.common import ensure_company_access, require_analyst


class FleetoneDashboardExportWizard(models.TransientModel):
    _name = "fleetone.dashboard.export.wizard"
    _description = "FleetOne Dashboard Export"

    workspace_id = fields.Many2one("fleetone.dashboard.workspace", required=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self:self.env.company)
    export_type = fields.Selection([("pdf","PDF Summary"),("csv","CSV Data")],required=True,default="pdf")
    period_key = fields.Selection([("today","Today"),("wtd","Week to Date"),("mtd","Month to Date"),("qtd","Quarter to Date"),("ytd","Year to Date"),("last_30","Last 30 Days"),("last_90","Last 90 Days"),("previous_month","Previous Month"),("custom","Custom")],required=True,default="mtd")
    date_from = fields.Date()
    date_to = fields.Date()

    @api.constrains("period_key","date_from","date_to")
    def _check_dates(self):
        for rec in self:
            if rec.period_key=="custom" and (not rec.date_from or not rec.date_to): raise ValidationError(_("Custom export requires both dates."))
            if rec.date_from and rec.date_to and rec.date_from>rec.date_to: raise ValidationError(_("Start date cannot be after end date."))

    def action_export(self):
        self.ensure_one(); require_analyst(self.env); ensure_company_access(self.env,self.company_id)
        if self.export_type=="pdf":
            return self.env.ref("fleetone_dashboard.action_report_dashboard_workspace").report_action(self.workspace_id,data={"period":self.period_key,"date_from":fields.Date.to_string(self.date_from) if self.date_from else False,"date_to":fields.Date.to_string(self.date_to) if self.date_to else False})
        attachment=self.workspace_id._csv_attachment(self.period_key,self.date_from,self.date_to)
        return {"type":"ir.actions.act_url","url":f"/web/content/{attachment.id}?download=true","target":"self"}


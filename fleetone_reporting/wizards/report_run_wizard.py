
# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetoneReportingRunWizard(models.TransientModel):
    _name = "fleetone.reporting.run.wizard"
    _description = "FleetOne Reporting Run Wizard"

    report_id = fields.Many2one(
        "fleetone.reporting.report", required=True,
        domain="[('state','=','active'), '|', ('company_id','=',False), ('company_id','=',company_id)]",
    )
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    date_from = fields.Date(required=True)
    date_to = fields.Date(required=True, default=fields.Date.context_today)
    vehicle_ids = fields.Many2many("fleet.vehicle", "f1_rpt_wiz_vehicle_rel", "wizard_id", "vehicle_id", string="Units")
    driver_ids = fields.Many2many("fleetone.driver", "f1_rpt_wiz_driver_rel", "wizard_id", "driver_id", string="Drivers")
    only_exceptions = fields.Boolean()
    include_inactive = fields.Boolean()
    compare_previous = fields.Boolean()
    save_filter = fields.Boolean()
    saved_filter_name = fields.Char()
    notes = fields.Text()

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        report = self.env["fleetone.reporting.report"].browse(values.get("report_id")).exists()
        parameter = self.env["ir.config_parameter"].sudo().get_param("fleetone_reporting.default_range_days", "30")
        try:
            configured_days = int(parameter)
        except (TypeError, ValueError):
            configured_days = 30
        days = report.default_range_days if report else min(max(configured_days, 1), 3650)
        today = fields.Date.context_today(self)
        values.setdefault("date_to", today)
        values.setdefault("date_from", today - timedelta(days=days - 1))
        return values

    @api.onchange("report_id")
    def _onchange_report_id(self):
        if self.report_id:
            today = fields.Date.context_today(self)
            self.date_to = today
            self.date_from = today - timedelta(days=max(self.report_id.default_range_days, 1) - 1)
            if self.report_id.company_id:
                self.company_id = self.report_id.company_id

    @api.constrains("date_from", "date_to")
    def _check_dates(self):
        for record in self:
            if record.date_from and record.date_to and record.date_from > record.date_to:
                raise ValidationError(_("Start Date cannot be after End Date."))

    def action_run(self):
        self.ensure_one()
        if not self.env.user.has_group("fleetone_reporting.group_fleetone_reporting_analyst"):
            raise AccessError(_("FleetOne Reporting Analyst access is required to run reports."))
        run = self.env["fleetone.reporting.run"].create({
            "report_id": self.report_id.id,
            "company_id": self.company_id.id,
            "date_from": self.date_from,
            "date_to": self.date_to,
            "vehicle_ids": [(6, 0, self.vehicle_ids.ids)],
            "driver_ids": [(6, 0, self.driver_ids.ids)],
            "only_exceptions": self.only_exceptions,
            "include_inactive": self.include_inactive,
            "compare_previous": self.compare_previous,
            "notes": self.notes,
        })
        if self.save_filter:
            saved = self.env["fleetone.reporting.saved.filter"].create({
                "name": self.saved_filter_name or _("%s Filter") % self.report_id.display_name,
                "company_id": self.company_id.id,
                "user_id": self.env.user.id,
                "report_id": self.report_id.id,
                "range_days": (self.date_to - self.date_from).days + 1,
                "vehicle_ids": [(6, 0, self.vehicle_ids.ids)],
                "driver_ids": [(6, 0, self.driver_ids.ids)],
                "only_exceptions": self.only_exceptions,
                "include_inactive": self.include_inactive,
                "compare_previous": self.compare_previous,
            })
            # The saved-filter link is execution evidence; assign through the owner's internal helper.
            run._internal_write({"saved_filter_id": saved.id})
        run.action_execute()
        return {
            "type": "ir.actions.act_window", "name": run.display_name,
            "res_model": "fleetone.reporting.run", "res_id": run.id,
            "view_mode": "form", "target": "current",
        }



# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from .common import internal_context


class FleetoneReportingSavedFilter(models.Model):
    _name = "fleetone.reporting.saved.filter"
    _description = "FleetOne Reporting Saved Filter"
    _order = "name, id"

    name = fields.Char(required=True, index=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, index=True)
    report_id = fields.Many2one("fleetone.reporting.report", required=True, ondelete="cascade", index=True)
    range_days = fields.Integer(default=30, required=True)
    vehicle_ids = fields.Many2many("fleet.vehicle", "f1_rpt_filter_vehicle_rel", "filter_id", "vehicle_id", string="Units")
    driver_ids = fields.Many2many("fleetone.driver", "f1_rpt_filter_driver_rel", "filter_id", "driver_id", string="Drivers")
    expiry_scope = fields.Selection([("date_range", "Expiry in Date Range"), ("all_expired", "All Expired as of End Date"), ("expiring", "Expiring after End Date"), ("attention", "All Expired + Expiring")], default="date_range", required=True)
    expiry_warning_days = fields.Integer(default=30, required=True)
    repair_date_basis = fields.Selection([("open_date", "RO Opening"), ("scheduled_date", "Scheduled Start"), ("close_date", "Actual Completion")], default="close_date", required=True)
    repair_state_scope = fields.Selection([("closed", "Closed Service Only"), ("active", "All except Cancelled")], default="closed", required=True)
    repair_code_ids = fields.Many2many("fleetone.pm.repair.code", "f1_rpt_filter_repair_rel", "scope_id", "code_id")
    assembly_code_ids = fields.Many2many("fleetone.assembly.code", "f1_rpt_filter_assembly_rel", "scope_id", "code_id")
    cost_code_ids = fields.Many2many("fleetone.cost.code", "f1_rpt_filter_cost_rel", "scope_id", "code_id")
    department_ids = fields.Many2many("fleetone.department", "f1_rpt_filter_department_rel", "scope_id", "master_id")
    location_ids = fields.Many2many("fleetone.location", "f1_rpt_filter_location_rel", "scope_id", "master_id")

    @api.constrains("expiry_warning_days", "company_id", "repair_code_ids", "assembly_code_ids", "cost_code_ids", "department_ids", "location_ids")
    def _check_batch_scope(self):
        for rec in self:
            if not 0 <= rec.expiry_warning_days <= 3650:
                raise ValidationError(_("Expiry warning days must be between 0 and 3650."))
            for links in (rec.repair_code_ids, rec.assembly_code_ids, rec.cost_code_ids, rec.department_ids, rec.location_ids):
                if any(x.company_id and x.company_id != rec.company_id for x in links):
                    raise ValidationError(_("Report filters must be shared or belong to the report company."))

    def _batch_filter_values(self):
        self.ensure_one()
        values = {name: self[name] for name in ("expiry_scope", "expiry_warning_days", "repair_date_basis", "repair_state_scope")}
        for name in ("repair_code_ids", "assembly_code_ids", "cost_code_ids", "department_ids", "location_ids"):
            values[name] = [(6, 0, self[name].ids)]
        return values

    only_exceptions = fields.Boolean()
    include_inactive = fields.Boolean()
    compare_previous = fields.Boolean()
    notes = fields.Text()

    _uniq_reporting_saved_filter_name_user = models.Constraint(
        "UNIQUE(name, user_id, company_id)",
        "Saved filter name must be unique for the user and company.",
    )

    @api.constrains("range_days")
    def _check_range_days(self):
        for record in self:
            if not 1 <= record.range_days <= 3650:
                raise ValidationError(_("Saved filter range days must be between 1 and 3650."))

    @api.constrains("report_id", "company_id")
    def _check_report_company(self):
        for record in self:
            if record.report_id.company_id and record.report_id.company_id != record.company_id:
                raise ValidationError(_("Saved filter report belongs to another company."))

    @api.constrains("company_id", "user_id", "vehicle_ids", "driver_ids")
    def _check_related_company_scope(self):
        for record in self:
            if record.company_id not in record.user_id.company_ids:
                raise ValidationError(_("Saved Filter user must have access to the selected company."))
            if any(vehicle.company_id and vehicle.company_id != record.company_id for vehicle in record.vehicle_ids):
                raise ValidationError(_("Every selected Unit must belong to the Saved Filter company."))
            if any(driver.company_id and driver.company_id != record.company_id for driver in record.driver_ids):
                raise ValidationError(_("Every selected Driver must belong to the Saved Filter company."))

    def action_run_now(self):
        self.ensure_one()
        today = fields.Date.context_today(self)
        run = self.env["fleetone.reporting.run"].sudo().with_context(**internal_context()).create({
            "report_id": self.report_id.id,
            "company_id": self.company_id.id,
            "date_from": today - timedelta(days=self.range_days - 1),
            "date_to": today,
            "vehicle_ids": [(6, 0, self.vehicle_ids.ids)],
            "driver_ids": [(6, 0, self.driver_ids.ids)],
            "only_exceptions": self.only_exceptions,
            "include_inactive": self.include_inactive,
            "compare_previous": self.compare_previous,
            **self._batch_filter_values(),
            "saved_filter_id": self.id,
            "requested_by_id": self.env.user.id,
        })
        run = self.env["fleetone.reporting.run"].browse(run.id)
        run.action_execute()
        return {
            "type": "ir.actions.act_window", "name": run.display_name,
            "res_model": "fleetone.reporting.run", "res_id": run.id,
            "view_mode": "form", "target": "current",
        }

    def action_open_report(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": self.report_id.display_name,
            "res_model": "fleetone.reporting.report", "res_id": self.report_id.id,
            "view_mode": "form", "target": "current",
        }



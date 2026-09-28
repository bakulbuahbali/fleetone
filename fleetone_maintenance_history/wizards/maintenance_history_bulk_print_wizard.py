# -*- coding: utf-8 -*-
"""Controlled multi-unit/date-range maintenance-history printing."""

from datetime import datetime, time

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneMaintenanceHistoryBulkPrintWizard(models.TransientModel):
    _name = "fleetone.maintenance.history.bulk.print.wizard"
    _description = "Maintenance History Bulk Print"

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    vehicle_ids = fields.Many2many(
        "fleet.vehicle",
        "fo_mh_bulk_vehicle_rel",
        "wizard_id",
        "vehicle_id",
        string="Units",
        domain="[('company_id','=',company_id),('fleetone_unit_id','!=',False)]",
    )
    date_from = fields.Date()
    date_to = fields.Date(default=fields.Date.context_today)
    state_scope = fields.Selection(
        [("all", "All Including Cancelled"), ("not_cancelled", "All Except Cancelled"), ("open", "Open / Active"), ("closed", "Closed"), ("cancelled", "Cancelled")],
        default="not_cancelled",
        required=True,
    )
    report_level = fields.Selection(
        [("summary", "Summary"), ("detail", "Detailed - Repair Codes, Labor and Parts")],
        default="detail",
        required=True,
    )

    @api.constrains("date_from", "date_to")
    def _check_dates(self):
        for record in self:
            if record.date_from and record.date_to and record.date_to < record.date_from:
                raise ValidationError(_("Date To must be on or after Date From."))

    def action_print(self):
        self.ensure_one()
        domain = [("company_id", "=", self.company_id.id)]
        if self.vehicle_ids:
            domain.append(("vehicle_id", "in", self.vehicle_ids.ids))
        if self.date_from:
            domain.append(("scheduled_datetime", ">=", datetime.combine(self.date_from, time.min)))
        if self.date_to:
            domain.append(("scheduled_datetime", "<=", datetime.combine(self.date_to, time.max)))
        if self.state_scope == "not_cancelled":
            domain.append(("repair_state", "!=", "cancelled"))
        elif self.state_scope == "open":
            domain.append(("repair_state", "not in", ["closed", "cancelled"]))
        elif self.state_scope == "closed":
            domain.append(("repair_state", "=", "closed"))
        elif self.state_scope == "cancelled":
            domain.append(("repair_state", "=", "cancelled"))

        histories = self.env["fleetone.maintenance.history"].search(domain, order="vehicle_id, scheduled_datetime desc")
        if not histories:
            raise UserError(_("No Maintenance History records match the selected criteria."))
        report_xmlid = (
            "fleetone_maintenance_history.action_report_maintenance_history_summary"
            if self.report_level == "summary"
            else "fleetone_maintenance_history.action_report_maintenance_history_detail"
        )
        return self.env.ref(report_xmlid).report_action(histories)


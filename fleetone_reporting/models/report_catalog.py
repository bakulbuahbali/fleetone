
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import REPORT_TYPE_SELECTION, internal_context, is_internal


class FleetoneReportingReport(models.Model):
    _name = "fleetone.reporting.report"
    _description = "FleetOne Reporting Report Catalog"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, name, id"

    name = fields.Char(required=True, tracking=True, index=True)
    code = fields.Selection(REPORT_TYPE_SELECTION, required=True, tracking=True, index=True)
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    state = fields.Selection(
        [("draft", "Draft"), ("active", "Active"), ("retired", "Retired")],
        default="draft", required=True, tracking=True, index=True,
    )
    default_range_days = fields.Integer(default=30, required=True)
    allow_compare = fields.Boolean(default=True)
    allow_exception_only = fields.Boolean(default=True)
    description = fields.Text()
    business_purpose = fields.Text()
    run_ids = fields.One2many("fleetone.reporting.run", "report_id", string="Runs")
    run_count = fields.Integer(compute="_compute_run_count")
    completed_run_count = fields.Integer(compute="_compute_run_count")

    _uniq_reporting_report_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "A report type can only be configured once per company scope.",
    )

    @api.depends("run_ids", "run_ids.state")
    def _compute_run_count(self):
        for record in self:
            record.run_count = len(record.run_ids)
            record.completed_run_count = len(record.run_ids.filtered(lambda r: r.state == "done"))

    @api.constrains("default_range_days")
    def _check_default_range_days(self):
        for record in self:
            if not 1 <= record.default_range_days <= 3650:
                raise ValidationError(_("Default range days must be between 1 and 3650."))

    @api.constrains("code", "company_id")
    def _check_shared_code_uniqueness(self):
        for record in self:
            domain = [("code", "=", record.code), ("id", "!=", record.id)]
            if record.company_id:
                domain += [("company_id", "=", record.company_id.id)]
            else:
                domain += [("company_id", "=", False)]
            if self.search_count(domain):
                raise ValidationError(_("Report type must be unique in the selected company scope."))

    def _require_manager(self):
        if self.env.su or is_internal(self.env):
            return True
        if not self.env.user.has_group("fleetone_reporting.group_fleetone_reporting_manager"):
            raise AccessError(_("Only a FleetOne Reporting Manager can change report lifecycle."))
        return True

    def write(self, vals):
        if {"state", "active"}.intersection(vals) and not (self.env.su or is_internal(self.env)):
            raise AccessError(_("Report lifecycle can only be changed through the governed lifecycle actions."))
        return super().write(vals)

    def action_activate(self):
        self._require_manager()
        self.sudo().with_context(**internal_context()).write({"state": "active", "active": True})
        return True

    def action_retire(self):
        self._require_manager()
        self.sudo().with_context(**internal_context()).write({"state": "retired", "active": False})
        return True

    def action_reopen_draft(self):
        self._require_manager()
        self.sudo().with_context(**internal_context()).write({"state": "draft", "active": True})
        return True

    def action_run_report(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Run %s") % self.display_name,
            "res_model": "fleetone.reporting.run.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_report_id": self.id, "default_company_id": self.company_id.id or self.env.company.id},
        }

    def action_view_runs(self):
        self.ensure_one()
        action = self.env.ref("fleetone_reporting.action_reporting_run").read()[0]
        action["domain"] = [("report_id", "=", self.id)]
        action["context"] = {"default_report_id": self.id, "default_company_id": self.company_id.id or self.env.company.id}
        return action




# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError

from .common import is_internal


class FleetoneReportingKpiSnapshot(models.Model):
    _name = "fleetone.reporting.kpi.snapshot"
    _description = "FleetOne Reporting Immutable KPI Snapshot"
    _order = "snapshot_date desc, generated_at desc, id desc"

    kpi_id = fields.Many2one("fleetone.reporting.kpi", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one("res.company", required=True, index=True)
    currency_id = fields.Many2one(related="company_id.currency_id", store=True)
    snapshot_date = fields.Date(required=True, index=True)
    generated_at = fields.Datetime(required=True, default=fields.Datetime.now, index=True)
    generated_by_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, index=True)
    value = fields.Float(digits=(16, 4))
    monetary_value = fields.Monetary(currency_field="currency_id")
    count_value = fields.Integer()
    target_value = fields.Float(digits=(16, 4))
    target_enabled_snapshot = fields.Boolean(
        string="Target Enabled at Snapshot",
        help="Frozen target-enabled policy used when this immutable snapshot was generated.",
    )
    direction_snapshot = fields.Selection(
        [("higher", "Higher is Better"), ("lower", "Lower is Better"), ("neutral", "Target Match")],
        string="Direction at Snapshot",
        required=True,
        default="neutral",
        help="Frozen KPI direction used to evaluate this immutable historical snapshot.",
    )
    variance_value = fields.Float(digits=(16, 4), compute="_compute_variance", store=True)
    meets_target = fields.Boolean(compute="_compute_variance", store=True)
    source_record_count = fields.Integer()
    note = fields.Text()

    _uniq_reporting_kpi_snapshot_day = models.Constraint(
        "UNIQUE(kpi_id, company_id, snapshot_date)",
        "Only one KPI snapshot may exist per KPI, company, and snapshot date.",
    )

    @api.depends("value", "target_value", "target_enabled_snapshot", "direction_snapshot")
    def _compute_variance(self):
        for record in self:
            record.variance_value = record.value - record.target_value
            if not record.target_enabled_snapshot:
                record.meets_target = True
            elif record.direction_snapshot == "higher":
                record.meets_target = record.value >= record.target_value
            elif record.direction_snapshot == "lower":
                record.meets_target = record.value <= record.target_value
            else:
                record.meets_target = abs(record.value - record.target_value) < 0.0001

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env):
            raise AccessError(_("KPI snapshots are immutable evidence created by the Reporting KPI engine."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("KPI snapshots are immutable evidence."))

    def unlink(self):
        raise AccessError(_("KPI snapshots are immutable evidence."))

    def action_open_kpi(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": self.kpi_id.display_name,
            "res_model": "fleetone.reporting.kpi", "res_id": self.kpi_id.id,
            "view_mode": "form", "target": "current",
        }



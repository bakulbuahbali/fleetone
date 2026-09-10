from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import is_internal, require_viewer, source_action
class FleetOneAIFeatureSnapshot(models.Model):
    _name = "fleetone.ai.feature.snapshot"
    _description = "FleetOne AI Feature Snapshot"
    _order = "snapshot_at desc, id desc"
    name = fields.Char(required=True, readonly=True, copy=False)
    company_id = fields.Many2one("res.company", required=True, index=True, readonly=True)
    vehicle_id = fields.Many2one("fleet.vehicle", required=True, index=True, ondelete="cascade", readonly=True)
    snapshot_at = fields.Datetime(required=True, default=fields.Datetime.now, index=True, readonly=True)
    window_days = fields.Integer(required=True, readonly=True)
    repair_open_count = fields.Integer(readonly=True)
    repair_waiting_count = fields.Integer(readonly=True)
    repair_cost = fields.Monetary(readonly=True, currency_field="currency_id")
    pm_overdue_count = fields.Integer(readonly=True)
    fuel_anomaly_count = fields.Integer(readonly=True)
    fuel_error_count = fields.Integer(readonly=True)
    fluid_error_count = fields.Integer(readonly=True)
    meter_error_count = fields.Integer(readonly=True)
    tire_warning_count = fields.Integer(readonly=True)
    tire_replace_count = fields.Integer(readonly=True)
    trip_overdue_count = fields.Integer(readonly=True)
    open_alert_count = fields.Integer(readonly=True)
    critical_alert_count = fields.Integer(readonly=True)
    integration_failed_count = fields.Integer(readonly=True)
    mobile_failed_sync_count = fields.Integer(readonly=True)
    component_count = fields.Integer(readonly=True)
    tracker_duration_hours = fields.Float(readonly=True)
    tracker_status = fields.Char(readonly=True)
    raw_feature_json = fields.Text(readonly=True)
    feature_hash = fields.Char(required=True, readonly=True, index=True)
    currency_id = fields.Many2one("res.currency", required=True, readonly=True)
    _uniq_feature_hash = models.Constraint("UNIQUE(company_id, vehicle_id, feature_hash)", "Duplicate AI feature evidence is not allowed.")
    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env): raise AccessError(_("Feature snapshots are created only by the governed feature service."))
        return super().create(vals_list)
    def write(self, vals): raise AccessError(_("AI Feature Snapshot evidence is immutable."))
    def unlink(self): raise AccessError(_("AI Feature Snapshot evidence is retained for auditability."))
    @api.constrains("company_id","vehicle_id")
    def _check_company(self):
        for r in self:
            if r.vehicle_id.company_id and r.vehicle_id.company_id != r.company_id: raise ValidationError(_("Feature Snapshot Unit must belong to the same company."))
    def action_open_vehicle(self): self.ensure_one(); require_viewer(self.env); return source_action("fleet.vehicle",self.vehicle_id.id,_('Unit'))

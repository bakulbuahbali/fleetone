from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .common import is_internal, require_viewer, source_action
class FleetOneAIMonitoring(models.Model):
    _name="fleetone.ai.monitoring"; _description="FleetOne AI Model Monitoring"; _order="checked_at desc,id desc"
    name=fields.Char(required=True,readonly=True); company_id=fields.Many2one("res.company",required=True,index=True,readonly=True); model_id=fields.Many2one("fleetone.ai.model.profile",required=True,ondelete="cascade",index=True,readonly=True); checked_at=fields.Datetime(required=True,default=fields.Datetime.now,readonly=True,index=True); state=fields.Selection([("healthy","Healthy"),("attention","Attention"),("critical","Critical")],required=True,readonly=True,index=True); recent_prediction_count=fields.Integer(readonly=True); critical_rate=fields.Float(readonly=True); feature_freshness_hours=fields.Float(readonly=True); drift_score=fields.Float(readonly=True); message=fields.Text(readonly=True)
    @api.model_create_multi
    def create(self,vals_list):
        if not is_internal(self.env):raise AccessError(_("AI monitoring evidence is created only by the monitoring service."))
        return super().create(vals_list)
    def write(self,vals):raise AccessError(_("AI monitoring evidence is immutable."))
    def unlink(self):raise AccessError(_("AI monitoring evidence is retained."))
    def action_open_model(self):self.ensure_one();require_viewer(self.env);return source_action("fleetone.ai.model.profile",self.model_id.id,_("AI Model"))

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import internal_context, is_internal, require_operator, require_viewer, source_action
class FleetOneAITrainingRun(models.Model):
    _name="fleetone.ai.training.run"; _description="FleetOne AI Calibration / Training Evidence"; _order="started_at desc,id desc"
    name=fields.Char(required=True,readonly=True,copy=False); company_id=fields.Many2one("res.company",required=True,index=True,readonly=True); model_id=fields.Many2one("fleetone.ai.model.profile",required=True,ondelete="restrict",index=True,readonly=True); dataset_id=fields.Many2one("fleetone.ai.dataset",required=True,ondelete="restrict",index=True,readonly=True)
    state=fields.Selection([("running","Running"),("done","Done"),("error","Error")],required=True,readonly=True,index=True); started_at=fields.Datetime(required=True,readonly=True); finished_at=fields.Datetime(readonly=True); requested_by_id=fields.Many2one("res.users",required=True,readonly=True)
    sample_count=fields.Integer(readonly=True); mean_risk=fields.Float(readonly=True); high_risk_count=fields.Integer(readonly=True); critical_risk_count=fields.Integer(readonly=True); error_message=fields.Text(readonly=True); parameter_json=fields.Text(readonly=True)
    @api.model_create_multi
    def create(self,vals_list):
        if not is_internal(self.env):raise AccessError(_("Training evidence is created only by the governed AI service."))
        return super().create(vals_list)
    def write(self,vals):
        if not is_internal(self.env):raise AccessError(_("Training evidence is immutable outside the governed AI service."))
        return super().write(vals)
    def unlink(self):raise AccessError(_("Training evidence is retained for auditability."))
    def action_open_model(self):self.ensure_one();require_viewer(self.env);return source_action("fleetone.ai.model.profile",self.model_id.id,_("AI Model"))
    def action_open_dataset(self):self.ensure_one();require_viewer(self.env);return source_action("fleetone.ai.dataset",self.dataset_id.id,_("AI Dataset"))

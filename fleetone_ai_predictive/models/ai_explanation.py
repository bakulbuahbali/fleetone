from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .common import is_internal, require_viewer, source_action
class FleetOneAIExplanation(models.Model):
    _name="fleetone.ai.explanation"; _description="FleetOne AI Prediction Explanation"; _order="contribution desc,id"
    prediction_id=fields.Many2one("fleetone.ai.prediction",required=True,ondelete="cascade",index=True,readonly=True); company_id=fields.Many2one("res.company",related="prediction_id.company_id",store=True,index=True,readonly=True); feature_name=fields.Char(required=True,readonly=True,index=True); feature_label=fields.Char(required=True,readonly=True); feature_value=fields.Float(readonly=True); weight=fields.Float(readonly=True); contribution=fields.Float(readonly=True); explanation=fields.Char(readonly=True)
    @api.model_create_multi
    def create(self,vals_list):
        if not is_internal(self.env):raise AccessError(_("AI explanations are created only with governed predictions."))
        return super().create(vals_list)
    def write(self,vals):raise AccessError(_("AI explanation evidence is immutable."))
    def unlink(self):raise AccessError(_("AI explanation evidence is retained."))
    def action_open_prediction(self):self.ensure_one();require_viewer(self.env);return source_action("fleetone.ai.prediction",self.prediction_id.id,_("Prediction"))

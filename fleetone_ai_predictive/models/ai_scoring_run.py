from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .common import is_internal, require_viewer, source_action
class FleetOneAIScoringRun(models.Model):
    _name="fleetone.ai.scoring.run"; _description="FleetOne AI Scoring Run"; _order="started_at desc,id desc"
    name=fields.Char(required=True,readonly=True,copy=False); company_id=fields.Many2one("res.company",required=True,index=True,readonly=True); model_id=fields.Many2one("fleetone.ai.model.profile",required=True,ondelete="restrict",readonly=True,index=True)
    state=fields.Selection([("running","Running"),("done","Done"),("error","Error")],required=True,index=True,readonly=True); started_at=fields.Datetime(required=True,readonly=True); finished_at=fields.Datetime(readonly=True); requested_by_id=fields.Many2one("res.users",required=True,readonly=True)
    vehicle_count=fields.Integer(readonly=True); prediction_count=fields.Integer(readonly=True); warning_count=fields.Integer(readonly=True); critical_count=fields.Integer(readonly=True); error_message=fields.Text(readonly=True)
    @api.model_create_multi
    def create(self,vals_list):
        if not is_internal(self.env):raise AccessError(_("Scoring Run evidence is created only by the governed AI service."))
        return super().create(vals_list)
    def write(self,vals):
        if not is_internal(self.env):raise AccessError(_("Scoring Run evidence is immutable outside the governed AI service."))
        return super().write(vals)
    def unlink(self):raise AccessError(_("Scoring Run evidence is retained for auditability."))
    def action_open_model(self):self.ensure_one();require_viewer(self.env);return source_action("fleetone.ai.model.profile",self.model_id.id,_("AI Model"))
    def action_view_predictions(self):self.ensure_one();require_viewer(self.env);return {"type":"ir.actions.act_window","name":_("Run Predictions"),"res_model":"fleetone.ai.prediction","view_mode":"list,form,kanban","domain":[("scoring_run_id","=",self.id)]}

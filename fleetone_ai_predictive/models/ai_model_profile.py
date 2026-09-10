from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import require_model_manager, require_manager, require_operator, require_viewer
class FleetOneAIModelProfile(models.Model):
    _name="fleetone.ai.model.profile"; _description="FleetOne Predictive Model Profile"; _inherit=["mail.thread"]; _order="state,code,id"
    name=fields.Char(required=True,tracking=True); code=fields.Char(required=True,index=True,tracking=True); version=fields.Char(required=True,default="1.0",tracking=True)
    company_id=fields.Many2one("res.company",required=True,default=lambda s:s.env.company,index=True); state=fields.Selection([("draft","Draft"),("validated","Validated"),("production","Production"),("retired","Retired")],default="draft",required=True,index=True,tracking=True)
    algorithm=fields.Selection([("weighted_risk_v1","Interpretable Weighted Risk v1")],required=True,default="weighted_risk_v1",readonly=True)
    window_days=fields.Integer(default=90,required=True); warning_threshold=fields.Float(default=40.0,required=True); critical_threshold=fields.Float(default=70.0,required=True)
    weight_repair=fields.Float(default=8.0); weight_pm=fields.Float(default=8.0); weight_fuel=fields.Float(default=5.0); weight_fluid=fields.Float(default=5.0); weight_meter=fields.Float(default=5.0); weight_tire=fields.Float(default=6.0); weight_trip=fields.Float(default=4.0); weight_alert=fields.Float(default=6.0); weight_integration=fields.Float(default=3.0); weight_mobile=fields.Float(default=2.0); weight_tracker=fields.Float(default=2.0)
    training_run_ids=fields.One2many("fleetone.ai.training.run","model_id",readonly=True); prediction_ids=fields.One2many("fleetone.ai.prediction","model_id",readonly=True)
    training_run_count=fields.Integer(compute="_compute_counts"); prediction_count=fields.Integer(compute="_compute_counts"); note=fields.Text()
    _uniq_model_code_version=models.Constraint("UNIQUE(company_id,code,version)","AI Model code/version must be unique per company.")
    @api.depends("training_run_ids","prediction_ids")
    def _compute_counts(self):
        for r in self:r.training_run_count=len(r.training_run_ids);r.prediction_count=len(r.prediction_ids)
    @api.constrains("window_days","warning_threshold","critical_threshold")
    def _check_values(self):
        for r in self:
            if r.window_days<1 or r.window_days>3650:raise ValidationError(_("Feature Window must be between 1 and 3650 days."))
            if not 0<=r.warning_threshold<r.critical_threshold<=100:raise ValidationError(_("Risk thresholds must satisfy 0 <= warning < critical <= 100."))
    @api.model_create_multi
    def create(self,vals_list): require_model_manager(self.env); return super().create(vals_list)
    def write(self,vals): require_model_manager(self.env); return super().write(vals)
    def unlink(self):
        require_model_manager(self.env)
        if any(r.state == "production" for r in self): raise UserError(_("Production AI models cannot be deleted. Retire them instead."))
        return super().unlink()
    def action_validate(self): require_model_manager(self.env); self.write({"state":"validated"}); return True
    def action_publish(self):
        require_model_manager(self.env)
        for r in self:
            if r.state!="validated":raise UserError(_("Only Validated models can be published."))
            self.search([("company_id","=",r.company_id.id),("state","=","production"),("id","!=",r.id)]).write({"state":"retired"}); r.write({"state":"production"})
        return True
    def action_retire(self): require_model_manager(self.env); self.write({"state":"retired"}); return True
    @api.model
    def _cron_score_production_models(self):
        return self.env["fleetone.ai.service"]._cron_score_production_models()

    @api.model
    def _cron_monitor_models(self):
        return self.env["fleetone.ai.service"]._cron_monitor_models()

    def action_view_training_runs(self): self.ensure_one(); require_viewer(self.env); return {"type":"ir.actions.act_window","name":_("Training Runs"),"res_model":"fleetone.ai.training.run","view_mode":"list,form","domain":[("model_id","=",self.id)]}
    def action_view_predictions(self): self.ensure_one(); require_viewer(self.env); return {"type":"ir.actions.act_window","name":_("Predictions"),"res_model":"fleetone.ai.prediction","view_mode":"list,form,kanban,pivot,graph","domain":[("model_id","=",self.id)]}

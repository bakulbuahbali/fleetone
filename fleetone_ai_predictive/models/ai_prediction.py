from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import is_internal, require_operator, require_viewer, source_action
class FleetOneAIPrediction(models.Model):
    _name="fleetone.ai.prediction"; _description="FleetOne Predictive Result"; _inherit=["mail.thread"]; _order="risk_score desc,scored_at desc,id desc"
    name=fields.Char(required=True,readonly=True,copy=False,index=True); company_id=fields.Many2one("res.company",required=True,index=True,readonly=True); vehicle_id=fields.Many2one("fleet.vehicle",required=True,ondelete="cascade",index=True,readonly=True); tracker_unit_id=fields.Many2one("fleetone.tracker.unit",ondelete="set null",readonly=True,index=True)
    model_id=fields.Many2one("fleetone.ai.model.profile",required=True,ondelete="restrict",index=True,readonly=True); feature_snapshot_id=fields.Many2one("fleetone.ai.feature.snapshot",required=True,ondelete="restrict",readonly=True,index=True); scoring_run_id=fields.Many2one("fleetone.ai.scoring.run",ondelete="set null",readonly=True,index=True)
    scored_at=fields.Datetime(required=True,default=fields.Datetime.now,readonly=True,index=True); risk_score=fields.Float(required=True,readonly=True,index=True); risk_band=fields.Selection([("low","Low"),("warning","Warning"),("critical","Critical")],required=True,readonly=True,index=True); failure_eta_days=fields.Integer(readonly=True); confidence=fields.Float(readonly=True)
    recommendation=fields.Text(readonly=True); state=fields.Selection([("active","Active"),("reviewed","Reviewed"),("superseded","Superseded")],default="active",required=True,readonly=True,index=True); reviewed_by_id=fields.Many2one("res.users",readonly=True); reviewed_at=fields.Datetime(readonly=True); review_note=fields.Text(readonly=True)
    explanation_ids=fields.One2many("fleetone.ai.explanation","prediction_id",readonly=True); explanation_count=fields.Integer(compute="_compute_explanation_count")
    @api.depends("explanation_ids")
    def _compute_explanation_count(self):
        for r in self:r.explanation_count=len(r.explanation_ids)
    @api.model_create_multi
    def create(self,vals_list):
        if not is_internal(self.env):raise AccessError(_("Predictions are created only by the governed scoring service."))
        return super().create(vals_list)
    def write(self,vals):
        if not is_internal(self.env):raise AccessError(_("Prediction evidence is changed only through governed actions."))
        return super().write(vals)
    def unlink(self):raise AccessError(_("Prediction evidence is retained for auditability."))
    @api.constrains("risk_score","confidence")
    def _check_values(self):
        for r in self:
            if not 0<=r.risk_score<=100 or not 0<=r.confidence<=1:raise ValidationError(_("Risk must be 0..100 and confidence 0..1."))
    def action_mark_reviewed(self):
        require_operator(self.env)
        for r in self:
            if r.state!="active":continue
            r.with_context(_fleetone_ai_internal_token=self.env["fleetone.ai.service"]._internal_token()).write({"state":"reviewed","reviewed_by_id":self.env.user.id,"reviewed_at":fields.Datetime.now(),"review_note":_("Reviewed from AI Predictive.")})
        return True
    def action_open_vehicle(self):self.ensure_one();require_viewer(self.env);return source_action("fleet.vehicle",self.vehicle_id.id,_("Unit"))
    def action_view_explanations(self):self.ensure_one();require_viewer(self.env);return {"type":"ir.actions.act_window","name":_("Prediction Explanations"),"res_model":"fleetone.ai.explanation","view_mode":"list,form","domain":[("prediction_id","=",self.id)]}
    def action_print_prediction(self):self.ensure_one();require_viewer(self.env);return self.env.ref("fleetone_ai_predictive.action_report_ai_prediction").report_action(self)

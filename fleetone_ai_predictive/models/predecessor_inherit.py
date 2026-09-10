from odoo import fields, models, _
from .common import require_operator, require_viewer
class FleetVehicle(models.Model):
    _inherit="fleet.vehicle"
    fleetone_ai_prediction_count=fields.Integer(compute="_compute_ai_prediction_count"); fleetone_ai_latest_risk_score=fields.Float(compute="_compute_ai_prediction_count"); fleetone_ai_latest_risk_band=fields.Selection([("low","Low"),("warning","Warning"),("critical","Critical")],compute="_compute_ai_prediction_count")
    def _compute_ai_prediction_count(self):
        P=self.env["fleetone.ai.prediction"]
        for v in self:
            domain=[("vehicle_id","=",v.id)];v.fleetone_ai_prediction_count=P.search_count(domain);p=P.search(domain+[('state','=','active')],order='scored_at desc',limit=1);v.fleetone_ai_latest_risk_score=p.risk_score if p else 0.0;v.fleetone_ai_latest_risk_band=p.risk_band if p else False
    def action_open_ai_predictions(self):self.ensure_one();require_viewer(self.env);return {"type":"ir.actions.act_window","name":_("Unit Predictions"),"res_model":"fleetone.ai.prediction","view_mode":"list,form,kanban,pivot,graph","domain":[("vehicle_id","=",self.id)]}
    def action_ai_score_now(self):self.ensure_one();require_operator(self.env);p=self.env['fleetone.ai.service'].score_vehicle(self);return {"type":"ir.actions.act_window","res_model":"fleetone.ai.prediction","res_id":p.id,"view_mode":"form"}
class FleetOneRepairOrder(models.Model):
    _inherit="fleetone.repair.order"
    def action_open_unit_ai_predictions(self):self.ensure_one();return self.vehicle_id.action_open_ai_predictions()
class FleetOneTire(models.Model):
    _inherit="fleetone.tire"
    def action_open_unit_ai_predictions(self):self.ensure_one();return self.vehicle_id.action_open_ai_predictions() if self.vehicle_id else False

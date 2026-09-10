from odoo import fields, models, _
from .common import require_viewer
class FleetoneTrackerUnit(models.Model):
    _inherit="fleetone.tracker.unit"
    fleetone_ai_prediction_count=fields.Integer(compute="_compute_ai_prediction_count")
    def _compute_ai_prediction_count(self):
        P=self.env["fleetone.ai.prediction"]
        for r in self:r.fleetone_ai_prediction_count=P.search_count([("tracker_unit_id","=",r.id)])
    def _prepare_ai_predictive_bridge_payload(self):
        self.ensure_one()
        return {"tracker_unit_id":self.id,"vehicle_id":self.vehicle_id.id,"company_id":self.company_id.id if self.company_id else False,"status":self.status,"history_count":self.history_count,"tool_assignment_count":self.tool_assignment_count,"current_duration_hours":self.current_duration_hours,"current_duration_days":self.current_duration_days,"current_earned_amount":self.current_earned_amount}
    def action_open_ai_predictions(self):
        self.ensure_one();require_viewer(self.env);return {"type":"ir.actions.act_window","name":_("Tracker Predictions"),"res_model":"fleetone.ai.prediction","view_mode":"list,form,kanban","domain":[("tracker_unit_id","=",self.id)]}

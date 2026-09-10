from odoo import fields,models,_
from odoo.exceptions import ValidationError
from ..models.common import require_operator
class FleetOneAIForecastWizard(models.TransientModel):
    _name="fleetone.ai.forecast.wizard";_description="Generate FleetOne Forecast"
    vehicle_id=fields.Many2one("fleet.vehicle",required=True);forecast_type=fields.Selection([("fuel_quantity","Fuel Quantity"),("fuel_cost","Fuel Cost"),("repair_cost","Repair Cost"),("downtime_days","Downtime Days")],required=True,default="repair_cost");history_days=fields.Integer(default=90,required=True);horizon_days=fields.Integer(default=30,required=True)
    def action_generate(self):
        self.ensure_one();require_operator(self.env)
        if self.history_days<1 or self.horizon_days<1:raise ValidationError(_("History and Horizon Days must be positive."))
        r=self.env['fleetone.ai.service'].forecast_vehicle(self.vehicle_id,self.forecast_type,self.history_days,self.horizon_days);return {"type":"ir.actions.act_window","res_model":"fleetone.ai.forecast","res_id":r.id,"view_mode":"form"}

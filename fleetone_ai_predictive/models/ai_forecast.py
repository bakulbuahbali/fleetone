from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import is_internal, require_viewer, source_action
class FleetOneAIForecast(models.Model):
    _name="fleetone.ai.forecast"; _description="FleetOne Operational Forecast"; _order="generated_at desc,id desc"
    name=fields.Char(required=True,readonly=True,copy=False); company_id=fields.Many2one("res.company",required=True,index=True,readonly=True); vehicle_id=fields.Many2one("fleet.vehicle",required=True,index=True,ondelete="cascade",readonly=True); forecast_type=fields.Selection([("fuel_quantity","Fuel Quantity"),("fuel_cost","Fuel Cost"),("repair_cost","Repair Cost"),("downtime_days","Downtime Days")],required=True,index=True,readonly=True)
    generated_at=fields.Datetime(required=True,default=fields.Datetime.now,readonly=True); history_days=fields.Integer(required=True,readonly=True); horizon_days=fields.Integer(required=True,readonly=True); historical_value=fields.Float(readonly=True); predicted_value=fields.Float(readonly=True); low_value=fields.Float(readonly=True); high_value=fields.Float(readonly=True); unit_label=fields.Char(readonly=True); confidence=fields.Float(readonly=True); method=fields.Char(default="rolling_average_v1",readonly=True); note=fields.Text(readonly=True)
    @api.model_create_multi
    def create(self,vals_list):
        if not is_internal(self.env):raise AccessError(_("Forecast evidence is created only by the governed AI service."))
        return super().create(vals_list)
    def write(self,vals):raise AccessError(_("Forecast evidence is immutable."))
    def unlink(self):raise AccessError(_("Forecast evidence is retained."))
    def action_open_vehicle(self):self.ensure_one();require_viewer(self.env);return source_action("fleet.vehicle",self.vehicle_id.id,_("Unit"))

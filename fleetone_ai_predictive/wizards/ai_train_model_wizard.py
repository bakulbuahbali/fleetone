from odoo import fields,models,_
from ..models.common import require_model_manager
class FleetOneAITrainModelWizard(models.TransientModel):
    _name="fleetone.ai.train.model.wizard";_description="Calibrate AI Model"
    model_id=fields.Many2one("fleetone.ai.model.profile",required=True);dataset_id=fields.Many2one("fleetone.ai.dataset",required=True)
    def action_run(self):
        self.ensure_one();require_model_manager(self.env);r=self.env['fleetone.ai.service'].calibrate_model(self.model_id,self.dataset_id);return {"type":"ir.actions.act_window","res_model":"fleetone.ai.training.run","res_id":r.id,"view_mode":"form"}

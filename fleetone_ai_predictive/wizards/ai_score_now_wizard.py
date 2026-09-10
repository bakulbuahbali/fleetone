from odoo import fields,models,_
from ..models.common import require_operator
class FleetOneAIScoreNowWizard(models.TransientModel):
    _name="fleetone.ai.score.now.wizard";_description="Score Fleet Units Now"
    company_id=fields.Many2one("res.company",required=True,default=lambda s:s.env.company);model_id=fields.Many2one("fleetone.ai.model.profile",domain="[('company_id','=',company_id),('state','=','production')]");vehicle_ids=fields.Many2many("fleet.vehicle",domain="[('company_id','=',company_id)]")
    def action_score(self):
        self.ensure_one();require_operator(self.env);r=self.env['fleetone.ai.service'].run_scoring(self.company_id,self.vehicle_ids,self.model_id or None);return {"type":"ir.actions.act_window","res_model":"fleetone.ai.scoring.run","res_id":r.id,"view_mode":"form"}

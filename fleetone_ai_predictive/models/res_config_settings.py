from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
class ResConfigSettings(models.TransientModel):
    _inherit="res.config.settings"
    fleetone_ai_auto_score=fields.Boolean(string="Auto-score Production AI Models",config_parameter="fleetone_ai.auto_score",default=True)
    fleetone_ai_batch_limit=fields.Integer(string="AI Scoring Batch Limit",config_parameter="fleetone_ai.batch_limit",default=500)
    @api.constrains("fleetone_ai_batch_limit")
    def _check_limit(self):
        for r in self:
            if r.fleetone_ai_batch_limit<1 or r.fleetone_ai_batch_limit>5000:raise ValidationError(_("AI Scoring Batch Limit must be between 1 and 5000."))

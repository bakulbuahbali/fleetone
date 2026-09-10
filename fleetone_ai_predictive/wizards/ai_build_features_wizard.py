from odoo import fields, models, _
from odoo.exceptions import ValidationError
from ..models.common import require_operator
class FleetOneAIBuildFeaturesWizard(models.TransientModel):
    _name="fleetone.ai.build.features.wizard";_description="Build AI Feature Snapshots"
    company_id=fields.Many2one("res.company",required=True,default=lambda s:s.env.company);vehicle_ids=fields.Many2many("fleet.vehicle",string="Units",domain="[('company_id','=',company_id)]");window_days=fields.Integer(default=90,required=True);create_dataset=fields.Boolean(default=True)
    def action_build(self):
        self.ensure_one();require_operator(self.env)
        if not 1<=self.window_days<=3650:raise ValidationError(_("Window Days must be 1..3650."))
        vehicles=self.vehicle_ids or self.env['fleet.vehicle'].search([('company_id','=',self.company_id.id),('fleetone_unit_id','!=',False)])
        snaps=self.env['fleetone.ai.feature.snapshot']
        for v in vehicles:snaps|=self.env['fleetone.ai.service'].build_feature_snapshot(v,self.window_days)
        if self.create_dataset and snaps:self.env['fleetone.ai.service'].create_dataset(self.company_id,snaps)
        return {"type":"ir.actions.act_window","name":_("Built Feature Snapshots"),"res_model":"fleetone.ai.feature.snapshot","view_mode":"list,form,pivot,graph","domain":[('id','in',snaps.ids)]}

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import is_internal, require_manager, require_viewer
class FleetOneAIDataset(models.Model):
    _name="fleetone.ai.dataset"; _description="FleetOne AI Dataset Version"; _order="generated_at desc,id desc"
    name=fields.Char(required=True,readonly=True,copy=False); company_id=fields.Many2one("res.company",required=True,index=True,readonly=True)
    generated_at=fields.Datetime(required=True,default=fields.Datetime.now,readonly=True); generated_by_id=fields.Many2one("res.users",required=True,readonly=True)
    date_from=fields.Date(readonly=True); date_to=fields.Date(readonly=True); snapshot_ids=fields.Many2many("fleetone.ai.feature.snapshot","fo_ai_dataset_snapshot_rel","dataset_id","snapshot_id",readonly=True)
    snapshot_count=fields.Integer(compute="_compute_count"); schema_version=fields.Char(default="feature-v1",required=True,readonly=True); data_hash=fields.Char(required=True,readonly=True,index=True); note=fields.Text(readonly=True)
    _uniq_dataset_hash=models.Constraint("UNIQUE(company_id,data_hash)","The same AI Dataset evidence may only be registered once per company.")
    @api.depends("snapshot_ids")
    def _compute_count(self):
        for r in self:r.snapshot_count=len(r.snapshot_ids)
    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env):raise AccessError(_("AI Dataset versions are created only by governed workflows."))
        return super().create(vals_list)
    def write(self,vals):raise AccessError(_("AI Dataset evidence is immutable."))
    def unlink(self):require_manager(self.env); raise AccessError(_("AI Dataset evidence is retained; create a new version instead."))
    def action_view_snapshots(self): self.ensure_one(); require_viewer(self.env); return {"type":"ir.actions.act_window","name":_("Dataset Features"),"res_model":"fleetone.ai.feature.snapshot","view_mode":"list,form,pivot,graph","domain":[("id","in",self.snapshot_ids.ids)]}

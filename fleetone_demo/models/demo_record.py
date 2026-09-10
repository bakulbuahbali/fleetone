# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .demo_internal import is_internal

class FleetOneDemoRecord(models.Model):
    _name="fleetone.demo.record"; _description="FleetOne Demo Ownership Registry"; _order="delete_priority desc,id"
    dataset_id=fields.Many2one("fleetone.demo.dataset",required=True,ondelete="cascade",index=True)
    company_id=fields.Many2one("res.company",index=True)
    model_key=fields.Char(required=True,readonly=True,index=True); model_name=fields.Char(required=True,readonly=True,index=True); record_id=fields.Integer(required=True,readonly=True,index=True)
    logical_demo_key=fields.Char(required=True,readonly=True,index=True); generation_step=fields.Char(required=True,readonly=True,index=True)
    ownership_type=fields.Selection([("created_owned","Created / Owned"),("side_effect_owned","Owner Side Effect"),("reference_only","Reference Only"),("retained_immutable","Retained Immutable")],required=True,readonly=True,index=True)
    delete_strategy=fields.Selection([("DIRECT_RESETTABLE","Direct Resettable"),("OWNER_ACTION_THEN_RESETTABLE","Owner Action Then Resettable"),("CASCADE_RESETTABLE","Cascade Resettable"),("IMMUTABLE_RETAINED","Immutable Retained"),("RESET_UNSUPPORTED","Reset Unsupported"),("REFERENCE_ONLY","Reference Only")],required=True,readonly=True,index=True)
    delete_priority=fields.Integer(default=0,readonly=True,index=True); display_label=fields.Char(readonly=True); parent_logical_key=fields.Char(readonly=True,index=True)
    provenance_model_key=fields.Char(readonly=True); provenance_record_id=fields.Integer(readonly=True)
    registry_state=fields.Selection([("active","Active"),("reset_deleted","Reset Deleted"),("cascade_deleted","Cascade Deleted"),("retained","Retained"),("reset_blocked","Reset Blocked")],default="active",required=True,readonly=True,index=True)
    reset_result=fields.Char(readonly=True); reset_note=fields.Text(readonly=True); binding_revision=fields.Integer(default=1,required=True,readonly=True,index=True); created_at=fields.Datetime(default=fields.Datetime.now,readonly=True)
    _uniq_logical=models.Constraint("UNIQUE(dataset_id,logical_demo_key)","Dataset logical demo keys must be unique.")

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env):
            raise AccessError(_("Demo Registry rows are created only by the ownership registry service."))
        return super().create(vals_list)

    def write(self,vals):
        if not (is_internal(self.env) or self.env.context.get("_fleetone_demo_reset_internal") or self.env.context.get("_fleetone_demo_rebind_internal")):
            raise AccessError(_("Demo Registry evidence is controlled by FleetOne Demo services."))
        return super().write(vals)
    def unlink(self): raise AccessError(_("Demo Registry evidence is retained for auditability."))








# -*- coding: utf-8 -*-
"""Immutable sync-run evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import is_internal_operation, require_viewer, source_action


class FleetOneIntegrationSyncRun(models.Model):
    _name = "fleetone.integration.sync.run"
    _description = "FleetOne Integration Sync Run"
    _order = "started_at desc, id desc"

    name = fields.Char(required=True, readonly=True, copy=False)
    profile_id = fields.Many2one("fleetone.integration.sync.profile", required=True, ondelete="restrict", index=True, readonly=True)
    company_id = fields.Many2one(related="profile_id.company_id", store=True, index=True, readonly=True)
    started_at = fields.Datetime(required=True, readonly=True, index=True)
    finished_at = fields.Datetime(readonly=True)
    state = fields.Selection([("running","Running"),("done","Done"),("partial","Partial"),("error","Error")], required=True, readonly=True, index=True)
    scanned_count = fields.Integer(readonly=True)
    queued_count = fields.Integer(readonly=True)
    skipped_count = fields.Integer(readonly=True)
    error_count = fields.Integer(readonly=True)
    message = fields.Text(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_operation(self.env):
            raise AccessError(_("Sync Run evidence is created only by the governed synchronization engine."))
        return super().create(vals_list)
    def write(self, vals):
        if not is_internal_operation(self.env): raise AccessError(_("Sync Run evidence is controlled by the synchronization engine."))
        return super().write(vals)
    def unlink(self): raise AccessError(_("Integration Sync Runs are retained as evidence."))

    @api.constrains("scanned_count","queued_count","skipped_count","error_count")
    def _check_counts(self):
        for rec in self:
            if min(rec.scanned_count,rec.queued_count,rec.skipped_count,rec.error_count)<0:
                raise ValidationError(_("Sync Run counters cannot be negative."))

    def action_open_profile(self):
        self.ensure_one(); require_viewer(self.env); return source_action("fleetone.integration.sync.profile",self.profile_id.id,_("Sync Profile"))
    def action_view_events(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Sync Run Events"),"res_model":"fleetone.integration.event","view_mode":"list,form","domain":[("sync_run_id","=",self.id)]}

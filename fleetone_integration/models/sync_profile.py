# -*- coding: utf-8 -*-
"""Governed outbound synchronization profiles using fixed source adapters."""

from datetime import timedelta
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_operation, require_manager, require_operator, require_viewer
from ..services.adapter_registry import OUTBOUND_ADAPTERS, OUTBOUND_SELECTION


class FleetOneIntegrationSyncProfile(models.Model):
    _name = "fleetone.integration.sync.profile"
    _description = "FleetOne Integration Sync Profile"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "company_id, sequence, code, id"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, index=True, tracking=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one("res.company", required=True, default=lambda self:self.env.company, index=True, tracking=True)
    channel_id = fields.Many2one("fleetone.integration.channel", required=True, ondelete="restrict", index=True, tracking=True, domain="[('company_id','=',company_id),('direction','in',['outbound','bidirectional'])]")
    source_type = fields.Selection(OUTBOUND_SELECTION, required=True, index=True, tracking=True)
    mapping_id = fields.Many2one("fleetone.integration.mapping", ondelete="restrict", tracking=True, domain="[('company_id','=',company_id),('direction','=','outbound'),('state','=','active')]")
    state = fields.Selection([("draft","Draft"),("active","Active"),("paused","Paused"),("retired","Retired")], default="draft", required=True, tracking=True, index=True)
    active = fields.Boolean(default=True)
    auto_sync = fields.Boolean(default=False, tracking=True)
    batch_size = fields.Integer(default=200)
    schedule_minutes = fields.Integer(default=60)
    last_sync_at = fields.Datetime(readonly=True, copy=False, index=True)
    next_run_at = fields.Datetime(readonly=True, copy=False, index=True)
    run_ids = fields.One2many("fleetone.integration.sync.run","profile_id",readonly=True)
    event_ids = fields.One2many("fleetone.integration.event","sync_profile_id",readonly=True)
    run_count = fields.Integer(compute="_compute_counts")
    event_count = fields.Integer(compute="_compute_counts")
    pending_event_count = fields.Integer(compute="_compute_counts")
    notes = fields.Text()

    _code_company_unique=models.Constraint("UNIQUE(code, company_id)","Integration Sync Profile code must be unique per company.")

    @api.depends("run_ids","event_ids")
    def _compute_counts(self):
        Event=self.env["fleetone.integration.event"]; Run=self.env["fleetone.integration.sync.run"]
        for rec in self:
            rec.run_count=Run.search_count([("profile_id","=",rec.id)])
            rec.event_count=Event.search_count([("sync_profile_id","=",rec.id)])
            rec.pending_event_count=Event.search_count([("sync_profile_id","=",rec.id),("state","in",("queued","retry","processing"))])

    @api.model_create_multi
    def create(self, vals_list):
        require_manager(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming); vals["code"]=(vals.get("code") or "").strip().upper(); prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        vals=dict(vals)
        if not is_internal_operation(self.env):
            require_manager(self.env)
            if {"last_sync_at","next_run_at"}.intersection(vals):
                raise AccessError(_("Sync timestamps can only be updated by the synchronization engine."))
        if "code" in vals: vals["code"]=(vals.get("code") or "").strip().upper()
        return super().write(vals)

    def unlink(self):
        require_manager(self.env)
        if any(rec.run_count or rec.event_count for rec in self):
            raise UserError(_("Sync Profiles with evidence cannot be deleted. Retire them instead."))
        return super().unlink()

    @api.constrains("company_id","channel_id","mapping_id","source_type","batch_size","schedule_minutes")
    def _check_profile(self):
        for rec in self:
            if rec.channel_id.company_id != rec.company_id or rec.channel_id.direction not in ("outbound","bidirectional"):
                raise ValidationError(_("Sync Profile requires an outbound-capable Channel from the same company."))
            if rec.mapping_id and (rec.mapping_id.company_id != rec.company_id or rec.mapping_id.direction != "outbound"):
                raise ValidationError(_("Sync Mapping must be an outbound Mapping from the same company."))
            if rec.mapping_id and rec.mapping_id.adapter_type != rec.source_type:
                raise ValidationError(_("Sync Mapping adapter must match the Profile source type."))
            if rec.source_type not in OUTBOUND_ADAPTERS:
                raise ValidationError(_("Unsupported fixed outbound source adapter."))
            if rec.batch_size < 1 or rec.batch_size > 5000 or rec.schedule_minutes < 5 or rec.schedule_minutes > 10080:
                raise ValidationError(_("Batch Size must be 1..5000 and schedule interval 5..10080 minutes."))

    def action_activate(self):
        require_manager(self.env)
        for rec in self:
            if rec.channel_id.state != "active": raise UserError(_("Activate the Integration Channel first."))
            rec.with_context(**internal_context()).write({"state":"active","next_run_at":fields.Datetime.now() if rec.auto_sync else False})
        return True
    def action_pause(self): require_manager(self.env); self.with_context(**internal_context()).write({"state":"paused"}); return True
    def action_resume(self): require_manager(self.env); self.with_context(**internal_context()).write({"state":"active","next_run_at":fields.Datetime.now()}); return True
    def action_retire(self): require_manager(self.env); self.with_context(**internal_context()).write({"state":"retired","active":False,"next_run_at":False}); return True
    def action_run_now(self):
        require_operator(self.env)
        for rec in self: rec._run_sync(manual=True)
        return True

    @api.model
    def _cron_queue_outbound_sync(self):
        now=fields.Datetime.now()
        profiles=self.sudo().search([("state","=","active"),("auto_sync","=",True),"|",("next_run_at","=",False),("next_run_at","<=",now)],order="sequence,id")
        for rec in profiles:
            rec._run_sync(manual=False)
        return True

    def _run_sync(self, *, manual=False):
        self.ensure_one()
        if self.state != "active" and not manual:
            return False
        if manual and self.state not in ("active","paused"):
            raise UserError(_("Only Active or Paused Sync Profiles can run manually."))
        Run=self.env["fleetone.integration.sync.run"].sudo().with_context(**internal_context())
        run=Run.create({"name":self.env["ir.sequence"].next_by_code("fleetone.integration.sync.run") or "SYNC","profile_id":self.id,"started_at":fields.Datetime.now(),"state":"running"})
        counts={"scanned_count":0,"queued_count":0,"skipped_count":0,"error_count":0}
        try:
            model_name,_fields=OUTBOUND_ADAPTERS[self.source_type]
            user=self.channel_id.run_as_user_id
            if not user:
                raise ValidationError(_("Outbound Sync requires a Channel Run As User."))
            Model=self.env[model_name].with_user(user).with_company(self.company_id)
            domain=[]
            if "company_id" in Model._fields:
                domain.extend(["|", ("company_id", "=", False), ("company_id", "=", self.company_id.id)])
            if self.last_sync_at and "write_date" in Model._fields: domain.append(("write_date",">",self.last_sync_at))
            records=Model.search(domain,order="write_date,id",limit=self.batch_size)
            counts["scanned_count"]=len(records)
            Event=self.env["fleetone.integration.event"]
            for record in records:
                try:
                    _event,created=Event._queue_outbound_record(self,record,run)
                    counts["queued_count" if created else "skipped_count"]+=1
                except Exception:
                    # Keep processing the bounded batch so the Sync Run can preserve a
                    # durable partial result instead of rolling back all evidence.
                    counts["error_count"] += 1
            finished=fields.Datetime.now()
            state="partial" if counts["error_count"] else "done"
            run.with_context(**internal_context()).write({**counts,"finished_at":finished,"state":state,"message":_("Queued %(queued)s of %(scanned)s changed records.", queued=counts["queued_count"], scanned=counts["scanned_count"])})
            self.with_context(**internal_context()).write({"last_sync_at":finished,"next_run_at":finished+timedelta(minutes=self.schedule_minutes) if self.auto_sync else False})
        except Exception as exc:
            run.with_context(**internal_context()).write({**counts, "finished_at": fields.Datetime.now(), "state": "error", "message": str(exc)})
            # Do not re-raise after writing evidence; RPC rollback would erase the Run.
        return run

    def action_view_runs(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Sync Runs"),"res_model":"fleetone.integration.sync.run","view_mode":"list,form,pivot,graph","domain":[("profile_id","=",self.id)]}
    def action_view_events(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Sync Events"),"res_model":"fleetone.integration.event","view_mode":"list,form,kanban","domain":[("sync_profile_id","=",self.id)]}

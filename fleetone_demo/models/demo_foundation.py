# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError


class FleetOneDemoFoundation(models.Model):
    _name = "fleetone.demo.foundation"
    _description = "FleetOne Demo Reusable Foundation"
    _order = "id desc"

    name = fields.Char(required=True, readonly=True)
    code = fields.Char(required=True, readonly=True, index=True)
    company_id = fields.Many2one("res.company", readonly=True, index=True)
    state = fields.Selection([
        ("draft","Draft"),("bootstrapping","Bootstrapping"),
        ("ready","Ready"),("failed","Failed"),
    ], default="draft", required=True, readonly=True, index=True)
    source_contract_version = fields.Char(required=True, readonly=True)
    generator_version = fields.Char(required=True, readonly=True)
    bootstrap_started_at = fields.Datetime(readonly=True)
    bootstrap_finished_at = fields.Datetime(readonly=True)
    bootstrap_by_id = fields.Many2one("res.users", readonly=True)
    last_validated_at = fields.Datetime(readonly=True)
    baseline_fingerprint = fields.Char(readonly=True, index=True)
    anchor_count = fields.Integer(compute="_compute_anchor_count")
    record_ids = fields.One2many("fleetone.demo.foundation.record","foundation_id",readonly=True)
    failure_message = fields.Text(readonly=True)
    readiness_summary = fields.Text(readonly=True)

    _uniq_code = models.Constraint("UNIQUE(code)", "A FleetOne Demo Foundation code must be unique.")

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get("_fleetone_demo_foundation_internal"):
            raise AccessError(_("Foundation is created only by FleetOne Demo Foundation service."))
        return super().create(vals_list)

    @api.depends("record_ids")
    def _compute_anchor_count(self):
        for record in self:
            record.anchor_count = len(record.record_ids)

    def write(self, vals):
        if not self.env.context.get("_fleetone_demo_foundation_internal"):
            raise AccessError(_("Foundation is controlled by FleetOne Demo Foundation service."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Reusable Demo Foundation is retained; use a disposable database for zero-state testing."))


class FleetOneDemoFoundationRecord(models.Model):
    _name = "fleetone.demo.foundation.record"
    _description = "FleetOne Demo Foundation Anchor"
    _order = "anchor_sequence,id"

    foundation_id = fields.Many2one("fleetone.demo.foundation", required=True, ondelete="restrict", index=True)
    anchor_sequence = fields.Integer(required=True, readonly=True)
    anchor_code = fields.Char(required=True, readonly=True, index=True)
    anchor_type = fields.Selection([
        ("created_reusable","Created Reusable"),("reference_only","Reference Only"),
    ], required=True, readonly=True, index=True)
    model_key = fields.Char(required=True, readonly=True, index=True)
    model_name = fields.Char(required=True, readonly=True)
    record_id = fields.Integer(required=True, readonly=True)
    logical_anchor_key = fields.Char(required=True, readonly=True, index=True)
    source_owner_addon = fields.Char(required=True, readonly=True)
    display_label = fields.Char(readonly=True)
    identity_fingerprint = fields.Char(required=True, readonly=True, index=True)
    state = fields.Selection([
        ("active","Active"),("missing","Missing"),("changed","Changed"),
    ], default="active", required=True, readonly=True, index=True)
    bootstrap_note = fields.Text(readonly=True)

    _uniq_logical = models.Constraint(
        "UNIQUE(foundation_id,logical_anchor_key)",
        "Foundation logical anchor keys must be unique."
    )
    _uniq_record = models.Constraint(
        "UNIQUE(foundation_id,model_name,record_id)",
        "Same business record cannot be registered twice in one Foundation."
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get("_fleetone_demo_foundation_internal"):
            raise AccessError(_("Foundation anchor evidence is created only by the Demo engine."))
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.context.get("_fleetone_demo_foundation_internal"):
            raise AccessError(_("Foundation anchor evidence is controlled by the Demo engine."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Foundation anchor evidence is retained."))








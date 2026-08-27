# -*- coding: utf-8 -*-
"""Human-readable field mappings restricted to fixed Integration adapters."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from .common import internal_context, is_internal_operation, require_manager, require_viewer, source_action
from ..services.adapter_registry import INBOUND_TARGETS, OUTBOUND_ADAPTERS

ADAPTER_SELECTION = sorted(
    [(key, key.replace("_", " ").title()) for key in set(INBOUND_TARGETS) | set(OUTBOUND_ADAPTERS)]
)
TRANSFORM_SELECTION = [
    ("none", "No Transform"), ("strip", "Trim Text"), ("upper", "Uppercase"),
    ("lower", "Lowercase"), ("float", "Decimal Number"), ("int", "Integer"),
    ("bool", "Boolean"), ("iso_datetime", "ISO Date/Time"),
]


class FleetOneIntegrationMapping(models.Model):
    _name = "fleetone.integration.mapping"
    _description = "FleetOne Integration Mapping"
    _order = "company_id, code, id"

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    direction = fields.Selection([("inbound", "Inbound"), ("outbound", "Outbound")], required=True, default="inbound", index=True)
    adapter_type = fields.Selection(ADAPTER_SELECTION, required=True, index=True)
    state = fields.Selection([("draft", "Draft"), ("active", "Active"), ("retired", "Retired")], required=True, default="draft", index=True)
    active = fields.Boolean(default=True)
    line_ids = fields.One2many("fleetone.integration.mapping.line", "mapping_id", string="Field Mapping", copy=True)
    line_count = fields.Integer(compute="_compute_line_count")
    notes = fields.Text()

    _code_company_unique = models.Constraint(
        "UNIQUE(code, company_id)", "Integration Mapping code must be unique per company."
    )

    @api.depends("line_ids")
    def _compute_line_count(self):
        for rec in self:
            rec.line_count = len(rec.line_ids)

    @api.model_create_multi
    def create(self, vals_list):
        require_manager(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            vals["code"]=(vals.get("code") or "").strip().upper()
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if not is_internal_operation(self.env):
            require_manager(self.env)
        vals=dict(vals)
        if "code" in vals:
            vals["code"]=(vals.get("code") or "").strip().upper()
        if (
            self.filtered(lambda r: r.state == "retired")
            and not is_internal_operation(self.env)
            and set(vals) - {"active", "notes"}
        ):
            raise UserError(_("Retired Integration Mappings can only be restored through the governed Restore Draft action."))
        return super().write(vals)

    def unlink(self):
        require_manager(self.env)
        if self.env["fleetone.integration.channel"].search_count([("mapping_id", "in", self.ids)]):
            raise UserError(_("Mappings used by Channels cannot be deleted. Retire them instead."))
        if self.env["fleetone.integration.sync.profile"].search_count([("mapping_id", "in", self.ids)]):
            raise UserError(_("Mappings used by Sync Profiles cannot be deleted. Retire them instead."))
        return super().unlink()

    @api.constrains("direction", "adapter_type")
    def _check_adapter_direction(self):
        for rec in self:
            if rec.direction == "inbound" and rec.adapter_type not in INBOUND_TARGETS:
                raise ValidationError(_("Selected adapter is not an inbound Integration adapter."))
            if rec.direction == "outbound" and rec.adapter_type not in OUTBOUND_ADAPTERS:
                raise ValidationError(_("Selected adapter is not an outbound Integration adapter."))

    def action_activate(self):
        require_manager(self.env)
        for rec in self:
            if not rec.line_ids:
                raise UserError(_("Add at least one Field Mapping line before activation."))
            rec.state="active"
        return True

    def action_retire(self):
        require_manager(self.env); self.write({"state":"retired", "active":False}); return True

    def action_restore_draft(self):
        require_manager(self.env)
        self.with_context(**internal_context()).write({"state": "draft", "active": True})
        return True

    def action_open_lines(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Mapping Lines"),"res_model":"fleetone.integration.mapping.line","view_mode":"list,form","domain":[("mapping_id","=",self.id)],"context":{"default_mapping_id":self.id}}


class FleetOneIntegrationMappingLine(models.Model):
    _name = "fleetone.integration.mapping.line"
    _description = "FleetOne Integration Mapping Line"
    _order = "mapping_id, sequence, id"

    mapping_id = fields.Many2one("fleetone.integration.mapping", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="mapping_id.company_id", store=True, index=True, readonly=True)
    sequence = fields.Integer(default=10)
    external_key = fields.Char(required=True, help="External JSON key. Dot-path expressions are deliberately unsupported.")
    target_key = fields.Char(required=True, help="FleetOne allow-listed key used by the fixed adapter.")
    transform = fields.Selection(TRANSFORM_SELECTION, required=True, default="none")
    required = fields.Boolean(default=False)
    default_value = fields.Char()
    notes = fields.Char()

    _line_unique = models.Constraint(
        "UNIQUE(mapping_id, external_key, target_key)",
        "The same external/target mapping pair can only occur once.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        require_manager(self.env); return super().create(vals_list)

    def write(self, vals):
        require_manager(self.env); return super().write(vals)

    def unlink(self):
        require_manager(self.env); return super().unlink()

    @api.constrains("external_key", "target_key", "mapping_id")
    def _check_fixed_key_contract(self):
        for line in self:
            if "." in (line.external_key or "") or "." in (line.target_key or ""):
                raise ValidationError(_("Nested/dotted mapping expressions are not allowed."))
            mapping=line.mapping_id
            if mapping.direction == "inbound":
                allowed=INBOUND_TARGETS.get(mapping.adapter_type, set())
                if line.target_key not in allowed:
                    raise ValidationError(_("Target key '%s' is not allowed for this inbound adapter.") % line.target_key)
            else:
                _model, allowed_fields = OUTBOUND_ADAPTERS.get(mapping.adapter_type, (False, ()))
                if not _model or line.target_key not in set(allowed_fields):
                    raise ValidationError(_("Source key '%s' is not allowed for this outbound adapter.") % line.target_key)

    def action_open_mapping(self):
        self.ensure_one(); require_viewer(self.env)
        return source_action("fleetone.integration.mapping", self.mapping_id.id, _("Integration Mapping"))

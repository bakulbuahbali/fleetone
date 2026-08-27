# -*- coding: utf-8 -*-
"""External telemetry-device identity and controlled FleetOne pairing."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from .common import internal_context, is_internal_operation, require_manager, require_operator, require_viewer, source_action


class FleetOneIntegrationTelemetryDevice(models.Model):
    _name = "fleetone.integration.telemetry.device"
    _description = "FleetOne Integration Telemetry Device"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "company_id, external_device_id, id"

    name = fields.Char(required=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    provider_id = fields.Many2one("fleetone.integration.provider", required=True, ondelete="restrict", index=True, tracking=True, domain="[('company_id','=',company_id)]")
    channel_id = fields.Many2one("fleetone.integration.channel", ondelete="restrict", index=True, tracking=True, domain="[('company_id','=',company_id),('state','=','active')]")
    external_device_id = fields.Char(required=True, index=True, tracking=True)
    device_type = fields.Selection([("gps","GPS / Telematics"),("iot","IoT Sensor"),("eld","ELD"),("other","Other")], default="gps", required=True, tracking=True)
    imei = fields.Char(index=True)
    serial_number = fields.Char(index=True)
    state = fields.Selection([("draft","Draft"),("paired","Paired"),("hold","On Hold"),("retired","Retired")], default="draft", required=True, tracking=True, index=True)
    active = fields.Boolean(default=True)
    tracker_unit_id = fields.Many2one("fleetone.tracker.unit", ondelete="restrict", index=True, tracking=True, domain="[('company_id','=',company_id)]")
    vehicle_id = fields.Many2one("fleet.vehicle", ondelete="restrict", index=True, tracking=True, domain="[('company_id','=',company_id)]")
    driver_id = fields.Many2one("fleetone.driver", ondelete="set null", index=True, tracking=True, domain="[('company_id','=',company_id)]")
    last_message_at = fields.Datetime(readonly=True, copy=False, index=True)
    message_ids = fields.One2many("fleetone.integration.telemetry.message", "device_id", readonly=True)
    message_count = fields.Integer(compute="_compute_message_count")
    notes = fields.Text()

    _external_company_unique = models.Constraint("UNIQUE(external_device_id, company_id)", "External Device ID must be unique per company.")

    @api.depends("message_ids")
    def _compute_message_count(self):
        Message=self.env["fleetone.integration.telemetry.message"]
        for rec in self:
            rec.message_count=Message.search_count([("device_id","=",rec.id)])

    @api.model_create_multi
    def create(self, vals_list):
        require_manager(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming); vals["external_device_id"]=(vals.get("external_device_id") or "").strip(); prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if not is_internal_operation(self.env):
            require_manager(self.env)
        if self.filtered(lambda r:r.state=="retired") and set(vals)-{"active","notes"}:
            raise UserError(_("Retired telemetry devices cannot be reconfigured."))
        return super().write(vals)

    def unlink(self):
        require_manager(self.env)
        if any(rec.message_count for rec in self):
            raise UserError(_("Telemetry Devices with message evidence cannot be deleted. Retire them instead."))
        return super().unlink()

    @api.constrains("company_id","provider_id","channel_id","tracker_unit_id","vehicle_id","driver_id")
    def _check_company_scope(self):
        for rec in self:
            for related,label in ((rec.provider_id,_("Provider")),(rec.channel_id,_("Channel")),(rec.tracker_unit_id,_("Tracker Unit")),(rec.vehicle_id,_("Unit")),(rec.driver_id,_("Driver"))):
                if related and "company_id" in related._fields and related.company_id and related.company_id!=rec.company_id:
                    raise ValidationError(_("%(label)s must belong to the Telemetry Device company.", label=label))
            if rec.channel_id and rec.channel_id.provider_id != rec.provider_id:
                raise ValidationError(_("Telemetry Device Channel must belong to the selected Provider."))
            if rec.tracker_unit_id and rec.vehicle_id and rec.tracker_unit_id.vehicle_id != rec.vehicle_id:
                raise ValidationError(_("Tracker Unit and paired Unit must describe the same Unit."))

    def action_pair(self):
        require_operator(self.env)
        for rec in self:
            if not rec.channel_id:
                raise UserError(_("Choose the inbound Integration Channel before pairing the device."))
            if rec.channel_id.state != "active" or rec.channel_id.direction not in ("inbound", "bidirectional"):
                raise UserError(_("Telemetry Devices require an Active inbound-capable Channel."))
            if rec.channel_id.provider_id != rec.provider_id:
                raise UserError(_("Telemetry Device Channel must belong to the selected Provider."))
            if not rec.tracker_unit_id and not rec.vehicle_id:
                raise UserError(_("Choose a Tracker Unit or Unit before pairing the device."))
            rec.with_context(**internal_context()).write({"state": "paired"})
        return True

    def action_hold(self):
        require_operator(self.env); self.with_context(**internal_context()).write({"state":"hold"}); return True

    def action_resume(self):
        require_operator(self.env); self.with_context(**internal_context()).write({"state":"paired"}); return True

    def action_retire(self):
        require_manager(self.env); self.with_context(**internal_context()).write({"state":"retired","active":False}); return True

    def action_view_messages(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Telemetry Messages"),"res_model":"fleetone.integration.telemetry.message","view_mode":"list,form,graph,pivot","domain":[("device_id","=",self.id)]}

    def action_open_unit(self):
        self.ensure_one(); require_viewer(self.env)
        vehicle=self.vehicle_id or self.tracker_unit_id.vehicle_id
        return source_action("fleet.vehicle", vehicle.id if vehicle else False, _("Unit"))

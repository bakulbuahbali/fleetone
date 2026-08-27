# -*- coding: utf-8 -*-
"""Integration Event queue, inbound processing, outbound transport, and evidence.

The Event is the transport owner. Business records always remain in their named
FleetOne/Odoo owners and are changed only through ordinary secured owner APIs.
"""

import hashlib
from datetime import date, datetime, timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_operation,
    require_manager,
    require_operator,
    require_viewer,
    safe_json_dumps,
    safe_json_loads,
    source_action,
)
from ..services.adapter_registry import INBOUND_TARGETS, OUTBOUND_ADAPTERS
from ..services.outbound_http import send_json
from ..services.payload_service import apply_inbound_mapping, apply_outbound_mapping


EVENT_STATES = [
    ("received", "Received"),
    ("queued", "Queued"),
    ("processing", "Processing"),
    ("done", "Done"),
    ("retry", "Retry Scheduled"),
    ("failed", "Failed"),
    ("dead_letter", "Dead Letter"),
    ("cancelled", "Cancelled"),
]


class FleetOneIntegrationEvent(models.Model):
    _name = "fleetone.integration.event"
    _description = "FleetOne Integration Event"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "received_at desc, id desc"
    _rec_name = "name"

    name = fields.Char(default="New", required=True, readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, index=True, readonly=True)
    channel_id = fields.Many2one("fleetone.integration.channel", required=True, ondelete="restrict", index=True, readonly=True)
    direction = fields.Selection([("inbound", "Inbound"), ("outbound", "Outbound")], required=True, readonly=True, index=True)
    adapter_type = fields.Char(required=True, readonly=True, index=True)
    sync_profile_id = fields.Many2one("fleetone.integration.sync.profile", ondelete="set null", readonly=True, index=True)
    sync_run_id = fields.Many2one("fleetone.integration.sync.run", ondelete="set null", readonly=True, index=True)
    mapping_id = fields.Many2one("fleetone.integration.mapping", ondelete="set null", readonly=True)

    external_event_id = fields.Char(readonly=True, copy=False, index=True)
    idempotency_key = fields.Char(required=True, readonly=True, copy=False, index=True)
    payload_hash = fields.Char(required=True, readonly=True, copy=False, index=True)
    payload_json = fields.Text(required=True, readonly=True, copy=False)
    header_json = fields.Text(readonly=True, copy=False)
    response_json = fields.Text(readonly=True, copy=False)

    state = fields.Selection(EVENT_STATES, default="queued", required=True, readonly=True, copy=False, tracking=True, index=True)
    received_at = fields.Datetime(default=fields.Datetime.now, required=True, readonly=True, copy=False, index=True)
    queued_at = fields.Datetime(readonly=True, copy=False, index=True)
    processed_at = fields.Datetime(readonly=True, copy=False, index=True)
    next_retry_at = fields.Datetime(readonly=True, copy=False, index=True)
    attempt_count = fields.Integer(default=0, readonly=True, copy=False)
    error_message = fields.Text(readonly=True, copy=False)

    source_model = fields.Char(readonly=True, copy=False, index=True)
    source_res_id = fields.Integer(readonly=True, copy=False, index=True)
    source_reference = fields.Char(readonly=True, copy=False)
    result_model = fields.Char(readonly=True, copy=False, index=True)
    result_res_id = fields.Integer(readonly=True, copy=False, index=True)
    result_reference = fields.Char(readonly=True, copy=False)

    attempt_ids = fields.One2many("fleetone.integration.attempt", "event_id", string="Attempts", readonly=True)
    attempt_evidence_count = fields.Integer(compute="_compute_attempt_count")

    _idempotency_channel_unique = models.Constraint(
        "UNIQUE(channel_id, idempotency_key)",
        "Integration Event idempotency key must be unique per Channel.",
    )

    @api.depends("attempt_ids")
    def _compute_attempt_count(self):
        for rec in self:
            rec.attempt_evidence_count = len(rec.attempt_ids)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_operation(self.env):
            raise AccessError(_("Integration Events are created only by the governed Integration engine."))
        sequence = self.env["ir.sequence"]
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            if vals.get("name", "New") == "New":
                vals["name"] = sequence.next_by_code("fleetone.integration.event") or "New"
            vals.setdefault("received_at", fields.Datetime.now())
            vals.setdefault("queued_at", fields.Datetime.now() if vals.get("direction") == "outbound" else False)
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if not is_internal_operation(self.env):
            raise AccessError(_("Integration Event evidence can only be changed through governed actions."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Integration Events are retained as operational evidence."))

    @api.constrains("company_id", "channel_id", "sync_profile_id", "sync_run_id", "mapping_id", "adapter_type", "direction")
    def _check_company_scope(self):
        for rec in self:
            if rec.channel_id.company_id != rec.company_id:
                raise ValidationError(_("Integration Event and Channel must belong to the same company."))
            if rec.sync_profile_id and rec.sync_profile_id.company_id != rec.company_id:
                raise ValidationError(_("Sync Profile and Event must belong to the same company."))
            if rec.sync_run_id and rec.sync_run_id.company_id != rec.company_id:
                raise ValidationError(_("Sync Run and Event must belong to the same company."))
            if rec.mapping_id:
                if rec.mapping_id.company_id != rec.company_id:
                    raise ValidationError(_("Mapping and Event must belong to the same company."))
                if rec.mapping_id.direction != rec.direction:
                    raise ValidationError(_("Integration Event Mapping direction must match the Event direction."))
                if rec.mapping_id.adapter_type != rec.adapter_type:
                    raise ValidationError(_("Integration Event Mapping adapter must match the Event adapter."))

    def _internal_write(self, vals):
        return self.sudo().with_context(**internal_context()).write(vals)

    # ------------------------------------------------------------------
    # User workflow
    # ------------------------------------------------------------------
    def action_process(self):
        require_operator(self.env)
        for rec in self:
            rec._process_event(from_scheduler=False)
        return True

    def action_retry(self):
        require_operator(self.env)
        for rec in self:
            if rec.state not in ("failed", "retry", "dead_letter"):
                raise UserError(_("Only Failed, Retry, or Dead Letter events can be retried."))
            rec._internal_write({"state":"queued", "next_retry_at":False, "error_message":False, "queued_at":fields.Datetime.now()})
            rec._process_event(from_scheduler=False)
        return True

    def action_dead_letter(self):
        require_manager(self.env)
        for rec in self:
            if rec.state not in ("failed", "retry"):
                raise UserError(_("Only Failed or Retry events can be moved to Dead Letter."))
            rec._internal_write({"state": "dead_letter", "next_retry_at": False})
        return True

    def action_cancel(self):
        require_manager(self.env)
        for rec in self:
            if rec.state not in ("received", "queued", "retry", "failed"):
                raise UserError(_("Only pending or failed Integration Events can be cancelled."))
            rec._internal_write({"state": "cancelled", "next_retry_at": False})
        return True

    def action_open_source(self):
        self.ensure_one(); require_viewer(self.env)
        return source_action(self.source_model, self.source_res_id, _("Integration Source"))

    def action_open_result(self):
        self.ensure_one(); require_viewer(self.env)
        return source_action(self.result_model, self.result_res_id, _("Integration Result"))

    def action_view_attempts(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Integration Attempts"),"res_model":"fleetone.integration.attempt","view_mode":"list,form","domain":[("event_id","=",self.id)]}

    def action_print_event(self):
        self.ensure_one(); require_viewer(self.env)
        return self.env.ref("fleetone_integration.action_report_integration_event").report_action(self)

    # ------------------------------------------------------------------
    # Schedulers
    # ------------------------------------------------------------------
    @api.model
    def _cron_process_pending_events(self):
        now=fields.Datetime.now()
        limit=int(self.env["ir.config_parameter"].sudo().get_param("fleetone_integration.queue_batch_size", 200) or 200)
        limit=max(1,min(limit,2000))
        events=self.sudo().search([
            ("state","in",("received","queued","retry")),
            "|",("next_retry_at","=",False),("next_retry_at","<=",now),
        ],order="received_at,id",limit=limit)
        for event in events:
            try:
                event.with_context(**internal_context())._process_event(from_scheduler=True)
            except Exception:
                # State/Attempt evidence records the bounded failure; one event must not block the queue.
                continue
        return True

    # ------------------------------------------------------------------
    # Processing engine
    # ------------------------------------------------------------------
    def _process_event(self, *, from_scheduler=False):
        self.ensure_one()
        if not from_scheduler and not is_internal_operation(self.env):
            require_operator(self.env)
        if self.state in ("done", "cancelled"):
            return True
        if self.channel_id.state != "active":
            raise UserError(_("Integration Channel must be Active before processing."))

        attempt_no=self.attempt_count+1
        started=fields.Datetime.now()
        self._internal_write({"state":"processing", "attempt_count":attempt_no, "error_message":False})
        Attempt=self.env["fleetone.integration.attempt"].sudo().with_context(**internal_context())
        http_status=0; latency=0; response_excerpt=False
        try:
            if self.direction == "inbound":
                result=self._process_inbound_payload()
                response_excerpt=safe_json_dumps(result or {"status":"accepted"})[:4000]
            else:
                response=send_json(self.channel_id, self.payload_json)
                http_status=response.get("status",0)
                latency=response.get("latency_ms",0)
                response_excerpt=(response.get("body") or "")[:4000]
                if not 200 <= http_status < 300:
                    raise ValidationError(_("External endpoint returned HTTP %s.") % http_status)
                self._mark_source_sync_success()
            finished=fields.Datetime.now()
            self._internal_write({"state":"done","processed_at":finished,"next_retry_at":False,"error_message":False,"response_json":response_excerpt or False})
            Attempt.create({"event_id":self.id,"attempt_no":attempt_no,"started_at":started,"finished_at":finished,"state":"done","http_status":http_status,"latency_ms":latency,"response_excerpt":response_excerpt})
            return True
        except Exception as exc:
            finished=fields.Datetime.now()
            retry_allowed=attempt_no <= self.channel_id.max_retries
            new_state="retry" if retry_allowed else "failed"
            next_retry=finished+timedelta(minutes=self.channel_id.retry_delay_minutes) if retry_allowed else False
            message=str(exc)
            self._internal_write({"state":new_state,"processed_at":finished,"next_retry_at":next_retry,"error_message":message,"response_json":response_excerpt or False})
            Attempt.create({"event_id":self.id,"attempt_no":attempt_no,"started_at":started,"finished_at":finished,"state":"retry" if retry_allowed else "failed","http_status":http_status,"latency_ms":latency,"response_excerpt":response_excerpt,"error_message":message})
            # Do not re-raise after evidence is written. A normal RPC rollback would
            # erase the exact failure evidence operators need for governed retry.
            return False

    def _business_env(self, model_name):
        self.ensure_one()
        user=self.channel_id.run_as_user_id
        if not user:
            raise ValidationError(_("Integration Channel requires a Run As User for business processing."))
        # Private Integration context enables only Integration-owned extension metadata;
        # owner-model ACLs/record rules still execute as the normal Run As User.
        return self.env[model_name].with_user(user).with_company(self.company_id).with_context(**internal_context())

    def _process_inbound_payload(self):
        self.ensure_one()
        if self.adapter_type not in INBOUND_TARGETS:
            raise ValidationError(_("Unsupported inbound adapter type: %s") % self.adapter_type)
        raw=safe_json_loads(self.payload_json)
        payload=apply_inbound_mapping(self.mapping_id or self.channel_id.mapping_id, raw)
        handlers={
            "generic_webhook":self._process_generic_webhook,
            "telemetry_gps":self._process_telemetry,
            "meter_reading":self._process_meter_reading,
            "fuel_ticket":self._process_fuel_ticket,
            "purchase_ack":self._process_purchase_ack,
            "receipt_ack":self._process_receipt_ack,
        }
        return handlers[self.adapter_type](payload, raw)

    def _process_generic_webhook(self, payload, raw):
        return {"status":"accepted","reference":payload.get("reference") or self.external_event_id or self.name}

    def _resolve_vehicle(self, payload):
        Vehicle=self._business_env("fleet.vehicle")
        domain=[("company_id","=",self.company_id.id)]
        external=(payload.get("vehicle_external_id") or "").strip()
        plate=(payload.get("vehicle_license_plate") or "").strip()
        if external:
            vehicle=Vehicle.search(domain+[("integration_external_id","=",external)],limit=1)
            if not vehicle:
                vehicle=Vehicle.search(domain+[("fleetone_unit_id","=",external.upper())],limit=1)
        elif plate:
            vehicle=Vehicle.search(domain+[("license_plate","=",plate)],limit=1)
        else:
            vehicle=Vehicle
        if not vehicle:
            raise ValidationError(_("Inbound payload cannot be matched to a FleetOne Unit."))
        return vehicle

    def _process_meter_reading(self, payload, raw):
        vehicle=self._resolve_vehicle(payload)
        value=float(payload.get("value") or 0.0)
        reading_date=payload.get("timestamp") or fields.Datetime.now()
        post=bool(payload.get("post"))
        meter=self._business_env("fleetone.vehicle.meter")
        reading=meter.create_reading_from_source(vehicle,value,reading_date=reading_date,source="api",reference=payload.get("reference") or self.external_event_id or self.name,post=post)
        self._internal_write({"result_model":reading._name,"result_res_id":reading.id,"result_reference":reading.display_name})
        return {"status":"meter_reading_created","id":reading.id}

    def _process_telemetry(self, payload, raw):
        external_device=(payload.get("external_device_id") or "").strip()
        if not external_device:
            raise ValidationError(_("Telemetry payload requires external_device_id."))
        Device = self.env["fleetone.integration.telemetry.device"].sudo()
        device = Device.search([
            ("company_id", "=", self.company_id.id),
            ("channel_id", "=", self.channel_id.id),
            ("external_device_id", "=", external_device),
            ("state", "=", "paired"),
        ], limit=1)
        if not device:
            raise ValidationError(_("Telemetry device is not registered and Paired for this company."))
        vehicle=device.vehicle_id or device.tracker_unit_id.vehicle_id
        message_time=payload.get("timestamp") or fields.Datetime.now()
        Message=self.env["fleetone.integration.telemetry.message"].sudo().with_context(**internal_context())
        msg=Message.create({
            "event_id":self.id,"device_id":device.id,"external_event_id":payload.get("external_event_id") or self.external_event_id,
            "message_time":message_time,"received_at":self.received_at,
            "latitude":float(payload.get("latitude") or 0.0),"longitude":float(payload.get("longitude") or 0.0),
            "speed_kph":float(payload.get("speed_kph") or 0.0),"heading":float(payload.get("heading") or 0.0),
            "odometer":float(payload.get("odometer") or 0.0),"engine_hours":float(payload.get("engine_hours") or 0.0),
            "fuel_level":float(payload.get("fuel_level") or 0.0),"ignition":bool(payload.get("ignition")),
            "tracker_unit_id":device.tracker_unit_id.id if device.tracker_unit_id else False,
            "vehicle_id":vehicle.id if vehicle else False,"raw_payload_json":safe_json_dumps(raw),
        })
        meter_reading=False
        if self.channel_id.create_meter_reading and vehicle and payload.get("odometer") not in (None,""):
            Meter=self._business_env("fleetone.vehicle.meter")
            meter_reading=Meter.create_reading_from_source(vehicle,float(payload["odometer"]),reading_date=message_time,source="api",reference=self.external_event_id or self.name,post=self.channel_id.auto_post_meter)
            msg._internal_write({"meter_reading_id":meter_reading.id})
        device.sudo().with_context(**internal_context()).write({"last_message_at":message_time})
        self._internal_write({"result_model":msg._name,"result_res_id":msg.id,"result_reference":msg.display_name})
        return {"status":"telemetry_recorded","id":msg.id,"meter_reading_id":meter_reading.id if meter_reading else False}

    def _process_fuel_ticket(self, payload, raw):
        """Create a Draft Fuel-owned Pump Import ticket, never posted evidence.

        Fuel #15 requires managed Tank ownership for Pump Import tickets. Integration
        resolves a reviewed active Pump/Tank, then lets the Fuel owner enforce every
        remaining Unit, UoM, stock, and workflow rule under the Channel Run As User.
        """
        vehicle = self._resolve_vehicle(payload)
        pump_code = (payload.get("pump_code") or "").strip().upper()
        tank_code = (payload.get("tank_code") or "").strip().upper()

        Pump = self._business_env("fleetone.fuel.pump")
        Tank = self._business_env("fleetone.fuel.tank")
        pump = Pump
        tank = Tank

        if pump_code:
            pump = Pump.search([
                ("company_id", "=", self.company_id.id),
                ("state", "=", "active"),
                "|",
                ("external_pump_code", "=", pump_code),
                ("code", "=", pump_code),
            ], limit=1)
            if not pump:
                raise ValidationError(_("Active Fuel Pump '%s' is not configured.") % pump_code)
            tank = pump.tank_id

        if tank_code:
            explicit_tank = Tank.search([
                ("company_id", "=", self.company_id.id),
                ("code", "=", tank_code),
                ("state", "=", "active"),
            ], limit=1)
            if not explicit_tank:
                raise ValidationError(_("Active Fuel Tank '%s' is not configured.") % tank_code)
            if tank and explicit_tank != tank:
                raise ValidationError(_("Fuel Pump and Tank codes refer to different managed Tanks."))
            tank = explicit_tank

        if not tank:
            raise ValidationError(_("Integrated Pump Fuel Tickets require an Active managed Fuel Tank or Pump Code."))
        if tank.state != "active":
            raise ValidationError(_("Integrated Fuel Tickets require an Active managed Fuel Tank."))

        fuel_type = tank.fuel_type_id
        requested_fuel_code = (payload.get("fuel_type_code") or "").strip().upper()
        if requested_fuel_code and fuel_type.code != requested_fuel_code:
            raise ValidationError(
                _("Payload Fuel Type %(requested)s does not match managed Tank Fuel Type %(actual)s.",
                  requested=requested_fuel_code, actual=fuel_type.code)
            )

        external_ref = (
            payload.get("external_reference") or self.external_event_id or self.idempotency_key or ""
        ).strip()
        if not external_ref:
            raise ValidationError(_("External Reference is required for integrated Fuel Tickets."))

        Ticket = self._business_env("fleetone.fuel.ticket")
        duplicate_domain = [
            ("company_id", "=", self.company_id.id),
            ("source_kind", "=", "pump_import"),
            ("external_reference", "=", external_ref),
            ("pump_id", "=", pump.id if pump else False),
        ]
        existing = Ticket.search(duplicate_domain, limit=1)
        if existing:
            self._internal_write({
                "result_model": existing._name,
                "result_res_id": existing.id,
                "result_reference": existing.display_name,
            })
            return {"status": "fuel_ticket_existing", "id": existing.id}

        quantity = float(payload.get("quantity") or 0.0)
        if quantity <= 0:
            raise ValidationError(_("Integrated Fuel Ticket quantity must be greater than zero."))

        vals = {
            "company_id": self.company_id.id,
            "source_kind": "pump_import",
            "external_reference": external_ref,
            "vehicle_id": vehicle.id,
            "fuel_type_id": fuel_type.id,
            "tank_id": tank.id,
            "pump_id": pump.id if pump else False,
            "uom_id": tank.uom_id.id,
            "quantity": quantity,
            "transaction_date": payload.get("transaction_date") or fields.Datetime.now(),
            "external_unit_cost": float(payload.get("external_unit_cost") or 0.0),
            "meter_reading_value": float(payload.get("meter_reading") or 0.0),
            "notes": _(
                "Created as Draft from FleetOne Integration Event %s. Validate and Post only in the Fuel workflow."
            ) % self.name,
        }
        ticket = Ticket.create(vals)
        # Intentionally no action_validate()/action_post(): Fuel remains lifecycle owner.
        self._internal_write({
            "result_model": ticket._name,
            "result_res_id": ticket.id,
            "result_reference": ticket.display_name,
        })
        return {"status": "fuel_ticket_draft_created", "id": ticket.id}

    def _process_purchase_ack(self, payload, raw):
        PO=self._business_env("purchase.order")
        po=PO.search([("company_id","=",self.company_id.id),("name","=",payload.get("purchase_name"))],limit=1)
        if not po: raise ValidationError(_("Purchase Order acknowledgement cannot be matched."))
        po.write({"fleetone_integration_external_ref":payload.get("external_reference") or po.fleetone_integration_external_ref,"fleetone_integration_status":payload.get("status") or "acknowledged","fleetone_integration_message":payload.get("message"),"fleetone_integration_last_sync_at":fields.Datetime.now()})
        self._internal_write({"result_model":po._name,"result_res_id":po.id,"result_reference":po.display_name})
        return {"status":"purchase_ack_recorded","id":po.id}

    def _process_receipt_ack(self, payload, raw):
        Picking=self._business_env("stock.picking")
        picking=Picking.search([("company_id","=",self.company_id.id),("name","=",payload.get("picking_name"))],limit=1)
        if not picking: raise ValidationError(_("Receipt acknowledgement cannot be matched."))
        picking.write({"fleetone_integration_external_ref":payload.get("external_reference") or picking.fleetone_integration_external_ref,"fleetone_integration_status":payload.get("status") or "acknowledged","fleetone_integration_message":payload.get("message"),"fleetone_integration_last_sync_at":fields.Datetime.now()})
        self._internal_write({"result_model":picking._name,"result_res_id":picking.id,"result_reference":picking.display_name})
        return {"status":"receipt_ack_recorded","id":picking.id}

    # ------------------------------------------------------------------
    # Outbound queue
    # ------------------------------------------------------------------
    @api.model
    def _queue_outbound_record(self, profile, record, sync_run=False):
        if profile.channel_id.state != "active" or profile.channel_id.direction not in ("outbound", "bidirectional"):
            raise ValidationError(_("Outbound Integration requires an Active outbound-capable Channel."))
        if profile.source_type not in OUTBOUND_ADAPTERS:
            raise ValidationError(_("Unsupported fixed outbound adapter."))
        if record._name != OUTBOUND_ADAPTERS[profile.source_type][0]:
            raise ValidationError(_("Outbound source model does not match the fixed adapter."))
        payload=self._serialize_record(profile.source_type,record)
        payload=apply_outbound_mapping(profile.mapping_id,payload)
        payload_text=safe_json_dumps(payload)
        revision=fields.Datetime.to_string(record.write_date or record.create_date or fields.Datetime.now())
        idem=f"{profile.id}:{record._name}:{record.id}:{revision}"
        digest=hashlib.sha256(payload_text.encode("utf-8")).hexdigest()
        existing=self.sudo().search([("channel_id","=",profile.channel_id.id),("idempotency_key","=",idem)],limit=1)
        if existing:
            return existing,False
        event=self.sudo().with_context(**internal_context()).create({
            "company_id":profile.company_id.id,"channel_id":profile.channel_id.id,"direction":"outbound",
            "adapter_type":profile.source_type,"sync_profile_id":profile.id,"sync_run_id":sync_run.id if sync_run else False,
            "mapping_id":profile.mapping_id.id if profile.mapping_id else False,"idempotency_key":idem,"payload_hash":digest,
            "payload_json":payload_text,"state":"queued","source_model":record._name,"source_res_id":record.id,
            "source_reference":record.display_name,
        })
        return event,True

    @api.model
    def _serialize_record(self, source_type, record):
        model_name, allowed_fields=OUTBOUND_ADAPTERS[source_type]
        if record._name != model_name:
            raise ValidationError(_("Source record is not compatible with the selected adapter."))
        if source_type == "tracker_unit":
            return record._prepare_external_integration_payload()
        if source_type == "tracker_rate":
            return record._prepare_external_rate_payload()
        if source_type == "dashboard_workspace":
            return record.with_context(allowed_company_ids=record.company_id.ids if record.company_id else self.env.company.ids).get_dashboard_payload(workspace_id=record.id,period="mtd")
        payload={"id":record.id,"display_name":record.display_name}
        for field_name in allowed_fields:
            if field_name not in record._fields:
                continue
            payload[field_name]=self._json_value(record[field_name])
        return payload

    @api.model
    def _json_value(self, value):
        if hasattr(value,"_name"):
            if len(value)==0: return False
            if len(value)==1: return {"id":value.id,"name":value.display_name}
            return [{"id":rec.id,"name":rec.display_name} for rec in value]
        if isinstance(value,(datetime,date)):
            return value.isoformat()
        return value

    def _mark_source_sync_success(self):
        self.ensure_one()
        if not self.source_model or not self.source_res_id:
            return
        if self.source_model == "fleetone.tracker.rate":
            rate=self.env[self.source_model].sudo().browse(self.source_res_id).exists()
            if rate:
                rate.with_context(**internal_context()).write({"last_external_sync_at":fields.Datetime.now()})

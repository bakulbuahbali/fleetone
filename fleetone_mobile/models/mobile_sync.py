
# -*- coding: utf-8 -*-
"""Idempotent offline queue with a fixed owner-safe operation whitelist."""

from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_mobile_operation,
    json_dumps,
    json_loads,
    require_mobile_supervisor,
    source_action,
)


OPERATION_SELECTION = [
    ("assignment_start", "Assignment — Start"),
    ("assignment_hold", "Assignment — Hold"),
    ("assignment_resume", "Assignment — Resume"),
    ("trip_inspection_post", "Trip — Post Inspection"),
    ("trip_start", "Trip — Start"),
    ("trip_complete", "Trip — Complete"),
    ("workshop_start", "Workshop — Start Work"),
    ("workshop_pause", "Workshop — Pause Work"),
    ("workshop_complete", "Workshop — Complete Work"),
    ("meter_reading", "Meter — Submit Reading"),
    ("fuel_draft", "Fuel — Create Draft"),
    ("alert_acknowledge", "Alert — Acknowledge"),
    ("alert_resolve", "Alert — Resolve"),
]

SOURCE_BY_OPERATION = {
    "assignment_start": ("fleetone.assignment", "assignment_id"),
    "assignment_hold": ("fleetone.assignment", "assignment_id"),
    "assignment_resume": ("fleetone.assignment", "assignment_id"),
    "trip_inspection_post": ("fleetone.trip", "trip_id"),
    "trip_start": ("fleetone.trip", "trip_id"),
    "trip_complete": ("fleetone.trip", "trip_id"),
    "workshop_start": ("fleetone.workshop.assignment", "workshop_assignment_id"),
    "workshop_pause": ("fleetone.workshop.assignment", "workshop_assignment_id"),
    "workshop_complete": ("fleetone.workshop.assignment", "workshop_assignment_id"),
    "meter_reading": ("fleet.vehicle", "vehicle_id"),
    "fuel_draft": ("fleet.vehicle", "vehicle_id"),
    "alert_acknowledge": ("fleetone.alert.event", "alert_id"),
    "alert_resolve": ("fleetone.alert.event", "alert_id"),
}


class FleetOneMobileSync(models.Model):
    _name = "fleetone.mobile.sync"
    _description = "FleetOne Mobile Offline Sync"
    _order = "queued_at desc, id desc"
    _rec_name = "name"

    name = fields.Char(required=True, readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    user_id = fields.Many2one("res.users", required=True, readonly=True, index=True)
    device_id = fields.Many2one("fleetone.mobile.device", required=True, ondelete="restrict", readonly=True, index=True)
    session_id = fields.Many2one("fleetone.mobile.session", required=True, ondelete="restrict", readonly=True, index=True)
    idempotency_key = fields.Char(required=True, readonly=True, copy=False, index=True)
    operation = fields.Selection(OPERATION_SELECTION, required=True, readonly=True, index=True)
    payload_json = fields.Text(required=True, readonly=True)
    source_model = fields.Char(readonly=True, index=True)
    source_res_id = fields.Integer(readonly=True, index=True)
    source_reference = fields.Char(readonly=True, index=True)
    state = fields.Selection(
        [("queued", "Queued"), ("processing", "Processing"), ("done", "Done"),
         ("retry", "Retry"), ("dead_letter", "Dead Letter")],
        required=True, default="queued", readonly=True, index=True,
    )
    queued_at = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, index=True)
    processed_at = fields.Datetime(readonly=True, index=True)
    next_retry_at = fields.Datetime(readonly=True, index=True)
    attempt_count = fields.Integer(default=0, readonly=True)
    result_model = fields.Char(readonly=True, index=True)
    result_res_id = fields.Integer(readonly=True, index=True)
    result_reference = fields.Char(readonly=True)
    result_json = fields.Text(readonly=True)
    error_message = fields.Text(readonly=True)

    _uniq_mobile_sync_idempotency = models.Constraint(
        "UNIQUE(device_id, idempotency_key)",
        "The same Mobile idempotency key may only be accepted once per Device.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_mobile_operation(self.env):
            raise AccessError(_("Offline Sync items can only be created by the secured Mobile API."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_mobile_operation(self.env):
            raise AccessError(_("Offline Sync evidence can only be changed by the governed sync processor."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Offline Sync evidence is retained for auditability."))

    @api.constrains("company_id", "user_id", "device_id", "session_id")
    def _check_scope(self):
        for item in self:
            if item.device_id.company_id != item.company_id or item.device_id.user_id != item.user_id:
                raise ValidationError(_("Offline Sync Device/User/company scope is inconsistent."))
            if item.session_id.device_id != item.device_id or item.session_id.user_id != item.user_id:
                raise ValidationError(_("Offline Sync Session must belong to the same Device and User."))

    @api.model
    def _source_identity(self, operation, payload):
        source = SOURCE_BY_OPERATION.get(operation)
        if not source:
            return False, 0
        model_name, key = source
        try:
            record_id = int(payload.get(key) or 0)
        except (TypeError, ValueError):
            record_id = 0
        return model_name, record_id

    @api.model
    def _enqueue(self, session, item):
        session.ensure_one()
        if session.state != "active":
            raise AccessError(_("Only an active Mobile Session can enqueue offline work."))
        operation = (item.get("operation") or "").strip()
        allowed = {key for key, _label in OPERATION_SELECTION}
        if operation not in allowed:
            raise ValidationError(_("Unsupported Mobile operation: %s") % operation)
        idempotency_key = (item.get("idempotency_key") or "").strip()
        if not idempotency_key or len(idempotency_key) > 128:
            raise ValidationError(_("A Mobile idempotency key of at most 128 characters is required."))
        payload = item.get("payload") or {}
        if not isinstance(payload, dict):
            raise ValidationError(_("Mobile operation payload must be a JSON object."))

        existing = self.sudo().search([
            ("device_id", "=", session.device_id.id),
            ("idempotency_key", "=", idempotency_key),
        ], limit=1)
        if existing:
            return existing

        source_model, source_res_id = self._source_identity(operation, payload)
        source_reference = False
        if source_model and source_res_id:
            user_model = self.env[source_model].with_user(session.user_id).with_company(session.company_id)
            source_record = user_model.browse(source_res_id).exists()
            if source_record:
                source_record.check_access("read")
                source_reference = source_record.display_name

        return self.sudo().with_context(**internal_context()).create({
            "name": self.env["ir.sequence"].next_by_code("fleetone.mobile.sync") or "MOBILE-SYNC",
            "company_id": session.company_id.id,
            "user_id": session.user_id.id,
            "device_id": session.device_id.id,
            "session_id": session.id,
            "idempotency_key": idempotency_key,
            "operation": operation,
            "payload_json": json_dumps(payload),
            "source_model": source_model,
            "source_res_id": source_res_id,
            "source_reference": source_reference,
        })

    def _user_model(self, model_name):
        self.ensure_one()
        return self.env[model_name].with_user(self.user_id).with_company(self.company_id)

    def _record(self, model_name, record_id, label):
        if not record_id:
            raise ValidationError(_("%(label)s identifier is required.", label=label))
        record = self._user_model(model_name).browse(int(record_id)).exists()
        if not record:
            raise UserError(_("%(label)s no longer exists.", label=label))
        record.check_access("read")
        if "company_id" in record._fields and record.company_id and record.company_id != self.company_id:
            raise AccessError(_("%(label)s belongs to another company.", label=label))
        return record

    def _process_one(self):
        self.ensure_one()
        if self.state not in ("queued", "retry"):
            return self
        attempt = self.attempt_count + 1
        self.sudo().with_context(**internal_context()).write({
            "state": "processing", "attempt_count": attempt, "error_message": False,
        })
        try:
            with self.env.cr.savepoint():
                result_model, result_id, result_reference, result_payload = self._dispatch_owner_operation()
            self.sudo().with_context(**internal_context()).write({
                "state": "done",
                "processed_at": fields.Datetime.now(),
                "next_retry_at": False,
                "result_model": result_model,
                "result_res_id": result_id,
                "result_reference": result_reference,
                "result_json": json_dumps(result_payload or {}),
                "error_message": False,
            })
        except (AccessError, UserError, ValidationError) as exc:
            self.sudo().with_context(**internal_context()).write({
                "state": "dead_letter",
                "processed_at": fields.Datetime.now(),
                "next_retry_at": False,
                "error_message": str(exc)[:4000],
            })
        except Exception as exc:
            max_attempts = self._max_attempts()
            dead = attempt >= max_attempts
            self.sudo().with_context(**internal_context()).write({
                "state": "dead_letter" if dead else "retry",
                "processed_at": fields.Datetime.now() if dead else False,
                "next_retry_at": False if dead else fields.Datetime.now() + timedelta(minutes=min(5 * attempt, 60)),
                "error_message": str(exc)[:4000],
            })
        return self

    def _max_attempts(self):
        raw = self.env["ir.config_parameter"].sudo().get_param("fleetone_mobile.sync_max_attempts", "3")
        try:
            return max(1, min(int(raw), 10))
        except (TypeError, ValueError):
            return 3

    def _apply_trip_inspection_lines(self, inspection, incoming_lines):
        """Apply mobile answers to the Trip owner's draft checklist.

        Trip may preload lines from its configured template. Mobile updates those
        owner-created lines when present; it creates explicit lines only when the
        owner has no template. This avoids duplicate checklist items and preserves
        Trip's required-line validation.
        """
        self.ensure_one()
        inspection.ensure_one()
        Line = self._user_model("fleetone.trip.inspection.line")
        existing_by_id = {line.id: line for line in inspection.line_ids}
        existing_by_name = {
            (line.name or "").strip().casefold(): line
            for line in inspection.line_ids
            if (line.name or "").strip()
        }

        for sequence, incoming in enumerate(incoming_lines, 1):
            if not isinstance(incoming, dict) or not (incoming.get("name") or "").strip():
                raise ValidationError(_("Every Trip Inspection line needs a name."))
            result = incoming.get("result") or "unchecked"
            if result not in ("unchecked", "pass", "fail", "na"):
                raise ValidationError(_("Unsupported Trip Inspection result."))
            category = incoming.get("category") or "other"
            if category not in ("safety", "lights", "brakes", "tires", "fluids", "body", "documents", "other"):
                raise ValidationError(_("Unsupported Trip Inspection category."))

            line = False
            if incoming.get("line_id"):
                line = existing_by_id.get(int(incoming["line_id"]))
                if not line:
                    raise ValidationError(_("Trip Inspection line does not belong to this Inspection."))
            elif inspection.line_ids:
                line = existing_by_name.get(incoming["name"].strip().casefold())
                if not line:
                    raise ValidationError(_("Mobile checklist item is not part of the configured Trip Inspection template."))

            values = {
                "result": result,
                "comment": incoming.get("comment"),
            }
            values.update({'di_value':float(incoming.get('value') or 0),
                           'di_value_entered':bool(incoming.get('value_entered'))})
            if line:
                line.write(values)
            else:
                values.update({
                    "inspection_id": inspection.id,
                    "sequence": int(incoming.get("sequence") or sequence * 10),
                    "name": incoming["name"].strip(),
                    "category": category,
                    "required": bool(incoming.get("required", False)),
                })
                line = Line.create(values)
            photos = incoming.get('photos') or []
            if not isinstance(photos,list) or len(photos) > 5:
                raise ValidationError(_('At most five photos per checklist item.'))
            for photo in photos:
                self._user_model('fleetone.inspection.photo').create({
                    'line_id':line.id,'name':str(photo.get('name') or 'Mobile photo')[:120],
                    'image':photo.get('image')})

    def _dispatch_owner_operation(self):
        """Dispatch only fixed FleetOne owner services; never client-selected model/method."""
        self.ensure_one()
        payload = json_loads(self.payload_json)
        operation = self.operation

        if operation.startswith("assignment_"):
            assignment = self._record("fleetone.assignment", payload.get("assignment_id"), _("Assignment"))
            if operation == "assignment_start":
                assignment.action_start()
            elif operation == "assignment_hold":
                assignment.action_hold()
            else:
                assignment.action_resume()
            return assignment._name, assignment.id, assignment.display_name, {"state": assignment.state}

        if operation == "trip_inspection_post":
            trip = self._record("fleetone.trip", payload.get("trip_id"), _("Trip"))
            inspection_type = payload.get("inspection_type")
            if inspection_type not in ("pretrip", "posttrip"):
                raise ValidationError(_("Inspection Type must be pretrip or posttrip."))
            lines = payload.get("lines") or []
            if not isinstance(lines, list) or not lines:
                raise ValidationError(_("At least one Trip Inspection line is required."))
            inspection = self._user_model("fleetone.trip.inspection").create({
                "trip_id": trip.id,
                "inspection_type": inspection_type,
                "inspection_datetime": payload.get("inspection_datetime") or fields.Datetime.now(),
                "odometer": float(payload.get("odometer") or 0.0),
                "hour_meter": float(payload.get("hour_meter") or 0.0),
                "comment": payload.get("comment") or payload.get("notes"),
            })
            self._apply_trip_inspection_lines(inspection, lines)
            inspection.write({"di_confirmed": bool(payload.get("confirmed"))})
            inspection.action_post()
            return inspection._name, inspection.id, inspection.display_name, {"state": inspection.state}

        if operation in ("trip_start", "trip_complete"):
            trip = self._record("fleetone.trip", payload.get("trip_id"), _("Trip"))
            inspection = False
            if payload.get("inspection_id"):
                inspection = self._record("fleetone.trip.inspection", payload.get("inspection_id"), _("Trip Inspection"))
                if inspection.trip_id != trip:
                    raise ValidationError(_("Trip Inspection must belong to the selected Trip."))
            if operation == "trip_start":
                trip._start_trip(
                    start_datetime=fields.Datetime.to_datetime(payload.get("start_datetime")) if payload.get("start_datetime") else fields.Datetime.now(),
                    odometer=float(payload.get("odometer") or 0.0),
                    hour_meter=float(payload.get("hour_meter") or 0.0),
                    inspection=inspection,
                    note=payload.get("note"),
                )
            else:
                trip._complete_trip(
                    end_datetime=fields.Datetime.to_datetime(payload.get("end_datetime")) if payload.get("end_datetime") else fields.Datetime.now(),
                    end_odometer=float(payload.get("end_odometer") or 0.0),
                    end_hour_meter=float(payload.get("end_hour_meter") or 0.0),
                    inspection=inspection,
                    notes=payload.get("notes"),
                )
            return trip._name, trip.id, trip.display_name, {"state": trip.state}

        if operation.startswith("workshop_"):
            assignment = self._record(
                "fleetone.workshop.assignment", payload.get("workshop_assignment_id"), _("Workshop Assignment")
            )
            if operation == "workshop_start":
                assignment.action_start()
            elif operation == "workshop_pause":
                assignment.action_pause()
            else:
                assignment.action_complete()
            return assignment._name, assignment.id, assignment.display_name, {"state": assignment.state}

        if operation == "meter_reading":
            vehicle = self._record("fleet.vehicle", payload.get("vehicle_id"), _("Unit"))
            if payload.get("value") is None:
                raise ValidationError(_("Meter value is required."))
            reading_date = fields.Datetime.to_datetime(payload.get("reading_date")) if payload.get("reading_date") else fields.Datetime.now()
            reading = self._user_model("fleetone.vehicle.meter").create_reading_from_source(
                vehicle,
                float(payload["value"]),
                reading_date=reading_date,
                source="api",
                reference="MOBILE:%s" % self.idempotency_key,
                post=bool(payload.get("post", False)),
            )
            return reading._name, reading.id, reading.display_name, {"state": reading.state}

        if operation == "fuel_draft":
            required = ("vehicle_id", "fuel_type_id", "uom_id", "quantity")
            missing = [key for key in required if payload.get(key) in (None, False, "")]
            if missing:
                raise ValidationError(_("Fuel Draft is missing: %s") % ", ".join(missing))

            vehicle = self._record("fleet.vehicle", payload["vehicle_id"], _("Unit"))
            source_kind = payload.get("source_kind") or "manual"
            if source_kind not in ("manual", "external_vendor"):
                raise ValidationError(_("Mobile Fuel Draft supports only manual or external_vendor source kinds."))
            if source_kind == "manual" and not payload.get("tank_id"):
                raise ValidationError(_("Managed-tank Mobile Fuel Draft requires a Fuel Tank."))
            if source_kind == "external_vendor" and not payload.get("vendor_id"):
                raise ValidationError(_("External-vendor Mobile Fuel Draft requires a Fuel Vendor."))

            allowed = {
                "fuel_type_id", "uom_id", "quantity", "transaction_date",
                "tank_id", "pump_id", "vendor_id", "cost_code_id",
                "external_unit_cost", "meter_id", "meter_reading_value", "notes",
            }
            vals = {
                key: payload[key]
                for key in allowed
                if key in payload and payload[key] not in (None, "")
            }

            # Mobile speaks in FleetOne Driver identity. Fuel owns an hr.employee
            # field, so the bridge resolves that relationship explicitly instead
            # of leaking the predecessor's storage detail into the client API.
            if payload.get("driver_id"):
                driver = self._record("fleetone.driver", payload["driver_id"], _("Driver"))
                if not driver.employee_id:
                    raise ValidationError(_("The selected FleetOne Driver is not linked to an HR Employee."))
                vals["driver_id"] = driver.employee_id.id

            vals.update({
                "company_id": self.company_id.id,
                "vehicle_id": vehicle.id,
                "source_kind": source_kind,
                "external_reference": "MOBILE:%s" % self.idempotency_key,
            })
            ticket = self._user_model("fleetone.fuel.ticket").create(vals)
            return ticket._name, ticket.id, ticket.display_name, {"state": ticket.state}

        if operation in ("alert_acknowledge", "alert_resolve"):
            alert = self._record("fleetone.alert.event", payload.get("alert_id"), _("Alert"))
            note = (payload.get("note") or "").strip()
            if not note:
                raise ValidationError(_("Alert note is required."))
            if operation == "alert_acknowledge":
                alert._acknowledge(note)
            else:
                alert._resolve(note)
            return alert._name, alert.id, alert.display_name, {"state": alert.state}

        raise ValidationError(_("Unsupported Mobile operation."))

    def action_process_now(self):
        require_mobile_supervisor(self.env)
        for item in self:
            item._process_one()
        return True

    def action_retry(self):
        require_mobile_supervisor(self.env)
        for item in self:
            if item.state != "dead_letter":
                raise UserError(_("Only Dead Letter items can be retried manually."))
            item.sudo().with_context(**internal_context()).write({
                "state": "retry", "next_retry_at": fields.Datetime.now(), "error_message": False,
            })
        return True

    def action_dead_letter(self):
        require_mobile_supervisor(self.env)
        for item in self.filtered(lambda record: record.state in ("queued", "retry")):
            item.sudo().with_context(**internal_context()).write({
                "state": "dead_letter", "processed_at": fields.Datetime.now(), "next_retry_at": False,
                "error_message": _("Moved to Dead Letter from FleetOne backend."),
            })
        return True

    def action_open_source(self):
        self.ensure_one()
        return source_action(self.source_model, self.source_res_id, _("Offline Sync Source"))

    def action_open_result(self):
        self.ensure_one()
        return source_action(self.result_model, self.result_res_id, _("Offline Sync Result"))

    @api.model
    def _cron_process_queue(self):
        now = fields.Datetime.now()
        items = self.sudo().search([
            ("state", "in", ("queued", "retry")),
            "|", ("next_retry_at", "=", False), ("next_retry_at", "<=", now),
        ], order="queued_at,id", limit=200)
        for item in items:
            item._process_one()
        return True


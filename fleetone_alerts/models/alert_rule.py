# -*- coding: utf-8 -*-
"""Explicit, whitelisted alert rules and source adapters.

There is deliberately no arbitrary model/domain/code evaluator. Every source adapter
is named, readable and owned by a completed predecessor addon.
"""

from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_alert_operation, require_alert_manager, require_alert_operator, require_alert_viewer


SOURCE_SELECTION = [
    ("tracker_history", "Tracker History / Billing Anomaly"),
    ("unit_license", "Unit License / Permit"),
    ("driver_license", "Driver License"),
    ("driver_certification", "Driver Certification"),
    ("document", "FleetOne Document"),
    ("pm_schedule", "Preventive Maintenance Schedule"),
    ("tickler", "Tickler / Follow-up"),
    ("fuel_ticket", "Fuel Ticket Anomaly"),
    ("fluid_ticket", "Fluid Ticket Exception"),
    ("meter_reading", "Meter Reading Exception"),
    ("repair_order", "Repair Order Staleness / Waiting"),
    ("recall_campaign", "Recall Campaign"),
    ("tire", "Tire Condition"),
    ("trip", "Trip Deadline"),
    ("driver_violation", "Traffic Violation"),
    ("contract", "Contract Expiry"),
    ("insurance_policy", "Insurance Policy Expiry"),
    ("insurance_claim", "Insurance Claim"),
    ("compliance_task", "Compliance Task"),
    ("compliance_finding", "Compliance Finding"),
    ("compliance_incident", "Compliance Incident"),
    ("compliance_certification", "Compliance Certificate Expiry"),
]

SEVERITY_RANK = {"info": 10, "warning": 20, "critical": 30}


SOURCE_MODEL_MAP = {
    "tracker_history": "fleetone.tracker.history",
    "unit_license": "fleetone.unit.license",
    "driver_license": "fleetone.driver.license",
    "driver_certification": "fleetone.driver.certification",
    "document": "fleetone.document",
    "pm_schedule": "fleetone.vehicle.pm.schedule",
    "tickler": "fleetone.vehicle.tickler",
    "fuel_ticket": "fleetone.fuel.ticket",
    "fluid_ticket": "fleetone.fluid.ticket",
    "meter_reading": "fleetone.vehicle.meter.line",
    "repair_order": "fleetone.repair.order",
    "recall_campaign": "fleetone.recall.campaign",
    "tire": "fleetone.tire",
    "trip": "fleetone.trip",
    "driver_violation": "fleetone.driver.violation",
    "contract": "fleetone.contract",
    "insurance_policy": "fleetone.insurance.policy",
    "insurance_claim": "fleetone.insurance.claim",
    "compliance_task": "fleetone.compliance.task",
    "compliance_finding": "fleetone.compliance.violation",
    "compliance_incident": "fleetone.compliance.incident",
    "compliance_certification": "fleetone.compliance.certification",
}


class FleetOneAlertRule(models.Model):
    _name = "fleetone.alert.rule"
    _description = "FleetOne Alert Rule"
    _order = "sequence, code, id"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, help="Company whose source records this rule evaluates.")
    source_type = fields.Selection(SOURCE_SELECTION, required=True, index=True)
    default_severity = fields.Selection([("info","Info"),("warning","Warning"),("critical","Critical")], required=True, default="warning")
    lead_days = fields.Integer(default=30, help="Generic expiry/due look-ahead. Source adapters may use owner-native attention fields instead.")
    stale_hours = fields.Integer(default=72, help="Used by stale Repair/Tracker style adapters.")
    cooldown_hours = fields.Integer(default=24, help="Minimum time between repeated deliveries for the same still-open event.")
    auto_resolve = fields.Boolean(default=True, help="Resolve an existing alert when its source no longer matches the rule condition.")
    channel_ids = fields.Many2many("fleetone.alert.channel", "fo_alert_rule_channel_rel", "rule_id", "channel_id", string="Channels")
    subscription_ids = fields.One2many("fleetone.alert.subscription", "rule_id", string="Subscriptions")
    responsible_user_id = fields.Many2one("res.users", ondelete="set null", domain="[('share','=',False)]", help="Fallback recipient/owner when the source adapter has no owner.")
    description = fields.Text()
    last_run_at = fields.Datetime(readonly=True, copy=False)
    last_run_state = fields.Selection([("never","Never"),("done","Done"),("error","Error")], default="never", readonly=True, copy=False)
    last_run_message = fields.Text(readonly=True, copy=False)
    run_count = fields.Integer(default=0, readonly=True, copy=False)
    event_ids = fields.One2many("fleetone.alert.event", "rule_id", string="Alert Events", readonly=True)
    execution_ids = fields.One2many("fleetone.alert.execution", "rule_id", string="Executions", readonly=True)
    event_count = fields.Integer(compute="_compute_counts")
    open_event_count = fields.Integer(compute="_compute_counts")
    execution_count = fields.Integer(compute="_compute_counts")

    _uniq_alert_rule_code_company = models.Constraint("UNIQUE(code, company_id)", "Alert Rule code must be unique inside its company scope.")

    @api.depends("source_type")
    def _compute_counts(self):
        Event=self.env["fleetone.alert.event"]
        Execution=self.env["fleetone.alert.execution"]
        for rule in self:
            d=[("rule_id","=",rule.id)]
            rule.event_count=Event.search_count(d)
            rule.open_event_count=Event.search_count(d+[("state","in",("open","acknowledged"))])
            rule.execution_count=Execution.search_count([("rule_id","=",rule.id)])

    @api.model_create_multi
    def create(self, vals_list):
        require_alert_manager(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            vals["code"]=(vals.get("code") or "").strip().upper()
            if vals.get("cooldown_hours") is None:
                vals["cooldown_hours"] = int(self.env["ir.config_parameter"].sudo().get_param("fleetone_alerts.default_cooldown_hours", 24))
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        vals=dict(vals)
        if not is_internal_alert_operation(self.env):
            require_alert_manager(self.env)
            if {"last_run_at","last_run_state","last_run_message","run_count"}.intersection(vals):
                raise AccessError(_("Rule execution evidence can only be updated by the rule engine."))
        if "code" in vals:
            vals["code"]=(vals.get("code") or "").strip().upper()
        return super().write(vals)

    def unlink(self):
        require_alert_manager(self.env)
        for rule in self:
            if rule.event_count or rule.execution_count:
                raise UserError(_("Rules with Alert history cannot be deleted. Archive them instead."))
        return super().unlink()


    @api.constrains("code", "company_id")
    def _check_code_scope(self):
        for record in self:
            scope = [("company_id", "=", record.company_id.id)] if record.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", record.id), ("code", "=", record.code)] + scope):
                raise ValidationError(_("Alert Rule code must be unique inside its company/shared scope."))

    @api.constrains("company_id", "responsible_user_id", "channel_ids")
    def _check_company_scope(self):
        """Keep recipients and channels inside the Rule company boundary."""
        for rule in self:
            if rule.responsible_user_id and rule.company_id not in rule.responsible_user_id.company_ids:
                raise ValidationError(
                    _("Responsible User must have access to the Alert Rule company.")
                )
            if any(
                channel.company_id and channel.company_id != rule.company_id
                for channel in rule.channel_ids
            ):
                raise ValidationError(
                    _("Alert Rule Channels must be shared or belong to the Rule company.")
                )

    @api.constrains("lead_days", "stale_hours", "cooldown_hours")
    def _check_nonnegative_parameters(self):
        for rule in self:
            if rule.lead_days < 0 or rule.stale_hours < 0 or rule.cooldown_hours < 0:
                raise ValidationError(_("Lead Days, Stale Hours and Cooldown Hours cannot be negative."))

    def action_run_now(self):
        require_alert_operator(self.env)
        for rule in self:
            rule._run_rule(manual=True)
        return True

    @api.model
    def _cron_evaluate_alert_rules(self):
        enabled=self.env["ir.config_parameter"].sudo().get_param("fleetone_alerts.auto_evaluate", "True")
        if str(enabled).lower() not in ("true","1","yes"):
            return True
        for rule in self.sudo().search([("active","=",True)], order="sequence,id"):
            rule._run_rule(manual=False)
        return True

    @api.model
    def _run_source_now(self, source_type, source_model, source_res_id):
        """Evaluate one source record only with rules from its own company.

        A manual body-form button must never become a cross-company shortcut.
        The source record is read with the operator's normal access first; the
        matching Rule then applies its own fixed adapter and backend guards.
        """
        require_alert_operator(self.env)

        if source_type not in SOURCE_MODEL_MAP:
            raise ValidationError(_("Unsupported Alert source type."))
        if source_model != SOURCE_MODEL_MAP[source_type]:
            raise ValidationError(
                _("The requested source model does not match the fixed Alert adapter.")
            )

        source_record = self.env[source_model].browse(source_res_id).exists()
        if not source_record:
            raise UserError(_("The source record no longer exists."))

        source_company = self._record_company_for_source(source_record)
        rules = self.search(
            [
                ("active", "=", True),
                ("source_type", "=", source_type),
                ("company_id", "=", source_company.id),
            ],
            order="sequence,id",
        )
        if not rules:
            raise UserError(
                _("No active Alert Rule is configured for this source type and company.")
            )

        created = []
        for rule in rules:
            event = rule._evaluate_single_source(source_model, source_res_id, notify=True)
            if event:
                created.append(event.id)

        if not created:
            raise UserError(_("The source record does not currently satisfy an Alert condition."))

        return {
            "type": "ir.actions.act_window",
            "name": _("Generated Alerts"),
            "res_model": "fleetone.alert.event",
            "view_mode": "list,form",
            "domain": [("id", "in", created)],
        }

    @api.model
    def _record_company_for_source(self, record):
        """Return the canonical company of a source record without sudo."""
        if "company_id" in record._fields and record.company_id:
            return record.company_id
        return self.env.company

    def _source_model_name(self):
        self.ensure_one()
        return SOURCE_MODEL_MAP[self.source_type]

    def _candidate_domain(self):
        self.ensure_one()
        company_part=[]
        model=self._source_model_name()
        Model=self.env[model]
        if self.company_id and "company_id" in Model._fields:
            company_part=[("company_id","=",self.company_id.id)]
        domains={
            "tracker_history":[("alerts_bridge_enabled","=",True),"|",("alert_candidate_state","!=","none"),("state","=","open")],
            "unit_license":[("active_alert","=",True)],
            "driver_license":[("active","=",True),("state","not in",("cancel","expired"))],
            "driver_certification":[("active","=",True),("state","not in",("cancel","expired"))],
            "document":[("needs_attention","=",True)],
            "pm_schedule":[("state","=","active")],
            "tickler":[("state","in",("draft","open"))],
            "fuel_ticket":[("state","not in",("voided","cancelled"))],
            "fluid_ticket":[("state","not in",("voided","cancelled"))],
            "meter_reading":[("state","!=","void")],
            "repair_order":[("state","not in",("closed","cancelled"))],
            "recall_campaign":[("state","not in",("closed","cancelled"))],
            "tire":[("active","=",True)],
            "trip":[("state","not in",("completed","cancelled"))],
            "driver_violation":[("state","not in",("paid","closed","cancelled"))],
            "contract":[("state","in",("active","on_hold","expired"))],
            "insurance_policy":[("state","in",("active","suspended","expired"))],
            "insurance_claim":[("state","not in",("rejected","closed"))],
            "compliance_task":[("state","not in",("compliant","waived","closed"))],
            "compliance_finding":[("state","not in",("closed","waived"))],
            "compliance_incident":[("state","!=","closed")],
            "compliance_certification":[("active","=",True),("state","in",("issued","suspended","expired"))],
        }
        return company_part + domains[self.source_type]

    def _candidate_limit(self):
        try:
            return max(1, min(int(self.env["ir.config_parameter"].sudo().get_param("fleetone_alerts.batch_size", 500)), 5000))
        except Exception:
            return 500

    def _run_rule(self, *, manual=False, notify=True):
        self.ensure_one()
        if not self.active:
            return False
        started=fields.Datetime.now()
        execution=self.env["fleetone.alert.execution"].sudo().with_context(**internal_context()).create({
            "name": self.env["ir.sequence"].next_by_code("fleetone.alert.execution") or "RUN",
            "company_id": self.company_id.id if self.company_id else self.env.company.id,
            "rule_id": self.id,
            "started_at": started,
            "state":"running",
        })
        counts={"candidate_count":0,"created_count":0,"updated_count":0,"resolved_count":0,"notification_count":0}
        try:
            Model=self.env[self._source_model_name()].sudo()
            candidates=Model.search(self._candidate_domain(), limit=self._candidate_limit())
            counts["candidate_count"]=len(candidates)
            matched_ids=set()
            for record in candidates:
                payload=self._evaluate_record(record)
                if not payload:
                    continue
                event, created=self._upsert_event(record,payload)
                matched_ids.add(record.id)
                counts["created_count" if created else "updated_count"] += 1
                counts["notification_count"] += self._deliver_event(event, force=created) if notify else 0
            if self.auto_resolve:
                counts["resolved_count"] += self._resolve_stale_events(matched_ids)
            execution.with_context(**internal_context()).write({**counts,"finished_at":fields.Datetime.now(),"state":"done"})
            self.with_context(**internal_context()).write({
                "last_run_at":fields.Datetime.now(),"last_run_state":"done","last_run_message":_("Processed %(c)s candidates; %(n)s notifications.", c=counts["candidate_count"], n=counts["notification_count"]),"run_count":self.run_count+1,
            })
        except Exception as exc:
            execution.with_context(**internal_context()).write({**counts,"finished_at":fields.Datetime.now(),"state":"error","error_message":str(exc)})
            self.with_context(**internal_context()).write({"last_run_at":fields.Datetime.now(),"last_run_state":"error","last_run_message":str(exc),"run_count":self.run_count+1})
            if manual:
                raise
        return execution

    def _evaluate_single_source(self, source_model, source_res_id, *, notify=False):
        self.ensure_one()
        if source_model != self._source_model_name():
            raise ValidationError(_("The requested source model does not match the Alert Rule adapter."))
        record = self.env[source_model].browse(source_res_id).exists()
        if not record:
            return False
        if self._record_company(record) != self.company_id:
            raise ValidationError(
                _("The source record and Alert Rule must belong to the same company.")
            )
        payload=self._evaluate_record(record)
        if not payload:
            return False
        event,_created=self._upsert_event(record,payload)
        if notify:
            self._deliver_event(event, force=True)
        return event

    def _record_company(self, record):
        company = record.company_id if "company_id" in record._fields else self.env.company
        return company or self.env.company

    def _record_ref(self, record):
        for field_name in ("name","code","certificate_number","policy_number","claim_number","tire_id","title"):
            if field_name in record._fields and record[field_name]:
                return str(record[field_name])
        return record.display_name

    def _record_vehicle(self, record):
        for field_name in ("vehicle_id","unit_id"):
            if field_name in record._fields and record[field_name] and record[field_name]._name == "fleet.vehicle":
                return record[field_name]
        if record._name == "fleetone.tracker.history" and record.tracker_unit_id:
            return record.tracker_unit_id.vehicle_id
        return self.env["fleet.vehicle"]

    def _record_driver(self, record):
        if "driver_id" in record._fields and record.driver_id and record.driver_id._name == "fleetone.driver":
            return record.driver_id
        return self.env["fleetone.driver"]

    def _record_partner(self, record):
        for field_name in ("partner_id", "current_partner_id", "insurer_id", "vendor_id"):
            if field_name in record._fields and record[field_name] and record[field_name]._name == "res.partner":
                return record[field_name]
        return self.env["res.partner"]

    def _record_location(self, record):
        for field_name in ("location_id", "current_location_id"):
            if field_name in record._fields and record[field_name] and record[field_name]._name == "fleetone.location":
                return record[field_name]
        if record._name == "fleetone.tracker.history" and record.location_id:
            return record.location_id
        return self.env["fleetone.location"]

    def _record_tracker(self, record):
        if record._name == "fleetone.tracker.history":
            return record.tracker_unit_id
        if "tracker_unit_id" in record._fields:
            return record.tracker_unit_id
        return self.env["fleetone.tracker.unit"]

    def _responsible_user(self, record):
        """Return a company-authorized operational owner when one is available.

        Cron runs may execute as a technical user. We therefore never fall back
        to ``env.user`` merely because no source owner is configured.
        """
        company = self._record_company(record)
        for field_name in (
            "responsible_user_id",
            "assigned_user_id",
            "owner_user_id",
            "owner_id",
            "responsible_id",
            "adjuster_user_id",
        ):
            if field_name not in record._fields:
                continue
            user = record[field_name]
            if user and user._name == "res.users" and company in user.company_ids:
                return user

        if self.responsible_user_id and company in self.responsible_user_id.company_ids:
            return self.responsible_user_id
        return self.env["res.users"]

    def _expiry_payload(self, record, label, compliance_field=None):
        today=fields.Date.context_today(self)
        expiry=record.expiry_date if "expiry_date" in record._fields else False
        status=record[compliance_field] if compliance_field and compliance_field in record._fields else False
        if status == "non_compliant":
            severity="critical"
        elif status == "warning":
            severity="warning"
        elif expiry:
            days=(expiry-today).days
            if days < 0: severity="critical"
            elif days <= self.lead_days: severity=self.default_severity
            else: return False
        else:
            return False
        return {"title":_("%(label)s attention", label=label),"severity":severity,"due_date":expiry,"message":_("%(label)s %(ref)s requires attention; expiry %(date)s.", label=label, ref=self._record_ref(record), date=expiry or _("not set"))}

    def _evaluate_record(self, record):
        self.ensure_one()
        t=self.source_type
        today=fields.Date.context_today(self)
        now=fields.Datetime.now()
        payload=False
        if t == "tracker_history":
            state = record.alert_candidate_state
            if state == "none" and record.state == "open" and record.start_datetime:
                start_at = fields.Datetime.to_datetime(record.start_datetime)
                open_hours = max((now - start_at).total_seconds() / 3600.0, 0.0)
                if open_hours < self.stale_hours:
                    return False
                state = "warning"
                note = _(
                    "Tracker History has remained open for %(hours).1f hours.",
                    hours=open_hours,
                )
            elif state == "none":
                return False
            else:
                note = record.alert_candidate_note or _("Tracker History requires review.")

            payload = {
                "title": _("Tracker anomaly: %s") % self._record_ref(record),
                "severity": state,
                "message": note,
            }
        elif t == "unit_license":
            if not record.active_alert: return False
            sev="critical" if record.overdue_severity == "critical" or record.status == "expired" else self.default_severity
            payload={"title":_("Unit License / Permit attention"),"severity":sev,"due_date":record.expiry_date,"message":record.alert_message or _("Unit License / Permit requires renewal or compliance attention.")}
        elif t == "driver_license":
            payload=self._expiry_payload(record, _("Driver License"), "compliance_status")
        elif t == "driver_certification":
            payload=self._expiry_payload(record, _("Driver Certification"), "compliance_status")
        elif t == "document":
            if not record.needs_attention: return False
            sev="critical" if record.compliance_state == "non_compliant" else self.default_severity
            payload={"title":_("Document attention: %s") % self._record_ref(record),"severity":sev,"message":_("Document compliance state is %s.") % (record.compliance_state or _("attention"))}
        elif t == "pm_schedule":
            status=record.service_attention if getattr(record, "service_policy_enabled", False) else record.due_status
            if status not in ("upcoming","due_soon","due","overdue") and record.data_quality_state != "attention": return False
            sev="critical" if status == "overdue" else ("warning" if status == "due" else self.default_severity)
            payload={"title":_("PM %(status)s: %(ref)s",status=status or _("attention"),ref=self._record_ref(record)),"severity":sev,"due_date":record.next_due_date,"message":record.data_quality_note or _("Preventive Maintenance schedule requires attention.")}
            if getattr(record, 'service_policy_enabled', False):
                meter = record._find_current_meter('odometer')
                distance_uom = record._service_distance_uom()
                payload['title'] = '%s — %s %s' % (record.vehicle_id.display_name,
                    record.service_medium or record.repair_code, 'DATA QUALITY REVIEW' if status in ('normal', 'not_due') and record.data_quality_state == 'attention' else status.upper().replace('_', ' '))
                payload['message'] = (
                    'Current: %s %s; Due: %s %s; Remaining: %s %s. '
                    'Hours current/due: %s / %s. Date due: %s. '
                    'Last service: %s. Product: %s. Expected quantity: %s %s.' % (
                    record.current_miles, distance_uom, record.next_due_miles, distance_uom,
                    record.next_due_miles - record.current_miles, distance_uom,
                    record.current_hours, record.next_due_hours, record.next_due_date or '-',
                    record.last_service_date or '-', record.service_product_id.display_name,
                    record.expected_service_quantity, record.service_uom_id.display_name))
                if 'fleetone.repair.service.record' in record.env.registry.models:
                    last = record.env['fleetone.repair.service.record'].search([
                        ('pm_schedule_id', '=', record.id), ('company_id', '=', record.company_id.id)],
                        order='service_datetime desc, revision desc, id desc', limit=1)
                    if last:
                        payload['message'] += ' Last applied product: %s. Last quantity: %s %s. Last job cost: %s %s. Source: %s.' % (
                            last.product_name, last.actual_quantity, last.uom_id.display_name, last.total_cost,
                            last.currency_id.name, last.reference)
                if record.data_quality_note:
                    payload['message'] += ' Data quality: ' + record.data_quality_note

        elif t == "tickler":
            status=record.status
            if status not in ("warning","due","overdue","escalated"): return False
            sev="critical" if status in ("overdue","escalated") else self.default_severity
            payload={"title":_("Tickler %(status)s: %(ref)s",status=status,ref=self._record_ref(record)),"severity":sev,"due_date":record.due_date,"message":record.description or _("Tickler requires follow-up.")}
        elif t == "fuel_ticket":
            if not record.anomaly and record.validation_state not in ("warning","error"): return False
            sev="critical" if record.validation_state == "error" else self.default_severity
            payload={"title":_("Fuel anomaly: %s") % self._record_ref(record),"severity":sev,"message":record.validation_note or _("Fuel usage or validation anomaly detected.")}
        elif t == "fluid_ticket":
            if record.validation_state not in ("warning","error"): return False
            sev="critical" if record.validation_state == "error" else self.default_severity
            payload={"title":_("Fluid exception: %s") % self._record_ref(record),"severity":sev,"message":record.validation_note or _("Fluid transaction validation requires attention.")}
        elif t == "meter_reading":
            if record.validation_state not in ("warning","error"): return False
            sev="critical" if record.validation_state == "error" else self.default_severity
            payload={"title":_("Meter exception: %s") % self._record_ref(record),"severity":sev,"message":record.validation_note or _("Meter reading validation requires attention.")}
        elif t == "repair_order":
            waiting=record.state in ("waiting_parts","waiting_vendor")
            opened=record.open_date if "open_date" in record._fields else record.create_date
            stale=bool(opened and (now-opened).total_seconds() >= self.stale_hours*3600)
            if not waiting and not stale: return False
            sev="critical" if stale and self.stale_hours and (now-opened).total_seconds() >= self.stale_hours*7200 else self.default_severity
            payload={"title":_("Repair Order requires attention: %s") % self._record_ref(record),"severity":sev,"message":_("Repair Order is %(state)s and has been open for %(hours).1f hours.",state=record.state,hours=(now-opened).total_seconds()/3600 if opened else 0.0)}
        elif t == "recall_campaign":
            if not record.is_overdue and not record.overdue_unit_count: return False
            payload={"title":_("Recall follow-up: %s") % self._record_ref(record),"severity":"critical" if record.is_overdue else self.default_severity,"due_date":record.target_date,"message":_("Recall campaign has %s overdue Unit(s).") % record.overdue_unit_count}
        elif t == "tire":
            if record.condition_state not in ("warning","replace"): return False
            payload={"title":_("Tire condition: %s") % self._record_ref(record),"severity":"critical" if record.condition_state == "replace" else self.default_severity,"message":_("Tire condition is %s; estimated remaining life %.1f%%.") % (record.condition_state, record.estimated_remaining_life_percent)}
        elif t == "trip":
            if not record.is_overdue: return False
            payload={"title":_("Trip overdue: %s") % self._record_ref(record),"severity":self.default_severity,"message":_("Trip is past its planned completion window.")}
        elif t == "driver_violation":
            overdue=record.is_fine_overdue
            if not overdue and record.severity not in ("high","critical","major","severe"): return False
            payload={"title":_("Traffic violation attention: %s") % self._record_ref(record),"severity":"critical" if overdue else self.default_severity,"due_date":record.fine_due_date,"message":_("Traffic violation requires follow-up; current severity is %s.") % (record.severity or _("attention"))}
        elif t == "contract":
            if not record.date_end: return False
            days=(record.date_end-today).days
            if days > self.lead_days: return False
            payload={"title":_("Contract expiry: %s") % self._record_ref(record),"severity":"critical" if days < 0 else self.default_severity,"due_date":record.date_end,"message":_("Contract expires in %(days)s day(s).",days=days)}
        elif t == "insurance_policy":
            if not record.date_end: return False
            days=(record.date_end-today).days
            if days > self.lead_days and not record.open_claim_count: return False
            sev="critical" if days < 0 else self.default_severity
            payload={"title":_("Insurance Policy attention: %s") % self._record_ref(record),"severity":sev,"due_date":record.date_end,"message":_("Policy has %(claims)s open claim(s) and %(days)s day(s) to expiry.",claims=record.open_claim_count,days=days)}
        elif t == "insurance_claim":
            if record.state in ("draft","rejected","closed"): return False
            critical=record.severity in ("major", "total_loss") or record.outstanding_amount > 0
            if not critical and record.state not in ("submitted","survey","approved"): return False
            payload={"title":_("Insurance Claim attention: %s") % self._record_ref(record),"severity":"critical" if record.severity in ("major", "total_loss") else self.default_severity,"message":_("Claim is %(state)s with outstanding amount %(amount).2f.",state=record.state,amount=record.outstanding_amount)}
        elif t == "compliance_task":
            if record.attention_state not in ("due_soon","overdue","failed"): return False
            payload={"title":_("Compliance Task %(state)s: %(ref)s",state=record.attention_state,ref=self._record_ref(record)),"severity":"critical" if record.attention_state in ("overdue","failed") else self.default_severity,"due_date":record.due_date,"message":record.evidence_summary or _("Compliance Task requires attention.")}
        elif t == "compliance_finding":
            if not record.is_overdue and record.severity != "critical": return False
            payload={"title":_("Compliance Finding: %s") % self._record_ref(record),"severity":"critical" if record.severity == "critical" or record.is_overdue else self.default_severity,"due_date":record.due_date,"message":record.description or _("Open compliance finding requires corrective action.")}
        elif t == "compliance_incident":
            if record.severity != "critical" and record.state not in ("reported","investigating"): return False
            payload={"title":_("Compliance Incident: %s") % self._record_ref(record),"severity":"critical" if record.severity == "critical" else self.default_severity,"message":record.description or _("Compliance Incident requires investigation.")}
        elif t == "compliance_certification":
            if not record.date_end:
                return False
            days = (record.date_end - today).days
            if record.state != "expired" and days > self.lead_days:
                return False
            severity = "critical" if record.state == "expired" or days < 0 else self.default_severity
            payload = {
                "title": _("Compliance Certificate expiry: %s") % self._record_ref(record),
                "severity": severity,
                "due_date": record.date_end,
                "message": _(
                    "Compliance Certificate is %(state)s with %(days)s day(s) to expiry.",
                    state=record.state,
                    days=days,
                ),
            }
        if not payload:
            return False
        payload.setdefault("severity", self.default_severity)
        payload.setdefault("due_date", False)
        payload.setdefault("message", _("FleetOne source record requires attention."))
        return payload

    def _upsert_event(self, record, payload):
        self.ensure_one()
        Event=self.env["fleetone.alert.event"].sudo()
        company=self._record_company(record)
        dedupe=f"{self.id}:{record._name}:{record.id}"
        event=Event.search([("company_id","=",company.id),("dedupe_key","=",dedupe)],limit=1)
        now=fields.Datetime.now()
        vehicle = self._record_vehicle(record)
        driver = self._record_driver(record)
        tracker = self._record_tracker(record)
        partner = self._record_partner(record)
        location = self._record_location(record)
        responsible = self._responsible_user(record)
        vals = {
            "title": payload["title"],
            "severity": payload["severity"],
            "due_date": payload.get("due_date"),
            "message": payload["message"],
            "details": payload.get("details"),
            "source_reference": self._record_ref(record),
            "vehicle_id": vehicle.id if vehicle else False,
            "driver_id": driver.id if driver else False,
            "tracker_unit_id": tracker.id if tracker else False,
            "partner_id": partner.id if partner else False,
            "location_id": location.id if location else False,
            "responsible_user_id": responsible.id if responsible else False,
            "owner_user_id": responsible.id if responsible else False,
            "last_detected_at": now,
        }
        if event:
            vals["occurrence_count"]=event.occurrence_count+1
            if event.state in ("resolved","dismissed"):
                vals.update({"state":"open","resolved_by_id":False,"resolved_at":False,"resolution_note":False,"dismissed_by_id":False,"dismissed_at":False,"dismissal_note":False})
            event.with_context(**internal_context()).write(vals)
            return event,False
        vals.update({"company_id":company.id,"rule_id":self.id,"source_model":record._name,"source_res_id":record.id,"dedupe_key":dedupe,"detected_at":now,"first_detected_at":now})
        event=Event.with_context(**internal_context()).create(vals)
        return event,True

    def _resolve_stale_events(self, matched_ids):
        self.ensure_one()
        count=0
        model=self._source_model_name()
        events=self.env["fleetone.alert.event"].sudo().search([("rule_id","=",self.id),("state","in",("open","acknowledged"))])
        for event in events:
            if event.source_model != model:
                continue
            if event.source_res_id in matched_ids:
                continue
            record=self.env[model].sudo().browse(event.source_res_id).exists()
            still_matches=bool(record and self._evaluate_record(record))
            if not still_matches:
                event.with_context(**internal_context())._resolve(_("Automatically resolved because the source no longer matches the Alert Rule."), automatic=True)
                count += 1
        return count

    def _subscription_users(self, event, channel=None):
        self.ensure_one()
        severity_rank=SEVERITY_RANK[event.severity]
        users=self.env["res.users"]
        for sub in self.subscription_ids.filtered(lambda s: s.active and s.company_id == event.company_id):
            if SEVERITY_RANK[sub.minimum_severity] > severity_rank: continue
            if sub.vehicle_id and sub.vehicle_id != event.vehicle_id: continue
            if sub.driver_id and sub.driver_id != event.driver_id: continue
            if channel and sub.channel_ids and channel not in sub.channel_ids: continue
            users |= sub.user_id
        if event.responsible_user_id:
            users |= event.responsible_user_id
        return users

    def _deliver_event(self, event, *, force=False):
        self.ensure_one(); event.ensure_one()
        now=fields.Datetime.now()
        if not force and event.next_notify_at and event.next_notify_at > now:
            return 0
        channels=self.channel_ids.filtered(lambda c: c.active and (not c.company_id or c.company_id == event.company_id))
        if not channels:
            return 0
        sent=0
        Delivery=self.env["fleetone.alert.delivery"].sudo()
        for channel in channels:
            users=self._subscription_users(event, channel=channel)
            if channel.channel_type == "in_app":
                Delivery.with_context(**internal_context()).create({"event_id":event.id,"channel_id":channel.id,"state":"sent","sent_at":now,"message":_("Alert is available in FleetOne Alerts.")})
                sent+=1
                continue
            targets=users or event.responsible_user_id
            for user in targets:
                vals={"event_id":event.id,"channel_id":channel.id,"user_id":user.id,"recipient":user.email or user.display_name,"sent_at":now}
                try:
                    if channel.channel_type == "activity":
                        model_id=self.env["ir.model"]._get_id(event._name)
                        existing=self.env["mail.activity"].sudo().search([("res_model_id","=",model_id),("res_id","=",event.id),("activity_type_id","=",channel.activity_type_id.id),("user_id","=",user.id)],limit=1)
                        activity=existing
                        if not existing:
                            event.sudo().activity_schedule(activity_type_id=channel.activity_type_id.id,user_id=user.id,summary=event.title,note=event.message)
                            activity=self.env["mail.activity"].sudo().search([("res_model_id","=",model_id),("res_id","=",event.id),("activity_type_id","=",channel.activity_type_id.id),("user_id","=",user.id)],order="id desc",limit=1)
                        vals.update({"state":"sent","activity_id":activity.id if activity else False,"message":_("Review activity scheduled.")})
                    elif channel.channel_type == "email":
                        if not user.email:
                            vals.update({"state":"skipped","message":_("User has no email address.")})
                        else:
                            mail_id=channel.mail_template_id.sudo().send_mail(event.id, force_send=False, email_values={"email_to":user.email})
                            vals.update({"state":"sent","mail_id":mail_id,"message":_("Email queued for delivery.")})
                    Delivery.with_context(**internal_context()).create(vals)
                    if vals.get("state") == "sent": sent += 1
                except Exception as exc:
                    vals.update({"state":"error","message":str(exc)})
                    Delivery.with_context(**internal_context()).create(vals)
        event.with_context(**internal_context()).write({"last_notified_at":now,"next_notify_at":now+timedelta(hours=self.cooldown_hours) if self.cooldown_hours else False})
        return sent

    def action_view_events(self):
        self.ensure_one(); require_alert_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Rule Alerts"),"res_model":"fleetone.alert.event","view_mode":"list,form,kanban,calendar,pivot,graph","domain":[("rule_id","=",self.id)]}

    def action_view_executions(self):
        self.ensure_one(); require_alert_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Rule Executions"),"res_model":"fleetone.alert.execution","view_mode":"list,form,pivot,graph","domain":[("rule_id","=",self.id)]}

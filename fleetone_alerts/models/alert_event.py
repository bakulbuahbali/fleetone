# -*- coding: utf-8 -*-
"""Central alert event with protected lifecycle and source ownership boundaries."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_alert_operation,
    require_alert_manager,
    require_alert_operator,
    require_alert_viewer,
    source_action,
)


class FleetOneAlertEvent(models.Model):
    _name = "fleetone.alert.event"
    _description = "FleetOne Alert Event"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "severity_rank desc, detected_at desc, id desc"
    _rec_name = "name"

    name = fields.Char(string="Alert No.", required=True, default="New", readonly=True, copy=False, index=True, tracking=True)
    title = fields.Char(required=True, tracking=True, index=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    rule_id = fields.Many2one("fleetone.alert.rule", required=True, ondelete="restrict", index=True, tracking=True)
    source_type = fields.Selection(related="rule_id.source_type", store=True, readonly=True, index=True)
    source_model = fields.Char(required=True, readonly=True, copy=False, index=True)
    source_res_id = fields.Integer(required=True, readonly=True, copy=False, index=True)
    source_reference = fields.Char(readonly=True, copy=False, index=True)
    dedupe_key = fields.Char(required=True, readonly=True, copy=False, index=True)

    severity = fields.Selection(
        [("info", "Info"), ("warning", "Warning"), ("critical", "Critical")],
        required=True,
        default="warning",
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    state = fields.Selection(
        [("open", "Open"), ("acknowledged", "Acknowledged"), ("resolved", "Resolved"), ("dismissed", "Dismissed")],
        required=True,
        default="open",
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    detected_at = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, copy=False, index=True)
    first_detected_at = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, copy=False)
    last_detected_at = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, copy=False, index=True)
    due_date = fields.Date(readonly=True, copy=False, index=True)
    responsible_user_id = fields.Many2one("res.users", ondelete="set null", tracking=True, index=True, domain="[('share','=',False)]", string='Alert Event Owner')
    owner_user_id = fields.Many2one("res.users", ondelete="set null", tracking=True, index=True, domain="[('share','=',False)]")
    message = fields.Text(required=True, readonly=True, copy=False)
    details = fields.Text(readonly=True, copy=False)

    vehicle_id = fields.Many2one("fleet.vehicle", ondelete="set null", readonly=True, copy=False, index=True)
    driver_id = fields.Many2one("fleetone.driver", ondelete="set null", readonly=True, copy=False, index=True)
    tracker_unit_id = fields.Many2one("fleetone.tracker.unit", ondelete="set null", readonly=True, copy=False, index=True)
    partner_id = fields.Many2one("res.partner", ondelete="set null", readonly=True, copy=False, index=True)
    location_id = fields.Many2one("fleetone.location", ondelete="set null", readonly=True, copy=False, index=True)

    occurrence_count = fields.Integer(default=1, readonly=True, copy=False)
    notification_count = fields.Integer(compute="_compute_delivery_stats")
    delivery_ids = fields.One2many("fleetone.alert.delivery", "event_id", string="Delivery Evidence", readonly=True, copy=False)
    next_notify_at = fields.Datetime(readonly=True, copy=False, index=True)
    last_notified_at = fields.Datetime(readonly=True, copy=False, index=True)

    acknowledged_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    acknowledged_at = fields.Datetime(readonly=True, copy=False)
    acknowledgement_note = fields.Text(readonly=True, copy=False)
    resolved_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    resolved_at = fields.Datetime(readonly=True, copy=False)
    resolution_note = fields.Text(readonly=True, copy=False)
    dismissed_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    dismissed_at = fields.Datetime(readonly=True, copy=False)
    dismissal_note = fields.Text(readonly=True, copy=False)

    severity_rank = fields.Integer(compute="_compute_severity_rank", store=True, index=True)
    age_hours = fields.Float(compute="_compute_live_metrics")
    is_overdue = fields.Boolean(compute="_compute_live_metrics")
    attention_rank = fields.Integer(compute="_compute_live_metrics", store=False)

    _uniq_alert_event_dedupe_company = models.Constraint(
        "UNIQUE(company_id, dedupe_key)",
        "Only one alert event may exist for the same rule/source/company dedupe key.",
    )


    @api.depends("severity")
    def _compute_severity_rank(self):
        rank = {"info": 10, "warning": 20, "critical": 30}
        for event in self:
            event.severity_rank = rank.get(event.severity, 0)

    @api.depends("delivery_ids")
    def _compute_delivery_stats(self):
        for event in self:
            event.notification_count = len(event.delivery_ids.filtered(lambda d: d.state == "sent"))

    @api.depends("first_detected_at", "due_date", "state", "severity")
    def _compute_live_metrics(self):
        now = fields.Datetime.now()
        today = fields.Date.context_today(self)
        rank = {"info": 10, "warning": 20, "critical": 30}
        for event in self:
            event.age_hours = max((now - event.first_detected_at).total_seconds() / 3600.0, 0.0) if event.first_detected_at else 0.0
            event.is_overdue = bool(event.state in ("open", "acknowledged") and event.due_date and event.due_date < today)
            event.attention_rank = rank.get(event.severity, 0) + (10 if event.is_overdue else 0)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_alert_operation(self.env):
            raise AccessError(_("Alert Events are created only by the controlled rule engine."))
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.alert.event") or "New"
            vals.setdefault("state", "open")
            vals.setdefault("first_detected_at", fields.Datetime.now())
            vals.setdefault("last_detected_at", fields.Datetime.now())
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        vals=dict(vals)
        internal=is_internal_alert_operation(self.env)
        if internal:
            return super().write(vals)
        require_alert_operator(self.env)
        protected={
            "name", "company_id", "rule_id", "source_model", "source_res_id", "source_reference", "dedupe_key",
            "severity", "state", "detected_at", "first_detected_at", "last_detected_at", "due_date",
            "message", "details", "vehicle_id", "driver_id", "tracker_unit_id", "partner_id", "location_id",
            "occurrence_count", "next_notify_at", "last_notified_at", "acknowledged_by_id", "acknowledged_at",
            "acknowledgement_note", "resolved_by_id", "resolved_at", "resolution_note", "dismissed_by_id",
            "dismissed_at", "dismissal_note",
        }
        if protected.intersection(vals):
            raise AccessError(_("Alert lifecycle and source evidence fields can only be changed through governed actions."))
        allowed={"responsible_user_id", "owner_user_id"}
        if set(vals) - allowed:
            raise AccessError(_("Only Alert ownership fields may be edited directly."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Alert Events are retained as operational evidence."))

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    @api.constrains(
        "company_id",
        "rule_id",
        "vehicle_id",
        "driver_id",
        "tracker_unit_id",
        "partner_id",
        "location_id",
        "responsible_user_id",
        "owner_user_id",
    )
    def _check_company_scope(self):
        """Enforce company integrity even for internally generated events."""
        for event in self:
            if event.rule_id and event.rule_id.company_id != event.company_id:
                raise ValidationError(
                    _("Alert Rule and Alert Event must belong to the same company.")
                )

            for related, label in (
                (event.vehicle_id, _("Unit")),
                (event.driver_id, _("Driver")),
                (event.tracker_unit_id, _("Tracker Unit")),
                (event.partner_id, _("Partner")),
                (event.location_id, _("Location")),
            ):
                if (
                    related
                    and "company_id" in related._fields
                    and related.company_id
                    and related.company_id != event.company_id
                ):
                    raise ValidationError(
                        _("%(label)s must belong to the Alert company.", label=label)
                    )

            for user, label in (
                (event.responsible_user_id, _("Responsible User")),
                (event.owner_user_id, _("Owner User")),
            ):
                if user and event.company_id not in user.company_ids:
                    raise ValidationError(
                        _("%(label)s must have access to the Alert company.", label=label)
                    )

    def action_open_acknowledge_wizard(self):
        self.ensure_one(); require_alert_operator(self.env)
        if self.state != "open":
            raise UserError(_("Only Open alerts can be acknowledged."))
        return {"type":"ir.actions.act_window","name":_("Acknowledge Alert"),"res_model":"fleetone.alert.acknowledge.wizard","view_mode":"form","target":"new","context":{"default_event_id":self.id}}

    def action_open_resolve_wizard(self):
        self.ensure_one(); require_alert_operator(self.env)
        if self.state not in ("open", "acknowledged"):
            raise UserError(_("Only Open or Acknowledged alerts can be resolved."))
        return {"type":"ir.actions.act_window","name":_("Resolve Alert"),"res_model":"fleetone.alert.resolve.wizard","view_mode":"form","target":"new","context":{"default_event_id":self.id,"default_resolution_mode":"resolve"}}

    def action_open_dismiss_wizard(self):
        self.ensure_one(); require_alert_manager(self.env)
        if self.state not in ("open", "acknowledged"):
            raise UserError(_("Only Open or Acknowledged alerts can be dismissed."))
        return {"type":"ir.actions.act_window","name":_("Dismiss Alert"),"res_model":"fleetone.alert.resolve.wizard","view_mode":"form","target":"new","context":{"default_event_id":self.id,"default_resolution_mode":"dismiss"}}

    def _acknowledge(self, note):
        self.ensure_one(); require_alert_operator(self.env)
        if self.state != "open":
            raise UserError(_("Only Open alerts can be acknowledged."))
        if not (note or "").strip():
            raise ValidationError(_("Acknowledgement Note is required."))
        self._internal_write({"state":"acknowledged","acknowledged_by_id":self.env.user.id,"acknowledged_at":fields.Datetime.now(),"acknowledgement_note":note.strip()})
        self.message_post(body=_("Alert acknowledged: %s") % note.strip())
        return True

    def _resolve(self, note, *, automatic=False):
        self.ensure_one()
        if not automatic:
            require_alert_operator(self.env)
        if self.state not in ("open", "acknowledged"):
            return True
        note=(note or "").strip()
        if not note:
            raise ValidationError(_("Resolution Note is required."))
        self._internal_write({"state":"resolved","resolved_by_id":self.env.user.id,"resolved_at":fields.Datetime.now(),"resolution_note":note})
        if not automatic:
            self.message_post(body=_("Alert resolved: %s") % note)
        return True

    def _dismiss(self, note):
        self.ensure_one(); require_alert_manager(self.env)
        if self.state not in ("open", "acknowledged"):
            raise UserError(_("Only Open or Acknowledged alerts can be dismissed."))
        note=(note or "").strip()
        if not note:
            raise ValidationError(_("Dismissal reason is required."))
        self._internal_write({"state":"dismissed","dismissed_by_id":self.env.user.id,"dismissed_at":fields.Datetime.now(),"dismissal_note":note})
        self.message_post(body=_("Alert dismissed: %s") % note)
        return True

    def action_reopen(self):
        require_alert_manager(self.env)
        for event in self:
            if event.state not in ("resolved", "dismissed"):
                raise UserError(_("Only Resolved or Dismissed alerts can be reopened."))
            event._internal_write({
                "state":"open", "resolved_by_id":False, "resolved_at":False, "resolution_note":False,
                "dismissed_by_id":False, "dismissed_at":False, "dismissal_note":False,
            })
            event.message_post(body=_("Alert reopened by %s.") % self.env.user.display_name)
        return True

    def action_open_source(self):
        self.ensure_one(); require_alert_viewer(self.env)
        return source_action(self.source_model, self.source_res_id, _("Alert Source"))

    def action_open_rule(self):
        self.ensure_one(); require_alert_viewer(self.env)
        return source_action("fleetone.alert.rule", self.rule_id.id, _("Alert Rule"))

    def action_view_deliveries(self):
        self.ensure_one(); require_alert_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Alert Deliveries"),"res_model":"fleetone.alert.delivery","view_mode":"list,form","domain":[("event_id","=",self.id)]}

    def action_notify_now(self):
        require_alert_operator(self.env)
        total=0
        for event in self:
            total += event.rule_id._deliver_event(event, force=True)
        return True

    def action_print_alert(self):
        self.ensure_one(); require_alert_viewer(self.env)
        return self.env.ref("fleetone_alerts.action_report_alert_event").report_action(self)


# -*- coding: utf-8 -*-
"""Unit Tickler transaction and lifecycle.

A Tickler is non-essential maintenance that should be remembered for a future
service visit.  This model owns the finding; the later Repair owner consumes a
one-way payload instead of being a forward dependency here.
"""

from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.fields import Domain

from .common import (
    _TICKLER_INTERNAL_TOKEN,
    _TICKLER_OWNER_TOKEN,
    require_tickler_manager,
    require_tickler_user,
    require_tickler_viewer,
)


class FleetOneVehicleTickler(models.Model):
    _name = "fleetone.vehicle.tickler"
    _description = "FleetOne Unit Tickler"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "due_date asc, priority desc, code desc"

    code = fields.Char(
        string="Tickler No.",
        required=True,
        default="New",
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
    )
    _code_company_unique = models.Constraint(
        "UNIQUE (code, company_id)",
        "Tickler number must be unique per company.",
    )

    name = fields.Char(string="Finding / Work Needed", required=True, tracking=True, index=True)
    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        check_company=True,
    )
    repair_code_id = fields.Many2one(
        "fleetone.pm.repair.code",
        string="Repair Code",
        required=True,
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True)]",
        help="FleetWise Repair Code for the maintenance work that will eventually be performed.",
    )
    category_id = fields.Many2one(
        "fleetone.vehicle.tickler.category",
        compute="_compute_category_from_template",
        store=True,
        readonly=False,
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True)]",
    )
    template_id = fields.Many2one(
        "fleetone.vehicle.tickler.template",
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True)]",
    )

    tickler_type = fields.Selection(
        [
            ("manual", "Manual Finding"),
            ("pretrip", "Pre-Trip Finding"),
            ("inspection", "Inspection Finding"),
            ("maintenance", "Maintenance Follow-up"),
            ("other", "Other"),
        ],
        required=True,
        default="manual",
        tracking=True,
        index=True,
    )
    severity = fields.Selection(
        [("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical")],
        required=True,
        default="medium",
        tracking=True,
        index=True,
    )
    priority = fields.Selection(
        [("0", "Normal"), ("1", "Low"), ("2", "High"), ("3", "Very High")],
        string="Priority",
        default="1",
        required=True,
        tracking=True,
        index=True,
    )

    description = fields.Text(tracking=True)
    notes = fields.Html(sanitize=True)
    owner_id = fields.Many2one(
        "res.users",
        string="Reported / Owned By",
        default=lambda self: self.env.user,
        tracking=True,
        ondelete="restrict",
    )
    responsible_id = fields.Many2one(
        "res.users",
        string="Responsible",
        default=lambda self: self.env.user,
        tracking=True,
        ondelete="restrict",
    )

    due_date = fields.Date(tracking=True, index=True)
    lead_days = fields.Integer(string="Warning Lead Days", default=0, tracking=True)
    escalation_days = fields.Integer(string="Escalate After Days", default=0, tracking=True)
    start_warn_date = fields.Date(compute="_compute_warn_dates", store=True, index=True)
    escalation_date = fields.Date(compute="_compute_warn_dates", store=True, index=True)
    days_to_due = fields.Integer(compute="_compute_days_to_due")

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("open", "Open"),
            ("done", "Resolved"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        default="draft",
        tracking=True,
        index=True,
        copy=False,
    )
    done = fields.Boolean(default=False, copy=False, tracking=True)
    done_date = fields.Datetime(copy=False, readonly=True, tracking=True)
    status = fields.Selection(
        [
            ("draft", "Draft"),
            ("open", "Open"),
            ("warning", "Warning"),
            ("due", "Due"),
            ("overdue", "Overdue"),
            ("escalated", "Escalated"),
            ("done", "Resolved"),
            ("cancelled", "Cancelled"),
        ],
        compute="_compute_status",
        search="_search_status",
        string="Operational Status",
    )

    ref_model = fields.Char(string="Source Model", index=True, copy=False)
    ref_res_id = fields.Integer(string="Source Record ID", index=True, copy=False)
    event_ids = fields.One2many("fleetone.tickler.event", "tickler_id", string="History", readonly=True)
    event_count = fields.Integer(compute="_compute_event_count")

    @api.depends("template_id", "template_id.category_id")
    def _compute_category_from_template(self):
        for record in self:
            if record.template_id:
                record.category_id = record.template_id.category_id

    @api.depends("due_date", "lead_days", "escalation_days")
    def _compute_warn_dates(self):
        for record in self:
            record.start_warn_date = (
                record.due_date - timedelta(days=record.lead_days)
                if record.due_date
                else False
            )
            record.escalation_date = (
                record.due_date + timedelta(days=record.escalation_days)
                if record.due_date and record.escalation_days
                else False
            )

    @api.depends("due_date")
    def _compute_days_to_due(self):
        today = fields.Date.context_today(self)
        for record in self:
            record.days_to_due = (record.due_date - today).days if record.due_date else 0

    @api.depends("state", "due_date", "start_warn_date", "escalation_date")
    def _compute_status(self):
        today = fields.Date.context_today(self)
        for record in self:
            if record.state == "done":
                record.status = "done"
            elif record.state == "cancelled":
                record.status = "cancelled"
            elif record.state == "draft":
                record.status = "draft"
            elif not record.due_date:
                record.status = "open"
            elif record.escalation_date and today >= record.escalation_date:
                record.status = "escalated"
            elif today > record.due_date:
                record.status = "overdue"
            elif today == record.due_date:
                record.status = "due"
            elif record.start_warn_date and today >= record.start_warn_date:
                record.status = "warning"
            else:
                record.status = "open"

    @api.model
    def _domain_for_status(self, operator, value):
        if operator not in ("=", "!=", "in", "not in"):
            raise UserError(_("Operational Status supports =, !=, in and not in searches."))
        values = value if operator in ("in", "not in") else [value]
        today = fields.Date.context_today(self)
        by_value = {
            "draft": [("state", "=", "draft")],
            "done": [("state", "=", "done")],
            "cancelled": [("state", "=", "cancelled")],
            "open": [
                ("state", "=", "open"),
                "|",
                ("due_date", "=", False),
                "&",
                ("due_date", ">", today),
                "|",
                ("start_warn_date", "=", False),
                ("start_warn_date", ">", today),
            ],
            "warning": [
                ("state", "=", "open"),
                ("due_date", ">", today),
                ("start_warn_date", "!=", False),
                ("start_warn_date", "<=", today),
            ],
            "due": [("state", "=", "open"), ("due_date", "=", today)],
            "overdue": [
                ("state", "=", "open"),
                ("due_date", "<", today),
                "|",
                ("escalation_date", "=", False),
                ("escalation_date", ">", today),
            ],
            "escalated": [
                ("state", "=", "open"),
                ("escalation_date", "!=", False),
                ("escalation_date", "<=", today),
            ],
        }
        domains = [by_value[item] for item in values if item in by_value]
        positive = list(Domain.OR(domains)) if domains else [("id", "=", 0)]
        return (["!"] + positive) if operator in ("!=", "not in") else positive

    def _search_status(self, operator, value):
        return self._domain_for_status(operator, value)

    @api.depends("event_ids")
    def _compute_event_count(self):
        event_model = self.env["fleetone.tickler.event"]
        for record in self:
            record.event_count = event_model.search_count([("tickler_id", "=", record.id)])

    @api.constrains("lead_days", "escalation_days")
    def _check_days(self):
        for record in self:
            if record.lead_days < 0 or record.escalation_days < 0:
                raise ValidationError(_("Warning Lead Days and Escalation Days cannot be negative."))

    @api.constrains("done", "state", "done_date")
    def _check_done_state_consistency(self):
        for record in self:
            if record.state == "done" and (not record.done or not record.done_date):
                raise ValidationError(_("A resolved Tickler must have Done and Resolved Date set."))
            if record.state != "done" and record.done:
                raise ValidationError(_("Done can only be set for a resolved Tickler."))

    @api.constrains("ref_model", "ref_res_id")
    def _check_reference_pair(self):
        for record in self:
            if bool(record.ref_model) != bool(record.ref_res_id):
                raise ValidationError(_("Source Model and Source Record ID must be entered together."))
            if record.ref_model and record.ref_model not in self.env:
                raise ValidationError(_("Source Model %s is not installed.") % record.ref_model)

    @api.constrains("company_id", "vehicle_id", "category_id", "template_id", "repair_code_id")
    def _check_business_scope(self):
        for record in self:
            if record.vehicle_id.company_id != record.company_id:
                raise ValidationError(_("Unit and Tickler must belong to the same company."))
            for linked, label in (
                (record.category_id, _("Category")),
                (record.template_id, _("Template")),
                (record.repair_code_id, _("Repair Code")),
            ):
                if linked and linked.company_id and linked.company_id != record.company_id:
                    raise ValidationError(_("%s must be shared or belong to the Tickler company.") % label)

    @api.constrains("responsible_id")
    def _check_responsible_role(self):
        # Odoo group hierarchy is authoritative: Manager/User roles imply Viewer.
        # Checking direct ``group_ids`` only rejects valid implied memberships.
        for record in self:
            if record.responsible_id and not record.responsible_id.has_group(
                "fleetone_tickler.group_fleetone_tickler_viewer"
            ):
                raise ValidationError(_("Responsible user must have the Tickler Viewer role."))

    def _fleetone_tickler_is_overdue(self):
        self.ensure_one()
        return self.status in ("overdue", "escalated")

    def _fleetone_tickler_should_warn(self):
        self.ensure_one()
        return self.status in ("warning", "due", "overdue", "escalated")

    @api.onchange("template_id")
    def _onchange_template_id(self):
        if self.template_id:
            self.category_id = self.template_id.category_id
            self.repair_code_id = self.template_id.repair_code_id or self.repair_code_id
            self.severity = self.template_id.severity
            self.lead_days = self.template_id.lead_days
            self.escalation_days = self.template_id.escalation_days
            if not self.description:
                self.description = self.template_id.description

    @api.model
    def _normalize_done_state_vals(self, vals):
        vals = dict(vals)
        state = vals.get("state")
        if state == "done":
            vals["done"] = True
            vals.setdefault("done_date", fields.Datetime.now())
        elif state in ("draft", "open", "cancelled"):
            vals["done"] = False
            vals["done_date"] = False
        return vals

    @api.model
    def _template_defaults(self, vals):
        vals = dict(vals)
        template_id = vals.get("template_id")
        if not template_id:
            return vals
        template = self.env["fleetone.vehicle.tickler.template"].browse(template_id).exists()
        if not template:
            return vals
        vals.setdefault("category_id", template.category_id.id)
        if template.repair_code_id:
            vals.setdefault("repair_code_id", template.repair_code_id.id)
        vals.setdefault("severity", template.severity)
        vals.setdefault("lead_days", template.lead_days)
        vals.setdefault("escalation_days", template.escalation_days)
        vals.setdefault("description", template.description)
        return vals

    @api.model_create_multi
    def create(self, vals_list):
        require_tickler_user(self.env)
        prepared = []
        default_buffer = int(
            self.env["ir.config_parameter"].sudo().get_param("fleetone_base.tickler_buffer_days", 0) or 0
        )
        for incoming in vals_list:
            vals = self._template_defaults(incoming)
            if vals.get("code", "New") == "New":
                vals["code"] = self.env["ir.sequence"].next_by_code("fleetone.tickler") or "New"
            if vals.get("vehicle_id") and not vals.get("company_id"):
                vals["company_id"] = self.env["fleet.vehicle"].browse(vals["vehicle_id"]).company_id.id
            vals.setdefault("lead_days", default_buffer)
            vals = self._normalize_done_state_vals(vals)
            prepared.append(vals)
        records = super().create(prepared)
        for record in records:
            record._create_event("created", _("Tickler created."))
        return records

    def write(self, vals):
        internal = self.env.context.get("fleetone_tickler_internal_token") is _TICKLER_INTERNAL_TOKEN
        if not internal:
            require_tickler_user(self.env)
            forbidden = {"code", "company_id", "vehicle_id", "repair_code_id", "state", "done", "done_date"}
            touched = forbidden.intersection(vals)
            if touched:
                raise AccessError(
                    _("Identity and lifecycle fields must be changed through controlled Tickler actions: %s")
                    % ", ".join(sorted(touched))
                )
        vals = self._normalize_done_state_vals(vals)
        result = super().write(vals)
        if not internal and vals:
            for record in self:
                record._create_event("updated", _("Tickler details updated."))
        return result

    def unlink(self):
        require_tickler_manager(self.env)
        for record in self:
            if record.state not in ("draft", "cancelled"):
                raise UserError(_("Only Draft or Cancelled Ticklers can be deleted. Archive operational history instead."))
            if record.event_count > 1:
                raise UserError(_("Ticklers with lifecycle history cannot be deleted."))
        self.mapped("event_ids").with_context(fleetone_tickler_internal_token=_TICKLER_INTERNAL_TOKEN).unlink()
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(fleetone_tickler_internal_token=_TICKLER_INTERNAL_TOKEN).write(vals)

    def _create_event(self, event_type, note=None, source_model=None, source_res_id=None, actor_id=None):
        values = []
        actor_id = actor_id or self.env.user.id
        for record in self:
            values.append(
                {
                    "tickler_id": record.id,
                    "event_type": event_type,
                    "actor_id": actor_id,
                    "note": note,
                    "source_model": source_model,
                    "source_res_id": source_res_id,
                }
            )
        return self.env["fleetone.tickler.event"].with_context(
            fleetone_tickler_internal_token=_TICKLER_INTERNAL_TOKEN
        ).create(values)

    def action_open(self):
        require_tickler_user(self.env)
        for record in self:
            if record.state != "draft":
                continue
            record._internal_write({"state": "open"})
            record._create_event("opened", _("Tickler opened for follow-up."))
        return True

    def action_done(self):
        require_tickler_user(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Resolve Tickler"),
            "res_model": "fleetone.tickler.close.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"active_model": self._name, "active_ids": self.ids},
        }

    def _action_resolve(self, note=None, source_model=None, source_res_id=None, actor_id=None):
        for record in self:
            if record.state not in ("draft", "open"):
                raise UserError(_("Only Draft or Open Ticklers can be resolved."))
            record._internal_write({"state": "done"})
            record._create_event(
                "resolved",
                note or _("Tickler resolved."),
                source_model=source_model,
                source_res_id=source_res_id,
                actor_id=actor_id,
            )
        return True

    def action_cancel(self):
        require_tickler_user(self.env)
        for record in self:
            if record.state in ("done", "cancelled"):
                continue
            record._internal_write({"state": "cancelled"})
            record._create_event("cancelled", _("Tickler cancelled."))
        return True

    def action_set_to_draft(self):
        require_tickler_manager(self.env)
        for record in self:
            record._internal_write({"state": "draft"})
            record._create_event("reopened", _("Tickler reopened to Draft by a manager."))
        return True

    def action_view_vehicle(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleet.vehicle",
            "res_id": self.vehicle_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_repair_code(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.pm.repair.code",
            "res_id": self.repair_code_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_events(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Tickler History"),
            "res_model": "fleetone.tickler.event",
            "view_mode": "list,form",
            "domain": [("tickler_id", "=", self.id)],
        }

    def action_open_source(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        if not self.ref_model or not self.ref_res_id or self.ref_model not in self.env:
            return False
        source = self.env[self.ref_model].browse(self.ref_res_id).exists()
        if not source:
            return False
        source.check_access("read")
        return {
            "type": "ir.actions.act_window",
            "res_model": self.ref_model,
            "res_id": source.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_prepare_repair_package(self):
        require_tickler_user(self.env)
        eligible = self.filtered(lambda item: item.state == "open")
        if not eligible:
            raise UserError(_("Select at least one Open Tickler."))
        companies = eligible.mapped("company_id")
        if len(companies) != 1:
            raise UserError(_("Prepare one repair handoff per company."))
        wizard = self.env["fleetone.tickler.repair.package.wizard"].create(
            {
                "company_id": companies.id,
                "line_ids": [
                    (0, 0, {"tickler_id": record.id, "selected": True}) for record in eligible
                ],
            }
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Repair Handoff Package"),
            "res_model": wizard._name,
            "res_id": wizard.id,
            "view_mode": "form",
            "target": "new",
        }

    def _prepare_repair_bridge_payload(self):
        """Stable one-way contract consumed by a later corrective-work owner."""
        self.ensure_one()
        return {
            "tickler_id": self.id,
            "tickler_code": self.code,
            "company_id": self.company_id.id,
            "vehicle_id": self.vehicle_id.id,
            "repair_code_id": self.repair_code_id.id,
            "category_id": self.category_id.id if self.category_id else False,
            "severity": self.severity,
            "priority": self.priority,
            "due_date": self.due_date,
            "name": self.name,
            "description": self.description,
        }

    @api.model
    def get_repair_candidates(self, vehicle_id, include_warning=True):
        require_tickler_viewer(self.env)
        statuses = ["due", "overdue", "escalated"]
        if include_warning:
            statuses.insert(0, "warning")
        records = self.search([("vehicle_id", "=", vehicle_id), ("status", "in", statuses)])
        return [record._prepare_repair_bridge_payload() for record in records]

    def resolve_from_owner(self, values, token):
        """Protected capability for a future owning transaction addon.

        The opaque token cannot be supplied through JSON/RPC.  A narrow sudo is
        allowed only after the token is proven so the future owner does not need
        broad Tickler CRUD rights merely to close a transferred finding.
        """
        if token is not _TICKLER_OWNER_TOKEN:
            raise AccessError(_("Invalid Tickler owner capability."))
        actor_id = self.env.user.id
        note = values.get("note") if isinstance(values, dict) else False
        source_model = values.get("source_model") if isinstance(values, dict) else False
        source_res_id = values.get("source_res_id") if isinstance(values, dict) else False
        for record in self:
            target = record.sudo()
            target._action_resolve(
                note=note,
                source_model=source_model,
                source_res_id=source_res_id,
                actor_id=actor_id,
            )
            target._create_event(
                "repair_handoff",
                _("Tickler resolved by an authorized owner transaction."),
                source_model=source_model,
                source_res_id=source_res_id,
                actor_id=actor_id,
            )
        return True

    def action_print_tickler(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        return self.env.ref("fleetone_tickler.action_report_fleetone_tickler_detail").report_action(self)

    @api.model
    def _cron_schedule_due_activities(self):
        enabled = self.env["ir.config_parameter"].sudo().get_param("fleetone_tickler.auto_activity", "True")
        if str(enabled).lower() not in ("true", "1", "yes"):
            return True
        activity_type = self.env.ref("mail.mail_activity_data_todo", raise_if_not_found=False)
        if not activity_type:
            return True
        records = self.search([("state", "=", "open"), ("status", "in", ["due", "overdue", "escalated"])])
        model_id = self.env["ir.model"]._get_id(self._name)
        for record in records:
            if not record.responsible_id:
                continue
            duplicate = self.env["mail.activity"].search_count(
                [
                    ("res_model_id", "=", model_id),
                    ("res_id", "=", record.id),
                    ("activity_type_id", "=", activity_type.id),
                    ("user_id", "=", record.responsible_id.id),
                ]
            )
            if duplicate:
                continue
            record.activity_schedule(
                "mail.mail_activity_data_todo",
                user_id=record.responsible_id.id,
                summary=_("Tickler due: %s") % record.name,
                note=_("Review Unit %s Tickler %s before the next maintenance visit.")
                % (record.vehicle_id.display_name, record.code),
            )
            record._create_event("activity", _("Due reminder activity scheduled."))
        return True




# -*- coding: utf-8 -*-
"""Workshop execution layer over the canonical FleetOne Repair Order.

Repair #22 owns maintenance accounting/evidence. Workshop #23 owns internal shop
planning, bay/team capacity, technician execution and QA.  This model is therefore
one-to-one with an Inside Repair Order instead of creating a competing RO engine.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import require_workshop_manager, require_workshop_planner, require_workshop_supervisor


class FleetOneWorkshopOrder(models.Model):
    _name = "fleetone.workshop.order"
    _description = "FleetOne Workshop Order"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "planned_start desc, id desc"

    name = fields.Char(string="Workshop Order", required=True, default="New", copy=False, readonly=True, index=True, tracking=True)
    repair_order_id = fields.Many2one("fleetone.repair.order", required=True, ondelete="restrict", index=True, tracking=True)
    company_id = fields.Many2one(related="repair_order_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="repair_order_id.vehicle_id", store=True, readonly=True, index=True)
    repair_state = fields.Selection(related="repair_order_id.state", string="Repair State", store=True, readonly=True)
    site_id = fields.Many2one("fleetone.workshop.site", required=True, ondelete="restrict", tracking=True, check_company=True)
    bay_id = fields.Many2one("fleetone.workshop.bay", ondelete="restrict", tracking=True, domain="[('site_id','=',site_id),('active','=',True),('unavailable','=',False)]")
    team_id = fields.Many2one("fleetone.workshop.team", ondelete="restrict", tracking=True, domain="[('site_id','=',site_id),('active','=',True)]")
    coordinator_user_id = fields.Many2one("res.users", default=lambda self: self.env.user, ondelete="restrict", tracking=True, domain="[('share','=',False)]")
    priority = fields.Selection([("0", "Normal"), ("1", "High"), ("2", "Urgent"), ("3", "Critical")], default="0", tracking=True, index=True)

    state = fields.Selection([
        ("draft", "Draft"),
        ("planned", "Planned"),
        ("ready", "Ready"),
        ("in_progress", "In Progress"),
        ("qa", "Quality Check"),
        ("done", "Completed"),
        ("cancelled", "Cancelled"),
    ], default="draft", required=True, copy=False, index=True, tracking=True)
    planned_start = fields.Datetime(tracking=True, index=True)
    planned_end = fields.Datetime(tracking=True, index=True)
    actual_start = fields.Datetime(readonly=True, copy=False, tracking=True)
    actual_end = fields.Datetime(readonly=True, copy=False, tracking=True)
    promised_date = fields.Datetime(string="Promised Ready", tracking=True, index=True)
    completion_note = fields.Text(readonly=True, copy=False)
    cancel_reason = fields.Text(readonly=True, copy=False)

    assignment_ids = fields.One2many("fleetone.workshop.assignment", "workshop_order_id", string="Job Assignments")
    time_entry_ids = fields.One2many("fleetone.workshop.time.entry", "workshop_order_id", string="Time Entries")
    part_request_ids = fields.One2many("fleetone.workshop.part.request", "workshop_order_id", string="Part Requests")
    estimate_ids = fields.One2many("fleetone.workshop.estimate", "workshop_order_id", string="Estimates")
    qa_check_ids = fields.One2many("fleetone.workshop.qa.check", "workshop_order_id", string="QA Checklist")

    repair_job_count = fields.Integer(compute="_compute_counts")
    assignment_count = fields.Integer(compute="_compute_counts")
    time_entry_count = fields.Integer(compute="_compute_counts")
    part_request_count = fields.Integer(compute="_compute_counts")
    estimate_count = fields.Integer(compute="_compute_counts")
    event_count = fields.Integer(compute="_compute_counts")
    approved_hours = fields.Float(compute="_compute_execution_metrics", digits=(16, 2))
    planned_hours = fields.Float(compute="_compute_execution_metrics", digits=(16, 2))
    progress_percent = fields.Float(compute="_compute_execution_metrics", digits=(16, 2))
    qa_passed = fields.Boolean(compute="_compute_execution_metrics")
    overdue = fields.Boolean(
        compute="_compute_execution_metrics",
        search="_search_overdue",
        help=(
            "True when the promised-ready datetime has passed while the Workshop "
            "Order is still open. The value is intentionally computed live; the "
            "custom search method keeps Odoo search views database-searchable."
        ),
    )

    _repair_unique = models.Constraint(
        "UNIQUE(repair_order_id)",
        "Only one Workshop Order may execute a Repair Order.",
    )
    _name_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Workshop Order number must be unique per company.",
    )

    def _compute_counts(self):
        Event = self.env["fleetone.workshop.event"]
        for rec in self:
            rec.repair_job_count = len(rec.repair_order_id.job_ids)
            rec.assignment_count = len(rec.assignment_ids)
            rec.time_entry_count = len(rec.time_entry_ids)
            rec.part_request_count = len(rec.part_request_ids)
            rec.estimate_count = len(rec.estimate_ids)
            rec.event_count = Event.search_count([("workshop_order_id", "=", rec.id)])

    @api.depends(
        "assignment_ids.planned_hours", "assignment_ids.state",
        "time_entry_ids.duration_hours", "time_entry_ids.state",
        "qa_check_ids.result", "qa_check_ids.item_id.mandatory",
        "promised_date", "state",
    )
    def _compute_execution_metrics(self):
        now = fields.Datetime.now()
        for rec in self:
            active_assignments = rec.assignment_ids.filtered(lambda a: a.state != "cancelled")
            rec.planned_hours = sum(active_assignments.mapped("planned_hours"))
            rec.approved_hours = sum(rec.time_entry_ids.filtered(lambda e: e.state == "approved").mapped("duration_hours"))
            if active_assignments:
                done = len(active_assignments.filtered(lambda a: a.state == "done"))
                rec.progress_percent = (done / len(active_assignments)) * 100.0
            else:
                rec.progress_percent = 0.0
            mandatory = rec.qa_check_ids.filtered(lambda q: q.item_id.mandatory)
            rec.qa_passed = bool(mandatory) and all(q.result == "pass" for q in mandatory)
            rec.overdue = bool(rec.promised_date and rec.promised_date < now and rec.state not in ("done", "cancelled"))

    @api.model
    def _search_overdue(self, operator, value):
        """Translate the live overdue flag into stored-field search criteria.

        ``overdue`` cannot be stored safely because it changes as wall-clock time
        passes even when no Workshop Order is written.  Odoo 19 therefore needs a
        search method whenever a search-view filter references this computed field.
        """
        if operator not in ("=", "!="):
            raise NotImplementedError(_("Overdue supports only '=' and '!=' searches."))

        want_overdue = bool(value)
        if operator == "!=":
            want_overdue = not want_overdue

        now = fields.Datetime.now()
        if want_overdue:
            return [
                ("promised_date", "!=", False),
                ("promised_date", "<", now),
                ("state", "not in", ["done", "cancelled"]),
            ]

        # NOT overdue = no promise, promise not yet passed, or lifecycle already final.
        return [
            "|",
            ("promised_date", "=", False),
            "|",
            ("promised_date", ">=", now),
            ("state", "in", ["done", "cancelled"]),
        ]

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_planner(self.env)
        normalized = []
        for source in vals_list:
            vals = dict(source)
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.workshop.order") or "New"
            normalized.append(vals)
        records = super().create(normalized)
        records._validate_workshop_order()
        records._ensure_default_qa_checks()
        for rec in records:
            rec._log_event("created", _("Workshop Order created from Repair Order %s.") % rec.repair_order_id.name)
        return records

    def write(self, vals):
        internal_state = self.env.context.get("_fleetone_workshop_state_write")
        if not internal_state:
            require_workshop_planner(self.env)
            if "state" in vals or {"actual_start", "actual_end", "completion_note", "cancel_reason"}.intersection(vals):
                raise AccessError(_("Workshop lifecycle fields are controlled by workflow actions."))
            if any(rec.state in ("done", "cancelled") for rec in self):
                raise AccessError(_("Completed/Cancelled Workshop Orders are immutable through normal editing."))
        result = super().write(vals)
        self._validate_workshop_order()
        return result

    def unlink(self):
        require_workshop_manager(self.env)
        if any(rec.state != "draft" for rec in self):
            raise AccessError(_("Only Draft Workshop Orders can be deleted."))
        if any(rec.assignment_ids or rec.time_entry_ids or rec.part_request_ids or rec.estimate_ids for rec in self):
            raise AccessError(_("Workshop Orders with execution evidence cannot be deleted."))
        return super().unlink()

    @api.constrains("repair_order_id", "site_id", "bay_id", "team_id", "planned_start", "planned_end")
    def _validate_workshop_order(self):
        for rec in self:
            if rec.repair_order_id.repair_type != "inside":
                raise ValidationError(_("Workshop Orders are only for Inside Repair Orders. Outside Vendor repairs remain in Repair."))
            if rec.repair_order_id.state == "cancelled":
                raise ValidationError(_("A Cancelled Repair Order cannot have an active Workshop Order."))
            if rec.site_id.company_id != rec.company_id:
                raise ValidationError(_("Workshop Site must belong to the Repair Order company."))
            if rec.bay_id and rec.bay_id.site_id != rec.site_id:
                raise ValidationError(_("Workshop Bay must belong to the selected Workshop Site."))
            if rec.team_id and rec.team_id.site_id != rec.site_id:
                raise ValidationError(_("Workshop Team must belong to the selected Workshop Site."))
            if rec.planned_start and rec.planned_end and rec.planned_end <= rec.planned_start:
                raise ValidationError(_("Planned End must be after Planned Start."))
            if rec.bay_id and rec.vehicle_id.fleetone_gvw and rec.bay_id.max_gvw and rec.vehicle_id.fleetone_gvw > rec.bay_id.max_gvw:
                raise ValidationError(_("The selected Unit exceeds this Bay's configured maximum GVW."))
            rec._check_bay_overlap()

    def _check_bay_overlap(self):
        for rec in self.filtered(lambda r: r.bay_id and r.planned_start and r.planned_end and r.state not in ("done", "cancelled")):
            conflicts = self.search([
                ("id", "!=", rec.id),
                ("bay_id", "=", rec.bay_id.id),
                ("state", "not in", ["done", "cancelled"]),
                ("planned_start", "<", rec.planned_end),
                ("planned_end", ">", rec.planned_start),
            ])
            if len(conflicts) >= rec.bay_id.capacity_units:
                raise ValidationError(_(
                    "Bay %s has reached its capacity of %s Unit(s) in the selected time window."
                ) % (rec.bay_id.display_name, rec.bay_id.capacity_units))

    def _ensure_default_qa_checks(self):
        Item = self.env["fleetone.workshop.qa.item"]
        Check = self.env["fleetone.workshop.qa.check"]
        for rec in self:
            existing = rec.qa_check_ids.mapped("item_id")
            items = Item.search([
                ("active", "=", True),
                "|", ("company_id", "=", False), ("company_id", "=", rec.company_id.id),
            ], order="sequence, id")
            for item in items - existing:
                Check.with_context(_fleetone_workshop_qa_seed=True).create({"workshop_order_id": rec.id, "item_id": item.id})

    def _set_state(self, state, **extra):
        return self.with_context(_fleetone_workshop_state_write=True).write({"state": state, **extra})

    def _log_event(self, event_type, message, assignment=None):
        self.ensure_one()
        return self.env["fleetone.workshop.event"]._create_event(self, event_type, message, assignment=assignment)

    def action_plan(self):
        require_workshop_planner(self.env)
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft Workshop Orders can be planned."))
            if not rec.planned_start or not rec.planned_end or not rec.bay_id:
                raise UserError(_("Set Planned Start, Planned End and Workshop Bay before planning."))
            rec._set_state("planned")
            rec._log_event("planned", _("Workshop Order planned in Bay %s.") % rec.bay_id.display_name)
        return True

    def action_mark_ready(self):
        require_workshop_planner(self.env)
        for rec in self:
            if rec.state not in ("draft", "planned"):
                raise UserError(_("Only Draft/Planned Workshop Orders can be marked Ready."))
            if not rec.assignment_ids.filtered(lambda a: a.state != "cancelled"):
                raise UserError(_("Assign at least one Repair Job before marking the Workshop Order Ready."))
            rec._set_state("ready")
            rec._log_event("ready", _("Workshop Order is ready for technician execution."))
        return True

    def action_start_work(self):
        require_workshop_supervisor(self.env)
        for rec in self:
            if rec.state not in ("planned", "ready"):
                raise UserError(_("Workshop work can only start from Planned/Ready."))
            if rec.repair_order_id.state == "draft":
                rec.repair_order_id.action_open()
            if rec.repair_order_id.state == "open":
                rec.repair_order_id.action_start_work()
            if rec.repair_order_id.state not in ("in_progress", "waiting_parts", "waiting_vendor", "ready_to_close"):
                raise UserError(_("The Repair Order is not in an executable state."))
            rec._set_state("in_progress", actual_start=rec.actual_start or fields.Datetime.now())
            rec._log_event("started", _("Workshop execution started."))
        return True

    def action_send_to_qa(self):
        require_workshop_supervisor(self.env)
        for rec in self:
            if rec.state != "in_progress":
                raise UserError(_("Only In Progress Workshop Orders can move to QA."))
            active = rec.assignment_ids.filtered(lambda a: a.state not in ("done", "cancelled"))
            if active:
                raise UserError(_("Complete or cancel every technician assignment before QA."))
            incomplete_jobs = rec.repair_order_id.job_ids.filtered(lambda job: not job.completed)
            if incomplete_jobs:
                raise UserError(_("All Repair Jobs must be completed before QA."))
            rec._ensure_default_qa_checks()
            rec._set_state("qa")
            rec._log_event("qa", _("Workshop Order moved to Quality Check."))
        return True

    def action_complete(self):
        require_workshop_supervisor(self.env)
        for rec in self:
            if rec.state != "qa":
                raise UserError(_("Workshop Order must be in Quality Check before completion."))
            mandatory = rec.qa_check_ids.filtered(lambda q: q.item_id.mandatory)
            if mandatory.filtered(lambda q: q.result != "pass"):
                raise UserError(_("All mandatory QA checks must Pass before completion."))
            if rec.repair_order_id.state in ("in_progress", "waiting_parts", "waiting_vendor"):
                rec.repair_order_id.action_ready_to_close()
            rec._set_state("done", actual_end=fields.Datetime.now(), completion_note=rec.completion_note or _("Workshop execution and QA completed."))
            rec._log_event("completed", _("Workshop execution completed; Repair Order is ready for its owner close workflow."))
        return True

    def action_cancel(self):
        require_workshop_manager(self.env)
        for rec in self:
            if rec.state == "done":
                raise UserError(_("Completed Workshop Orders cannot be cancelled."))
            if rec.time_entry_ids.filtered(lambda e: e.state == "approved"):
                raise UserError(_("Workshop Orders with approved time evidence cannot be cancelled. Use corrective workflow instead."))
            rec.assignment_ids.filtered(lambda a: a.state not in ("done", "cancelled")).action_cancel()
            rec._set_state("cancelled", cancel_reason=rec.cancel_reason or _("Cancelled by Workshop Manager."))
            rec._log_event("cancelled", rec.cancel_reason or _("Workshop Order cancelled."))
        return True

    def action_reset_to_draft(self):
        require_workshop_manager(self.env)
        for rec in self:
            if rec.state != "cancelled":
                raise UserError(_("Only Cancelled Workshop Orders can be reset to Draft."))
            rec._set_state("draft", cancel_reason=False)
            rec._log_event("reset", _("Workshop Order reset to Draft."))
        return True

    def action_open_complete_wizard(self):
        self.ensure_one()
        require_workshop_supervisor(self.env)
        return {
            "type": "ir.actions.act_window", "name": _("Complete Workshop"),
            "res_model": "fleetone.workshop.complete.wizard", "view_mode": "form", "target": "new",
            "context": {"default_workshop_order_id": self.id},
        }

    def action_open_assign_wizard(self):
        self.ensure_one()
        require_workshop_planner(self.env)
        return {
            "type": "ir.actions.act_window", "name": _("Assign Repair Jobs"),
            "res_model": "fleetone.workshop.assign.wizard", "view_mode": "form", "target": "new",
            "context": {"default_workshop_order_id": self.id},
        }

    def action_create_part_request(self):
        self.ensure_one()
        require_workshop_planner(self.env)
        request = self.env["fleetone.workshop.part.request"].create({"workshop_order_id": self.id})
        return {"type": "ir.actions.act_window", "res_model": request._name, "res_id": request.id, "view_mode": "form"}

    def action_create_estimate(self):
        self.ensure_one()
        require_workshop_planner(self.env)
        estimate = self.env["fleetone.workshop.estimate"].create_from_workshop_order(self)
        return {"type": "ir.actions.act_window", "res_model": estimate._name, "res_id": estimate.id, "view_mode": "form"}

    def action_open_repair_close(self):
        self.ensure_one()
        return self.repair_order_id.action_open_close_wizard()

    def _action(self, model, domain, name, modes="list,form", context=None):
        return {"type": "ir.actions.act_window", "name": name, "res_model": model, "view_mode": modes, "domain": domain, "context": context or {}}

    def action_view_repair_order(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.repair.order", "res_id": self.repair_order_id.id, "view_mode": "form"}

    def action_view_unit(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleet.vehicle", "res_id": self.vehicle_id.id, "view_mode": "form"}

    def action_view_assignments(self):
        self.ensure_one()
        return self._action("fleetone.workshop.assignment", [("workshop_order_id", "=", self.id)], _("Job Assignments"), "list,calendar,pivot,graph,form", {"default_workshop_order_id": self.id})

    def action_view_time_entries(self):
        self.ensure_one()
        return self._action("fleetone.workshop.time.entry", [("workshop_order_id", "=", self.id)], _("Workshop Time"), "list,pivot,graph,form", {"default_workshop_order_id": self.id})

    def action_view_part_requests(self):
        self.ensure_one()
        return self._action("fleetone.workshop.part.request", [("workshop_order_id", "=", self.id)], _("Part Requests"), "list,form", {"default_workshop_order_id": self.id})

    def action_view_estimates(self):
        self.ensure_one()
        return self._action("fleetone.workshop.estimate", [("workshop_order_id", "=", self.id)], _("Estimates"), "list,form", {"default_workshop_order_id": self.id})

    def action_view_events(self):
        self.ensure_one()
        return self._action("fleetone.workshop.event", [("workshop_order_id", "=", self.id)], _("Workshop Events"))

    def action_print_job_card(self):
        self.ensure_one()
        return self.env.ref("fleetone_workshop.action_report_workshop_job_card").report_action(self)

    @api.model
    def _cron_overdue_workshop_orders(self):
        now = fields.Datetime.now()
        orders = self.search([
            ("promised_date", "<", now),
            ("state", "not in", ["done", "cancelled"]),
        ])
        activity_type = self.env.ref("mail.mail_activity_data_todo")
        model_id = self.env["ir.model"]._get_id(self._name)
        for order in orders:
            if not order.company_id.fleetone_workshop_overdue_activity:
                continue
            user = order.coordinator_user_id or order.site_id.manager_user_id
            if not user:
                continue
            duplicate = self.env["mail.activity"].search_count([
                ("res_model_id", "=", model_id),
                ("res_id", "=", order.id),
                ("activity_type_id", "=", activity_type.id),
                ("user_id", "=", user.id),
                ("summary", "=", "Workshop order overdue"),
            ])
            if not duplicate:
                order.activity_schedule("mail.mail_activity_data_todo", user_id=user.id, summary="Workshop order overdue", note=_("Promised ready date has passed. Review bay, technician and parts blockers."))
        return True


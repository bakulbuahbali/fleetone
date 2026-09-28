# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import current_mechanic, require_workshop_manager, require_workshop_planner, require_workshop_supervisor, require_workshop_technician


class FleetOneWorkshopAssignment(models.Model):
    _name = "fleetone.workshop.assignment"
    _description = "FleetOne Workshop Job Assignment"
    _inherit = ["mail.thread"]
    _order = "planned_start, sequence, id"

    name = fields.Char(compute="_compute_name", store=True)
    sequence = fields.Integer(default=10)
    workshop_order_id = fields.Many2one("fleetone.workshop.order", required=True, ondelete="cascade", index=True, tracking=True)
    repair_order_id = fields.Many2one(related="workshop_order_id.repair_order_id", store=True, readonly=True, index=True)
    repair_job_id = fields.Many2one("fleetone.repair.job", required=True, ondelete="restrict", index=True, tracking=True, domain="[('repair_order_id','=',repair_order_id)]")
    company_id = fields.Many2one(related="workshop_order_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="workshop_order_id.vehicle_id", store=True, readonly=True, index=True)
    mechanic_id = fields.Many2one("fleetone.driver", required=True, ondelete="restrict", check_company=True, tracking=True, domain="[('active','=',True),('is_mechanic','=',True),('company_id','=',company_id)]")
    team_id = fields.Many2one("fleetone.workshop.team", ondelete="restrict", tracking=True, domain="[('site_id','=',workshop_order_id.site_id),('active','=',True)]")
    bay_id = fields.Many2one("fleetone.workshop.bay", ondelete="restrict", tracking=True, domain="[('site_id','=',workshop_order_id.site_id),('active','=',True),('unavailable','=',False)]")
    shift_id = fields.Many2one("fleetone.workshop.shift", ondelete="restrict", tracking=True, domain="[('site_id','=',workshop_order_id.site_id),('active','=',True)]")
    skill_ids = fields.Many2many("fleetone.workshop.skill", "fleetone_workshop_assignment_skill_rel", "assignment_id", "skill_id", string="Required Skills")
    planned_start = fields.Datetime(required=True, tracking=True, index=True)
    planned_end = fields.Datetime(required=True, tracking=True, index=True)
    planned_hours = fields.Float(default=0.0, digits=(16, 2), tracking=True)
    actual_start = fields.Datetime(readonly=True, copy=False)
    actual_end = fields.Datetime(readonly=True, copy=False)
    state = fields.Selection([
        ("planned", "Planned"), ("ready", "Ready"), ("in_progress", "In Progress"),
        ("paused", "Paused"), ("done", "Done"), ("cancelled", "Cancelled"),
    ], default="planned", required=True, index=True, tracking=True)
    notes = fields.Text()
    time_entry_ids = fields.One2many("fleetone.workshop.time.entry", "assignment_id")
    actual_hours = fields.Float(compute="_compute_actual_hours", digits=(16, 2))
    variance_hours = fields.Float(compute="_compute_actual_hours", digits=(16, 2))

    @api.depends("repair_job_id", "mechanic_id")
    def _compute_name(self):
        for rec in self:
            rec.name = "%s · %s" % (rec.repair_job_id.repair_code_id.display_name or _("Job"), rec.mechanic_id.display_name or _("Mechanic")) if rec.repair_job_id and rec.mechanic_id else _("Workshop Assignment")

    @api.depends("time_entry_ids.duration_hours", "time_entry_ids.state", "planned_hours")
    def _compute_actual_hours(self):
        for rec in self:
            rec.actual_hours = sum(rec.time_entry_ids.filtered(lambda e: e.state == "approved").mapped("duration_hours"))
            rec.variance_hours = rec.actual_hours - rec.planned_hours

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_planner(self.env)
        records = super().create(vals_list)
        records._validate_assignment()
        for rec in records:
            rec.workshop_order_id._log_event("assignment_created", _("%s assigned to %s.") % (rec.repair_job_id.repair_code_id.display_name, rec.mechanic_id.display_name), assignment=rec)
        return records

    def write(self, vals):
        internal = self.env.context.get("_fleetone_workshop_assignment_state")
        if not internal:
            require_workshop_planner(self.env)
            if "state" in vals or {"actual_start", "actual_end"}.intersection(vals):
                raise AccessError(_("Assignment lifecycle fields are workflow-controlled."))
            if any(rec.state in ("done", "cancelled") for rec in self):
                raise AccessError(_("Done/Cancelled assignments are immutable through normal editing."))
        result = super().write(vals)
        self._validate_assignment()
        return result

    def unlink(self):
        require_workshop_manager(self.env)
        if any(rec.state not in ("planned", "cancelled") or rec.time_entry_ids for rec in self):
            raise AccessError(_("Only unused Planned/Cancelled assignments can be deleted."))
        return super().unlink()

    @api.constrains("repair_job_id", "mechanic_id", "team_id", "bay_id", "shift_id", "planned_start", "planned_end", "planned_hours", "skill_ids")
    def _validate_assignment(self):
        for rec in self:
            if rec.repair_job_id.repair_order_id != rec.workshop_order_id.repair_order_id:
                raise ValidationError(_("Assigned Repair Job must belong to the Workshop Order's Repair Order."))
            if rec.mechanic_id.company_id != rec.company_id or not rec.mechanic_id.active or not rec.mechanic_id.is_mechanic:
                raise ValidationError(_("Assigned technician must be an active FleetOne Mechanic in the same company."))
            if rec.team_id and rec.team_id.site_id != rec.workshop_order_id.site_id:
                raise ValidationError(_("Assigned Team must belong to the Workshop Site."))
            if rec.bay_id and rec.bay_id.site_id != rec.workshop_order_id.site_id:
                raise ValidationError(_("Assigned Bay must belong to the Workshop Site."))
            if rec.shift_id and rec.shift_id.site_id != rec.workshop_order_id.site_id:
                raise ValidationError(_("Assigned Shift must belong to the Workshop Site."))
            if rec.planned_end <= rec.planned_start:
                raise ValidationError(_("Assignment Planned End must be after Planned Start."))
            if rec.planned_hours < 0:
                raise ValidationError(_("Planned Hours cannot be negative."))
            if rec.skill_ids and not rec.skill_ids <= rec.mechanic_id.workshop_skill_ids:
                raise ValidationError(_("Assigned mechanic does not have every required Workshop Skill."))
            rec._check_schedule_conflicts()

    def _check_schedule_conflicts(self):
        for rec in self.filtered(lambda r: r.state not in ("done", "cancelled")):
            mechanic_conflict = self.search([
                ("id", "!=", rec.id), ("mechanic_id", "=", rec.mechanic_id.id),
                ("state", "not in", ["done", "cancelled"]),
                ("planned_start", "<", rec.planned_end), ("planned_end", ">", rec.planned_start),
            ], limit=1)
            if mechanic_conflict:
                raise ValidationError(_("Mechanic %s is already assigned to %s in this time window.") % (rec.mechanic_id.display_name, mechanic_conflict.display_name))
            if rec.bay_id:
                # A bay reservation is consumed by a Unit/Workshop Order, not by every
                # technician on that Unit. Multiple mechanics may therefore work on the
                # same Unit concurrently without consuming duplicate bay capacity.
                bay_assignments = self.search([
                    ("id", "!=", rec.id),
                    ("bay_id", "=", rec.bay_id.id),
                    ("workshop_order_id", "!=", rec.workshop_order_id.id),
                    ("state", "not in", ["done", "cancelled"]),
                    ("planned_start", "<", rec.planned_end),
                    ("planned_end", ">", rec.planned_start),
                ])
                other_orders = bay_assignments.mapped("workshop_order_id")
                if len(other_orders) >= rec.bay_id.capacity_units:
                    raise ValidationError(_(
                        "Bay %s has reached its capacity of %s Unit(s) in this time window."
                    ) % (rec.bay_id.display_name, rec.bay_id.capacity_units))

    def _require_assigned_or_supervisor(self):
        if self.env.user.has_group("fleetone_workshop.group_fleetone_workshop_supervisor"):
            return
        require_workshop_technician(self.env)
        mechanic = current_mechanic(self.env)
        if not mechanic or any(rec.mechanic_id != mechanic for rec in self):
            raise AccessError(_("Technicians may operate only their own Workshop assignments."))

    def _set_state(self, state, **extra):
        return self.with_context(_fleetone_workshop_assignment_state=True).write({"state": state, **extra})

    def action_mark_ready(self):
        require_workshop_planner(self.env)
        for rec in self:
            if rec.state != "planned":
                raise UserError(_("Only Planned assignments can be marked Ready."))
            rec._set_state("ready")
        return True

    def action_start(self):
        self._require_assigned_or_supervisor()
        for rec in self:
            if rec.state not in ("planned", "ready", "paused"):
                raise UserError(_("Only Planned/Ready/Paused assignments can start."))
            if rec.workshop_order_id.state in ("planned", "ready"):
                if not self.env.user.has_group("fleetone_workshop.group_fleetone_workshop_supervisor"):
                    raise AccessError(_("A Supervisor must start the Workshop Order before technician execution."))
                rec.workshop_order_id.action_start_work()
            if rec.workshop_order_id.state != "in_progress":
                raise UserError(_("Workshop Order must be In Progress."))
            rec._set_state("in_progress", actual_start=rec.actual_start or fields.Datetime.now())
            rec.workshop_order_id._log_event("assignment_started", _("Assignment started by %s.") % rec.mechanic_id.display_name, assignment=rec)
        return True

    def action_pause(self):
        self._require_assigned_or_supervisor()
        for rec in self:
            if rec.state != "in_progress":
                raise UserError(_("Only In Progress assignments can be paused."))
            rec._set_state("paused")
            rec.workshop_order_id._log_event("assignment_paused", _("Assignment paused."), assignment=rec)
        return True

    def action_complete(self):
        self._require_assigned_or_supervisor()
        for rec in self:
            if rec.state not in ("in_progress", "paused"):
                raise UserError(_("Only In Progress/Paused assignments can be completed."))
            draft_time = rec.time_entry_ids.filtered(lambda e: e.state in ("draft", "submitted"))
            if draft_time:
                raise UserError(_("Approve or void all time entries before completing the assignment."))
            rec._set_state("done", actual_end=fields.Datetime.now())
            remaining = rec.repair_job_id.env[rec._name].search_count([
                ("repair_job_id", "=", rec.repair_job_id.id),
                ("state", "not in", ["done", "cancelled"]),
            ])
            if not remaining and not rec.repair_job_id.completed:
                rec.repair_job_id.action_mark_completed()
            rec.workshop_order_id._log_event("assignment_completed", _("Assignment completed by %s.") % rec.mechanic_id.display_name, assignment=rec)
        return True

    def action_cancel(self):
        if not self.env.user.has_group("fleetone_workshop.group_fleetone_workshop_manager"):
            require_workshop_planner(self.env)
        for rec in self:
            if rec.state == "done":
                raise UserError(_("Completed assignments cannot be cancelled."))
            if rec.time_entry_ids.filtered(lambda e: e.state == "approved"):
                raise UserError(_("Assignments with approved time evidence cannot be cancelled."))
            rec._set_state("cancelled")
            rec.workshop_order_id._log_event("assignment_cancelled", _("Assignment cancelled."), assignment=rec)
        return True

    def action_create_time_entry(self):
        self.ensure_one()
        self._require_assigned_or_supervisor()
        entry = self.env["fleetone.workshop.time.entry"].create({"assignment_id": self.id, "start_datetime": fields.Datetime.now()})
        return {"type": "ir.actions.act_window", "res_model": entry._name, "res_id": entry.id, "view_mode": "form"}

    def action_open_job(self):
        self.ensure_one()
        return self.repair_job_id.action_open_repair_order()

    def action_open_workshop_order(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.workshop.order", "res_id": self.workshop_order_id.id, "view_mode": "form"}


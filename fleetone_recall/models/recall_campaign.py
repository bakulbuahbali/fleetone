# -*- coding: utf-8 -*-
"""Recall Campaign header, lifecycle, progress, reminders, and reports."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    _RECALL_INTERNAL_TOKEN,
    is_internal_recall_operation,
    require_recall_manager,
    require_recall_user,
    require_recall_viewer,
)


class FleetOneRecallCampaign(models.Model):
    _name = "fleetone.recall.campaign"
    _description = "FleetOne Recall Campaign"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "target_date desc, id desc"
    _rec_name = "subject"

    name = fields.Char(
        string="Campaign No.",
        required=True,
        default="New",
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
    )
    _uniq_campaign_code = models.Constraint(
        "UNIQUE(name, company_id)",
        "Recall Campaign number must be unique per company.",
    )

    subject = fields.Char(
        string="Campaign Title",
        required=True,
        index=True,
        tracking=True,
        help="Human-readable recall title, bulletin subject, or manufacturer campaign name.",
    )
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    manufacturer_id = fields.Many2one(
        "fleet.vehicle.model.brand",
        string="Manufacturer",
        required=True,
        ondelete="restrict",
        tracking=True,
        index=True,
    )
    model_id = fields.Many2one(
        "fleet.vehicle.model",
        string="Vehicle Model",
        required=True,
        ondelete="restrict",
        tracking=True,
        index=True,
        domain="[('brand_id', '=', manufacturer_id)]",
    )
    repair_code_id = fields.Many2one(
        "fleetone.pm.repair.code",
        string="Repair Code",
        required=True,
        ondelete="restrict",
        tracking=True,
        index=True,
        domain="[('active', '=', True)]",
        help="Canonical FleetOne PM/Repair Code describing the work required by this recall.",
    )
    action_type = fields.Selection(
        [
            ("repair_order", "Create Repair Orders"),
            ("tickler", "Create Ticklers"),
        ],
        string="Generated Action",
        required=True,
        default="repair_order",
        tracking=True,
        index=True,
    )
    manufacturer_reference = fields.Char(
        string="Manufacturer Reference",
        tracking=True,
        index=True,
        help="OEM campaign, bulletin, or recall reference.",
    )
    regulatory_reference = fields.Char(
        string="Regulatory Reference",
        tracking=True,
        index=True,
        help="Optional regulator / authority reference where applicable.",
    )
    generation_sealed = fields.Boolean(readonly=True, copy=False)
    generation_sealed_at = fields.Datetime(readonly=True, copy=False)

    instructions = fields.Text(
        string="Detailed Instructions",
        required=True,
        tracking=True,
        help="FleetWise-style detailed instructions for the recall work and handling.",
    )
    responsible_user_id = fields.Many2one(
        "res.users",
        string="Campaign Owner",
        required=True,
        default=lambda self: self.env.user,
        ondelete="restrict",
        tracking=True,
        domain="[('share', '=', False)]",
    )
    launch_date = fields.Date(
        default=fields.Date.context_today,
        required=True,
        tracking=True,
        index=True,
    )
    target_date = fields.Date(
        string="Target Completion",
        required=True,
        tracking=True,
        index=True,
    )
    closed_date = fields.Date(
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    close_reason = fields.Text(readonly=True, copy=False)
    cancelled_date = fields.Date(readonly=True, copy=False)
    cancel_reason = fields.Text(readonly=True, copy=False)

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("ready", "Ready"),
            ("active", "Active"),
            ("ready_to_close", "Ready to Close"),
            ("closed", "Closed"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        default="draft",
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )

    unit_line_ids = fields.One2many(
        "fleetone.recall.unit.line",
        "campaign_id",
        string="Recall Units",
        copy=False,
    )
    event_ids = fields.One2many(
        "fleetone.recall.event",
        "campaign_id",
        string="Audit Events",
        readonly=True,
        copy=False,
    )

    unit_count = fields.Integer(compute="_compute_progress", string="Units")
    pending_count = fields.Integer(compute="_compute_progress", string="Pending")
    action_created_count = fields.Integer(compute="_compute_progress", string="Action Created")
    completed_count = fields.Integer(compute="_compute_progress", string="Completed")
    skipped_count = fields.Integer(compute="_compute_progress", string="Skipped")
    cancelled_count = fields.Integer(compute="_compute_progress", string="Cancelled")
    completion_percent = fields.Float(compute="_compute_progress", string="Completion %")
    repair_order_count = fields.Integer(compute="_compute_link_counts")
    tickler_count = fields.Integer(compute="_compute_link_counts")
    history_count = fields.Integer(compute="_compute_link_counts")
    event_count = fields.Integer(compute="_compute_link_counts")
    overdue_unit_count = fields.Integer(compute="_compute_overdue_count")
    is_overdue = fields.Boolean(compute="_compute_overdue_count")

    @api.depends("unit_line_ids.state")
    def _compute_progress(self):
        for campaign in self:
            lines = campaign.unit_line_ids
            total = len(lines)
            campaign.unit_count = total
            campaign.pending_count = len(lines.filtered(lambda line: line.state == "pending"))
            campaign.action_created_count = len(lines.filtered(lambda line: line.state == "action_created"))
            campaign.completed_count = len(lines.filtered(lambda line: line.state == "completed"))
            campaign.skipped_count = len(lines.filtered(lambda line: line.state == "skipped"))
            campaign.cancelled_count = len(lines.filtered(lambda line: line.state == "cancelled"))
            terminal = len(lines.filtered(lambda line: line.state in ("completed", "skipped", "cancelled")))
            campaign.completion_percent = (terminal * 100.0 / total) if total else 0.0

    def _compute_link_counts(self):
        Repair = self.env["fleetone.repair.order"]
        Tickler = self.env["fleetone.vehicle.tickler"]
        History = self.env["fleetone.maintenance.history"]
        Event = self.env["fleetone.recall.event"]
        for campaign in self:
            domain = [("recall_campaign_id", "=", campaign.id)]
            campaign.repair_order_count = Repair.search_count(domain)
            campaign.tickler_count = Tickler.search_count(domain)
            campaign.history_count = History.search_count(domain)
            campaign.event_count = Event.search_count([("campaign_id", "=", campaign.id)])

    @api.depends("target_date", "state", "unit_line_ids.state")
    def _compute_overdue_count(self):
        today = fields.Date.context_today(self)
        for campaign in self:
            if campaign.state not in ("ready", "active", "ready_to_close") or not campaign.target_date:
                campaign.overdue_unit_count = 0
                campaign.is_overdue = False
                continue
            pending = campaign.unit_line_ids.filtered(
                lambda line: line.state in ("pending", "action_created")
                and (line.planned_date or campaign.target_date) < today
            )
            campaign.overdue_unit_count = len(pending)
            campaign.is_overdue = bool(pending)

    @api.constrains("launch_date", "target_date")
    def _check_dates(self):
        for campaign in self:
            if campaign.target_date and campaign.launch_date and campaign.target_date < campaign.launch_date:
                raise ValidationError(_("Target Completion cannot be earlier than Launch Date."))

    @api.constrains("manufacturer_id", "model_id")
    def _check_model_brand(self):
        for campaign in self:
            if campaign.model_id and campaign.model_id.brand_id != campaign.manufacturer_id:
                raise ValidationError(_("Vehicle Model must belong to the selected Manufacturer."))

    @api.constrains("company_id", "repair_code_id")
    def _check_company_scope(self):
        for campaign in self:
            code_company = campaign.repair_code_id.company_id
            if code_company and code_company != campaign.company_id:
                raise ValidationError(_("Repair Code must be shared or belong to the Recall Campaign company."))

    @api.model_create_multi
    def create(self, vals_list):
        require_recall_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if {"generation_sealed", "generation_sealed_at"}.intersection(vals):
                raise AccessError(_("Recall generation evidence is workflow-controlled."))
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Recall Campaigns must be created in Draft."))
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.recall.campaign") or "New"
            prepared.append(vals)
        records = super().create(prepared)
        records._check_model_brand()
        records._check_company_scope()
        for campaign in records:
            campaign._create_event("created", _("Recall Campaign created."))
        return records

    def write(self, vals):
        internal = is_internal_recall_operation(self.env)
        if not internal:
            require_recall_user(self.env)
            if {"generation_sealed", "generation_sealed_at"}.intersection(vals):
                raise AccessError(_("Recall generation evidence is workflow-controlled."))
            frozen = {"instructions", "subject", "name", "company_id", "manufacturer_id", "model_id", "repair_code_id", "action_type", "unit_line_ids", "launch_date", "target_date"}
            if frozen.intersection(vals) and any(c.generation_sealed for c in self):
                raise AccessError(_("Recall scope and instructions are sealed after generation. Create a new campaign for revised work."))
            if "state" in vals or {"closed_date", "close_reason", "cancelled_date", "cancel_reason"}.intersection(vals):
                raise AccessError(_("Recall Campaign lifecycle fields are controlled by workflow actions."))
            identity_fields = {
                "name",
                "company_id",
                "manufacturer_id",
                "model_id",
                "repair_code_id",
                "action_type",
                "launch_date",
            }
            if any(campaign.state not in ("draft", "ready") for campaign in self) and identity_fields.intersection(vals):
                raise AccessError(_("Recall identity cannot be changed after action generation has started."))
            if any(campaign.state in ("closed", "cancelled") for campaign in self):
                allowed = {"instructions", "responsible_user_id"}
                if set(vals) - allowed:
                    raise AccessError(_("Closed or Cancelled Recall Campaigns are operationally locked."))
        result = super().write(vals)
        self._check_model_brand()
        self._check_company_scope()
        if not internal and vals:
            for campaign in self:
                campaign._create_event(
                    "updated",
                    _("Recall Campaign details updated: %s") % ", ".join(sorted(vals)),
                )
        return result

    def unlink(self):
        require_recall_manager(self.env)
        for campaign in self:
            if campaign.state not in ("draft", "cancelled"):
                raise UserError(_("Only Draft or Cancelled Recall Campaigns may be deleted."))
            if campaign.repair_order_count or campaign.tickler_count or campaign.history_count:
                raise UserError(_("Recall Campaigns with generated operational evidence cannot be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(_fleetone_recall_internal_token=_RECALL_INTERNAL_TOKEN).write(vals)

    def _create_event(self, event_type, message, unit_line=None, source=None):
        self.ensure_one()
        values = {
            "campaign_id": self.id,
            "unit_line_id": unit_line.id if unit_line else False,
            "event_type": event_type,
            "message": message,
            "user_id": self.env.user.id,
        }
        if source:
            values.update(
                {
                    "source_model": source._name,
                    "source_res_id": source.id,
                    "source_reference": source.display_name,
                }
            )
        return self.env["fleetone.recall.event"].sudo().with_context(
            _fleetone_recall_internal_token=_RECALL_INTERNAL_TOKEN
        ).create(values)

    def action_select_units(self):
        self.ensure_one()
        require_recall_user(self.env)
        if self.state != "draft":
            raise UserError(_("Units may only be selected while the Recall Campaign is Draft."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Select Recall Units"),
            "res_model": "fleetone.recall.select.units.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_campaign_id": self.id},
        }

    def action_mark_ready(self):
        require_recall_user(self.env)
        for campaign in self:
            if campaign.state != "draft":
                raise UserError(_("Only Draft Recall Campaigns can be marked Ready."))
            if not campaign.unit_line_ids:
                raise UserError(_("Select at least one Unit before marking the Recall Campaign Ready."))
            campaign._internal_write({"state": "ready"})
            campaign._create_event("ready", _("Recall Campaign marked Ready for action generation."))
        return True

    def action_back_to_draft(self):
        require_recall_manager(self.env)
        for campaign in self:
            if campaign.state != "ready":
                raise UserError(_("Only Ready Recall Campaigns can return to Draft."))
            if campaign.unit_line_ids.filtered(lambda line: line.generated_ro_id or line.generated_tickler_id):
                raise UserError(_("A Recall Campaign with generated actions cannot return to Draft."))
            campaign._internal_write({"state": "draft"})
            campaign._create_event("reopened", _("Recall Campaign returned to Draft by a manager."))
        return True

    def action_generate_actions(self):
        self.ensure_one()
        require_recall_user(self.env)
        if self.state not in ("ready", "active"):
            raise UserError(_("Actions can only be generated from a Ready or Active Recall Campaign."))
        candidates = self.unit_line_ids.filtered(lambda line: line.state == "pending")
        if not candidates:
            raise UserError(_("There are no Pending Recall Units to process."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Generate Recall Actions"),
            "res_model": "fleetone.recall.create.actions.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_campaign_id": self.id,
                "default_line_ids": [(6, 0, candidates.ids)],
                "default_planned_date": self.target_date,
                "default_responsible_user_id": self.responsible_user_id.id,
            },
        }

    def action_sync_progress(self):
        require_recall_viewer(self.env)
        for campaign in self:
            campaign.unit_line_ids._sync_status_from_source()
            campaign._try_mark_ready_to_close()
        return True

    def _try_mark_ready_to_close(self):
        """Keep campaign lifecycle consistent with canonical generated actions."""
        for campaign in self:
            if campaign.state in ("draft", "cancelled"):
                continue
            lines = campaign.unit_line_ids
            non_terminal = lines.filtered(lambda line: line.state in ("pending", "action_created"))

            if non_terminal:
                if campaign.state == "ready_to_close":
                    campaign._internal_write({"state": "active"})
                    campaign._create_event(
                        "reopened",
                        _("Recall Campaign returned to Active because a Unit action is no longer terminal."),
                    )
                elif campaign.state == "closed":
                    campaign._internal_write(
                        {"state": "active", "closed_date": False, "close_reason": False}
                    )
                    campaign._create_event(
                        "reopened",
                        _("Closed Recall Campaign automatically reopened because generated work became active again."),
                    )
                continue

            if lines and campaign.state in ("active", "ready"):
                campaign._internal_write({"state": "ready_to_close"})
                campaign._create_event("ready_to_close", _("All Recall Units are in a terminal state."))

    def action_open_close_wizard(self):
        self.ensure_one()
        require_recall_manager(self.env)
        self.action_sync_progress()
        if self.state not in ("ready_to_close", "active", "ready"):
            raise UserError(_("This Recall Campaign cannot be closed from its current state."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Close / Abort Recall Campaign"),
            "res_model": "fleetone.recall.close.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_campaign_id": self.id},
        }

    def action_cancel(self):
        require_recall_manager(self.env)
        for campaign in self:
            campaign.unit_line_ids._sync_status_from_source()
            open_actions = campaign.unit_line_ids.filtered(lambda line: line.state == "action_created")
            if open_actions:
                raise UserError(
                    _("Cancel or complete generated Repair Orders / Ticklers before cancelling the Recall Campaign.")
                )
            for line in campaign.unit_line_ids.filtered(lambda item: item.state == "pending"):
                line._internal_write({"state": "cancelled"})
            campaign._internal_write(
                {
                    "state": "cancelled",
                    "cancelled_date": fields.Date.context_today(campaign),
                    "cancel_reason": _("Cancelled by Recall Manager."),
                }
            )
            campaign._create_event("cancelled", _("Recall Campaign cancelled."))
        return True

    def action_view_units(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Recall Units"),
            "res_model": "fleetone.recall.unit.line",
            "view_mode": "list,form,pivot,graph",
            "domain": [("campaign_id", "=", self.id)],
            "context": {"default_campaign_id": self.id},
        }

    def action_view_repair_orders(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Recall Repair Orders"),
            "res_model": "fleetone.repair.order",
            "view_mode": "list,kanban,form",
            "domain": [("recall_campaign_id", "=", self.id)],
        }

    def action_view_ticklers(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Recall Ticklers"),
            "res_model": "fleetone.vehicle.tickler",
            "view_mode": "list,kanban,form",
            "domain": [("recall_campaign_id", "=", self.id)],
        }

    def action_view_history(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Recall Maintenance History"),
            "res_model": "fleetone.maintenance.history",
            "view_mode": "list,form",
            "domain": [("recall_campaign_id", "=", self.id)],
        }

    def action_view_events(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Recall Audit Events"),
            "res_model": "fleetone.recall.event",
            "view_mode": "list,form",
            "domain": [("campaign_id", "=", self.id)],
        }

    def action_print_brief(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return self.env.ref("fleetone_recall.action_report_recall_brief").report_action(self)

    def action_print_progress(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return self.env.ref("fleetone_recall.action_report_recall_progress").report_action(self)

    @api.model
    def _cron_follow_up(self):
        """Schedule one bounded To-Do per overdue active campaign; never spam duplicates."""
        today = fields.Date.context_today(self)
        campaigns = self.search(
            [
                ("state", "in", ["ready", "active", "ready_to_close"]),
                ("target_date", "<", today),
            ],
            limit=200,
        )
        todo_type = self.env.ref("mail.mail_activity_data_todo", raise_if_not_found=False)
        if not todo_type:
            return True
        for campaign in campaigns:
            campaign.unit_line_ids._sync_status_from_source()
            if not campaign.is_overdue:
                continue
            summary = _("Recall Campaign overdue")
            exists = campaign.activity_ids.filtered(
                lambda activity: activity.activity_type_id == todo_type
                and activity.user_id == campaign.responsible_user_id
                and activity.summary == summary
            )
            if not exists:
                campaign.activity_schedule(
                    "mail.mail_activity_data_todo",
                    user_id=campaign.responsible_user_id.id,
                    summary=summary,
                    note=_("%s Recall Unit(s) still require attention.") % campaign.overdue_unit_count,
                    date_deadline=today,
                )
        return True


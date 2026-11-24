# -*- coding: utf-8 -*-
"""FleetWise-style Unit selection line with immutable snapshots and action traceability."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    _RECALL_INTERNAL_TOKEN,
    is_internal_recall_operation,
    require_recall_manager,
    require_recall_user,
    require_recall_viewer,
)


class FleetOneRecallUnitLine(models.Model):
    _name = "fleetone.recall.unit.line"
    _description = "FleetOne Recall Unit"
    _order = "planned_date, campaign_id, unit_id_snapshot, id"

    campaign_id = fields.Many2one(
        "fleetone.recall.campaign",
        required=True,
        ondelete="cascade",
        index=True,
    )
    company_id = fields.Many2one(
        related="campaign_id.company_id",
        store=True,
        readonly=True,
        index=True,
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        required=True,
        ondelete="restrict",
        index=True,
        check_company=True,
        domain="[('fleetone_unit_id', '!=', False)]",
    )
    _uniq_campaign_vehicle = models.Constraint(
        "UNIQUE(campaign_id, vehicle_id)",
        "A Unit can only appear once in the same Recall Campaign.",
    )

    current_unit_id = fields.Char(related="vehicle_id.fleetone_unit_id", store=True, readonly=True, index=True)
    unit_id_snapshot = fields.Char(readonly=True, copy=False, index=True)
    license_plate_snapshot = fields.Char(readonly=True, copy=False)
    model_snapshot = fields.Char(readonly=True, copy=False)
    driver_id = fields.Many2one(
        "fleetone.driver",
        string="Employee / Driver Snapshot",
        ondelete="restrict",
        readonly=True,
        copy=False,
    )
    department_id = fields.Many2one(
        "fleetone.department",
        string="Department Snapshot",
        ondelete="restrict",
        readonly=True,
        copy=False,
    )
    location_id = fields.Many2one(
        "fleetone.location",
        string="Location Snapshot",
        ondelete="restrict",
        readonly=True,
        copy=False,
    )
    planned_date = fields.Date(
        string="Planned Date",
        index=True,
    )
    state = fields.Selection(
        [
            ("pending", "Pending"),
            ("action_created", "Action Created"),
            ("completed", "Completed"),
            ("skipped", "Skipped"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        default="pending",
        readonly=True,
        copy=False,
        index=True,
    )
    generated_ro_id = fields.Many2one(
        "fleetone.repair.order",
        string="Generated Repair Order",
        ondelete="set null",
        readonly=True,
        copy=False,
        index=True,
    )
    generated_tickler_id = fields.Many2one(
        "fleetone.vehicle.tickler",
        string="Generated Tickler",
        ondelete="set null",
        readonly=True,
        copy=False,
        index=True,
    )
    generated_reference = fields.Char(
        string="Generated Action Reference",
        readonly=True,
        copy=False,
        index=True,
        help="Immutable display reference captured when the Recall action was generated.",
    )
    generated_at = fields.Datetime(readonly=True, copy=False, index=True)
    generated_by_id = fields.Many2one("res.users", readonly=True, copy=False, ondelete="restrict")
    completed_date = fields.Datetime(readonly=True, copy=False, index=True)
    skip_reason = fields.Text(readonly=True, copy=False)
    skipped_at = fields.Datetime(readonly=True, copy=False)
    skipped_by_id = fields.Many2one("res.users", readonly=True, copy=False, ondelete="restrict")
    action_type = fields.Selection(
        related="campaign_id.action_type",
        store=True,
        readonly=True,
    )
    campaign_state = fields.Selection(
        related="campaign_id.state",
        store=True,
        readonly=True,
        string='Campaign State',
    )
    is_overdue = fields.Boolean(compute="_compute_is_overdue")

    @api.depends("planned_date", "campaign_id.target_date", "state")
    def _compute_is_overdue(self):
        today = fields.Date.context_today(self)
        for line in self:
            due = line.planned_date or line.campaign_id.target_date
            line.is_overdue = bool(
                due
                and due < today
                and line.state in ("pending", "action_created")
            )

    @api.model
    def _snapshot_values(self, vehicle):
        return {
            "unit_id_snapshot": vehicle.fleetone_unit_id or vehicle.display_name,
            "license_plate_snapshot": vehicle.license_plate or False,
            "model_snapshot": vehicle.model_id.display_name if vehicle.model_id else False,
            "driver_id": vehicle.fleetone_driver_id.id if vehicle.fleetone_driver_id else False,
            "department_id": vehicle.fleetone_department_id.id if vehicle.fleetone_department_id else False,
            "location_id": vehicle.fleetone_location_id.id if vehicle.fleetone_location_id else False,
        }

    @api.model_create_multi
    def create(self, vals_list):
        require_recall_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("state", "pending") != "pending":
                raise AccessError(_("Recall Unit lines must be created in Pending state."))
            campaign = self.env["fleetone.recall.campaign"].browse(vals.get("campaign_id")).exists()
            vehicle = self.env["fleet.vehicle"].browse(vals.get("vehicle_id")).exists()
            if not campaign or not vehicle:
                raise ValidationError(_("Recall Campaign and Unit are required."))
            if campaign.state != "draft" or campaign.generation_sealed:
                raise AccessError(_("Recall Units may only be added while the Campaign is Draft."))
            vals.update(self._snapshot_values(vehicle))
            vals.setdefault("planned_date", campaign.target_date)
            prepared.append(vals)
        records = super().create(prepared)
        records._check_business_scope()
        for line in records:
            line.campaign_id._create_event(
                "unit_added",
                _("Unit %s added to Recall Campaign.") % line.unit_id_snapshot,
                unit_line=line,
            )
        return records

    def write(self, vals):
        internal = is_internal_recall_operation(self.env)
        if not internal:
            require_recall_user(self.env)
            protected = {
                "campaign_id",
                "company_id",
                "vehicle_id",
                "unit_id_snapshot",
                "license_plate_snapshot",
                "model_snapshot",
                "driver_id",
                "department_id",
                "location_id",
                "state",
                "generated_ro_id",
                "generated_tickler_id",
                "generated_reference",
                "generated_at",
                "generated_by_id",
                "completed_date",
                "skip_reason",
                "skipped_at",
                "skipped_by_id",
            }
            if protected.intersection(vals):
                raise AccessError(_("Recall Unit identity, snapshots, and lifecycle are workflow-controlled."))
            if any(line.campaign_id.state not in ("draft", "ready") for line in self):
                raise AccessError(_("Recall Unit scheduling cannot be edited after generation has started."))
        result = super().write(vals)
        self._check_business_scope()
        return result

    def unlink(self):
        require_recall_manager(self.env)
        for line in self:
            if line.campaign_id.state != "draft" or line.campaign_id.generation_sealed:
                raise UserError(_("Recall Units can only be removed while the Campaign is Draft."))
            if line.generated_ro_id or line.generated_tickler_id:
                raise UserError(_("A Recall Unit with generated operational evidence cannot be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(_fleetone_recall_internal_token=_RECALL_INTERNAL_TOKEN).write(vals)

    @api.constrains(
        "campaign_id",
        "vehicle_id",
        "generated_ro_id",
        "generated_tickler_id",
        "action_type",
    )
    def _check_business_scope(self):
        for line in self:
            campaign = line.campaign_id
            vehicle = line.vehicle_id
            if vehicle.company_id != campaign.company_id:
                raise ValidationError(_("Recall Unit and Campaign must belong to the same company."))
            if vehicle.model_id != campaign.model_id:
                raise ValidationError(_("Recall Unit must match the Campaign Vehicle Model."))
            if not vehicle.model_id or vehicle.model_id.brand_id != campaign.manufacturer_id:
                raise ValidationError(_("Recall Unit must match the Campaign Manufacturer."))
            if not vehicle.fleetone_unit_id:
                raise ValidationError(_("Only managed FleetOne Units can be selected for a Recall Campaign."))
            if line.generated_ro_id and line.generated_tickler_id:
                raise ValidationError(_("A Recall Unit cannot own both a Repair Order and a Tickler action."))
            if line.generated_ro_id:
                if campaign.action_type != "repair_order":
                    raise ValidationError(_("Generated Repair Order conflicts with the Campaign action type."))
                if line.generated_ro_id.vehicle_id != vehicle:
                    raise ValidationError(_("Generated Repair Order must belong to the same Unit."))
            if line.generated_tickler_id:
                if campaign.action_type != "tickler":
                    raise ValidationError(_("Generated Tickler conflicts with the Campaign action type."))
                if line.generated_tickler_id.vehicle_id != vehicle:
                    raise ValidationError(_("Generated Tickler must belong to the same Unit."))

    def _source_state(self):
        self.ensure_one()
        if self.campaign_id.state == "cancelled":
            return "cancelled"
        if self.generated_ro_id:
            if self.generated_ro_id.state == "closed":
                return "completed"
            if self.generated_ro_id.state == "cancelled":
                return "cancelled"
            return "action_created"
        if self.generated_tickler_id:
            if self.generated_tickler_id.state == "done":
                return "completed"
            if self.generated_tickler_id.state == "cancelled":
                return "cancelled"
            return "action_created"
        return self.state if self.state in ("skipped", "cancelled") else "pending"

    def _sync_status_from_source(self):
        """Synchronize generated-action state without imposing a Recall UI role.

        Repair/Tickler owners and scheduled jobs may legitimately trigger this
        bridge. Authorization of their source operation remains with the owning
        addon; this helper only updates Recall-owned evidence.
        """
        for line in self:
            source_before = line.generated_ro_id or line.generated_tickler_id
            new_state = line._source_state()
            values = {}
            if new_state != line.state:
                values["state"] = new_state
            if new_state == "completed" and not line.completed_date:
                values["completed_date"] = fields.Datetime.now()
            elif new_state != "completed" and line.completed_date:
                values["completed_date"] = False
            if values:
                old_state = line.state
                line._internal_write(values)
                line.campaign_id._create_event(
                    "unit_status",
                    _("Unit %s status changed from %s to %s.")
                    % (line.unit_id_snapshot, old_state, new_state),
                    unit_line=line,
                    source=source_before,
                )
        self.mapped("campaign_id")._try_mark_ready_to_close()
        return True

    def action_sync_status(self):
        require_recall_viewer(self.env)
        return self._sync_status_from_source()

    def action_generate_action(self):
        self.ensure_one()
        require_recall_user(self.env)
        if self.state != "pending":
            raise UserError(_("Only Pending Recall Units can generate a new action."))
        campaign = self.campaign_id
        if campaign.state not in ("ready", "active"):
            raise UserError(_("The Recall Campaign must be Ready or Active."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Generate Recall Action"),
            "res_model": "fleetone.recall.create.actions.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_campaign_id": campaign.id,
                "default_line_ids": [(6, 0, self.ids)],
                "default_planned_date": self.planned_date or campaign.target_date,
                "default_responsible_user_id": campaign.responsible_user_id.id,
            },
        }

    def action_bulk_generate_actions(self):
        require_recall_user(self.env)
        if not self:
            return False
        campaigns = self.mapped("campaign_id")
        if len(campaigns) != 1:
            raise UserError(_("Bulk generation must use Recall Units from one Campaign only."))
        lines = self.filtered(lambda line: line.state == "pending")
        if not lines:
            raise UserError(_("Select at least one Pending Recall Unit."))
        campaign = campaigns
        if campaign.state not in ("ready", "active"):
            raise UserError(_("The Recall Campaign must be Ready or Active."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Generate Recall Actions"),
            "res_model": "fleetone.recall.create.actions.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_campaign_id": campaign.id,
                "default_line_ids": [(6, 0, lines.ids)],
                "default_planned_date": campaign.target_date,
                "default_responsible_user_id": campaign.responsible_user_id.id,
            },
        }

    def action_open_skip_wizard(self):
        require_recall_manager(self.env)
        lines = self.filtered(lambda line: line.state == "pending")
        if not lines or len(lines) != len(self):
            raise UserError(_("Only Pending Recall Units without generated actions can be skipped."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Skip Recall Unit"),
            "res_model": "fleetone.recall.skip.unit.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_line_ids": [(6, 0, lines.ids)]},
        }

    def action_open_generated(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        source = self.generated_ro_id or self.generated_tickler_id
        if not source:
            raise UserError(_("No generated operational action is linked to this Recall Unit."))
        return {
            "type": "ir.actions.act_window",
            "res_model": source._name,
            "res_id": source.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_vehicle(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleet.vehicle",
            "res_id": self.vehicle_id.id,
            "view_mode": "form",
            "target": "current",
        }


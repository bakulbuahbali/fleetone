# -*- coding: utf-8 -*-
"""Generate Recall-owned handoffs into canonical Repair or Tickler owners."""

from odoo import Command, fields, models, _
from odoo.exceptions import UserError, ValidationError

from ..models.common import _RECALL_INTERNAL_TOKEN, require_recall_user


class FleetOneRecallCreateActionsWizard(models.TransientModel):
    _name = "fleetone.recall.create.actions.wizard"
    _description = "Generate Recall Repair Orders or Ticklers"

    campaign_id = fields.Many2one(
        "fleetone.recall.campaign",
        required=True,
        readonly=True,
        ondelete="cascade",
    )
    action_type = fields.Selection(related="campaign_id.action_type", readonly=True)
    line_ids = fields.Many2many(
        "fleetone.recall.unit.line",
        "fo_recall_action_line_rel",
        "wizard_id",
        "line_id",
        string="Recall Units",
        required=True,
    )
    planned_date = fields.Date(string="Action Due / Planned Date")
    responsible_user_id = fields.Many2one(
        "res.users",
        string="Responsible User",
        required=True,
        default=lambda self: self.env.user,
        domain="[('share', '=', False)]",
    )
    repair_type = fields.Selection(
        [("inside", "Inside Repair"), ("outside", "Outside Vendor Repair")],
        default=lambda self: self.env["fleetone.repair.order"]._default_repair_type(),
        string="Repair Type",
    )
    vendor_id = fields.Many2one(
        "fleetone.vendor",
        string="Outside Repair Vendor",
        domain="[('active', '=', True), ('is_outside_repair_vendor', '=', True)]",
    )
    open_after_generation = fields.Boolean(
        string="Open Generated Actions",
        default=True,
        help="Open draft Repair Orders or Ticklers through their canonical owner workflow after creation.",
    )

    def _validate_selection(self):
        self.ensure_one()
        require_recall_user(self.env)
        campaign = self.campaign_id
        if campaign.state not in ("ready", "active"):
            raise UserError(_("The Recall Campaign must be Ready or Active."))
        if not self.line_ids:
            raise UserError(_("Select at least one Recall Unit."))
        wrong = self.line_ids.filtered(
            lambda line: line.campaign_id != campaign or (line.state != "pending" and not (line.generated_ro_id or line.generated_tickler_id))
        )
        if wrong:
            raise UserError(_("Only Pending Units from this Recall Campaign can generate actions."))
        if campaign.action_type == "repair_order":
            if self.repair_type == "inside":
                missing_location = self.line_ids.filtered(
                    lambda line: not (line.location_id or line.vehicle_id.fleetone_location_id)
                )
                if missing_location:
                    raise UserError(
                        _("Inside Repair generation requires a Repair Location for every selected Unit. "
                          "Missing: %s")
                        % ", ".join(missing_location.mapped("unit_id_snapshot"))
                    )
            if self.repair_type == "outside" and not self.vendor_id:
                raise UserError(_("An Outside Repair requires a qualified repair vendor."))
            if self.repair_type == "inside" and self.vendor_id:
                raise UserError(_("Vendor is only used for Outside Repair recall actions."))
            if self.vendor_id and self.vendor_id.company_id != campaign.company_id:
                raise ValidationError(_("Outside Repair Vendor must belong to the Recall Campaign company."))

    def _create_repair_order(self, line):
        campaign = self.campaign_id
        values = {
            "company_id": campaign.company_id.id,
            "vehicle_id": line.vehicle_id.id,
            "repair_type": self.repair_type,
            "vendor_id": self.vendor_id.id if self.repair_type == "outside" else False,
            "department_id": line.department_id.id or line.vehicle_id.fleetone_department_id.id,
            "location_id": line.location_id.id or line.vehicle_id.fleetone_location_id.id,
            "responsible_user_id": self.responsible_user_id.id,
            "recall_campaign_id": campaign.id,
            "recall_unit_line_id": line.id,
            "job_ids": [
                Command.create(
                    {
                        "repair_code_id": campaign.repair_code_id.id,
                        "cost_code_id": campaign.repair_code_id.cost_code_id.id,
                        "component_category_id": campaign.repair_code_id.component_category_id.id,
                        "standard_hours": campaign.repair_code_id.estimated_hours,
                        "description": campaign.instructions,
                    }
                )
            ],
        }
        # Let Repair apply its own defaults, then enforce the exact selected type.
        order = self.env["fleetone.repair.order"].with_context(
            _fleetone_recall_internal_token=_RECALL_INTERNAL_TOKEN
        ).create(values)
        if self.open_after_generation:
            order.action_open()
        return order

    def _create_tickler(self, line):
        campaign = self.campaign_id
        tickler = self.env["fleetone.vehicle.tickler"].with_context(
            _fleetone_recall_internal_token=_RECALL_INTERNAL_TOKEN
        ).create(
            {
                "company_id": campaign.company_id.id,
                "vehicle_id": line.vehicle_id.id,
                "repair_code_id": campaign.repair_code_id.id,
                "name": campaign.subject,
                "tickler_type": "maintenance",
                "severity": "high",
                "priority": "2",
                "description": campaign.instructions,
                "owner_id": self.env.user.id,
                "responsible_id": self.responsible_user_id.id,
                "due_date": self.planned_date or line.planned_date or campaign.target_date,
                "ref_model": "fleetone.recall.unit.line",
                "ref_res_id": line.id,
                "recall_campaign_id": campaign.id,
                "recall_unit_line_id": line.id,
            }
        )
        if self.open_after_generation:
            tickler.action_open()
        return tickler

    def action_generate(self):
        self.ensure_one()
        self.campaign_id.check_access("write")
        self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)", ("fleetone.recall.campaign", self.campaign_id.id))
        self.campaign_id.invalidate_recordset()
        self.line_ids.invalidate_recordset()
        self._validate_selection()
        campaign = self.campaign_id
        generated = self.env["fleetone.repair.order"] if campaign.action_type == "repair_order" else self.env["fleetone.vehicle.tickler"]

        for line in self.line_ids.sorted(lambda record: record.id):
            existing = line.generated_ro_id if campaign.action_type == "repair_order" else line.generated_tickler_id
            if existing:
                generated |= existing
                continue
            source = (
                self._create_repair_order(line)
                if campaign.action_type == "repair_order"
                else self._create_tickler(line)
            )
            generated |= source
            values = {
                "state": "action_created",
                "generated_reference": source.display_name,
                "generated_at": fields.Datetime.now(),
                "generated_by_id": self.env.user.id,
                "completed_date": False,
            }
            if campaign.action_type == "repair_order":
                values["generated_ro_id"] = source.id
            else:
                values["generated_tickler_id"] = source.id
            line.with_context(_fleetone_recall_internal_token=_RECALL_INTERNAL_TOKEN).write(values)
            campaign._create_event(
                "action_created",
                _("%s created for Unit %s.") % (source.display_name, line.unit_id_snapshot),
                unit_line=line,
                source=source,
            )

        if campaign.state == "ready":
            campaign._internal_write({"state": "active"})
        if generated and not campaign.generation_sealed:
            campaign._internal_write({"generation_sealed": True, "generation_sealed_at": fields.Datetime.now()})
        campaign._try_mark_ready_to_close()

        if len(generated) == 1:
            return {
                "type": "ir.actions.act_window",
                "res_model": generated._name,
                "res_id": generated.id,
                "view_mode": "form",
                "target": "current",
            }
        return {
            "type": "ir.actions.act_window",
            "name": _("Generated Recall Actions"),
            "res_model": generated._name,
            "view_mode": "list,form",
            "domain": [("id", "in", generated.ids)],
        }


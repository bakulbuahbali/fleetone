



# -*- coding: utf-8 -*-
"""Inspection results and maintenance-finding handoff to Tickler."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_trip_operation, require_trip_user


class FleetOneTripInspectionLine(models.Model):
    _name = "fleetone.trip.inspection.line"
    _description = "FleetOne Trip Inspection Line"
    _order = "sequence, id"

    inspection_id = fields.Many2one("fleetone.trip.inspection", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="inspection_id.company_id", store=True, readonly=True, index=True)
    inspection_state = fields.Selection(related="inspection_id.state", store=True, readonly=True)
    sequence = fields.Integer(default=10)
    template_line_id = fields.Many2one("fleetone.trip.inspection.template.line", ondelete="set null")
    name = fields.Char(required=True)
    category = fields.Selection(
        [("safety", "Safety"), ("lights", "Lights"), ("brakes", "Brakes"), ("tires", "Tires"), ("fluids", "Fluids"), ("body", "Body"), ("documents", "Documents"), ("other", "Other")],
        default="safety",
        required=True,
    )
    required = fields.Boolean(default=True)
    result = fields.Selection(
        [("unchecked", "Unchecked"), ("pass", "Pass"), ("fail", "Fail"), ("na", "N/A")],
        default="unchecked",
        required=True,
        index=True,
    )
    comment = fields.Char()
    repair_code_id = fields.Many2one("fleetone.pm.repair.code", ondelete="restrict", domain="[('active', '=', True)]")
    tickler_id = fields.Many2one("fleetone.vehicle.tickler", readonly=True, copy=False, ondelete="set null")

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_trip_operation(self.env):
            require_trip_user(self.env)
            for vals in vals_list:
                inspection = self.env["fleetone.trip.inspection"].browse(vals.get("inspection_id")).exists()
                if not inspection or inspection.state != "draft":
                    raise UserError(_("Inspection lines can be added only to a Draft inspection."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_trip_operation(self.env):
            require_trip_user(self.env)
            if any(line.inspection_id.state != "draft" for line in self):
                raise AccessError(_("Posted inspection lines are immutable."))
            if "tickler_id" in vals:
                raise AccessError(_("Tickler provenance is controlled by the inspection workflow."))
        return super().write(vals)

    def unlink(self):
        require_trip_user(self.env)
        if any(line.inspection_id.state != "draft" for line in self):
            raise UserError(_("Posted inspection lines cannot be deleted."))
        return super().unlink()

    def action_create_tickler(self):
        require_trip_user(self.env)
        for line in self:
            if line.inspection_id.state != "posted":
                raise UserError(_("Post the inspection before creating maintenance findings."))
            if line.result != "fail":
                raise UserError(_("Only failed inspection items can create a Tickler."))
            if line.tickler_id:
                continue
            if not line.repair_code_id:
                raise ValidationError(_("A Repair Code is required before a failed inspection item can create a Tickler."))
            if not self.env.user.has_group("fleetone_tickler.group_fleetone_tickler_user"):
                raise AccessError(_("Creating a Tickler also requires the FleetOne Tickler User role."))

            inspection = line.inspection_id
            trip = inspection.trip_id
            values = {
                "name": _("Trip inspection finding: %s") % line.name,
                "company_id": inspection.company_id.id,
                "vehicle_id": inspection.vehicle_id.id,
                "repair_code_id": line.repair_code_id.id,
                "tickler_type": "pretrip" if inspection.inspection_type == "pretrip" else "inspection",
                "severity": "high" if line.category in ("brakes", "tires", "safety") else "medium",
                "priority": "2",
                "description": line.comment or line.name,
                "owner_id": self.env.user.id,
                "responsible_id": trip.responsible_user_id.id,
                "due_date": fields.Date.context_today(self),
                "ref_model": "fleetone.trip.inspection.line",
                "ref_res_id": line.id,
                "trip_id": trip.id,
                "trip_inspection_id": inspection.id,
                "trip_inspection_line_id": line.id,
            }
            tickler = self.env["fleetone.vehicle.tickler"].with_context(**internal_context()).create(values)
            tickler.action_open()
            line.with_context(**internal_context()).write({"tickler_id": tickler.id})
            trip._create_event("inspection", _("Tickler created from failed inspection item: %s") % line.name, inspection=inspection)
        return True





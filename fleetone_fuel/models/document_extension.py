


# -*- coding: utf-8 -*-
"""FleetOne Documents bridge for Fuel Ticket evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneDocumentTypeFuel(models.Model):
    _inherit = "fleetone.document.type"

    applies_to = fields.Selection(selection_add=[("fuel", "Fuel")], ondelete={"fuel": "set default"})


class FleetOneDocumentFuel(models.Model):
    _inherit = "fleetone.document"

    document_scope = fields.Selection(selection_add=[("fuel", "Fuel")], ondelete={"fuel": "set default"})
    target_kind = fields.Selection(selection_add=[("fuel_ticket", "Fuel Ticket")], ondelete={"fuel_ticket": "set null"})
    fuel_ticket_id = fields.Many2one("fleetone.fuel.ticket", string="Fuel Ticket", index=True, tracking=True, ondelete="set null")

    @api.depends(
        "fuel_ticket_id", "fluid_ticket_id", "vehicle_id", "driver_profile_id", "driver_id",
        "component_id", "driver_license_id", "driver_certification_id", "driver_medical_id",
        "driver_training_id", "unit_license_id", "vehicle_license_id", "permit_id",
        "stock_picking_id", "partner_id",
    )
    def _compute_target_descriptor(self):
        super()._compute_target_descriptor()
        for rec in self.filtered("fuel_ticket_id"):
            rec.target_kind = "fuel_ticket"
            rec.target_display_name = rec.fuel_ticket_id.display_name

    @api.model
    def _prepare_predecessor_links(self, values):
        vals = super()._prepare_predecessor_links(values)
        if vals.get("fuel_ticket_id"):
            ticket = self.env["fleetone.fuel.ticket"].browse(vals["fuel_ticket_id"]).exists()
            if ticket:
                vals.setdefault("company_id", ticket.company_id.id)
                vals.setdefault("vehicle_id", ticket.vehicle_id.id)
                if vals.get("document_scope") in (False, "global", None):
                    vals["document_scope"] = "fuel"
                vals.setdefault("reference", ticket.name)
        return vals

    def write(self, vals):
        if "fuel_ticket_id" in vals:
            for rec in self:
                if rec.state != "draft" and not (self.env.is_superuser() or self.env.user.has_group("fleetone_documents.group_document_manager")):
                    raise AccessError(_("Only a FleetOne Document Manager may reassign a non-draft Fuel document."))
        return super().write(vals)

    @api.constrains("company_id", "fuel_ticket_id")
    def _check_fuel_ticket_company(self):
        for rec in self:
            if rec.fuel_ticket_id and rec.fuel_ticket_id.company_id != rec.company_id:
                raise ValidationError(_("Fuel Ticket company must match the Document company."))

    @api.constrains("document_scope", "fuel_ticket_id")
    def _check_fuel_scope_target(self):
        for rec in self:
            if rec.document_scope == "fuel" and not rec.fuel_ticket_id:
                raise ValidationError(_("Fuel-scoped documents require a Fuel Ticket."))


class MailActivityFuel(models.Model):
    _inherit = "mail.activity"

    fleetone_document_scope = fields.Selection(selection_add=[("fuel", "Fuel")], ondelete={"fuel": "set null"})

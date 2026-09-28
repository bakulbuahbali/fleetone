
# -*- coding: utf-8 -*-
"""FleetOne Documents bridge for Fluid Ticket evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneDocumentTypeFluid(models.Model):
    _inherit = "fleetone.document.type"

    applies_to = fields.Selection(
        selection_add=[("fluid", "Fluid")],
        ondelete={"fluid": "set default"},
    )


class FleetOneDocumentFluid(models.Model):
    _inherit = "fleetone.document"

    document_scope = fields.Selection(
        selection_add=[("fluid", "Fluid")],
        ondelete={"fluid": "set default"},
    )
    target_kind = fields.Selection(
        selection_add=[("fluid_ticket", "Fluid Ticket")],
        ondelete={"fluid_ticket": "set null"},
    )
    fluid_ticket_id = fields.Many2one(
        "fleetone.fluid.ticket",
        string="Fluid Ticket",
        index=True,
        tracking=True,
        ondelete="set null",
    )

    @api.depends(
        "fluid_ticket_id",
        "vehicle_id",
        "driver_profile_id",
        "driver_id",
        "component_id",
        "driver_license_id",
        "driver_certification_id",
        "driver_medical_id",
        "driver_training_id",
        "unit_license_id",
        "vehicle_license_id",
        "permit_id",
        "stock_picking_id",
        "partner_id",
    )
    def _compute_target_descriptor(self):
        super()._compute_target_descriptor()
        for record in self.filtered("fluid_ticket_id"):
            record.target_kind = "fluid_ticket"
            record.target_display_name = record.fluid_ticket_id.display_name

    @api.model
    def _prepare_predecessor_links(self, values):
        vals = super()._prepare_predecessor_links(values)
        if vals.get("fluid_ticket_id"):
            ticket = self.env["fleetone.fluid.ticket"].browse(vals["fluid_ticket_id"]).exists()
            if ticket:
                vals.setdefault("company_id", ticket.company_id.id)
                vals.setdefault("vehicle_id", ticket.vehicle_id.id)
                if ticket.component_id:
                    vals.setdefault("component_id", ticket.component_id.id)
                if vals.get("document_scope") in (False, "global", None):
                    vals["document_scope"] = "fluid"
                vals.setdefault("reference", ticket.name)
        return vals

    def write(self, vals):
        if "fluid_ticket_id" in vals:
            for record in self:
                if record.state != "draft" and not (
                    self.env.is_superuser()
                    or self.env.user.has_group("fleetone_documents.group_document_manager")
                ):
                    raise AccessError(_("Only a FleetOne Document Manager may reassign a non-draft Fluid document."))
        return super().write(vals)

    @api.constrains("company_id", "fluid_ticket_id")
    def _check_fluid_ticket_company(self):
        for record in self:
            if record.fluid_ticket_id and record.fluid_ticket_id.company_id != record.company_id:
                raise ValidationError(_("Fluid Ticket company must match the Document company."))

    @api.constrains("document_scope", "fluid_ticket_id")
    def _check_fluid_scope_target(self):
        for record in self:
            if record.document_scope == "fluid" and not record.fluid_ticket_id:
                raise ValidationError(_("Fluid-scoped documents require a Fluid Ticket."))


class MailActivityFluid(models.Model):
    _inherit = "mail.activity"

    fleetone_document_scope = fields.Selection(
        selection_add=[("fluid", "Fluid")],
        ondelete={"fluid": "set null"},
    )


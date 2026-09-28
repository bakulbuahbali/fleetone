# -*- coding: utf-8 -*-
"""Digital-document bridges for addon #9 Unit License & Permit records."""

from odoo import _, fields, models


def _document_defaults(record, relation_field):
    values = {
        "default_document_scope": "license",
        f"default_{relation_field}": record.id,
    }
    if "company_id" in record._fields and record.company_id:
        values["default_company_id"] = record.company_id.id
    if "vehicle_id" in record._fields and record.vehicle_id:
        values["default_vehicle_id"] = record.vehicle_id.id
    if "partner_id" in record._fields and record.partner_id:
        values["default_partner_id"] = record.partner_id.id
    return values


def _document_action(record, relation_field, title):
    return {
        "type": "ir.actions.act_window",
        "name": title,
        "res_model": "fleetone.document",
        "view_mode": "list,form",
        "domain": [(relation_field, "=", record.id)],
        "context": _document_defaults(record, relation_field),
    }


class FleetoneUnitLicense(models.Model):
    _inherit = "fleetone.unit.license"

    fleetone_document_ids = fields.One2many(
        "fleetone.document", "unit_license_id", string="Digital Documents"
    )
    fleetone_document_count = fields.Integer(
        compute="_compute_fleetone_document_count", string="Documents"
    )

    def _compute_fleetone_document_count(self):
        for record in self:
            record.fleetone_document_count = len(record.fleetone_document_ids)

    def action_view_fleetone_documents(self):
        self.ensure_one()
        return _document_action(self, "unit_license_id", _("Unit License / Permit Documents"))

    def action_create_fleetone_document(self):
        action = self.action_view_fleetone_documents()
        action["view_mode"] = "form"
        action["views"] = [(False, "form")]
        return action


class FleetoneVehicleLicense(models.Model):
    _inherit = "fleetone.vehicle.license"

    fleetone_document_ids = fields.One2many(
        "fleetone.document", "vehicle_license_id", string="Digital Documents"
    )
    fleetone_document_count = fields.Integer(
        compute="_compute_fleetone_document_count", string="Documents"
    )

    def _compute_fleetone_document_count(self):
        for record in self:
            record.fleetone_document_count = len(record.fleetone_document_ids)

    def action_view_fleetone_documents(self):
        self.ensure_one()
        return _document_action(self, "vehicle_license_id", _("Vehicle License Documents"))

    def action_create_fleetone_document(self):
        action = self.action_view_fleetone_documents()
        action["view_mode"] = "form"
        action["views"] = [(False, "form")]
        return action


class FleetonePermit(models.Model):
    _inherit = "fleetone.permit"

    fleetone_document_ids = fields.One2many(
        "fleetone.document", "permit_id", string="Digital Documents"
    )
    fleetone_document_count = fields.Integer(
        compute="_compute_fleetone_document_count", string="Documents"
    )

    def _compute_fleetone_document_count(self):
        for record in self:
            record.fleetone_document_count = len(record.fleetone_document_ids)

    def action_view_fleetone_documents(self):
        self.ensure_one()
        return _document_action(self, "permit_id", _("Permit Documents"))

    def action_create_fleetone_document(self):
        action = self.action_view_fleetone_documents()
        action["view_mode"] = "form"
        action["views"] = [(False, "form")]
        return action


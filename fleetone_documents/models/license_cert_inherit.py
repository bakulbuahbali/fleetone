# -*- coding: utf-8 -*-
"""Digital-document bridges for addon #8 License & Certification evidence."""

from odoo import _, api, fields, models


def _document_defaults(record, relation_field):
    """Build stable defaults without assuming optional bridge fields exist."""
    values = {
        "default_document_scope": "license",
        f"default_{relation_field}": record.id,
    }
    if "company_id" in record._fields and record.company_id:
        values["default_company_id"] = record.company_id.id
    if "driver_id" in record._fields and record.driver_id:
        if record._fields["driver_id"].comodel_name == "fleetone.driver":
            values["default_driver_profile_id"] = record.driver_id.id
            if record.driver_id.employee_id:
                values["default_driver_id"] = record.driver_id.employee_id.id
    if "employee_id" in record._fields and record.employee_id:
        values["default_driver_id"] = record.employee_id.id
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


class FleetoneDriverLicense(models.Model):
    _inherit = "fleetone.driver.license"

    fleetone_document_ids = fields.One2many(
        "fleetone.document", "driver_license_id", string="Digital Documents"
    )
    fleetone_document_count = fields.Integer(
        compute="_compute_fleetone_document_count", string="Documents"
    )

    def _compute_fleetone_document_count(self):
        for record in self:
            record.fleetone_document_count = len(record.fleetone_document_ids)

    def action_view_fleetone_documents(self):
        self.ensure_one()
        return _document_action(self, "driver_license_id", _("Driver License Documents"))

    def action_create_fleetone_document(self):
        action = self.action_view_fleetone_documents()
        action["view_mode"] = "form"
        action["views"] = [(False, "form")]
        return action


class FleetoneDriverCertification(models.Model):
    _inherit = "fleetone.driver.certification"

    fleetone_document_ids = fields.One2many(
        "fleetone.document", "driver_certification_id", string="Digital Documents"
    )
    fleetone_document_count = fields.Integer(
        compute="_compute_fleetone_document_count", string="Documents"
    )

    def _compute_fleetone_document_count(self):
        for record in self:
            record.fleetone_document_count = len(record.fleetone_document_ids)

    def action_view_fleetone_documents(self):
        self.ensure_one()
        return _document_action(
            self, "driver_certification_id", _("Driver Certification Documents")
        )

    def action_create_fleetone_document(self):
        action = self.action_view_fleetone_documents()
        action["view_mode"] = "form"
        action["views"] = [(False, "form")]
        return action


class FleetoneDriverMedical(models.Model):
    _inherit = "fleetone.driver.medical"

    fleetone_document_ids = fields.One2many(
        "fleetone.document", "driver_medical_id", string="Digital Documents"
    )
    fleetone_document_count = fields.Integer(
        compute="_compute_fleetone_document_count", string="Documents"
    )
    documents_document_ref_id = fields.Many2one(
        "fleetone.document",
        string="Primary Documents Record",
        compute="_compute_documents_document_ref_id",
        inverse="_inverse_documents_document_ref_id",
        help=(
            "Typed addon #10 bridge for the integer handoff field created by addon #8. "
            "The original documents_document_id field is preserved unchanged."
        ),
    )

    def _compute_fleetone_document_count(self):
        for record in self:
            record.fleetone_document_count = len(record.fleetone_document_ids)

    @api.depends("documents_document_id")
    def _compute_documents_document_ref_id(self):
        document_model = self.env["fleetone.document"]
        for record in self:
            document = (
                document_model.browse(record.documents_document_id).exists()
                if record.documents_document_id
                else document_model.browse()
            )
            record.documents_document_ref_id = document[:1]

    def _inverse_documents_document_ref_id(self):
        for record in self:
            record.documents_document_id = record.documents_document_ref_id.id or 0

    def action_view_fleetone_documents(self):
        self.ensure_one()
        return _document_action(self, "driver_medical_id", _("Medical / Screening Documents"))

    def action_create_fleetone_document(self):
        action = self.action_view_fleetone_documents()
        action["view_mode"] = "form"
        action["views"] = [(False, "form")]
        return action


class FleetoneDriverTraining(models.Model):
    _inherit = "fleetone.driver.training"

    fleetone_document_ids = fields.One2many(
        "fleetone.document", "driver_training_id", string="Digital Documents"
    )
    fleetone_document_count = fields.Integer(
        compute="_compute_fleetone_document_count", string="Documents"
    )

    def _compute_fleetone_document_count(self):
        for record in self:
            record.fleetone_document_count = len(record.fleetone_document_ids)

    def action_view_fleetone_documents(self):
        self.ensure_one()
        return _document_action(self, "driver_training_id", _("Training Documents"))

    def action_create_fleetone_document(self):
        action = self.action_view_fleetone_documents()
        action["view_mode"] = "form"
        action["views"] = [(False, "form")]
        return action


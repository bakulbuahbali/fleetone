# -*- coding: utf-8 -*-
"""Compatibility registers reclaimed from FleetOne Driver (#7).

Driver originally contained ``fleetone.driver.document.type`` and
``fleetone.driver.document``.  Addon #7 deliberately handed those identities to
addon #10.  They are implemented here as read-only SQL compatibility views over
the canonical Documents engine, so no second document or document-type engine is
created.
"""

from odoo import _, api, fields, models, tools
from odoo.exceptions import AccessError, ValidationError


class FleetoneDriverDocumentType(models.Model):
    _name = "fleetone.driver.document.type"
    _description = "FleetOne Driver Document Type Compatibility Register"
    _auto = False
    _rec_name = "name"
    _order = "sequence, name, id"

    name = fields.Char(readonly=True)
    code = fields.Char(readonly=True)
    active = fields.Boolean(readonly=True)
    company_id = fields.Many2one("res.company", readonly=True)
    sequence = fields.Integer(readonly=True)
    require_expiry = fields.Boolean(string="Require Expiry", readonly=True)
    require_number = fields.Boolean(string="Require Number", readonly=True)
    default_reminder_days = fields.Integer(readonly=True)
    note = fields.Text(readonly=True)
    canonical_type_id = fields.Many2one(
        "fleetone.document.type",
        string="Canonical Document Type",
        readonly=True,
    )

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            """
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    t.id AS id,
                    t.name AS name,
                    t.code AS code,
                    t.active AS active,
                    t.company_id AS company_id,
                    t.sequence AS sequence,
                    t.requires_expiry AS require_expiry,
                    t.requires_reference AS require_number,
                    t.default_reminder_days AS default_reminder_days,
                    t.note AS note,
                    t.id AS canonical_type_id
                FROM fleetone_document_type t
                WHERE t.applies_to IN ('driver', 'global')
                   OR t.category IN ('driver', 'license', 'certificate')
            )
            """ % self._table
        )

    def action_open_canonical_type(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.name,
            "res_model": "fleetone.document.type",
            "res_id": self.canonical_type_id.id,
            "view_mode": "form",
            "target": "current",
        }

    @api.model_create_multi
    def create(self, vals_list):
        raise AccessError(
            _("Driver Document Type is a compatibility register. Create the type in FleetOne Documents.")
        )

    def write(self, vals):
        raise AccessError(
            _("Driver Document Type is read-only. Maintain the canonical FleetOne Document Type.")
        )

    def unlink(self):
        raise AccessError(
            _("Driver Document Type is read-only. Archive the canonical FleetOne Document Type instead.")
        )


class FleetoneDriverDocument(models.Model):
    _name = "fleetone.driver.document"
    _description = "FleetOne Driver Document Compatibility Register"
    _auto = False
    _rec_name = "display_name"
    _order = "expiry_date asc, id desc"

    active = fields.Boolean(readonly=True)
    company_id = fields.Many2one("res.company", readonly=True)
    document_number = fields.Char(readonly=True)
    driver_id = fields.Many2one("fleetone.driver", readonly=True)
    employee_id = fields.Many2one("hr.employee", readonly=True)
    type_id = fields.Many2one("fleetone.driver.document.type", readonly=True)
    issue_date = fields.Date(readonly=True)
    expiry_date = fields.Date(readonly=True)
    days_to_expire = fields.Integer(readonly=True)
    is_expired = fields.Boolean(readonly=True)
    issuing_authority = fields.Char(readonly=True)
    notes = fields.Text(readonly=True)
    reminder_days = fields.Integer(readonly=True)
    reminder_date = fields.Date(readonly=True)
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("valid", "Valid"),
            ("expired", "Expired"),
            ("cancel", "Cancelled"),
        ],
        readonly=True,
    )
    display_name = fields.Char(readonly=True)
    canonical_document_id = fields.Many2one(
        "fleetone.document",
        string="Canonical Document",
        readonly=True,
    )
    attachment_ids = fields.Many2many(
        "ir.attachment",
        string="Attachments",
        compute="_compute_attachment_ids",
        readonly=True,
    )

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            """
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    d.id AS id,
                    d.active AS active,
                    d.company_id AS company_id,
                    d.doc_no AS document_number,
                    d.driver_profile_id AS driver_id,
                    d.driver_id AS employee_id,
                    d.doc_type_id AS type_id,
                    COALESCE(d.valid_from, d.issue_date, d.date_document) AS issue_date,
                    d.valid_to AS expiry_date,
                    d.days_to_expire AS days_to_expire,
                    d.is_expired AS is_expired,
                    d.issuer AS issuing_authority,
                    d.note AS notes,
                    d.reminder_days AS reminder_days,
                    CASE
                        WHEN d.valid_to IS NULL THEN NULL
                        ELSE d.valid_to - d.reminder_days
                    END AS reminder_date,
                    CASE
                        WHEN d.state = 'active' THEN 'valid'
                        WHEN d.state = 'expired' THEN 'expired'
                        WHEN d.state IN ('archived', 'cancel') THEN 'cancel'
                        ELSE 'draft'
                    END AS state,
                    CASE
                        WHEN COALESCE(d.reference, '') <> '' THEN
                            COALESCE(d.doc_no, '') || ' - ' || COALESCE(d.name, '') || ' - ' || d.reference
                        ELSE
                            COALESCE(d.doc_no, '') || ' - ' || COALESCE(d.name, '')
                    END AS display_name,
                    d.id AS canonical_document_id
                FROM fleetone_document d
                WHERE d.driver_profile_id IS NOT NULL
                   OR d.driver_id IS NOT NULL
                   OR d.document_scope = 'driver'
            )
            """ % self._table
        )

    def _compute_attachment_ids(self):
        for record in self:
            record.attachment_ids = record.canonical_document_id.line_ids.mapped("attachment_id")

    # Original Driver handoff method names retained as compatibility API.
    def _check_dates(self):
        for record in self:
            if record.issue_date and record.expiry_date and record.expiry_date < record.issue_date:
                raise ValidationError(_("Expiry Date cannot be earlier than Issue Date."))
        return True

    def _check_type_requirements(self):
        for record in self:
            document = record.canonical_document_id
            if document.doc_type_id.requires_expiry and not document.valid_to:
                raise ValidationError(_("This document type requires an expiry date."))
            if document.doc_type_id.requires_reference and not document.reference:
                raise ValidationError(_("This document type requires a reference."))
        return True

    def _compute_days_to_expire(self):
        return True

    def _compute_display_name(self):
        return True

    def _compute_is_expired(self):
        return True

    def _compute_reminder_date(self):
        return True

    @api.onchange("type_id")
    def _onchange_type_id(self):
        return

    def _prepare_expiry_alert_payload(self):
        self.ensure_one()
        return {
            "driver_document_id": self.id,
            "document_id": self.canonical_document_id.id,
            "driver_id": self.driver_id.id,
            "employee_id": self.employee_id.id,
            "expiry_date": self.expiry_date,
            "days_to_expire": self.days_to_expire,
            "state": self.state,
        }

    def _canonical(self):
        self.ensure_one()
        return self.canonical_document_id

    def action_set_draft(self):
        return self._canonical().action_reactivate_document()

    def action_set_valid(self):
        return self._canonical().action_confirm_document()

    def action_set_expired(self):
        return self._canonical().action_mark_expired()

    def action_cancel(self):
        return self._canonical().action_cancel_document()

    def action_open_canonical_document(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.display_name,
            "res_model": "fleetone.document",
            "res_id": self.canonical_document_id.id,
            "view_mode": "form",
            "target": "current",
        }

    @api.model_create_multi
    def create(self, vals_list):
        raise AccessError(
            _("Driver Document is a compatibility register. Create documents in FleetOne Documents.")
        )

    def write(self, vals):
        raise AccessError(
            _("Driver Document compatibility rows are read-only. Edit the canonical FleetOne Document.")
        )

    def unlink(self):
        raise AccessError(
            _("Driver Document compatibility rows cannot be deleted. Maintain the canonical FleetOne Document.")
        )

